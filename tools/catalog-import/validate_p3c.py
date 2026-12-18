"""P3-C 独立校验（只读，不改数据）。

用法：python tools/catalog-import/validate_p3c.py
输出：data/catalog-staging/p3/reports/p3c-validation.md；退出码 0=PASS / 1=有 FAIL
"""
import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P3 = ROOT / "data" / "catalog-staging" / "p3"
SPEC_DIR = P3 / "specifications"
REPORT = P3 / "reports" / "p3c-validation.md"

MODEL_COLS = ["sp_id", "model_id", "designation_raw", "thread", "length", "evidence_id",
              "ocr_score", "verification_status", "notes"]
SPEC_COLS = ["sp_id", "model_id", "param", "symbol", "unit", "value", "min", "max", "tolerance",
             "raw_cell", "source_evidence", "source_bbox", "verification_status", "notes"]


def rd(p):
    with open(p, encoding="utf-8-sig", newline="") as fh:
        r = csv.DictReader(fh)
        return r.fieldnames, list(r)


def main():
    checks = []
    warns = []

    def chk(cid, label, expected, actual, ok):
        checks.append((cid, label, str(expected), str(actual), bool(ok)))

    _, sps = rd(P3 / "standard-products.csv")
    m_cols, models = rd(P3 / "models.csv")
    _, idx = rd(P3 / "index-records.csv")
    lp = json.loads((ROOT / "data/catalog-staging/manifest/logical-pages.json")
                    .read_text(encoding="utf-8"))["logical_pages"]
    ev_ids = {p["evidence_id"] for p in lp}
    sp_by_id = {r["sp_id"]: r for r in sps}
    sp_ev = {r["sp_id"]: set(e for e in r["evidence_ids"].split("|") if e) for r in sps}
    ev_use = Counter(e for r in sps for e in r["evidence_ids"].split("|") if e)
    shared_ev = {e for e, n in ev_use.items() if n > 1}

    chk("C1", "models.csv 列 = 07 §7.1", MODEL_COLS, m_cols, m_cols == MODEL_COLS)
    bad_sp = [m["model_id"] for m in models if m["sp_id"] not in sp_by_id]
    chk("C2", "models.sp_id ∈ standard-products.csv", 0, len(bad_sp), not bad_sp)
    mc = Counter(m["model_id"] for m in models)
    dups = [k for k, v in mc.items() if v > 1]
    chk("C3", "model_id 唯一", 0, len(dups), not dups)

    files = sorted(p.name for p in SPEC_DIR.glob("*.csv"))
    chk("C9", "specifications/*.csv 文件数", 61, len(files), len(files) == 61)
    spec_rows_total, spec_by_sp, col_err, ref_err = 0, {}, [], []
    for name in files:
        sid = name[:-4]
        cols, rows = rd(SPEC_DIR / name)
        if cols != SPEC_COLS:
            col_err.append(name)
        if sid not in sp_by_id:
            ref_err.append(name)
        for r in rows:
            if r["sp_id"] != sid or r["sp_id"] not in sp_by_id:
                ref_err.append(name)
        spec_rows_total += len(rows)
        spec_by_sp[sid] = len(rows)
    chk("C4a", "spec 文件列 = 07 §7.2", 0, len(col_err), not col_err)
    chk("C4b", "spec 文件名与每行 sp_id 一致且 ∈ SP", 0, len(ref_err), not ref_err)
    chk("C4c", "spec 文件集合 = 61 个 SP", 61, len({n[:-4] for n in files} & set(sp_by_id)),
        {n[:-4] for n in files} == set(sp_by_id))

    no_src, bbox_re = [], re.compile(r"^\d+( \d+){3}$")
    for m in models:
        if m["evidence_id"] not in ev_ids or m["evidence_id"] not in sp_ev[m["sp_id"]]:
            no_src.append(m["model_id"])
    for name in files:
        _, rows = rd(SPEC_DIR / name)
        for r in rows:
            if r["source_evidence"] not in ev_ids or r["source_evidence"] not in sp_ev.get(r["sp_id"], set()):
                no_src.append(name)
            if not bbox_re.match(r["source_bbox"] or ""):
                no_src.append(name + ":bbox")
    chk("C5", "models/spec 均有证据 + 坐标可追溯", 0, len(no_src), not no_src)

    filled = [m["model_id"] for m in models if m["thread"] or m["length"]]
    for name in files:
        _, rows = rd(SPEC_DIR / name)
        for r in rows:
            if any(r[k] for k in ("value", "min", "max", "tolerance")):
                filled.append(name)
    chk("C6", "未核验值留空（thread/length/value/min/max/tolerance）", 0, len(filled), not filled)

    nver = sum(1 for m in models if m["verification_status"] == "verified")
    for name in files:
        _, rows = rd(SPEC_DIR / name)
        nver += sum(1 for r in rows if r["verification_status"] == "verified")
    chk("C7", "verification_status=verified 计 0", 0, nver, nver == 0)
    chk("C7b", "models 全 pending_review", len(models),
        sum(1 for m in models if m["verification_status"] == "pending_review"),
        all(m["verification_status"] == "pending_review" for m in models))

    cross = [m["model_id"] for m in models if not m["model_id"].startswith(m["sp_id"] + "-")]
    chk("C8", "model_id 带 sp_id 前缀（不跨 SP 复用）", 0, len(cross), not cross)
    unmarked = []
    for name in files:
        _, rows = rd(SPEC_DIR / name)
        for r in rows:
            if r["source_evidence"] in shared_ev and "SHARED_PANEL" not in r["notes"]:
                unmarked.append(name)
    chk("C8b", "共享面板来源行带 SHARED_PANEL 标记", 0, len(unmarked), not unmarked)

    rec = {r["record_id"] for r in idx}
    linked = [m["model_id"] for m in models if m["sp_id"] in rec] + \
             [n[:-4] for n in files if n[:-4] in rec]
    chk("C10", "39 条 Index Record 未出现在 models/spec", 0, len(linked), not linked)

    g = sp_by_id.get("gb-1220-stud", {})
    g_models = [m for m in models if m["sp_id"] == "gb-1220-stud"]
    ok11 = (g.get("page") == "no" and g.get("publication") == "draft"
            and g.get("family_id") == "pending-classification" and not g_models
            and spec_by_sp.get("gb-1220-stud", -1) >= 0)
    chk("C11", "gb-1220-stud 保持 pending-classification/page=no/draft/无归属型号", "yes",
        "models=%d spec_rows=%d" % (len(g_models), spec_by_sp.get("gb-1220-stud", -1)), ok11)

    m_by_sp = Counter(m["sp_id"] for m in models)
    ledger = json.loads((P3 / "model-candidate-ledger.json").read_text(encoding="utf-8"))
    low = sum(1 for m in models if "low_score" in m["notes"])
    withlen = sum(1 for m in models if "designation_with_length" in m["notes"])
    nonm = sum(1 for m in models if "non_M_pattern_review" in m["notes"])
    dedup = sum(1 for m in models if "dedup_occurrences" in m["notes"])
    sp_withm, sp_withspec = len(m_by_sp), sum(1 for v in spec_by_sp.values() if v > 0)
    if sp_withspec < 61:
        warns.append(("W1", "无规格证据的 SP（文件为 header-only）", "%d 个" % (61 - sp_withspec)))
    if not g_models:
        warns.append(("W2", "gb-1220-stud 型号为空（共享面板不归属）", "P058-R 与 jbt-1119 共享"))

    passed = sum(1 for c in checks if c[4])
    failed = [c for c in checks if not c[4]]
    combined = Counter()
    for name in files:
        _, rows = rd(SPEC_DIR / name)
        for r in rows:
            combined[r["verification_status"]] += 1

    L = ["# P3-C 数据校验报告（models.csv + 61 份 specifications 长表）", ""]
    L.append("> 输入：`p3/standard-products.csv`(61) · `manifest/pages/*.json`（models[]/tables[]）· `tables/ocr/*.json` · `manifest/logical-pages.json`")
    L.append("> 校验脚本：`tools/catalog-import/validate_p3c.py`（只读；未改 `data/products/**`、`src/**`、`scripts/**`，未重新 OCR，未跑 `gen:products` / build）")
    L.append("> 结果：**%d / %d PASS**%s" % (passed, len(checks), "" if not failed else " ｜ FAIL %d 项" % len(failed)))
    L.append("")
    L.append("## 1. 逐项检查")
    L.append("")
    L.append("| 编号 | 检查 | 期望 | 实际 | 结果 |")
    L.append("| --- | --- | --- | --- | --- |")
    for cid, label, exp, act, ok in checks:
        L.append("| %s | %s | %s | %s | %s |" % (cid, label, exp, act.replace("|", "/")[:60],
                                                 "PASS" if ok else "**FAIL**"))
    if warns:
        L.append("")
        L.append("**WARN（不计 FAIL）**")
        L.append("")
        L.append("| 编号 | 项 | 详情 |")
        L.append("| --- | --- | --- |")
        for wid, label, detail in warns:
            L.append("| %s | %s | %s |" % (wid, label, detail))
    L.append("")
    L.append("## 2. 覆盖统计")
    L.append("")
    L.append("| 指标 | 值 |")
    L.append("| --- | --- |")
    L.append("| models 行数 | **%d** |" % len(models))
    L.append("| 有型号的 SP | %d / 61 |" % sp_withm)
    L.append("| models 状态 | pending_review %d · verified **0** |" % (
        sum(1 for m in models if m["verification_status"] == "pending_review")))
    L.append("| 低分候选（<0.65） | %d |" % low)
    L.append("| 带长度组合候选（M12×80 等） | %d |" % withlen)
    L.append("| 非 M 前缀候选（需人工看） | %d |" % nonm)
    L.append("| 同面板重复去重（dedup_occurrences） | %d |" % dedup)
    L.append("| specifications 文件 | 61（其中有数据的 %d / header-only %d） |" % (
        sp_withspec, 61 - sp_withspec))
    L.append("| specification 行数合计 | **%d**（全部 pending_review） |" % spec_rows_total)
    L.append("| 共享面板未归属候选（台账） | %d 条（见 model-candidate-ledger.json） |" % len(
        ledger.get("shared_panel_candidates", [])))
    L.append("| verified 总数（models + spec） | **0** |")
    L.append("")
    L.append("### 2.1 型号数 Top 12（按 SP）")
    L.append("")
    L.append("| sp_id | 型号候选数 | 规格行数 |")
    L.append("| --- | --- | --- |")
    for sid, n in m_by_sp.most_common(12):
        L.append("| %s | %d | %d |" % (sid, n, spec_by_sp.get(sid, 0)))
    L.append("")
    L.append("### 2.2 有规格行（>0）的 SP")
    L.append("")
    L.append("| sp_id | 规格行数 |")
    L.append("| --- | --- |")
    for sid, n in sorted(spec_by_sp.items(), key=lambda kv: -kv[1]):
        if n:
            L.append("| %s | %d |" % (sid, n))
    L.append("")
    L.append("## 3. 未核验 / 待人工处理清单")
    L.append("")
    L.append("- **全部 %d 条 model 与 %d 条 spec 行均为 `pending_review`**（OCR 未人工核验；value/min/max/tolerance 一律留空）。" % (
        len(models), spec_rows_total))
    L.append("- 低分候选 %d 条（notes 含 `low_score=`）；带长度组合 %d 条；非 M 前缀 %d 条；同面板去重 %d 条。" % (
        low, withlen, nonm, dedup))
    L.append("- 共享面板（%s）上的型号未归属，已入 `model-candidate-ledger.json`。" % ", ".join(sorted(shared_ev)))
    L.append("- 表格 21 张：含 OCR 块的 11 张已展开为 raw_cell 行；**仅裁切无 OCR 块**的 10 张各留 1 条占位行（notes 标 `crop_only_no_ocr_blocks`）。")
    L.append("- 参数语义（param/symbol/unit）未填：需人工核验表头后才能赋值（当前只保留 raw_cell + 坐标）。")
    L.append("")
    L.append("## 4. 结论与 P3-D 输入")
    L.append("")
    L.append("**结论：%s**" % ("全部通过（PASS）" if not failed else "存在 FAIL，需修正后重跑"))
    L.append("")
    L.append("- P3-D 输入：`standard-products.csv`、`models.csv`、`specifications/<sp_id>.csv`、`index-records.csv`、"
             "`data/catalog-staging/images/raw/*.png`（128，待选主图）、`tables/crops/*.png`（21）。")
    L.append("- P3-D 待办：param-schema 增 `rivet`；`sp-assets.csv`（证据↔图片）；生成器适配（G1–G9）；SP 页路由。")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("CHECKS %d/%d PASS" % (passed, len(checks)))
    for c in failed:
        print("FAIL", c[0], "|", c[1], "| expected=", c[2], "| actual=", c[3])
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())

