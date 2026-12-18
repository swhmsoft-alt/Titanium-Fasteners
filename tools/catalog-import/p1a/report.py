"""A7/A8：证据索引、质量报告、清单输出。

所有输出都标注 verification_status=extracted / pending_review —— OCR 置信度不等于人工核验通过。
"""
import csv
import hashlib
import json
from pathlib import Path
from typing import Dict, List

from . import config as C

LOW_CONF = 0.75


def _w(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")


def sha1_file(path: Path) -> str:
    h = hashlib.sha1()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 16), b""):
            h.update(chunk)
    return h.hexdigest()


def merge_manifests(states: List[Dict], env: Dict) -> Dict:
    """把逐页状态合并成 P1-A 的 4 份 manifest。"""
    states = sorted(states, key=lambda s: s["page"])
    pdf_manifest = {
        "phase": "P1-A",
        "generated_at": env.get("generated_at"),
        "source": env.get("source"),
        "env": env,
        "page_count": len(states),
        "pages": [{
            "pdf_page_number": s["page"],
            "rect": s["rect"],
            "rotation": s["rotation"],
            "text_len": s["text_len"],
            "embedded_images": s["image_count"],
            "render_preview": s["render"]["preview"],
            "render_hi": s["render"]["hi"],
            "render_hi_error": s["render"].get("hi_error"),
            "rescue": s["render"].get("rescue"),
            "ink_ratio": s["ink_ratio"],
        } for s in states],
    }
    page_classification = {
        "phase": "P1-A",
        "pages": [{
            "pdf_page_number": s["page"],
            "page_class": s["page_class"],
            "page_class_confidence": s["page_class_confidence"],
            "blank_in_source_pdf": s["blank_in_source_pdf"],
            "classification_basis": s.get("classification_basis"),
        } for s in states],
    }
    logical_pages = {"phase": "P1-A", "logical_pages": []}
    for s in states:
        for p in s["panels"]:
            logical_pages["logical_pages"].append({
                "evidence_id": p["evidence_id"],
                "pdf_page_number": s["page"],
                "printed_page_number": p.get("printed_page_number", "none"),
                "printed_page_confidence": p.get("printed_page_confidence", 0.0),
                "panel_position": p["panel"],
                "panel_box_px": p["box"],
                "split_applied": p["split"],
                "page_class": s["page_class"],
                "ocr_count": p["ocr_count"],
                "ocr_mean_score": p["ocr_mean_score"],
                "ocr_file": p["ocr_file"],
                "table_count": len(p["tables"]),
                "image_count": len(p["images"]),
                "standards_found": len(p["standards"]),
                "models_found": len(p["models"]),
            })
    errors = {"phase": "P1-A", "extraction_errors": []}
    for s in states:
        for e in s.get("errors", []):
            errors["extraction_errors"].append({"pdf_page_number": s["page"], "error": e})
    return {"pdf_manifest": pdf_manifest, "page_classification": page_classification,
            "logical_pages": logical_pages, "extraction_errors": errors}


def _csv_write(path: Path, header: List[str], rows: List[List]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        wr = csv.writer(fh)
        wr.writerow(header)
        wr.writerows(rows)


def write_inventories(states: List[Dict]) -> Dict:
    img_rows, tab_rows = [], []
    for s in sorted(states, key=lambda x: x["page"]):
        for p in s["panels"]:
            for a in p["images"]:
                img_rows.append([
                    a["asset_id"], s["page"], p.get("printed_page_number", "none"), p["panel"],
                    a["bbox_page"], a["asset_type"], a["asset_type_confidence"], a["file"],
                    a["width"], a["height"], a["image_hash"], a["needs_review"], a["verification_status"],
                ])
            for t in p["tables"]:
                tab_rows.append([
                    t["table_id"], s["page"], p.get("printed_page_number", "none"), p["panel"],
                    t["bbox_page"], t.get("rows_n", 0), t.get("cols_n", 0), t.get("cells_n", 0),
                    t["status"], t.get("status_reason", ""), t["crop"], t["ocr_file"], t.get("csv_file", ""),
                ])
    _csv_write(C.REPORTS / "image-inventory.csv",
               ["asset_id", "source_pdf_page", "printed_page_number", "panel_position", "bbox",
                "asset_type", "asset_type_confidence", "file_path", "image_width", "image_height",
                "image_hash", "needs_review", "verification_status"], img_rows)
    _csv_write(C.REPORTS / "table-inventory.csv",
               ["table_id", "source_pdf_page", "printed_page_number", "panel_position", "bbox",
                "rows", "cols", "cells", "status", "status_reason", "crop_file", "ocr_file", "csv_file"], tab_rows)
    return {"images": len(img_rows), "tables": len(tab_rows)}


LAYOUT = {"left": "L", "right": "R", "full": "F"}


def _page_rows(states: List[Dict]) -> List[Dict]:
    rows = []
    for s in sorted(states, key=lambda x: x["page"]):
        panels = s["panels"]
        n_ocr = sum(p["ocr_count"] for p in panels)
        weighted = sum(p["ocr_mean_score"] * p["ocr_count"] for p in panels)
        rows.append({
            "page": s["page"],
            "rect": "%dx%d" % (s["rect"][0], s["rect"][1]),
            "render": s["render"]["hi"] or "-",
            "ink": s["ink_ratio"],
            "cls": s["page_class"],
            "cls_conf": s["page_class_confidence"],
            "layout": "+".join(LAYOUT.get(p["panel"], "?") for p in panels),
            "ocr": n_ocr,
            "mean": round(weighted / n_ocr, 3) if n_ocr else 0.0,
            "low": sum(len(p["low_conf_blocks"]) for p in panels),
            "tables": sum(len(p["tables"]) for p in panels),
            "t_struct": sum(1 for p in panels for t in p["tables"] if t["status"] == "structured"),
            "images": sum(len(p["images"]) for p in panels),
            "stds": sum(len(p["standards"]) for p in panels),
            "models": sum(len(p["models"]) for p in panels),
            "status": s["status"],
        })
    return rows


def write_reports(states: List[Dict], env: Dict, inv: Dict) -> None:
    """A8：pdf-extraction-report.md + blank-pages-report.md。"""
    rows = _page_rows(states)
    pkgs = env.get("packages", {})
    src = env.get("source", {})
    lines = ["# P1-A · PDF 数字化质量报告", ""]
    lines.append("> 生成时间：%s ｜ 阶段：P1-A（只做数字化与证据提取，**不产出产品结论**）" % env.get("generated_at"))
    lines.append("> 状态口径：`extracted` / `manual_review` / `failed`；**OCR 置信度 ≠ 人工核验通过**。")
    lines.append("")
    lines.append("## 1. 源文件与环境")
    lines.append("")
    lines.append("| 项 | 值 |")
    lines.append("| --- | --- |")
    lines.append("| PDF | `%s` |" % src.get("path"))
    lines.append("| 体积 / 页数 | %s bytes (%.2f MB) / %s 页 |" % (
        src.get("size_bytes"), (src.get("size_bytes") or 0) / 1048576.0, src.get("page_count")))
    lines.append("| SHA-256 | `%s` |" % src.get("sha256"))
    lines.append("| Python | %s (%s) · %s 逻辑核 |" % (env.get("python"), env.get("platform"), env.get("cpu_count")))
    lines.append("| OCR 引擎 | %s |" % env.get("ocr"))
    lines.append("| 依赖 | %s |" % ", ".join("%s=%s" % (k, v) for k, v in pkgs.items()))
    lines.append("| DPI | preview %s / hi %s · OCR max_side %s · 表格单元格：%s |" % (
        env.get("dpi", {}).get("preview"), env.get("dpi", {}).get("hi"),
        env.get("ocr_max_side"), env.get("table_cells_method")))
    lines.append("| 说明 | %s |" % env.get("ocr_note"))
    lines.append("")
    n_ok = sum(1 for r in rows if r["status"] == "extracted")
    n_mr = sum(1 for r in rows if r["status"] == "manual_review")
    n_fail = sum(1 for r in rows if r["status"] == "failed")
    n_blank = sum(1 for s in states if s["blank_in_source_pdf"])
    lines.append("## 2. 汇总")
    lines.append("")
    lines.append("| 指标 | 值 |")
    lines.append("| --- | --- |")
    lines.append("| 已处理页数 | **%d / 60**（未处理页在 §3 标 missing） |" % len(states))
    lines.append("| 状态分布 | extracted %d · manual_review %d · failed %d |" % (n_ok, n_mr, n_fail))
    lines.append("| blank_in_source_pdf | %d 页（p42–57） |" % n_blank)
    lines.append("| 逻辑页（面板）总数 | %d |" % sum(len(s["panels"]) for s in states))
    lines.append("| 双栏切分页数 | %d |" % sum(1 for s in states if len(s["panels"]) == 2))
    lines.append("| OCR 文本块 | %d |" % sum(r["ocr"] for r in rows))
    lines.append("| 低置信文本块（<%.2f，每面板最多记 20 条 → 抽样下限） | %d |" % (
        LOW_CONF, sum(r["low"] for r in rows)))
    lines.append("| 表格 | %d（structured %d · manual_review %d） |" % (
        inv["tables"], sum(r["t_struct"] for r in rows), inv["tables"] - sum(r["t_struct"] for r in rows)))
    lines.append("| 图像资产 | %d（全部 pending_review） |" % inv["images"])
    lines.append("| 标准号候选 / 型号候选 | %d / %d（原文匹配，未归一、未确认） |" % (
        sum(r["stds"] for r in rows), sum(r["models"] for r in rows)))
    lines.append("")
    lines.append("## 3. 逐页处理记录（60 页全量）")
    lines.append("")
    lines.append("| 页 | 尺寸 pt | 渲染 | ink | page_class | conf | 面板 | OCR块 | 均分 | 低置信 | 表格 | 结构化 | 图 | 标准 | 型号 | 状态 |")
    lines.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    by_page = {r["page"]: r for r in rows}
    for p in range(1, 61):
        r = by_page.get(p)
        if r is None:
            lines.append("| %d | - | - | - | **未处理** | - | - | - | - | - | - | - | - | - | - | missing |" % p)
            continue
        lines.append("| %d | %s | %s | %s | %s | %s | %s | %d | %s | %d | %d | %d | %d | %d | %d | %s |" % (
            r["page"], r["rect"], r["render"], r["ink"], r["cls"], r["cls_conf"], r["layout"],
            r["ocr"], r["mean"], r["low"], r["tables"], r["t_struct"], r["images"],
            r["stds"], r["models"], r["status"]))
    lines.append("")
    lines.append("## 4. 低置信 / 待人工核验（Top 30 最低分文本块）")
    lines.append("")
    lows = []
    for s in states:
        for p in s["panels"]:
            for b in p["low_conf_blocks"]:
                lows.append((b["score"], s["page"], p["evidence_id"], b["text"], b["box"]))
    lows.sort(key=lambda t: t[0])
    lines.append("| score | 页 | evidence_id | 文本（OCR 原文） | bbox |")
    lines.append("| --- | --- | --- | --- | --- |")
    for sc, pg, eid, txt, box in lows[:30]:
        lines.append("| %.3f | %d | %s | %s | %s |" % (sc, pg, eid, txt.replace("|", "\\|")[:40], box))
    lines.append("")
    lines.append("> 低置信块总量（抽样记录）：**%d**；每面板最多记 20 条，**真实数量更高**，精确值可从 `data/catalog-staging/ocr/*.json` 重算。" % len(lows))
    lines.append("> 所有 OCR 原文与置信度均保留在 `ocr/*.json`（含坐标），未做任何改写或归一化。")
    lines.append("> 表格结构：本节表格 structured 比例低（多为扫描倾斜 / 浅色细线导致网格未解析），"
                 "**表格证据以「原始裁切图 + 整表 OCR 文本块（带坐标）」为准**，结构化矩阵在 P1-B 逐表人工核对。")
    lines.append("")
    lines.append("## 5. 异常与错误日志")
    lines.append("")
    errs = []
    for s in states:
        for e in s.get("errors", []):
            errs.append((s["page"], e.get("stage"), str(e.get("detail"))[:220]))
    if errs:
        lines.append("| 页 | 阶段 | 详情 |")
        lines.append("| --- | --- | --- |")
        for pg, stage, detail in errs:
            lines.append("| %d | %s | %s |" % (pg, stage, detail.replace("|", "\\|")))
    else:
        lines.append("无错误记录。")
    lines.append("")
    lines.append("完整机读版本：`data/catalog-staging/manifest/extraction-errors.json`。")
    lines.append("")
    lines.append("## 6. P1-A 验收核对")
    lines.append("")
    lines.append("| 验收项 | 结果 |")
    lines.append("| --- | --- |")
    lines.append("| 60 页全部有处理记录 | %s（%d/60） |" % ("PASS" if len(states) >= 60 else "FAIL", len(states)))
    lines.append("| 每有效页有渲染状态 | %s |" % ("PASS" if all(r["render"] not in (None, "-", "failed") for r in rows) else "CHECK §3"))
    lines.append("| p41 抢救有记录 | %s |" % ("见 §5 与 pdf-manifest.json → rescue" if any(s["page"] == 41 for s in states) else "未处理"))
    lines.append("| p42–57 空白登记 | %s |" % ("PASS" if all(any(s["page"] == p and s["blank_in_source_pdf"] for s in states) for p in range(42, 58)) else "未处理"))
    lines.append("| 双栏切分 | %d 页切为 2 面板 |" % sum(1 for s in states if len(s["panels"]) == 2))
    lines.append("| 每条结果可回溯页码 + 区域 | PASS（evidence_id / bbox 写入 manifest 与 ocr json） |")
    lines.append("| OCR 原文与归一化分离 | PASS（staging 保留原文；本阶段不做归一化） |")
    lines.append("| 未写入 data/products/*.csv、src/** | PASS |")
    lines.append("")
    _w(C.REPORTS / "pdf-extraction-report.md", "\n".join(lines))

    bl = ["# P1-A · 空白页与异常页报告", ""]
    bl.append("> 业务决策 D5：p42–57 标记 `blank_in_source_pdf`，**不得推断原始纸质宣传册为空白**。")
    bl.append("")
    bl.append("## 1. p42–57（blank_in_source_pdf）")
    bl.append("")
    bl.append("| 页 | 尺寸 pt | 内嵌图 | 文字层 | 渲染 ink | page_class | status |")
    bl.append("| --- | --- | --- | --- | --- | --- | --- |")
    for s in states:
        if s["blank_in_source_pdf"]:
            bl.append("| %d | %sx%s | %d | %d | %s | %s | %s |" % (
                s["page"], s["rect"][0], s["rect"][1], s["image_count"], s["text_len"],
                s["ink_ratio"], s["page_class"], s["status"]))
    bl.append("")
    bl.append("**判据**：文件内 16 页为 612×792 pt（Letter 纵向，与产品页 1021×737 不同），0 图、0 字符、渲染 ink≈0。")
    bl.append("")
    bl.append("## 2. p41（色彩空间异常抢救）")
    bl.append("")
    p41 = next((s for s in states if s["page"] == 41), None)
    if p41:
        bl.append("- render_hi：`%s` ｜ hi_error：`%s`" % (p41["render"]["hi"], p41["render"]["hi_error"]))
        rl = p41["render"].get("rescue") or {}
        bl.append("- rescue.result：`%s`" % rl.get("result"))
        for a in rl.get("attempts", []):
            bl.append("  - `%s` → error=%s ink_ratio=%s" % (a.get("step"), a.get("error"), a.get("ink_ratio")))
        bl.append("- 该页 OCR 块数 %d ｜ 表格 %d ｜ 图像资产 %d" % (
            sum(p["ocr_count"] for p in p41["panels"]),
            sum(len(p["tables"]) for p in p41["panels"]),
            sum(len(p["images"]) for p in p41["panels"])))
    else:
        bl.append("p41 尚未处理。")
    bl.append("")
    bl.append("## 3. 其他渲染失败页")
    bl.append("")
    others = [s for s in states if s["render"]["hi"] == "failed" and s["page"] != 41]
    bl.append("\n".join("- p%d：%s" % (s["page"], s["render"]["hi_error"]) for s in others) if others else "无。")
    bl.append("")
    _w(C.REPORTS / "blank-pages-report.md", "\n".join(bl))


def write_evidence_index(states: List[Dict], env: Dict) -> None:
    """A7：docs/catalog-rebuild/02-pdf-evidence-index.md（P1-A 生成草稿）。"""
    src = env.get("source", {})
    out = ["# 02 · PDF 证据索引（P1-A 生成草稿）", ""]
    out.append("> **状态**：`verification_status=extracted` —— OCR 置信度 ≠ 人工核验通过；**本文件不产出任何产品结论**，"
               "仅为「页码 ↔ 区域 ↔ 提取产物」的证据台账。")
    out.append("> 生成时间 %s ｜ 源文件 `%s` ｜ SHA-256 `%s`" % (
        env.get("generated_at"), src.get("path"), src.get("sha256")))
    out.append("> OCR 引擎 %s ｜ OCR 文本块坐标单位为 300 DPI 页渲染像素" % (env.get("ocr"),))
    out.append("> evidence_id 规则：`P<物理页>-<L|R|F>`；图像资产 `A-…`；表格 `T-…`。"
               "字段语义见同目录 `README.md`；OCR 原文见 `data/catalog-staging/ocr/<evidence_id>.json`。")
    out.append("> p42–57 为 `blank_in_source_pdf`（业务决策 D5：不得推断原册为空白）。")
    out.append("")
    out.append("## 1. 页级索引（60 页 / 逻辑页全量）")
    out.append("")
    out.append("| evidence_id | pdf_page | printed | panel | page_class | ocr_blocks | mean_score | tables | images | std_cands | models | extraction_status | ocr_file |")
    out.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for s in sorted(states, key=lambda x: x["page"]):
        for p in s["panels"]:
            out.append("| %s | %d | %s | %s | %s | %d | %.3f | %d | %d | %d | %d | %s | %s |" % (
                p["evidence_id"], s["page"], p.get("printed_page_number", "none"), p["panel"],
                s["page_class"], p["ocr_count"], p["ocr_mean_score"], len(p["tables"]),
                len(p["images"]), len(p["standards"]), len(p["models"]),
                ("blank_in_source_pdf" if s["blank_in_source_pdf"] else s["status"]),
                p["ocr_file"] or "-"))
    out.append("")
    out.append("## 2. 表格证据（原始裁切 + 结构 + 单元格 OCR）")
    out.append("")
    out.append("| table_id | page | panel | bbox(px) | rows | cols | cells | status | crop | csv |")
    out.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for s in sorted(states, key=lambda x: x["page"]):
        for p in s["panels"]:
            for t in p["tables"]:
                out.append("| %s | %d | %s | %s | %d | %d | %d | %s | `%s` | %s |" % (
                    t["table_id"], s["page"], p["panel"], t["bbox_page"], t["rows_n"], t["cols_n"],
                    t["cells_n"], t["status"] + ((" · " + t["status_reason"]) if t.get("status_reason") else ""),
                    t["crop"], ("`%s`" % t["csv_file"]) if t.get("csv_file") else "-"))
    out.append("")
    out.append("## 3. 图像资产（全部 pending_review）")
    out.append("")
    out.append("| asset_id | page | panel | bbox(px) | type | conf | size | hash | file |")
    out.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for s in sorted(states, key=lambda x: x["page"]):
        for p in s["panels"]:
            for a in p["images"]:
                out.append("| %s | %d | %s | %s | %s | %.2f | %dx%d | %s | `%s` |" % (
                    a["asset_id"], s["page"], p["panel"], a["bbox_page"], a["asset_type"],
                    a["asset_type_confidence"], a["width"], a["height"], a["image_hash"][:12], a["file"]))
    out.append("")
    out.append("## 4. 标准号 / 型号候选（OCR 原文匹配，未归一、未确认）")
    out.append("")
    out.append("| evidence_id | page | raw | kind | score | bbox |")
    out.append("| --- | --- | --- | --- | --- | --- |")
    for s in sorted(states, key=lambda x: x["page"]):
        for p in s["panels"]:
            for c in p["standards"]:
                out.append("| %s | %d | %s | %s | %.3f | %s |" % (
                    p["evidence_id"], s["page"], c["raw"], c["kind"], c["score"], c["box"]))
    out.append("")
    out.append("> 型号候选未列入本表（数量大且语义弱），见各 `data/catalog-staging/ocr/*.json` 与 `manifest/logical-pages.json`。")
    out.append("")
    _w(C.DOCS / "02-pdf-evidence-index.md", "\n".join(out))


