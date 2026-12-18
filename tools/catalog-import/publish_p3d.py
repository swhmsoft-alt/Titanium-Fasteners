"""P3-E 发布开关：把新目录从 draft 切到 published（让 /products/ 能看到新产品）。

- management.csv：仅把 status=draft 的行改 published（即 21 个新族；旧 15 族本就是 published 不动）
- standard-products.csv：page=yes 的 60 条 → publication=published；page=no（gb-1220-stud）保持 draft
幂等，可重复执行；不改任何旧 CSV 的既有内容。
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DP = ROOT / "data" / "products"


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
    h, mgt = rd(DP / "management.csv")
    changed = 0
    for r in mgt:
        if r["status"] == "draft":
            r["status"] = "published"
            changed += 1
    wr(DP / "management.csv", h, [[r[c] for c in h] for r in mgt])

    hs, sp = rd(DP / "standard-products.csv")
    sp_changed = 0
    for r in sp:
        if r["page"] == "yes" and r["publication"] != "published":
            r["publication"] = "published"
            sp_changed += 1
    wr(DP / "standard-products.csv", hs, [[r[c] for c in hs] for r in sp])

    print("published families=%d sp=%d (page=no kept draft=%d)" % (
        changed, sp_changed, sum(1 for r in sp if r["page"] == "no")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
