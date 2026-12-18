"""恢复 plain-washers family 及其 4 个 SP（URL 保持原样）：数据取自 staging P3 源。"""
import csv
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DP = ROOT / "data" / "products"
STG = ROOT / "data" / "catalog-staging" / "p3"
FAM = "plain-washers"
SPS = ["din-125-1", "din-9021", "gb-96-1", "gb-97-1"]


def append_rows(dst, src, pred):
    cur = list(csv.DictReader(open(dst, encoding="utf-8-sig")))
    cols = list(cur[0].keys())
    have = {tuple(r.values()) for r in cur}
    add = [r for r in csv.DictReader(open(src, encoding="utf-8-sig")) if pred(r)]
    added = 0
    for r in add:
        if tuple(r[c] for c in cols) in have:
            continue
        cur.append({c: r.get(c, "") for c in cols})
        added += 1
    with open(dst, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(cur)
    return added


print("families", append_rows(DP / "families.csv", STG / "families.csv",
                              lambda r: r["family_id"] == FAM))
print("management", append_rows(DP / "management.csv", STG / "management.csv",
                               lambda r: r["family_id"] == FAM))
print("standard-products", append_rows(DP / "standard-products.csv", STG / "standard-products.csv",
                                      lambda r: r["family_id"] == FAM))
print("models", append_rows(DP / "models.csv", STG / "models.csv",
                           lambda r: r["sp_id"] in set(SPS)))

for s in SPS:
    src = STG / "specifications" / (s + ".csv")
    dst = DP / "specifications" / (s + ".csv")
    if src.exists():
        shutil.copyfile(src, dst)
        print("spec copied", s)
    else:
        print("spec MISSING in staging", s)
