"""一次性清理：删除 15 个旧 family 及其下属 SP 的全部数据与图片（无 301）。"""
import csv
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DP = ROOT / "data" / "products"
PUB = ROOT / "public"

LEGACY = [
    "hex-socket-head-cap-screw", "hex-nut", "countersunk-head-cap-screws",
    "hex-head-bolts-fully-threaded", "plain-washers",
    "hex-socket-head-cap-bolts-full-thread", "hexagon-head-bolts-full-thread",
    "hexagon-head-bolts-partial-thread", "hexagon-flange-bolts",
    "hex-socket-head-cap-bolts", "hex-socket-button-head-bolts",
    "hex-socket-countersunk-flat-head-bolts", "torx-flange-head-bolts",
    "double-end-stud-bolts", "12-point-flange-bolts",
]


def rw(path, keep):
    rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
    cols = list(rows[0].keys()) if rows else []
    kept = [r for r in rows if keep(r)]
    with open(path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        w.writerows(kept)
    return len(rows), len(kept)


def main():
    leg = set(LEGACY)
    n0, n1 = rw(DP / "families.csv", lambda r: r["family_id"] not in leg)
    print("families.csv", n0, "->", n1)

    sp_rows = list(csv.DictReader(open(DP / "standard-products.csv", encoding="utf-8-sig")))
    gone_sp = sorted({r["sp_id"] for r in sp_rows if r["family_id"] in leg})
    n0, n1 = rw(DP / "standard-products.csv", lambda r: r["family_id"] not in leg)
    print("standard-products.csv", n0, "->", n1, "removed sp", gone_sp)

    gsp = set(gone_sp)
    for f in ("models.csv", "sp-assets.csv", "sp-assets-v2.csv"):
        p = DP / f
        if p.exists():
            a, b = rw(p, lambda r: r["sp_id"] not in gsp)
            print(f, a, "->", b)

    mp = DP / "spec-matrix.json"
    if mp.exists():
        d = json.loads(mp.read_text(encoding="utf-8"))
        before = len(d.get("sp", {}))
        for s in gone_sp:
            d.get("sp", {}).pop(s, None)
        mp.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
        print("spec-matrix.json", before, "->", len(d.get("sp", {})))

    for s in gone_sp:
        f = DP / "specifications" / (s + ".csv")
        if f.exists():
            f.unlink()
            print("deleted", f.name)

    # 删除这些 SP 的图片文件（v2 + 旧 sp）
    removed_imgs = 0
    for s in gone_sp:
        for d in (PUB / "images" / "products" / "sp-v2", PUB / "images" / "products" / "sp"):
            if not d.exists():
                continue
            for f in d.glob(s + "-*"):
                f.unlink()
                removed_imgs += 1
            for f in d.glob(s + "_*"):
                f.unlink()
                removed_imgs += 1
    print("removed images", removed_imgs)

    # 旧 sp-assets 里的非 v2 文件名规则：sp_id-NN.webp（无 sp_id 前缀名），按 CSV 行已删，文件按前缀尝试
    for d in (PUB / "images" / "products" / "sp",):
        if d.exists():
            for s in gone_sp:
                for f in d.glob(s + "*"):
                    f.unlink()


if __name__ == "__main__":
    main()
