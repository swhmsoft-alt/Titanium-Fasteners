"""P1-B 读证据摘要（只读 P1-A staging，不跑 OCR / 渲染，不改证据）。

输出：
  data/catalog-staging/analysis/p1b-panel-digest.md   —— 逐逻辑页摘要，供人工/建模阅读
  data/catalog-staging/analysis/p1b-legacy-digest.md   —— 旧站产品族 × 规格矩阵结构
用法：python tools/catalog-import/analyze_p1b.py
"""
import csv
import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = ROOT / "data" / "catalog-staging"
OUT = ST / "analysis"
OUT.mkdir(parents=True, exist_ok=True)

KW = re.compile(
    r"螺栓|螺钉|螺母|垫圈|垫片|铆钉|螺柱|牙条|丝杆|自攻|紧定|弹垫|平垫|方垫|蝶形|卡箍|接头|锚栓|膨胀|钻尾|"
    r"圆柱销|开口销|弹性|组合|销|垫|螺母|螺栓|Bolt|Screw|Nut|Washer|Stud", re.I)


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def lines_of(ocr_path):
    d = load(ocr_path)
    bl = sorted(d.get("blocks", []), key=lambda b: (b["box"][1], b["box"][0]))
    return [b["text"] for b in bl if b.get("text")]


def main():
    cls = load(ST / "manifest/page-classification.json")
    lp = load(ST / "manifest/logical-pages.json")["logical_pages"]
    lp_by_eid = {p["evidence_id"]: p for p in lp}
    states = {}
    for f in sorted((ST / "manifest/pages").glob("pdf-page-*.json")):
        states[int(f.stem.split("-")[-1])] = load(f)

    out = ["# P1-B 逐逻辑页面板摘要（只读 P1-A 证据，OCR 原文片段）", "",
           "> 每行 = 一个逻辑页面板。`STD` = 标准号候选（OCR 原文匹配）；`TOP` = 面板最上方 4 行（标题区）；"
           "`KW` = 含产品关键词的行（最多 5 条）；`MODELS` = 型号候选（原文，未归一）。", ""]
    all_stds = defaultdict(list)
    all_models = defaultdict(list)
    for n in sorted(states):
        s = states[n]
        if s["blank_in_source_pdf"]:
            continue
        for p in s["panels"]:
            eid = p["evidence_id"]
            meta = lp_by_eid.get(eid, {})
            texts = lines_of(ROOT / p["ocr_file"]) if p.get("ocr_file") else []
            top = [t[:34] for t in texts[:4]]
            kw = [t[:34] for t in texts if KW.search(t) and t not in top][:5]
            stds = [c["raw"] for c in p.get("standards", [])]
            models = [m["raw"] for m in p.get("models", [])]
            out.append("### %s | pdf p%d | printed %s | %s | split=%s" % (
                eid, n, meta.get("printed_page_number", "?"), s["page_class"], p.get("split")))
            out.append("- STD: " + ("; ".join(stds) if stds else "-"))
            out.append("- TOP: " + " ‖ ".join(top))
            out.append("- KW: " + ("; ".join(kw) if kw else "-"))
            out.append("- TBL: %d | IMG: %d | MODELS(%d): %s | low_conf: %d" % (
                len(p["tables"]), len(p["images"]), len(models),
                ",".join(dict.fromkeys(models))[:120] if models else "-",
                len(p["low_conf_blocks"])))
            out.append("")
            for st in stds:
                all_stds[st].append(eid)
            for m in models:
                all_models[m].append(eid)

    out += ["## 标准号候选汇总（原文 key → evidence 列表）", ""]
    for k in sorted(all_stds, key=lambda x: (-len(all_stds[x]), x)):
        out.append("- `%s` × %d → %s" % (k, len(all_stds[k]), ", ".join(all_stds[k][:6])))
    out += ["", "## 型号候选 Top 40（按出现次数）", ""]
    for k, v in sorted(all_models.items(), key=lambda kv: -len(kv[1]))[:40]:
        out.append("- `%s` × %d" % (k, len(v)))
    (OUT / "p1b-panel-digest.md").write_text("\n".join(out), encoding="utf-8")

    # ── 旧站结构摘要 ──────────────────────────────────────────────────────
    fam = list(csv.DictReader(open(ROOT / "data/products/families.csv", encoding="utf-8")))
    cats = list(csv.DictReader(open(ROOT / "data/products/categories.csv", encoding="utf-8")))
    stds = {r["id"]: r for r in csv.DictReader(open(ROOT / "data/products/standards.csv", encoding="utf-8"))}
    leg = ["# 旧站产品族 × 规格矩阵结构（只读 data/products/*.csv）", "",
           "| family_id | name | category | type | standards | 规格行数 | 标准分布 | 螺纹档位 | 长度范围 |",
           "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    leg_rows = []
    for f in fam:
        fid = f["family_id"]
        p = ROOT / "data/products/dimensions" / (fid + ".csv")
        rows = list(csv.DictReader(open(p, encoding="utf-8"))) if p.exists() else []
        by_std = defaultdict(int)
        threads = []
        for r in rows:
            by_std[r.get("standard", "")] += 1
            t = (r.get("thread") or "").strip()
            if t and t not in threads:
                threads.append(t)
        leg.append("| %s | %s | %s | %s | %s | %d | %s | %s | %s |" % (
            fid, f["name"], f["category"], f["type"], f["standards"], len(rows),
            ", ".join("%s:%d" % (k, v) for k, v in by_std.items()),
            ",".join(threads[:14]) + ("…" if len(threads) > 14 else ""),
            "%d rows" % len(rows)))
        leg_rows.append({"family_id": fid, "standards": f["standards"], "rows": len(rows),
                         "by_std": dict(by_std), "threads": threads})
    leg += ["", "## 分类表", "", "| id | name | order |", "| --- | --- | --- |"]
    for c in cats:
        leg.append("| %s | %s | %s |" % (c["id"], c["name"], c["order"]))
    leg += ["", "## 标准字典（id → 展示）", ""]
    for k, r in stds.items():
        leg.append("- `%s` → %s" % (k, r))
    (OUT / "p1b-legacy-digest.md").write_text("\n".join(leg), encoding="utf-8")
    print("panel_digest_lines", len(out), "standards", len(all_stds), "models", len(all_models),
          "legacy_families", len(leg_rows))
    print("std_counts", json.dumps({k: len(v) for k, v in sorted(all_stds.items(), key=lambda kv: -len(kv[1]))[:30]}, ensure_ascii=False))


if __name__ == "__main__":
    main()
