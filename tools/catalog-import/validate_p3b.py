"""P3-B 独立数据校验（只读 CSV + 证据台账，不改任何数据）。

用法：python tools/catalog-import/validate_p3b.py
输出：data/catalog-staging/p3/reports/p3b-validation.md（PASS/FAIL 逐项 + 统计 + 待确认清单）
退出码：0 = 全部通过；1 = 有 FAIL（不放宽规则，去改数据）
"""
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P3 = ROOT / "data" / "catalog-staging" / "p3"
REPORT = P3 / "reports" / "p3b-validation.md"


def rd(name):
    with open(P3 / name, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def main():
    checks = []
    warns = []

    def chk(cid, label, expected, actual, ok):
        checks.append((cid, label, str(expected), str(actual), bool(ok)))

    cat, fam, mgt = rd("categories.csv"), rd("families.csv"), rd("management.csv")
    std, sp, idx = rd("standards.csv"), rd("standard-products.csv"), rd("index-records.csv")

    lp = json.loads((ROOT / "data/catalog-staging/manifest/logical-pages.json")
                    .read_text(encoding="utf-8"))["logical_pages"]
    ev_ids = {p["evidence_id"]: p.get("page_class") for p in lp}
    ps_types = sorted({r["type"] for r in csv.DictReader(
        open(ROOT / "data/products/param-schema.csv", encoding="utf-8"))})

    # 1–7 计数与状态
    chk("V1", "Category 行数", 6, len(cat), len(cat) == 6)
    chk("V2", "正式 Family 行数", 22, len(fam), len(fam) == 22)
    chk("V3", "Standard Product 行数", 61, len(sp), len(sp) == 61)
    chk("V4", "Index Record 行数", 39, len(idx), len(idx) == 39)
    st = Counter(r["evidence_status"] for r in sp)
    chk("V5", "SP status = extracted 60 + pending_review 1",
        {"extracted": 60, "pending_review": 1}, dict(st),
        st.get("extracted") == 60 and st.get("pending_review") == 1 and len(st) == 2)
    nver = sum(1 for r in sp + idx if r["evidence_status"] == "verified")
    chk("V6", "verified = 0", 0, nver, nver == 0)
    chk("V7", "Index Record 全部 not_covered", {"not_covered": 39},
        dict(Counter(r["evidence_status"] for r in idx)),
        all(r["evidence_status"] == "not_covered" for r in idx))

    # 8 证据可追溯
    bad_ev = []
    for r in sp:
        for e in r["evidence_ids"].split("|"):
            if e not in ev_ids or ev_ids.get(e) == "blank":
                bad_ev.append("%s:%s" % (r["sp_id"], e))
    for r in idx:
        if r["evidence_id"] not in ev_ids or ev_ids.get(r["evidence_id"]) == "blank":
            bad_ev.append("%s:%s" % (r["record_id"], r["evidence_id"]))
    chk("V8", "evidence_id 全部命中台账且非空白页", 0, len(bad_ev), not bad_ev)
    chk("V8b", "SP source_reference + 物理页非空", 61,
        sum(1 for r in sp if r["source_reference"] and r["source_pdf_pages"]),
        all(r["source_reference"] and r["source_pdf_pages"] for r in sp))

    # 9 引用完整性
    cats, fams, stds = {r["id"] for r in cat}, {r["family_id"] for r in fam}, {s["id"] for s in std}
    bad_ref = []
    for r in fam:
        if r["category"] not in cats:
            bad_ref.append("family:%s→%s" % (r["family_id"], r["category"]))
    for r in sp:
        internal = r["family_id"] == "pending-classification" and r["page"] == "no"
        allowed = cats | ({"unclassified"} if internal else set())
        if r["category"] not in allowed:
            bad_ref.append("sp:%s→cat %s" % (r["sp_id"], r["category"]))
        if r["page"] == "yes" and r["family_id"] not in fams:
            bad_ref.append("sp:%s→fam %s(page=yes)" % (r["sp_id"], r["family_id"]))
        if r["family_id"] not in fams and r["family_id"] != "pending-classification":
            bad_ref.append("sp:%s→fam %s" % (r["sp_id"], r["family_id"]))
        if r["standard_id"] not in stds:
            bad_ref.append("sp:%s→std %s" % (r["sp_id"], r["standard_id"]))
    chk("V9", "category / family / standard 引用有效", 0, len(bad_ref), not bad_ref)

    # 10 唯一性
    dup = []
    for label, rows, key in (("categories", cat, "id"), ("families", fam, "family_id"),
                             ("management", mgt, "family_id"), ("standards", std, "id"),
                             ("standard-products", sp, "sp_id"), ("index-records", idx, "record_id")):
        c = Counter(r[key] for r in rows)
        dup += ["%s.%s=%s×%d" % (label, key, k, v) for k, v in c.items() if v > 1]
    chk("V10", "ID 唯一（cat/fam/mgt/std/sp/record）", 0, len(dup), not dup)
    sp_std = Counter(r["standard_id"] for r in sp)
    chk("V10b", "SP↔standard_id 一一对应且 standards=61", 61,
        "%d 个 standard_id / standards=%d" % (len(sp_std), len(std)),
        len(sp_std) == 61 and len(std) == 61 and not [k for k, v in sp_std.items() if v > 1])

    # 11 索引不进 SP / 不进路由候选
    overlap = set(r["record_id"] for r in idx) & set(r["sp_id"] for r in sp)
    chk("V11", "Index Record 未混入 Standard Product", 0, len(overlap), not overlap)
    chk("V11b", "路由候选（SP page=yes）= 60", 60,
        sum(1 for r in sp if r["page"] == "yes"), sum(1 for r in sp if r["page"] == "yes") == 60)
    chk("V11c", "Index Record 无 page/publication 字段", "无",
        "无" if all("page" not in r and "publication" not in r for r in idx) else "有",
        all("page" not in r and "publication" not in r for r in idx))

    # 12 gb-1220-stud
    g = [r for r in sp if r["sp_id"] == "gb-1220-stud"]
    ok12 = bool(g) and g[0]["page"] == "no" and g[0]["publication"] == "draft" \
        and g[0]["family_id"] == "pending-classification" and "pending-classification" not in fams
    chk("V12", "gb-1220-stud = page:no + draft + 不在 families", "yes",
        (g[0]["page"] + "/" + g[0]["publication"] + "/" + g[0]["family_id"]) if g else "missing", ok12)
    uncls = [r for r in sp if r["category"] == "unclassified"]
    chk("V12b", "unclassified 仅用于 page=no + pending-classification 行", 1, len(uncls),
        all(r["page"] == "no" and r["family_id"] == "pending-classification" for r in uncls))

    # 13–20 附加一致性
    fam_ok = all(set(f["standards"].split("|")) ==
                 {r["standard_id"] for r in sp if r["family_id"] == f["family_id"]} for f in fam)
    chk("V13", "families.standards 并集 = 该族 SP standard_id", "一致",
        "一致" if fam_ok else "不一致", fam_ok)
    miss_t = [f["type"] for f in fam if f["type"] not in ps_types]
    if miss_t:
        warns.append(("W1", "families.type 未在 param-schema（P3-D 追加 type）", ",".join(miss_t)))
    n_blank = sum(1 for f in fam if f["materials"] or f["finishes"] or f["image"]) \
        + sum(1 for r in sp if r["image"] or r["spec_file"])
    chk("V15", "materials/finishes/image/spec_file 全空（不补造）", 0, n_blank, n_blank == 0)
    chk("V16", "publication 全 draft", 61,
        sum(1 for r in sp if r["publication"] == "draft"),
        all(r["publication"] == "draft" for r in sp))
    chk("V17", "supplier_confirmation_status 全 to_confirm", 100,
        sum(1 for r in sp + idx if r["supplier_confirmation_status"] == "to_confirm"),
        all(r["supplier_confirmation_status"] == "to_confirm" for r in sp + idx))
    chk("V18", "目录记录合计 = 100", 100, len(sp) + len(idx), len(sp) + len(idx) == 100)
    chk("V19", "management 行数 = families 且全 draft", 22,
        "%d（draft %d）" % (len(mgt), sum(1 for r in mgt if r["status"] == "draft")),
        len(mgt) == len(fam) and all(r["status"] == "draft" for r in mgt))
    n_leg = sum(1 for r in sp + fam + std if "bossard" in " ".join(r.values()).lower())
    chk("V20", "Bossard 值未进入新表", 0, n_leg, n_leg == 0)

    passed = sum(1 for c in checks if c[4])
    failed = [c for c in checks if not c[4]]
    sys_ = Counter(r["system"] for r in idx)
    fam_ctx = Counter(f["category"] for f in fam)
    ev_per_sp = Counter(len(r["evidence_ids"].split("|")) for r in sp)
    printed_missing = sum(1 for r in sp if not r["source_printed_pages"])

    L = ["# P3-B 数据校验报告（P2-FREEZE-1 → 6 份正式 CSV）", ""]
    L.append("> 校验对象：`data/catalog-staging/p3/{categories,families,management,standards,standard-products,index-records}.csv`")
    L.append("> 校验脚本：`tools/catalog-import/validate_p3b.py`（只读；未改 `data/products/**`、`src/**`、`scripts/**`，"
             "未跑 `gen:products` / build）")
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
        L.append("**WARN（不计 FAIL；属 P3-D 待办）**")
        L.append("")
        L.append("| 编号 | 项 | 详情 |")
        L.append("| --- | --- | --- |")
        for wid, label, detail in warns:
            L.append("| %s | %s | %s |" % (wid, label, detail))
    L.append("")
    L.append("## 2. 数量与状态")
    L.append("")
    L.append("| 项 | 值 |")
    L.append("| --- | --- |")
    L.append("| Category / Family / management | %d / %d / %d |" % (len(cat), len(fam), len(mgt)))
    L.append("| Standard Product / standard_id / standards | %d / %d / %d |" % (len(sp), len(sp_std), len(std)))
    L.append("| Index Record | %d（ASME %d / ISO %d / DIN %d / OTHER %d） |" % (
        len(idx), sys_.get("ASME", 0), sys_.get("ISO", 0), sys_.get("DIN", 0), sys_.get("OTHER", 0)))
    L.append("| SP status | extracted %d / pending_review %d / verified %d |" % (
        st.get("extracted", 0), st.get("pending_review", 0), st.get("verified", 0)))
    L.append("| SP page / publication | page=yes %d / no %d ；draft %d |" % (
        sum(1 for r in sp if r["page"] == "yes"), sum(1 for r in sp if r["page"] == "no"),
        sum(1 for r in sp if r["publication"] == "draft")))
    L.append("| 目录记录合计 | %d |" % (len(sp) + len(idx)))
    L.append("| Family 分布 | %s |" % ", ".join("%s %d" % kv for kv in sorted(fam_ctx.items())))
    L.append("")
    L.append("## 3. 61 条 SP 的证据映射统计")
    L.append("")
    L.append("- 证据引用总数 **%d**（单证据 %d 条 / 双证据 %d 条）" % (
        sum(len(r["evidence_ids"].split("|")) for r in sp), ev_per_sp.get(1, 0), ev_per_sp.get(2, 0)))
    L.append("- 标准体系分布：%s" % ", ".join(
        "%s %d" % kv for kv in Counter(r["standard_number"].split()[0].upper() for r in sp).items()))
    L.append("- 涉及物理页 %d 个；`source_printed_pages` 缺失 %d 条" % (
        len({p for r in sp for p in r["source_pdf_pages"].split("|")}), printed_missing))
    L.append("")
    L.append("## 4. 39 条 Index Record 完整性")
    L.append("")
    L.append("- 全部 `not_covered` + `to_confirm`；无 page/publication 字段 → **不进路由**")
    L.append("- 证据面板分布：%s" % ", ".join(
        "%s %d" % kv for kv in Counter(r["evidence_id"] for r in idx).items()))
    nums = [int(r["printed_page"].split(",")[0]) for r in idx
            if r["printed_page"] and r["printed_page"].split(",")[0].isdigit()]
    L.append("- 印刷页范围：%s" % ("%d – %d" % (min(nums), max(nums)) if nums else "-"))
    L.append("")
    L.append("## 5. 待确认数据清单（已留空，未补造）")
    L.append("")
    L.append("| 项 | 现状 | 后续 |")
    L.append("| --- | --- | --- |")
    L.append("| `materials` / `finishes` | 全空 | 业务确认 Grade↔GB / 表面处理口径（06 Q-B5） |")
    L.append("| `image` | 全空 | P3-D 选主图 + `sp-assets.csv` |")
    L.append("| `spec_file` | 全空 | P3-C 产出 `specifications/<sp_id>.csv` |")
    L.append("| `source_printed_pages` | 缺失 %d 条 | P3-C 按需回证据补 |" % printed_missing)
    L.append("| `families.type=rivet` | param-schema 无 `rivet` | P3-D 追加（现 types: %s） |" % ",".join(ps_types))
    L.append("| `categories.rivets` 图 | 空 | P3-D 补 |")
    L.append("| `gb-1220-stud` | page=no / draft / `pending-classification` | 业务确认标准归属（06 Q-B1） |")
    L.append("| index 3 处待人工确认 | p91 编号块未识别 / p86+p99 同行配对 / other-* 条目 | P3-D 前人工核 |")
    L.append("")
    L.append("## 6. 结论与 P3-C 输入")
    L.append("")
    L.append("**结论：%s**" % ("全部通过（PASS）" if not failed else "存在 FAIL，需改数据后重跑"))
    L.append("")
    L.append("- 旧数据零改动：`data/products/**`、`src/**`、`scripts/**` 未动；未跑 `gen:products` / build。")
    L.append("- P3-C 输入：`standard-products.csv`(61)、`index-records.csv`(39)、`standards.csv`(61)、"
             "`data/catalog-staging/ocr/*.json`、`data/catalog-staging/tables/{crops,ocr}`、`03`、`06 §0.2`、`07 §7`。")
    L.append("- P3-C 目标：`models.csv` + `specifications/<sp_id>.csv`（长表）；**未核验不写 value**。")
    REPORT.parent.mkdir(parents=True, exist_ok=True)
    REPORT.write_text("\n".join(L) + "\n", encoding="utf-8")
    print("CHECKS %d/%d PASS" % (passed, len(checks)))
    for c in failed:
        print("FAIL", c[0], "|", c[1], "| expected=", c[2], "| actual=", c[3])
    return 0 if not failed else 1


if __name__ == "__main__":
    raise SystemExit(main())


