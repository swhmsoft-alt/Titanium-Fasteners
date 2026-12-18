"""P1-A 编排：A1 校验 → A3 渲染+分类 → A4 抢救/空白 → A5 双栏切分 → A6 提取 → A7 索引 → A8 报告。

用法（仓库根目录执行）：
    python tools/catalog-import/run_p1a.py --pages 1-2        # 试跑
    python tools/catalog-import/run_p1a.py                    # 全量 60 页 + 输出报告
    python tools/catalog-import/run_p1a.py --merge-only       # 仅合并已跑页并出报告

纪律：不写 data/products/*.csv，不写 src/**，不产出产品结论。
"""
import argparse
import hashlib
import json
import sys
import time
import traceback
from datetime import datetime, timezone
from pathlib import Path

import cv2
import fitz

sys.path.insert(0, str(Path(__file__).resolve().parent))

from p1a import config as C  # noqa: E402
from p1a import report as R  # noqa: E402
from p1a.extract import (assign_cells, classify_asset, detect_image_regions,  # noqa: E402
                         detect_tables, find_candidates, ocr_blocks, table_structure)
from p1a.imaging import (crop, ink_ratio, render_page, rescue_render,  # noqa: E402
                         split_panels, tight_bbox)
from p1a.ocr_engine import get_engine  # noqa: E402

TAG = {"left": "L", "right": "R", "full": "F"}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_pages(spec: str, total: int):
    if not spec:
        return list(range(1, total + 1))
    out = []
    for part in spec.split(","):
        part = part.strip()
        if "-" in part:
            a, b = part.split("-", 1)
            out.extend(range(int(a), int(b) + 1))
        elif part:
            out.append(int(part))
    return [p for p in out if 1 <= p <= total]


def classify_page(page_no: int, blocks, tables_n: int, standards_n: int, blank: bool):
    if blank:
        return "blank", 1.0, "blank_in_source_pdf"
    text = " ".join(b["text"] for b in blocks).lower()
    scores = {}

    def add(cls, weight):
        scores[cls] = scores.get(cls, 0.0) + weight

    if page_no == 1:
        add("cover", 3)
    for kw in ("目录", "contents"):
        if kw in text:
            add("contents", 3)
    for kw in ("公司简介", "公司介绍", "企业简介", "about us", "company profile", "工厂"):
        if kw in text:
            add("company_profile", 3)
    for kw in ("认证", "证书", "certificate", "资质", "iso 9001"):
        if kw in text:
            add("certification", 3)
    for kw in ("材质", "材料", "牌号", "化学成分", "力学性能", "mechanical properties"):
        if kw in text:
            add("material_properties", 3)
    for kw in ("标记", "标识", "marking"):
        if kw in text:
            add("marking_guide", 3)
    for kw in ("工艺流程", "生产工艺", "制造流程", "production process", "manufacturing process"):
        if kw in text:
            add("manufacturing_process", 3)
    if tables_n:
        add("technical_table", tables_n * 2.0)
    if standards_n:
        add("standard_product", standards_n * 2.0)
    for kw in ("尺寸", "规格", "dimension"):
        if kw in text:
            add("technical_table", 1.0)
    if not scores:
        return "unknown", 0.3, "no_keyword_hit"
    total = sum(scores.values())
    cls, top = max(scores.items(), key=lambda kv: kv[1])
    conf = round(min(0.95, max(0.35, top / total)), 3)
    return cls, conf, "keywords:" + ",".join("%s=%g" % (k, v) for k, v in sorted(scores.items()))


def rel(path: Path) -> str:
    return str(path.relative_to(C.ROOT)).replace("\\", "/")

def _blank_panel(idx: int, note=None) -> dict:
    return {"evidence_id": "P%03d-F" % idx, "panel": "full", "box": [0, 0, 0, 0], "split": False,
            "panel_image": None, "ocr_file": None, "ocr_count": 0, "ocr_mean_score": 0.0,
            "chars": 0, "standards": [], "models": [], "tables": [], "images": [],
            "printed_page_number": "none", "printed_page_confidence": 0.0,
            "low_conf_blocks": [], "note": note}


def process_page(doc, engine, idx: int, skip_ocr: bool) -> dict:
    page = doc[idx - 1]
    state = {
        "page": idx,
        "rect": [round(page.rect.width), round(page.rect.height)],
        "rotation": int(page.rotation or 0),
        "text_len": len(page.get_text().strip()),
        "image_count": len(page.get_images(full=True)),
        "render": {"preview": None, "hi": None, "hi_error": None, "rescue": None},
        "ink_ratio": 0.0,
        "blank_in_source_pdf": idx in C.BLANK_IN_SOURCE_PDF,
        "page_class": "unknown", "page_class_confidence": 0.0, "classification_basis": None,
        "panels": [], "status": "extracted", "errors": [],
    }

    prev, perr = render_page(page, C.DPI_PREVIEW)
    if prev is None:
        state["render"]["preview"] = "failed"
        state["errors"].append({"stage": "render_preview", "detail": perr})
    else:
        cv2.imwrite(str(C.page_file(C.PREVIEW, idx, "jpg")), prev, [cv2.IMWRITE_JPEG_QUALITY, 82])
        state["render"]["preview"] = "ok"
        state["ink_ratio"] = round(ink_ratio(prev), 5)
    prev = None

    hi, herr = render_page(page, C.DPI_HI)
    if hi is None:
        state["render"]["hi"] = "failed"
        state["render"]["hi_error"] = herr
        state["errors"].append({"stage": "render_hi", "detail": herr})
    else:
        cv2.imwrite(str(C.page_file(C.HI, idx, "jpg")), hi, [cv2.IMWRITE_JPEG_QUALITY, 88])
        state["render"]["hi"] = "ok"

    # A4：有内嵌图但渲染全白 → 色彩空间异常 → 抢救
    if state["image_count"] > 0 and idx not in C.BLANK_IN_SOURCE_PDF:
        ratio = ink_ratio(hi) if hi is not None else 0.0
        if hi is None or ratio < 0.0005:
            hi2, rlog = rescue_render(doc, page, C.DPI_HI, C.page_file(C.HI, idx, "jpg"))
            state["render"]["rescue"] = rlog
            state["errors"].append({"stage": "rescue", "detail": str(rlog.get("result"))})
            if hi2 is not None:
                hi = hi2
                state["render"]["hi"] = "ok:rescue"
                state["ink_ratio"] = round(ink_ratio(hi), 5)
                state["ink_ratio_source"] = "rescue_image(预渲染为空白)"

    if idx in C.BLANK_IN_SOURCE_PDF:
        state["page_class"] = "blank"
        state["page_class_confidence"] = 1.0
        state["classification_basis"] = "blank_in_source_pdf(D5：不得推断原册为空白)"
        state["panels"] = [_blank_panel(idx, note="blank_in_source_pdf")]
        return state

    if hi is None:
        state["status"] = "failed"
        state["errors"].append({"stage": "hi_missing", "detail": "no usable hi-res image"})
        state["panels"] = [_blank_panel(idx, note="render_failed")]
        return state

    all_blocks, all_stds, tables_n = [], 0, 0
    for pd in split_panels(hi):
        side, pbox = pd["panel"], pd["box"]
        tag = TAG[side]
        eid = "P%03d-%s" % (idx, tag)
        ox, oy = pbox[0], pbox[1]
        pcrop = crop(hi, pbox)
        panel_img = C.PANELS / ("pdf-page-%03d-%s.jpg" % (idx, side))
        cv2.imwrite(str(panel_img), pcrop, [cv2.IMWRITE_JPEG_QUALITY, 90])
        cbox = tight_bbox(pcrop)

        blocks = [] if skip_ocr else ocr_blocks(engine, pcrop, C.OCR_MAX_SIDE, offset=(ox, oy))
        ocr_path = C.OCR_DIR / ("pdf-page-%03d-%s.json" % (idx, side))
        R.write_json(ocr_path, {"evidence_id": eid, "pdf_page_number": idx, "panel_position": side,
                                "engine": engine.info() if engine else None,
                                "panel_box_px": pbox, "blocks": blocks})
        for b in blocks:
            b["evidence_id"] = eid
        stds, models = find_candidates(blocks)
        all_blocks.extend(blocks)
        all_stds += len(stds)
        tables = []
        if not skip_ocr:
            import csv as _csv
            for ti, td in enumerate(detect_tables(pcrop), start=1):
                tb = td["bbox"]
                tid = "T-P%03d-%s-%02d" % (idx, tag, ti)
                tb_page = [tb[0] + ox, tb[1] + oy, tb[2] + ox, tb[3] + oy]
                t_img = crop(pcrop, tb)
                crop_path = C.TABLE_RAW / (tid + ".png")
                cv2.imwrite(str(crop_path), t_img)
                struct = table_structure(pcrop, tb)
                t_blocks = ocr_blocks(engine, t_img, C.OCR_MAX_SIDE, offset=(ox + tb[0], oy + tb[1]))
                matrix, cell_status = assign_cells(struct, t_blocks, (ox + tb[0], oy + tb[1]))
                ocr_t = C.TABLE_OCR / (tid + ".json")
                R.write_json(ocr_t, {"table_id": tid, "pdf_page_number": idx, "panel_position": side,
                                     "bbox_page": tb_page, "rows": struct["rows"], "cols": struct["cols"],
                                     "structure_status": cell_status,
                                     "structure_reason": struct.get("reason"),
                                     "blocks": t_blocks, "cells": matrix})
                csv_path = ""
                if matrix:
                    csv_p = C.TABLES / (tid + ".csv")
                    with open(csv_p, "w", newline="", encoding="utf-8-sig") as fh:
                        wr = _csv.writer(fh)
                        for row in matrix:
                            wr.writerow([c["text"] for c in row])
                    csv_path = rel(csv_p)
                tables.append({
                    "table_id": tid, "bbox_page": tb_page, "crop": rel(crop_path),
                    "ocr_file": rel(ocr_t), "csv_file": csv_path,
                    "rows_n": max(0, len(struct["rows"]) - 1),
                    "cols_n": max(0, len(struct["cols"]) - 1),
                    "cells_n": sum(len(r) for r in matrix), "status": cell_status,
                    "status_reason": struct.get("reason") or "",
                    "verification_status": "pending_review"})
                tables_n += 1

        excl = [[b["box"][0] - ox, b["box"][1] - oy, b["box"][2] - ox, b["box"][3] - oy] for b in blocks]
        excl += [[t["bbox_page"][0] - ox, t["bbox_page"][1] - oy,
                  t["bbox_page"][2] - ox, t["bbox_page"][3] - oy] for t in tables]
        images = []
        if not skip_ocr:
            for ai, rb in enumerate(detect_image_regions(pcrop, excl), start=1):
                aid = "A-P%03d-%s-%02d" % (idx, tag, ai)
                reg = crop(pcrop, rb)
                ap = C.IMG_RAW / (aid + ".png")
                cv2.imwrite(str(ap), reg)
                atype, aconf, needrev = classify_asset(reg)
                images.append({
                    "asset_id": aid,
                    "bbox_page": [rb[0] + ox, rb[1] + oy, rb[2] + ox, rb[3] + oy],
                    "file": rel(ap), "width": int(reg.shape[1]), "height": int(reg.shape[0]),
                    "image_hash": R.sha1_file(ap), "asset_type": atype,
                    "asset_type_confidence": aconf, "needs_review": bool(needrev),
                    "verification_status": "pending_review"})

        printed, pconf = "none", 0.0
        pane_h = max(1, pcrop.shape[0])
        for b in blocks:
            txt = b["text"].strip()
            if txt.isdigit() and 1 <= int(txt) <= 300:
                y_rel = (b["box"][1] - oy) / float(pane_h)
                weight = b["score"] * (1.4 if (y_rel > 0.86 or y_rel < 0.10) else 0.5)
                if weight > pconf:
                    printed, pconf = txt, round(b["score"], 3)

        state["panels"].append({
            "evidence_id": eid, "panel": side, "box": pbox, "split": bool(pd["split"]),
            "content_box_page": [cbox[0] + ox, cbox[1] + oy, cbox[2] + ox, cbox[3] + oy],
            "panel_image": rel(panel_img), "ocr_file": rel(ocr_path),
            "ocr_count": len(blocks),
            "ocr_mean_score": round(sum(b["score"] for b in blocks) / len(blocks), 4) if blocks else 0.0,
            "chars": sum(len(b["text"]) for b in blocks),
            "standards": stds, "models": models, "tables": tables, "images": images,
            "printed_page_number": printed, "printed_page_confidence": pconf,
            "low_conf_blocks": [b for b in blocks if b["score"] < R.LOW_CONF][:20]})

    state["page_class"], state["page_class_confidence"], state["classification_basis"] = classify_page(
        idx, all_blocks, tables_n, all_stds, False)
    if any(any(t["status"] != "structured" for t in p["tables"]) for p in state["panels"]):
        state["status"] = "manual_review"
    return state


def collect_env(engine) -> dict:
    import os
    import platform
    from importlib import metadata

    def ver(name):
        try:
            return metadata.version(name)
        except Exception:  # noqa: BLE001
            return "not-installed"

    return {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "phase": "P1-A",
        "python": sys.version.split()[0],
        "platform": platform.platform(),
        "cpu_count": os.cpu_count(),
        "packages": {
            "pymupdf": ver("pymupdf"), "pillow": ver("pillow"), "numpy": ver("numpy"),
            "opencv-python-headless": ver("opencv-python-headless"),
            "rapidocr-onnxruntime": ver("rapidocr-onnxruntime"), "onnxruntime": ver("onnxruntime"),
            "pydantic": ver("pydantic"), "paddlepaddle": ver("paddlepaddle"), "paddleocr": ver("paddleocr"),
        },
        "ocr": engine.info() if engine else None,
        "ocr_note": "paddlepaddle/paddleocr 在 Python 3.14 无 wheel，按 OcrEngine 抽象降级为 rapidocr_onnxruntime",
        "dpi": {"preview": C.DPI_PREVIEW, "hi": C.DPI_HI},
        "ocr_max_side": C.OCR_MAX_SIDE,
        "table_cells_method": "whole-table OCR + 几何落格（不再逐格 OCR）",
        "blank_in_source_pdf": sorted(C.BLANK_IN_SOURCE_PDF),
    }


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", default="")
    ap.add_argument("--skip-ocr", action="store_true")
    ap.add_argument("--merge-only", action="store_true")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--no-merge", action="store_true")
    args = ap.parse_args(argv)

    C.ensure_dirs()
    if not C.PDF_PATH.exists():
        print("PDF not found:", C.PDF_PATH)
        return 2
    doc = fitz.open(str(C.PDF_PATH))
    total = doc.page_count
    engine = None
    if not args.merge_only and not args.skip_ocr:
        engine = get_engine()
    env = collect_env(engine)
    env["source"] = {"path": rel(C.PDF_PATH), "size_bytes": C.PDF_PATH.stat().st_size,
                     "page_count": total, "sha256": sha256_file(C.PDF_PATH)}
    if args.merge_only:
        prev = C.MANIFEST / "pdf-manifest.json"
        if prev.exists():
            try:
                prev_env = json.loads(prev.read_text(encoding="utf-8")).get("env", {})
                for key in ("ocr", "ocr_note", "generated_at"):
                    if prev_env.get(key):
                        env[key] = prev_env[key]
            except Exception:  # noqa: BLE001
                pass

    if not args.merge_only:
        t0 = time.time()
        for idx in parse_pages(args.pages, total):
            sf = C.PAGE_STATE / ("pdf-page-%03d.json" % idx)
            if sf.exists() and not args.force:
                print("skip page %03d (cached)" % idx, flush=True)
                continue
            ts = time.time()
            try:
                st = process_page(doc, engine, idx, args.skip_ocr)
            except Exception:  # noqa: BLE001
                st = {"page": idx, "rect": [0, 0], "rotation": 0, "text_len": 0, "image_count": 0,
                      "render": {"preview": "failed", "hi": "failed", "hi_error": "exception",
                                 "rescue": None},
                      "ink_ratio": 0.0, "blank_in_source_pdf": idx in C.BLANK_IN_SOURCE_PDF,
                      "page_class": "unknown", "page_class_confidence": 0.0,
                      "classification_basis": "exception",
                      "panels": [_blank_panel(idx, note="exception")], "status": "failed",
                      "errors": [{"stage": "exception", "detail": traceback.format_exc()[-900:]}]}
            R.write_json(sf, st)
            print("page %03d %s class=%s ocr=%d tables=%d images=%d %.1fs" % (
                idx, st["status"], st["page_class"],
                sum(p["ocr_count"] for p in st["panels"]),
                sum(len(p["tables"]) for p in st["panels"]),
                sum(len(p["images"]) for p in st["panels"]), time.time() - ts), flush=True)
        print("processed in %.1fs" % (time.time() - t0), flush=True)

    states = [json.loads(f.read_text(encoding="utf-8"))
              for f in sorted(C.PAGE_STATE.glob("pdf-page-*.json"))]
    if args.no_merge:
        return 0
    merged = R.merge_manifests(states, env)
    R.write_json(C.MANIFEST / "pdf-manifest.json", merged["pdf_manifest"])
    R.write_json(C.MANIFEST / "page-classification.json", merged["page_classification"])
    R.write_json(C.MANIFEST / "logical-pages.json", merged["logical_pages"])
    R.write_json(C.MANIFEST / "extraction-errors.json", merged["extraction_errors"])
    inv = R.write_inventories(states)
    if len(states) >= total or args.force:
        R.write_reports(states, env, inv)
        R.write_evidence_index(states, env)
    print("merged %d/%d pages inventories=%s" % (len(states), total, inv), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())



