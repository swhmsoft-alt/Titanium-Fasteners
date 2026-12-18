"""P3-D3(v2)：从 panel OCR 块按几何还原「规格参数矩阵」→ data/products/spec-matrix.json。

v2（D2 定向解析）：支持三种表头形态 + 一面板多表 + 符号列继承；**不重新 OCR**。
- 形态 A：表头行 ≥4 个 `M1.6/(M3.5)` 规格块（螺栓/螺钉/螺母/螺柱）
- 形态 B：关键词表头（螺纹规格 / 用于螺纹直径 / 规格 / 公称直径）+ 右侧 Φ1.6 / 2.5 / (14) 等规格块（垫圈/铆钉）
- 一面板多表：按关键词 x 分区间（如 P041-F = DIN 9021 左 + DIN 127 右）；共享面板按 SP 出现顺序左→右归属
- 符号列：OCR 抓到的 ASCII 符号（da/ds/dw/k1…）按行带归位；子行（最大值/最小值/公差）继承上方符号与中文名；
  未抓到符号的行标 `symbol_pending`（不猜），页面显示「— / 待核验」
"""
import csv
import json
import re
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DP = ROOT / "data" / "products"
ST = ROOT / "data" / "catalog-staging"
PAGES = ST / "manifest" / "pages"

HDR_M = re.compile(r"^\(?M\d+(?:\.\d+)?\)?$")
HDR_KW = re.compile(r"^(螺纹规格|用于螺纹直径|规格|公称直径)$")
SIZE_TOK = re.compile(r"^[（(]?[ΦΦФ中]?\s?\d+(?:\.\d+)?[)）]?$|^[（(]?[ΦΦФ中]?M\d+(?:\.\d+)?[)）]?$")
SUB = re.compile(r"(最大值|最小值|公差|公称|最大|最小)")
SYM = re.compile(r"^[A-Za-z][A-Za-z0-9.]{0,3}$")
CJK = re.compile(r"[\u4e00-\u9fff]")


def cluster_bands(items, gap=26):
    items.sort(key=lambda t: t[0])
    bands, cur = [], []
    for yc, b in items:
        if cur and abs(yc - cur[-1][0]) > gap:
            bands.append(cur)
            cur = []
        cur.append((yc, b))
    if cur:
        bands.append(cur)
    return bands


def build_table(blocks, hdr_y, x0, x1, cols):
    """在 [x0,x1) 区间内从表头行向下构建表格。cols: [(label, x_center)] 已按 x 排序。"""
    xs = [c[1] for c in cols]
    labels = [c[0] for c in cols]
    gaps = [xs[i + 1] - xs[i] for i in range(len(xs) - 1)]
    if not gaps:
        return None
    med = statistics.median(gaps)
    notes = []
    col_labels, col_x = [], []
    for i, x in enumerate(xs):
        col_labels.append(labels[i])
        col_x.append(x)
        if i + 1 < len(xs) and gaps[i] > med * 1.55 and labels[i].startswith("M"):
            n = int(round(gaps[i] / med)) - 1
            for k in range(1, n + 1):
                col_labels.append("M?")
                col_x.append(x + gaps[i] * k / (n + 1))
                notes.append("header missing near x=%.0f; placeholder M? inserted" % col_x[-1])

    first_x = col_x[0] - med * 0.7
    body = [b for b in blocks
            if (b["box"][1] + b["box"][3]) / 2 > hdr_y + 18
            and x0 <= (b["box"][0] + b["box"][2]) / 2 < x1]
    rows = []
    last = ("", "")
    for band in cluster_bands([((b["box"][1] + b["box"][3]) / 2, b) for b in body]):
        blks = [b for _, b in band]
        left = [b for b in blks if (b["box"][0] + b["box"][2]) / 2 < first_x]
        right = [b for b in blks if (b["box"][0] + b["box"][2]) / 2 >= first_x]
        left.sort(key=lambda b: (b["box"][1], b["box"][0]))
        sym, sub, rest = "", "", []
        for b in left:
            t = b["text"].strip()
            if SUB.search(t) and not sub:
                sub = t.split("=")[0].strip()
            elif SYM.match(t) and not sym and not CJK.search(t):
                sym = t
            else:
                rest.append(t)
        label = " ".join(rest)[:40]
        if not sym:
            m = re.match(r"^([A-Za-z][A-Za-z0-9.]{0,3})\s+(.+)$", label)
            if m:
                sym, label = m.group(1), m.group(2)
        if sub and not sym and not label and (last[0] or last[1]):
            sym, label = last
        if sym or label:
            last = (sym, label)
        vals = [""] * len(col_labels)
        for b in sorted(right, key=lambda b: b["box"][0]):
            xc = (b["box"][0] + b["box"][2]) / 2
            j = min(range(len(col_x)), key=lambda i: abs(col_x[i] - xc))
            if abs(col_x[j] - xc) > med * 0.65:
                continue
            vals[j] = (vals[j] + " " + b["text"].strip()).strip()
        if any(vals) or label or sym or sub:
            rows.append({"symbol": sym, "label": label, "sub": sub, "values": vals,
                         "symbol_pending": bool(not sym)})
    if not rows:
        return None
    return {"threads": col_labels, "rows": rows, "notes": notes}


def parse_panel(blocks):
    """返回该面板内的全部表格（按 x 从左到右）。"""
    tables = []
    kws = sorted([b for b in blocks if HDR_KW.match(b["text"].strip())],
                 key=lambda b: b["box"][0])
    max_x = max((b["box"][2] for b in blocks), default=0)
    for i, kw in enumerate(kws):
        kw_x = kw["box"][0]
        kw_y = (kw["box"][1] + kw["box"][3]) / 2
        x1 = kws[i + 1]["box"][0] - 30 if i + 1 < len(kws) else max_x + 50
        band = [b for b in blocks
                if abs((b["box"][1] + b["box"][3]) / 2 - kw_y) <= 42
                and b["box"][0] > kw_x + 20 and b["box"][0] < x1
                and SIZE_TOK.match(b["text"].strip())]
        cols = sorted([((b["box"][0] + b["box"][2]) / 2, b["text"].strip()) for b in band])
        if len(cols) >= 4:
            t = build_table(blocks, kw_y, kw_x - 120, x1, [(t2, x) for x, t2 in cols])
            if t:
                t["_meta"] = (kw_y, kw_x - 120, x1)
                tables.append(t)
    ms = [b for b in blocks if HDR_M.match(b["text"].strip())]
    if len(ms) >= 4:
        ms.sort(key=lambda b: (b["box"][1] + b["box"][3]) / 2)
        best, cur = [], [ms[0]]
        for b in ms[1:]:
            yc = (b["box"][1] + b["box"][3]) / 2
            pc = (cur[-1]["box"][1] + cur[-1]["box"][3]) / 2
            if abs(yc - pc) <= 35:
                cur.append(b)
            else:
                if len(cur) > len(best):
                    best = cur
                cur = [b]
        if len(cur) > len(best):
            best = cur
        if len(best) >= 4:
            hdr_y = statistics.median((b["box"][1] + b["box"][3]) / 2 for b in best)
            cols = sorted([((b["box"][0] + b["box"][2]) / 2, b["text"].strip()) for b in best])
            t = build_table(blocks, hdr_y, 0, max_x + 50, [(t2, x) for x, t2 in cols])
            if t:
                t["_meta"] = (hdr_y, 0, max_x + 50)
                tables.append(t)
    # 去重：同一表头位置（y 相近且 x 区间重叠）同时被形态 A/B 命中 → 保留列多者
    uniq = []
    for t in sorted(tables, key=lambda t: -len(t["threads"])):
        hy, x0, x1 = t["_meta"]
        if any(abs(hy - u["_meta"][0]) < 70 and
               min(x1, u["_meta"][2]) - max(x0, u["_meta"][1]) >
               0.5 * min(x1 - x0, u["_meta"][2] - u["_meta"][1]) for u in uniq):
            continue
        uniq.append(t)
    uniq.sort(key=lambda t: t["_meta"][1])
    for t in uniq:
        t.pop("_meta", None)
    return uniq


def main():
    sps = [s for s in csv.DictReader(open(DP / "standard-products.csv", encoding="utf-8-sig"))
           if s["page"] == "yes"]
    panels = {}
    for f in sorted(PAGES.glob("pdf-page-*.json")):
        st = json.loads(f.read_text(encoding="utf-8"))
        for p in st.get("panels", []):
            if p.get("ocr_file"):
                panels[p["evidence_id"]] = p["ocr_file"]
    shared = defaultdict(list)
    for sp in sps:
        for e in sp["evidence_ids"].split("|"):
            shared[e].append(sp["sp_id"])

    out, stats = {}, {"parsed": 0, "no_matrix": [], "cols": 0, "rows": 0, "pending_sym": 0}
    for sp in sps:
        merged = {"threads": [], "rows": [], "evidence": [], "notes": [], "tables": 0}
        idx = {}
        for e in sp["evidence_ids"].split("|"):
            f = panels.get(e)
            if not f:
                continue
            try:
                blocks = json.loads((ROOT / f).read_text(encoding="utf-8")).get("blocks", [])
            except Exception:
                continue
            tables = parse_panel(blocks)
            if not tables:
                continue
            parts = []
            if len(tables) == 1:
                parts = tables
            else:
                order = shared[e]
                if len(order) > 1 and len(order) == len(tables) and sp["sp_id"] in order:
                    k = order.index(sp["sp_id"])
                    parts = [tables[k]]
                    merged["notes"].append("%s: table %d/%d assigned by left-to-right SP order" % (
                        e, k + 1, len(tables)))
                elif len(order) == 1:
                    base = max(tables, key=lambda t: len(t["threads"]))
                    bt = set(base["threads"])
                    parts = [t for t in tables
                             if len(bt & set(t["threads"])) >= 0.5 * len(t["threads"])]
                    if len(parts) < len(tables):
                        merged["notes"].append("%s: %d secondary table(s) skipped" % (
                            e, len(tables) - len(parts)))
                else:
                    merged["notes"].append("%s has %d tables / shared by %s; not attributable" % (
                        e, len(tables), ",".join(order)))
            for part in parts:
                merged["tables"] += 1
                if e not in merged["evidence"]:
                    merged["evidence"].append(e)
                merged["notes"] += part["notes"]
                remap = []
                for t in part["threads"]:
                    if t not in merged["threads"]:
                        merged["threads"].append(t)
                    remap.append(merged["threads"].index(t))
                for row in merged["rows"]:
                    while len(row["values"]) < len(merged["threads"]):
                        row["values"].append("")
                for r in part["rows"]:
                    key = (r["symbol"], r["label"], r["sub"])
                    if key not in idx:
                        idx[key] = {"symbol": r["symbol"], "label": r["label"], "sub": r["sub"],
                                    "symbol_pending": r["symbol_pending"],
                                    "values": [""] * len(merged["threads"])}
                        merged["rows"].append(idx[key])
                    tgt = idx[key]["values"]
                    for j, v in enumerate(r["values"]):
                        if v and not tgt[remap[j]]:
                            tgt[remap[j]] = v
        if merged["threads"] and merged["rows"]:
            for row in merged["rows"]:
                while len(row["values"]) < len(merged["threads"]):
                    row["values"].append("")
                if row["symbol_pending"]:
                    stats["pending_sym"] += 1
            out[sp["sp_id"]] = merged
            stats["parsed"] += 1
            stats["cols"] += len(merged["threads"])
            stats["rows"] += len(merged["rows"])
        else:
            stats["no_matrix"].append(sp["sp_id"])
            if merged["notes"]:
                print("NOTE %s: %s" % (sp["sp_id"], " | ".join(merged["notes"][:3])))

    payload = {"generated_by": "tools/catalog-import/build_dimension_matrix.py (v2)",
               "note": "OCR geometry reconstruction; values are catalogue raw text, pending_review",
               "sp": out}
    (DP / "spec-matrix.json").write_text(json.dumps(payload, ensure_ascii=False, indent=1),
                                         encoding="utf-8")
    print("MATRIX sp=%d cols=%d rows=%d pending_symbol=%d no_matrix=%d" % (
        stats["parsed"], stats["cols"], stats["rows"], stats["pending_sym"], len(stats["no_matrix"])))
    print("NO_MATRIX:", ",".join(stats["no_matrix"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
