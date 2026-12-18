"""P3-B：把 P2-FREEZE-1 的冻结目录落成 6 份正式 CSV（写入隔离区 data/catalog-staging/p3/）。

原则
----
- 数据源唯一 = `tools/catalog-import/build_p1b.py` 的 SP_*/INDEX_ONLY 冻结表（P2-FREEZE-1）+ P1-A 证据台账；
  不重新 OCR、不重新扫描 PDF、不改 `data/products/**`、不跑 `gen:products`。
- 每个 SP 行可追溯：standard_id / standard_number / category / family / evidence_ids /
  status / page / publication / source_reference。
- 不补造：materials、finishes、image、spec_file 全部留空；`gb-1220-stud` 保持 page=no + draft。
"""
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_p1b as B  # noqa: E402  —— 冻结表的唯一真相源

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "catalog-staging" / "p3"

CATS = [
    ("bolts", "Bolts", "Hexagon head bolts, flange bolts, U-bolts and clip bolts (GB/T and DIN series).",
     "/images/category/titanium-bolts-category-hero.webp", "1"),
    ("screws", "Screws", "Socket head, slotted, cross recessed, hexalobular and set screws (GB/T and DIN series).",
     "/images/category/titanium-screws-category-hero.webp", "2"),
    ("nuts", "Nuts", "Hexagon, thin, flange, acorn and prevailing-torque lock nuts (GB/T and DIN series).",
     "/images/category/titanium-nuts-category-hero.webp", "3"),
    ("washers", "Washers", "Plain washers and spring lock washers (GB/T and DIN series).",
     "/images/category/titanium-washers-category-hero.webp", "4"),
    ("studs", "Studs & Threaded Rods", "Double end studs and threaded rods (GB/T and DIN series).",
     "/images/products/TI-DOUBLE-END-STUD-BOLTS-BZ-110-bolts-titanium.webp", "5"),
    ("rivets", "Rivets", "Round head and countersunk head rivets (GB/T series).", "", "6"),
]
CATS_ORDER = {c[0]: int(c[4]) for c in CATS}

FAM_NAMES = {
    "hex-head-bolts": "Hexagon Head Bolts", "hex-flange-bolts": "Hexagon Flange Bolts",
    "u-bolts": "U-Bolts", "clip-bolts": "Clip Bolts",
    "socket-head-cap-screws": "Hexagon Socket Head Cap Screws",
    "socket-button-head-screws": "Hexagon Socket Button Head Screws",
    "socket-countersunk-screws": "Hexagon Socket Countersunk Head Screws",
    "socket-low-head-screws": "Hexagon Socket Low Head Screws",
    "slotted-screws": "Slotted Screws", "cross-recessed-screws": "Cross Recessed Screws",
    "hexalobular-screws": "Hexalobular Socket Screws", "set-screws": "Set Screws",
    "hex-nuts": "Hexagon Nuts", "thin-nuts": "Hexagon Thin Nuts",
    "lock-nuts": "Prevailing Torque Lock Nuts", "flange-nuts": "Hexagon Flange Nuts",
    "acorn-nuts": "Acorn Nuts", "plain-washers": "Plain Washers",
    "spring-lock-washers": "Spring Lock Washers", "double-end-studs": "Double End Studs",
    "threaded-rods": "Threaded Rods", "rivets": "Rivets",
}
TYPE_BY_CAT = {"bolts": "bolt", "screws": "screw", "nuts": "nut",
               "washers": "washer", "studs": "stud", "rivets": "rivet"}

SP_COLS = ["sp_id", "category", "family_id", "name_en", "name_zh", "standard_id", "standard_number",
           "standard_revision", "evidence_status", "supplier_confirmation_status", "publication",
           "page", "evidence_ids", "source_pdf_pages", "source_printed_pages", "source_reference",
           "spec_file", "image", "notes", "order"]


def std_id(label: str) -> str:
    """`07` §5.2 规范化：GB/T 5782 → gbt-5782；DIN 931-1 → din-931-1；DIN 912 TAP → din-912-tap。"""
    s = label.strip()
    s = re.sub(r"^GB/T\s*", "gbt-", s, flags=re.I)
    s = re.sub(r"^JB/T\s*", "jbt-", s, flags=re.I)
    s = re.sub(r"^JB/ZQ\s*", "jbzq-", s, flags=re.I)
    s = re.sub(r"^(DIN|ISO|ASME|ASTM|ANSI)\s*", lambda m: m.group(1).lower() + "-", s, flags=re.I)
    s = s.replace(".", "-").replace(" ", "-").replace("/", "-")
    s = re.sub(r"-+", "-", s).strip("-").lower()
    return s


def write_csv(path: Path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8-sig") as fh:
        wr = csv.writer(fh)
        wr.writerow(header)
        wr.writerows(rows)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    sps, fams, idx_only, issues, stat_rows, cat_order, n_models = B.main()
    if issues:
        print("FATAL: build_p1b issues:", issues)
        return 2

    # ── categories.csv（6）────────────────────────────────────────────────
    cat_rows, pending = [], []
    for cid, name, desc, img, order in CATS:
        if img and not (ROOT / "public" / img.lstrip("/")).exists():
            pending.append("categories/%s 图不存在：%s（已置空）" % (cid, img))
            img = ""
        cat_rows.append([cid, name, desc, img, order])
    write_csv(OUT / "categories.csv", ["id", "name", "description", "image", "order"], cat_rows)

    # ── families.csv（22；pending-classification 不落表）───────────────────
    by_fam = defaultdict(list)
    for sp in sps:
        sp["std_id"] = std_id(sp["standard"])
        if sp["family"] == "pending-classification":
            continue
        by_fam[(sp["category"], sp["family"])].append(sp)

    fam_rows = []
    for (cat, fam_id) in sorted(by_fam, key=lambda k: (CATS_ORDER.get(k[0], 9), k[1])):
        items = by_fam[(cat, fam_id)]
        ids = list(dict.fromkeys(sp["std_id"] for sp in items))
        labels = ", ".join(dict.fromkeys(sp["standard"] for sp in items))
        fam_rows.append([fam_id, FAM_NAMES.get(fam_id, fam_id), cat, TYPE_BY_CAT.get(cat, ""),
                         "|".join(ids), "", "",
                         "%s — %d standard products (%s)." % (
                             FAM_NAMES.get(fam_id, fam_id), len(items), labels), ""])
    write_csv(OUT / "families.csv",
              ["family_id", "name", "category", "type", "standards", "materials", "finishes",
               "description", "image"], fam_rows)

    # ── management.csv（22；D3 口径，价格留空）────────────────────────────
    write_csv(OUT / "management.csv",
              ["family_id", "status", "moq", "packaging", "lead_time", "price_from", "price_to",
               "price_currency", "price_unit"],
              [[r[0], "draft", "100 pcs", "Customizable", "Quote on inquiry", "", "", "", ""]
               for r in fam_rows])

    # ── standards.csv（61：每 SP 一个 standard_id，1:1）────────────────────
    std_rows = []
    for sp in sps:
        din = sp["standard"] if sp["standard"].upper().startswith("DIN") else ""
        std_rows.append([sp["std_id"], sp["standard"], din, "", sp["name_en"],
                         TYPE_BY_CAT.get(sp["category"], ""),
                         sp["note"] if sp["note"].startswith("**P2") else "", "0",
                         "" if sp["revision"] == "—" else sp["revision"]])
    write_csv(OUT / "standards.csv",
              ["id", "label", "din", "iso", "title", "type", "notes", "auto", "revision"], std_rows)

    # ── standard-products.csv（61）────────────────────────────────────────
    sp_rows, seq = [], defaultdict(int)
    for sp in sps:
        key = (sp["category"], sp["family"])
        seq[key] += 1
        page = "no" if sp["family"] == "pending-classification" else "yes"
        ev = "|".join(sp["evidence"])
        pages = "|".join(str(x) for x in sp["pdf_pages"])
        printed = "|".join(sp["printed_pages"])
        ref = "02-pdf-evidence-index.md: %s (pdf p%s; printed %s)" % (ev, pages or "-", printed or "none")
        sp_rows.append([sp["sp_id"], sp["category"], sp["family"], sp["name_en"], sp["name_zh"],
                        sp["std_id"], sp["standard"], "" if sp["revision"] == "—" else sp["revision"],
                        sp["status"], "to_confirm", "draft", page, ev, pages, printed, ref,
                        "", "", sp["note"], str(seq[key])])
    write_csv(OUT / "standard-products.csv", SP_COLS, sp_rows)

    # ── index-records.csv（39）────────────────────────────────────────────
    rec_rows = []
    for it in idx_only:
        m = re.search(r"TABLE\s+[0-9A-Za-z]+", it["name_hint"])
        rec_rows.append([it["sp_id"], it["system"], it["standard"],
                         "" if it["revision"] == "—" else it["revision"], m.group(0) if m else "",
                         it["name_hint"], it["printed"], it["evidence"][0], "not_covered",
                         "to_confirm", ""])
    write_csv(OUT / "index-records.csv",
              ["record_id", "system", "standard_label", "standard_revision", "table_ref",
               "name_hint", "printed_page", "evidence_id", "evidence_status",
               "supplier_confirmation_status", "notes"], rec_rows)

    print("P3B_WRITTEN categories=%d families=%d management=%d standards=%d standard-products=%d index-records=%d" % (
        len(cat_rows), len(fam_rows), len(fam_rows), len(std_rows), len(sp_rows), len(rec_rows)))
    for p in pending:
        print("PENDING:", p)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

