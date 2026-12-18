"""P3-D2：为每个 Standard Product 选目录裁切图 → 转 webp 写入 public/images/products/sp/ → 写 sp-assets.csv。

规则
----
- 只读 data/catalog-staging（P1-A 裁切 + manifest/pages 的 images[]），**不重新 OCR / 不重新渲染**。
- 归属：SP → evidence_id → 该面板的 images[]（含 bbox / asset_type / pdf 页）。
- 主图优先级：product_photo > technical_drawing > other；同类型按面积降序；每 SP 取 1 主图 + 最多 2 张 gallery。
- 全部 verification_status=pending_review（目录裁切，需人工核验）；不改旧族页素材（写在独立子目录 sp/，assets.mjs 扫描会跳过子目录）。
"""
import csv
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
DP = ROOT / "data" / "products"
ST = ROOT / "data" / "catalog-staging"
PAGES = ST / "manifest" / "pages"
OUT_DIR = ROOT / "public" / "images" / "products" / "sp"
PRIO = {"product_photo": 0, "technical_drawing": 1, "other": 2}
MAX_SIDE = 900


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sps = list(csv.DictReader(open(DP / "standard-products.csv", encoding="utf-8-sig")))
    panels = {}
    for f in sorted(PAGES.glob("pdf-page-*.json")):
        st = json.loads(f.read_text(encoding="utf-8"))
        for p in st.get("panels", []):
            panels[p["evidence_id"]] = {"page": st["page"], "panel": p}

    rows = []
    for sp in sps:
        cands = []
        for e in sp["evidence_ids"].split("|"):
            info = panels.get(e)
            if not info:
                continue
            for img in info["panel"].get("images", []):
                w = int(img.get("width", 0))
                h = int(img.get("height", 0))
                cands.append({
                    "asset_id": img["asset_id"], "file": img["file"], "evidence": e,
                    "pdf_page": info["page"], "bbox": img["bbox_page"],
                    "asset_type": img.get("asset_type", "other"), "area": w * h,
                })
        cands.sort(key=lambda c: (PRIO.get(c["asset_type"], 9), -c["area"]))
        picked = cands[:3]
        for i, c in enumerate(picked, start=1):
            src = ROOT / c["file"]
            if not src.exists():
                continue
            dst = OUT_DIR / ("%s-%02d.webp" % (sp["sp_id"], i))
            try:
                im = Image.open(src).convert("RGB")
                if max(im.size) > MAX_SIDE:
                    r = MAX_SIDE / max(im.size)
                    im = im.resize((int(im.width * r), int(im.height * r)))
                im.save(dst, "WEBP", quality=82, method=5)
            except Exception as exc:  # noqa: BLE001
                print("SKIP", sp["sp_id"], c["asset_id"], exc)
                continue
            rows.append([
                sp["sp_id"], c["asset_id"], "/images/products/sp/%s" % dst.name,
                c["evidence"], "main" if i == 1 else "gallery", "pending_review",
                "catalogue crop; asset_type=%s; pdf p%s; bbox=%s" % (
                    c["asset_type"], c["pdf_page"], " ".join(str(int(v)) for v in c["bbox"])),
            ])

    with open(DP / "sp-assets.csv", "w", newline="", encoding="utf-8-sig") as fh:
        wr = csv.writer(fh)
        wr.writerow(["sp_id", "asset_id", "image_path", "source_evidence", "image_role",
                     "verification_status", "notes"])
        wr.writerows(rows)
    print("SP_ASSETS rows=%d sp_with_main=%d files=%d" % (
        len(rows), len({r[0] for r in rows if r[4] == "main"}), len(list(OUT_DIR.glob("*.webp")))))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
