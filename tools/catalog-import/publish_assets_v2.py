"""把 staging 的 v2 裁切发布到 public/images/products/sp-v2/ 并写 data/products/sp-assets-v2.csv。

用法：python tools/catalog-import/publish_assets_v2.py [sp_id ...]
"""
import csv
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
STG = ROOT / "data" / "catalog-staging" / "p3" / "assets-v2"
PUB = ROOT / "public" / "images" / "products" / "sp-v2"
OUT_CSV = ROOT / "data" / "products" / "sp-assets-v2.csv"
COLS = ["sp_id", "asset_type", "asset_role", "image_path", "width", "height",
        "source_panel", "source_page", "source_bbox"]


def main(argv):
    targets = set(argv[1:]) or None
    rows = list(csv.DictReader(open(STG / "assets-v2.csv", encoding="utf-8-sig")))
    if targets:
        rows = [r for r in rows if r["sp_id"] in targets]
    PUB.mkdir(parents=True, exist_ok=True)
    out, old = [], []
    if OUT_CSV.exists():
        old = [r for r in csv.DictReader(open(OUT_CSV, encoding="utf-8-sig"))
               if targets and r["sp_id"] not in targets]
    for r in rows:
        src = ROOT / r["crop_path"]
        im = Image.open(src).convert("RGB")
        name = "%s-%s.webp" % (r["sp_id"], r["asset_type"])
        im.save(PUB / name, "WEBP", quality=92, method=6)
        out.append({"sp_id": r["sp_id"], "asset_type": r["asset_type"],
                    "asset_role": r["asset_role"],
                    "image_path": "/images/products/sp-v2/" + name,
                    "width": im.size[0], "height": im.size[1],
                    "source_panel": r["source_panel"], "source_page": r["source_page"],
                    "source_bbox": r["source_bbox"]})
    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        for r in old + out:
            w.writerow(r)
    print("published", len(out), "rows ->", OUT_CSV.relative_to(ROOT))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
