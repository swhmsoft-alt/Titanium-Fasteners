"""P3-C：建立 models.csv 与 61 份 specifications/<sp_id>.csv（写入 data/catalog-staging/p3/）。

原则
----
- 输入只读：p3/standard-products.csv · manifest/pages/*.json（models[] / tables[]）·
  tables/ocr/*.json（表级 OCR 块与坐标）· manifest/logical-pages.json。
- **不重新 OCR / 不重新渲染**；未核验的 `value` 一律留空；**不写 verified**；不从 Bossard / 其他目录补齐。
- 共享面板（同一 evidence 被多个 SP 引用）上的型号**不强行归属**（记入候选台账）。
- 不修改 data/products/**、src/**、scripts/**。
"""
import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P3 = ROOT / "data" / "catalog-staging" / "p3"
SPEC_DIR = P3 / "specifications"
PAGES = ROOT / "data" / "catalog-staging" / "manifest" / "pages"

MODEL_COLS = ["sp_id", "model_id", "designation_raw", "thread", "length", "evidence_id",
              "ocr_score", "verification_status", "notes"]
SPEC_COLS = ["sp_id", "model_id", "param", "symbol", "unit", "value", "min", "max", "tolerance",
             "raw_cell", "source_evidence", "source_bbox", "verification_status", "notes"]
LOW_SCORE = 0.65


def rd(p):
    with open(p, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def slug(text: str) -> str:
    s = (text.lower().replace("×", "x").replace("*", "x").replace(" ", "")
         .replace("—", "-").replace("－", "-"))
    s = re.sub(r"[^a-z0-9._-]", "", s)
    return re.sub(r"-+", "-", s).strip("-") or "x"


def load_panels():
    """evidence_id → {page, panel}"""
    out = {}
    for f in sorted(PAGES.glob("pdf-page-*.json")):
        st = json.loads(f.read_text(encoding="utf-8"))
        for p in st.get("panels", []):
            out[p["evidence_id"]] = {"page": st["page"], "panel": p}
    return out


def main():
    SPEC_DIR.mkdir(parents=True, exist_ok=True)
    sps = rd(P3 / "standard-products.csv")
    panels = load_panels()
    ev_use = Counter(e for r in sps for e in r["evidence_ids"].split("|") if e)
    shared_ev = {e for e, n in ev_use.items() if n > 1}

    model_rows, ledger, spec_stats = [], [], {}

    for r in sps:
        sp_id = r["sp_id"]
        evs = [e for e in r["evidence_ids"].split("|") if e]

        # ── models：只从「本 SP 独有」面板取；共享面板的型号进台账不归属 ──
        agg = {}
        for e in evs:
            info = panels.get(e)
            if not info:
                continue
            if e in shared_ev:
                for m in info["panel"].get("models", []):
                    ledger.append({"candidate": m["raw"], "reason": "shared_panel_not_attributed",
                                   "evidence_id": e, "pdf_page": info["page"],
                                   "score": round(float(m["score"]), 4),
                                   "sp_ids": [x["sp_id"] for x in sps
                                              if e in x["evidence_ids"].split("|")]})
                continue
            for m in info["panel"].get("models", []):
                a = agg.setdefault(m["raw"], {"score": 0.0, "evidence": e, "occ": 0})
                a["occ"] += 1
                if m["score"] > a["score"]:
                    a["score"] = round(float(m["score"]), 4)
                    a["evidence"] = e
        for raw in sorted(agg, key=lambda k: (len(k), k)):
            a = agg[raw]
            notes = ["class=candidate_own_evidence", "verify=pending_review"]
            if a["occ"] > 1:
                notes.append("dedup_occurrences=%d" % a["occ"])
            if a["score"] < LOW_SCORE:
                notes.append("low_score=%.2f" % a["score"])
            if re.search(r"[x×*]\d", raw):
                notes.append("designation_with_length")
            if not re.match(r"^M\d", raw):
                notes.append("non_M_pattern_review")
            model_rows.append([sp_id, "%s-%s" % (sp_id, slug(raw)), raw, "", "", a["evidence"],
                               "%.4f" % a["score"], "pending_review", "; ".join(notes)])

        # ── specifications：表级 OCR 块 → 长表行（raw_cell + 证据定位；value 留空）──
        rows, n_tables, n_blocks = [], 0, 0
        for e in evs:
            info = panels.get(e)
            if not info:
                continue
            for t in info["panel"].get("tables", []):
                n_tables += 1
                ocr_p = ROOT / t["ocr_file"]
                blocks = []
                if ocr_p.exists():
                    blocks = json.loads(ocr_p.read_text(encoding="utf-8")).get("blocks", []) or []
                shared = "; SHARED_PANEL" if e in shared_ev else ""
                if blocks:
                    for b in blocks:
                        n_blocks += 1
                        rows.append([sp_id, "", "", "", "", "", "", "", "", b.get("text", ""), e,
                                     " ".join(str(int(v)) for v in b["box"]), "pending_review",
                                     "table=%s; block_score=%.3f; structure=%s%s" % (
                                         t["table_id"], float(b.get("score", 0.0)), t["status"], shared)])
                else:
                    rows.append([sp_id, "", "", "", "", "", "", "", "", "", e,
                                 " ".join(str(int(v)) for v in t["bbox_page"]), "pending_review",
                                 "table=%s; crop_only_no_ocr_blocks; structure=%s%s" % (
                                     t["table_id"], t["status"], shared)])
        with open(SPEC_DIR / ("%s.csv" % sp_id), "w", newline="", encoding="utf-8-sig") as fh:
            wr = csv.writer(fh)
            wr.writerow(SPEC_COLS)
            wr.writerows(rows)
        spec_stats[sp_id] = {"rows": len(rows), "tables": n_tables, "blocks": n_blocks}

    with open(P3 / "models.csv", "w", newline="", encoding="utf-8-sig") as fh:
        wr = csv.writer(fh)
        wr.writerow(MODEL_COLS)
        wr.writerows(model_rows)

    with open(P3 / "model-candidate-ledger.json", "w", encoding="utf-8") as fh:
        json.dump({"shared_panel_candidates": ledger,
                   "note": "共享面板（P041-F / P058-R）上的型号不强行归属；"
                           "非 SP 页面（如 P010-R 标记示例页）的型号不进入 models.csv。"},
                  fh, ensure_ascii=False, indent=1)

    print("P3C_WRITTEN models=%d specs=%d spec_rows=%d ledger=%d" % (
        len(model_rows), len(spec_stats), sum(v["rows"] for v in spec_stats.values()), len(ledger)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

