"""P3-D 数据源接入：把 P3 数据并入 data/products/（**先备份旧 CSV，不删除任何旧文件**）。

做法（共存模式）
- categories.csv / families.csv / management.csv / standards.csv / param-schema.csv：**旧行保留** + 追加新行
  （`plain-washers` 与新目录族同名 → 由旧行承接新 SP，避免重复 id）
- 新增文件：standard-products.csv · index-records.csv · models.csv · specifications/*.csv · sp-assets.csv
- 旧文件先整份拷贝到 data/products/_legacy_pre_p3d/（可回滚）
"""
import csv
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
P3 = ROOT / "data" / "catalog-staging" / "p3"
DP = ROOT / "data" / "products"
BAK = DP / "_legacy_pre_p3d"

# 路由层必需：family_id 不可与 category_id 同名（E036）。新目录里两者均为 rivets，
# 保留 category=rivets，把 family 改为 solid-rivets（展示名仍为 Rivets）。
REMAP = {"rivets": "solid-rivets"}


def rd(p):
    with open(p, encoding="utf-8-sig", newline="") as fh:
        r = csv.DictReader(fh)
        return r.fieldnames, list(r)


def wr(p, header, rows):
    with open(p, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh)
        w.writerow(header)
        w.writerows(rows)


def main():
    BAK.mkdir(parents=True, exist_ok=True)
    for name in ("categories.csv", "families.csv", "management.csv", "standards.csv",
                 "param-schema.csv"):
        if not (BAK / name).exists():
            shutil.copy2(DP / name, BAK / name)

    # ── categories：旧 6 + 新缺的（studs / rivets）─────────────────────────
    h, old = rd(BAK / "categories.csv")
    _, new = rd(P3 / "categories.csv")
    have = {r["id"] for r in old}
    rows = [[r[c] for c in h] for r in old] + [[r[c] for c in h] for r in new if r["id"] not in have]
    wr(DP / "categories.csv", h, rows)
    print("categories", len(rows))

    # ── families：旧 15 + 新未重名的 21 个 ────────────────────────────────
    h, old = rd(BAK / "families.csv")
    _, new = rd(P3 / "families.csv")
    have = {r["family_id"] for r in old}
    added_fam = []
    for r in new:
        if r["family_id"] in have:
            continue
        d = dict(r)
        d["family_id"] = REMAP.get(d["family_id"], d["family_id"])
        added_fam.append(d)
    rows, seen_fid = [], set()
    for r in old + added_fam:
        d = dict(r)
        d["family_id"] = REMAP.get(d["family_id"], d["family_id"])
        if d["family_id"] in seen_fid:
            continue
        seen_fid.add(d["family_id"])
        rows.append([d[c] for c in h])
    wr(DP / "families.csv", h, rows)
    print("families", len(rows), "new", len(added_fam), "dup_skipped",
          sorted(have & {r["family_id"] for r in new}))

    # ── management：旧 15 + 新族（draft）──────────────────────────────────
    h, old = rd(BAK / "management.csv")
    _, newm = rd(P3 / "management.csv")
    have = {r["family_id"] for r in old}
    mnew = {r["family_id"]: r for r in newm}
    rows, seen_m = [], set()
    for r in old:
        d = dict(r)
        d["family_id"] = REMAP.get(d["family_id"], d["family_id"])
        if d["family_id"] in seen_m:
            continue
        seen_m.add(d["family_id"])
        rows.append([d[c] for c in h])
    for r in added_fam:
        src = mnew.get(r["family_id"], None)
        if src is None:
            continue
        d = dict(src)
        d["family_id"] = r["family_id"]
        if d["family_id"] in seen_m:
            continue
        seen_m.add(d["family_id"])
        rows.append([d[c] for c in h])
    wr(DP / "management.csv", h, rows)
    print("management", len(rows))

    # ── standards：旧 44 + 新缺的；旧行补 revision 列 ─────────────────────
    h, old = rd(BAK / "standards.csv")
    hnew, new = rd(P3 / "standards.csv")
    rev = {r["id"]: r.get("revision", "") for r in new}
    have = {r["id"] for r in old}
    header = h + ["revision"]
    rows = [[r[c] for c in h] + [rev.get(r["id"], "")] for r in old]
    rows += [[r.get(c, "") for c in h] + [r.get("revision", "")] for r in new if r["id"] not in have]
    wr(DP / "standards.csv", header, rows)
    print("standards", len(rows), "new", sum(1 for r in new if r["id"] not in have))

    # ── param-schema：追加 rivet 类型 ─────────────────────────────────────
    h, old = rd(BAK / "param-schema.csv")
    if not any(r["type"] == "rivet" for r in old):
        old += [
            {"type": "rivet", "param": "d", "label": "Ø d", "unit": "mm", "required": "0",
             "key": "1", "order": "1"},
            {"type": "rivet", "param": "l", "label": "L", "unit": "mm", "required": "0",
             "key": "0", "order": "2"},
        ]
    wr(DP / "param-schema.csv", h, [[r[c] for c in h] for r in old])
    print("param-schema", len(old))

    # ── 新表：直接拷贝；sp-assets.csv 建表头 ──────────────────────────────
    for name in ("standard-products.csv", "index-records.csv", "models.csv"):
        if name == "standard-products.csv":
            hsp, rsp = rd(P3 / name)
            out = []
            for r in rsp:
                d = dict(r)
                d["family_id"] = REMAP.get(d["family_id"], d["family_id"])
                out.append([d[c] for c in hsp])
            wr(DP / name, hsp, out)
        else:
            shutil.copy2(P3 / name, DP / name)
    spec_dst = DP / "specifications"
    if spec_dst.exists():
        shutil.rmtree(spec_dst)
    shutil.copytree(P3 / "specifications", spec_dst)
    wr(DP / "sp-assets.csv",
       ["sp_id", "asset_id", "image_path", "source_evidence", "image_role",
        "verification_status", "notes"], [])
    print("copied standard-products / index-records / models / specifications(%d) / sp-assets(header)" %
          len(list(spec_dst.glob("*.csv"))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
