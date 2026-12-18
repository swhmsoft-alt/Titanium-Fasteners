"""P1-A 只读验收审计：核对数量关系与证据追溯。**不修改任何证据文件**，只打印 JSON 结果。

用法：python tools/catalog-import/audit_p1a.py
"""
import hashlib
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = ROOT / "data" / "catalog-staging"


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def section(title, data):
    print("=" * 72)
    print(title)
    print(json.dumps(data, ensure_ascii=False, indent=1)[:6000])


man = load(ST / "manifest/pdf-manifest.json")
cls = load(ST / "manifest/page-classification.json")
lp = load(ST / "manifest/logical-pages.json")
err = load(ST / "manifest/extraction-errors.json")
states = {}
for f in sorted((ST / "manifest/pages").glob("pdf-page-*.json")):
    states[int(f.stem.split("-")[-1])] = load(f)

# ── 1. 物理页完整性 ────────────────────────────────────────────────────────
pm = [p["pdf_page_number"] for p in man["pages"]]
pc = [p["pdf_page_number"] for p in cls["pages"]]
section("1. PHYSICAL_PAGES", {
    "manifest_pages": len(pm), "manifest_unique": len(set(pm)),
    "manifest_missing": [i for i in range(1, 61) if i not in set(pm)],
    "manifest_dups": [k for k, v in Counter(pm).items() if v > 1],
    "class_pages": len(pc),
    "manifest_eq_class": sorted(pm) == sorted(pc),
    "state_files": len(states),
    "states_eq_manifest": sorted(states) == sorted(pm),
    "blank_in_source_pdf": sum(1 for p in cls["pages"] if p["blank_in_source_pdf"]),
    "blank_flag_equals_42_57": all(p["blank_in_source_pdf"] == (42 <= p["pdf_page_number"] <= 57)
                                   for p in cls["pages"]),
    "page_class_blank": sum(1 for p in cls["pages"] if p["page_class"] == "blank"),
    "render_hi": dict(Counter(str(p["render_hi"]) for p in man["pages"])),
    "render_preview": dict(Counter(str(p["render_preview"]) for p in man["pages"])),
    "state_status": dict(Counter(s["status"] for s in states.values())),
    "errors_entries": len(err.get("extraction_errors", [])),
})

# ── 2. 逻辑页与裁切资产 ────────────────────────────────────────────────────
lps = lp["logical_pages"]
per_page = Counter(p["pdf_page_number"] for p in lps)
blank_pages = {p["pdf_page_number"] for p in cls["pages"] if p["blank_in_source_pdf"]}
split_pages = {n for n, c in per_page.items() if c == 2}
panel_files = sorted(f.name for f in (ST / "page-renders/panels").glob("*.jpg"))
expected = []
for n in sorted(per_page):
    if n in blank_pages:
        continue
    if per_page[n] == 2:
        expected += ["pdf-page-%03d-left.jpg" % n, "pdf-page-%03d-right.jpg" % n]
    else:
        expected += ["pdf-page-%03d-full.jpg" % n]
section("2. LOGICAL_PAGES_VS_CROPS", {
    "logical_pages": len(lps),
    "split_applied_true": sum(1 for p in lps if p["split_applied"]),
    "panel_position": dict(Counter(p["panel_position"] for p in lps)),
    "pages_with_two_panels": len(split_pages),
    "pages_with_one_panel": sum(1 for n, c in per_page.items() if c == 1),
    "one_panel_non_blank": sum(1 for n, c in per_page.items() if c == 1 and n not in blank_pages),
    "one_panel_blank": sum(1 for n, c in per_page.items() if c == 1 and n in blank_pages),
    "expected_panel_crops": len(expected),
    "actual_panel_crops": len(panel_files),
    "expected_eq_actual": sorted(expected) == panel_files,
    "unexpected_files": sorted(set(panel_files) - set(expected)),
    "missing_files": sorted(set(expected) - set(panel_files)),
    "ocr_files": len(list((ST / "ocr").glob("*.json"))),
})

# ── 3. 印刷页码统计 ──────────────────────────────────────────────────────
pp = [p.get("printed_page_number", "none") for p in lps]
found = [x for x in pp if x != "none"]
section("3. PRINTED_PAGE_NUMBERS", {
    "logical_pages": len(lps),
    "printed_found": len(found),
    "printed_none": pp.count("none"),
    "sum_check": len(found) + pp.count("none") == len(lps),
    "blank_logical_pages": sum(1 for p in lps if p["pdf_page_number"] in blank_pages),
    "none_on_blank": sum(1 for p in lps if p["pdf_page_number"] in blank_pages
                        and p.get("printed_page_number") == "none"),
    "none_on_nonblank": sum(1 for p in lps if p["pdf_page_number"] not in blank_pages
                            and p.get("printed_page_number") == "none"),
    "nonblank_logical_found": sum(1 for p in lps if p["pdf_page_number"] not in blank_pages
                                 and p.get("printed_page_number") != "none"),
    "duplicate_printed_values": {k: v for k, v in Counter(found).items() if v > 1},
    "distinct_printed_values": len(set(found)),
    "printed_range": [min(int(x) for x in found), max(int(x) for x in found)] if found else None,
})

# ── 4. 追溯性 ────────────────────────────────────────────────────────────
ocr_files = {}
for f in (ST / "ocr").glob("*.json"):
    ocr_files[f.name] = load(f)

block_total = 0
block_ok = 0
block_missing_key = 0
block_has_evidence_id = 0
for name, d in ocr_files.items():
    for b in d.get("blocks", []):
        block_total += 1
        if isinstance(b.get("box"), list) and len(b["box"]) == 4 and isinstance(b.get("score"), (int, float)) and b.get("text"):
            block_ok += 1
        else:
            block_missing_key += 1
        if b.get("evidence_id"):
            block_has_evidence_id += 1

# 候选→OCR 块回溯
std_total = std_hit = model_total = model_hit = 0
std_samples = []
model_samples = []
for n, s in states.items():
    for p in s["panels"]:
        fname = Path(p["ocr_file"]).name if p.get("ocr_file") else None
        blocks = ocr_files.get(fname, {}).get("blocks", []) if fname else []
        for c in p.get("standards", []):
            std_total += 1
            hit = any(b.get("box") == c["box"] and c["raw"].replace(" ", "").lower() in b.get("text", "").replace(" ", "").lower()
                      for b in blocks)
            std_hit += 1 if hit else 0
            if len(std_samples) < 3:
                std_samples.append({"eid": p["evidence_id"], "raw": c["raw"], "score": c["score"], "box": c["box"], "backtracked": hit})
        for m in p.get("models", []):
            model_total += 1
            hit = any(b.get("box") == m["box"] and m["raw"].replace(" ", "").lower() in b.get("text", "").replace(" ", "").lower()
                      for b in blocks)
            model_hit += 1 if hit else 0
            if len(model_samples) < 3:
                model_samples.append({"eid": p["evidence_id"], "raw": m["raw"], "score": m["score"], "box": m["box"], "backtracked": hit})

# 图像资产
img_total = img_exists = img_hash_ok = img_pending = img_in_panel = 0
img_bad = []
for n, s in states.items():
    for p in s["panels"]:
        px0, py0, px1, py1 = p.get("box", [0, 0, 0, 0])
        for a in p.get("images", []):
            img_total += 1
            f = ROOT / a["file"]
            if f.exists():
                img_exists += 1
                h = hashlib.sha1(f.read_bytes()).hexdigest()
                if h == a["image_hash"]:
                    img_hash_ok += 1
                else:
                    img_bad.append(a["asset_id"])
            if a.get("verification_status") == "pending_review":
                img_pending += 1
            bx = a["bbox_page"]
            if (bx[0] >= px0 - 2 and bx[1] >= py0 - 2 and bx[2] <= px1 + 2 and bx[3] <= py1 + 2):
                img_in_panel += 1

# 表格
tab_total = tab_crop = tab_ocr = tab_csv = tab_blocks_inside = tab_structured = 0
for n, s in states.items():
    for p in s["panels"]:
        for t in p.get("tables", []):
            tab_total += 1
            if (ROOT / t["crop"]).exists():
                tab_crop += 1
            ocr_p = ROOT / t["ocr_file"]
            if ocr_p.exists():
                tab_ocr += 1
                d = load(ocr_p)
                tx0, ty0, tx1, ty1 = t["bbox_page"]
                inside = sum(1 for b in d.get("blocks", [])
                             if b["box"][0] >= tx0 - 5 and b["box"][1] >= ty0 - 5
                             and b["box"][2] <= tx1 + 5 and b["box"][3] <= ty1 + 5)
                if inside == len(d.get("blocks", [])) and d.get("blocks"):
                    tab_blocks_inside += 1
            if t.get("csv_file") and (ROOT / t["csv_file"]).exists():
                tab_csv += 1
            if t["status"] == "structured":
                tab_structured += 1

section("4. TRACEABILITY", {
    "ocr_files": len(ocr_files),
    "ocr_blocks_total": block_total,
    "ocr_blocks_with_text_box_score": block_ok,
    "ocr_blocks_bad": block_missing_key,
    "ocr_blocks_with_per_block_evidence_id": block_has_evidence_id,
    "standard_candidates": std_total, "standard_backtracked": std_hit,
    "standard_backtrack_rate": round(std_hit / std_total, 4) if std_total else None,
    "standard_samples": std_samples,
    "model_candidates": model_total, "model_backtracked": model_hit,
    "model_backtrack_rate": round(model_hit / model_total, 4) if model_total else None,
    "model_samples": model_samples,
    "image_assets": img_total, "image_file_exists": img_exists,
    "image_hash_match": img_hash_ok, "image_hash_mismatch": img_bad,
    "image_pending_review": img_pending, "image_bbox_in_panel": img_in_panel,
    "tables": tab_total, "table_crop_exists": tab_crop, "table_ocr_json": tab_ocr,
    "table_blocks_all_inside_bbox": tab_blocks_inside,
    "table_csv": tab_csv, "table_structured": tab_structured,
})

# ── 5. 状态语义 ──────────────────────────────────────────────────────────
evidence_doc = (ROOT / "docs/catalog-rebuild/02-pdf-evidence-index.md").read_text(encoding="utf-8")
readme_doc = (ROOT / "docs/catalog-rebuild/README.md").read_text(encoding="utf-8")


def count_in(files, token):
    n = 0
    for f in files:
        try:
            n += f.read_text(encoding="utf-8").count(token)
        except Exception:
            pass
    return n


json_files = list(ST.rglob("*.json"))
section("5. STATUS_SEMANTICS", {
    "page_state_status": dict(Counter(s["status"] for s in states.values())),
    "asset_verification_status": dict(Counter(
        a["verification_status"] for s in states.values() for p in s["panels"] for a in p["images"])),
    "table_verification_status": dict(Counter(
        t["verification_status"] for s in states.values() for p in s["panels"] for t in p["tables"])),
    "doc02_tokens": {tok: evidence_doc.count(tok) for tok in
                     ["verification_status", "extraction_status", "extracted", "pending_review",
                      "manual_review", "verified", "blank_in_source_pdf"]},
    "readme_tokens": {tok: readme_doc.count(tok) for tok in
                      ["verification_status", "extracted", "pending_review", "verified", "normalized", "published"]},
    "staging_verified_token": count_in(json_files, "\"verified\""),
    "staging_pending_review_token": count_in(json_files, "pending_review"),
    "staging_normalized_token": count_in(json_files, "\"normalized\""),
    "csv_rows": {
        "image-inventory": len((ST / "reports/image-inventory.csv").read_text(encoding="utf-8-sig").strip().splitlines()) - 1,
        "table-inventory": len((ST / "reports/table-inventory.csv").read_text(encoding="utf-8-sig").strip().splitlines()) - 1,
    },
})

# ── 6. p41 专项 ──────────────────────────────────────────────────────────
s41 = states.get(41, {})
p41 = (s41.get("panels") or [{}])[0]
hi41 = ST / "page-renders/hi/pdf-page-041.jpg"
ocr41 = ST / "ocr/pdf-page-041-full.json"
blocks41 = load(ocr41).get("blocks", []) if ocr41.exists() else []
section("6. PAGE_41", {
    "manifest_entry": [p for p in man["pages"] if p["pdf_page_number"] == 41],
    "class_entry": [p for p in cls["pages"] if p["pdf_page_number"] == 41],
    "state_render": s41.get("render"),
    "state_ink_ratio": s41.get("ink_ratio"),
    "state_status": s41.get("status"),
    "state_errors": s41.get("errors"),
    "panel_keys": sorted(p41.keys()),
    "panel_position": p41.get("panel"), "split": p41.get("split"),
    "panel_note": p41.get("note"),
    "panel_box": p41.get("box"),
    "ocr_count_state": p41.get("ocr_count"),
    "ocr_blocks_file": len(blocks41),
    "ocr_file_meta": {k: v for k, v in (load(ocr41) if ocr41.exists() else {}).items() if k != "blocks"},
    "ocr_blocks_with_box_score": sum(1 for b in blocks41 if b.get("box") and b.get("score") is not None),
    "hi_file_exists": hi41.exists(), "hi_file_bytes": hi41.stat().st_size if hi41.exists() else None,
    "images": p41.get("images"),
    "tables": len(p41.get("tables", [])),
    "standards": p41.get("standards"),
    "models_count": len(p41.get("models", [])),
})
# 