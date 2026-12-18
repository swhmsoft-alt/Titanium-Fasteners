"""P3-D4-B：从 panel 渲染图重建单品资产（产品照片 + 整体工程图），**不重新 OCR / 不重新渲染 PDF**。

用法：python tools/catalog-import/build_sp_assets_v2.py din-933|all|part:20:0|sp_id ...
输出（staging，不覆盖正式资产）：
  data/catalog-staging/p3/assets-v2/<sp_id>/product_photo.png | main_drawing.png
  data/catalog-staging/p3/assets-v2/assets-v2.csv
  data/catalog-staging/p3/assets-v2/preview-<sp_id>.png

做法：
1) 面板渲染灰度图，1/2 分辨率检测（裁切仍取原始分辨率）；
2) 行带从上往下找，跳过标题带（标题段分类为 other），取**第一个**能切出照片/图纸分段的带 → 图像带；
3) 图像带内按列投影切段，逐段分类：照片 = 有中灰渐变且几乎无深黑（mid≥0.10, dark≤0.02）；
   图纸 = 白底细线（white≥0.85, dark≤0.05）；其余（文字/标题）丢弃；
4) 相邻同类段合并（图纸两视图合并、照片多个零件合并）；
5) 共享面板（多个 SP 共用）在最大 x 间隙处切成 k 簇，按 SP 出现顺序归属；
6) 同面板同类型多段再取并集 bbox。
表格带永远位于图像带之后，因此不会进入图库。
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
DP = ROOT / "data" / "products"
ST = ROOT / "data" / "catalog-staging"
OUT = ST / "p3" / "assets-v2"

INK = 215          # 墨迹阈值（浅灰表格网格线不计入，避免表格带被误当图像带）
ROW_GAP = 25       # 行带合并间隙（1/2 分辨率）
X_GAP = 15         # 列段合并间隙（1/2 分辨率）
PAD = 18           # 裁切留白（1/2 分辨率 → 实际 36px）
MIN_BAND_Y = 220   # 标题带在此之上（1/2 分辨率）
MIN_BAND_H = 30
MIN_SEG = 12
CSV_COLS = ["sp_id", "asset_type", "asset_role", "source_panel", "source_page", "source_bbox",
            "crop_path"]


def runs(mask, gap=0):
    idx = np.flatnonzero(mask)
    if idx.size == 0:
        return []
    segs, s, p = [], idx[0], idx[0]
    for i in idx[1:]:
        if i - p - 1 <= gap:
            p = i
        else:
            segs.append((int(s), int(p) + 1))
            s = p = i
    segs.append((int(s), int(p) + 1))
    return segs


def load_panel(eid):
    pg = int(eid[1:4])
    mf = ST / "manifest" / "pages" / ("pdf-page-%03d.json" % pg)
    s = json.loads(mf.read_text(encoding="utf-8"))
    for p in s["panels"]:
        if p["evidence_id"] == eid:
            return p, pg
    return None, pg


def classify(arr):
    white = float((arr >= 235).mean())
    dark = float((arr <= 90).mean())
    mid = float(((arr > 90) & (arr < 235)).mean())
    if mid >= 0.10 and dark <= 0.02:
        return "product_photo", white, mid
    if white >= 0.85 and dark <= 0.05:
        return "main_drawing", white, mid
    return "other", white, mid


def split_clusters(groups, k):
    """把按 x 排列的图组 [(box, cls)] 切成 k 簇（在最大 x 间隙处切开），用于共享面板按 SP 归属。"""
    if k <= 1 or not groups:
        return [groups] if groups else []
    if len(groups) < k:
        return [[g] for g in groups]
    gaps = sorted(((groups[i + 1][0][0] - groups[i][0][2], i) for i in range(len(groups) - 1)),
                  reverse=True)
    cuts = sorted(i for _, i in gaps[:k - 1])
    clusters, start = [], 0
    for c in cuts:
        clusters.append(groups[start:c + 1])
        start = c + 1
    clusters.append(groups[start:])
    return clusters


def long_run_max(row):
    """一行内最长连续墨迹长度（相邻 3px 内合并）。"""
    idx = np.flatnonzero(row)
    if idx.size == 0:
        return 0
    best = cur = 1
    prev = idx[0]
    for i in idx[1:]:
        if i - prev <= 3:
            cur += i - prev
        else:
            if cur > best:
                best = cur
            cur = 1
        prev = i
    return max(best, cur)


def table_top(arr, ink):
    """表格顶：主判据 = 单条长横线 ≥60% 宽度（整页表格，深色墨迹）；
    兜底 = 浅灰(245)长横线 ≥40% 宽度在 80 行窗口内 ≥3 行（左右并排两张窄表）。"""
    H, W = ink.shape
    for y in range(H):
        row = ink[y]
        if row.any() and max((b - a for a, b in runs(row, 3)), default=0) > 0.6 * W:
            return y
    soft = arr < 245
    flags = np.zeros(H, dtype=bool)
    for y in range(H):
        row = soft[y]
        if row.any() and long_run_max(row) >= 0.40 * W:
            flags[y] = True
    for y in range(H - 80):
        if flags[y] and int(flags[y:y + 80].sum()) >= 3:
            return y
    return H


def _band_segs(arr, ink, b0, b1):
    H, W = ink.shape
    y0 = max(0, b0 - 30)
    y1 = min(H, b1 + 30)
    sub = ink[y0:y1]
    segs = []
    for a, b in runs(sub.sum(0) > 0, gap=X_GAP):
        s = sub[:, a:b]
        ys = np.flatnonzero(s.any(1))
        xs = np.flatnonzero(s.any(0))
        if ys.size == 0 or xs.size == 0:
            continue
        box = (a + int(xs[0]), y0 + int(ys[0]), a + int(xs[-1]) + 1, y0 + int(ys[-1]) + 1)
        if (box[2] - box[0]) < MIN_SEG or (box[3] - box[1]) < MIN_SEG:
            continue
        # 用“分段矩形”（含周边白底）判定类别，统计比紧裁框稳定
        cls, _, _ = classify(arr[y0:y1, a:b])
        if cls == "other":
            continue
        segs.append((box, cls))
    return segs


def _merge_boxes(segs, W, H):
    merged = []
    for box, cls in segs:
        if merged and merged[-1][1] == cls:
            b_ = merged[-1][0]
            merged[-1] = ((min(b_[0], box[0]), min(b_[1], box[1]),
                           max(b_[2], box[2]), max(b_[3], box[3])), cls)
        else:
            merged.append((box, cls))
    return [((max(0, x0 - PAD), max(0, y0b - PAD), min(W, x1 + PAD), min(H, y1b + PAD)), cls)
            for (x0, y0b, x1, y1b), cls in merged]


def figure_groups(arr):
    """返回 (groups, info)。groups = [(x0,y0,x1,y1)]（1/2 分辨率坐标），按 x 从左到右。"""
    ink = arr < INK
    H, W = ink.shape
    tt = table_top(arr, ink)
    rb = runs(ink[:tt].sum(1) > 0, gap=ROW_GAP)
    cand = [b for b in rb if (b[1] - b[0]) >= 50 and b[0] > 120 and b[1] < tt - 30]
    if cand:
        band = max(cand, key=lambda b: b[1] - b[0])
        segs = _band_segs(arr, ink, band[0], band[1])
        if segs:
            return _merge_boxes(segs, W, H), {"table_top": tt, "band": band}
    # 兜底：忽略表格顶，从上往下找第一个能切出照片/图纸的带
    for b0, b1 in runs(ink.sum(1) > 0, gap=ROW_GAP):
        if (b1 - b0) < 50 or b0 <= 120 or b0 >= tt - 30:
            continue
        segs = _band_segs(arr, ink, b0, b1)
        if segs:
            return _merge_boxes(segs, W, H), {"table_top": tt, "band": (b0, b1), "fallback": True}
    return [], {"table_top": tt, "band": None}


def build_preview(panel_path, boxes, crops, sp_id):
    panel = Image.open(panel_path).convert("RGB")
    pw, ph = panel.size
    tw = 760
    th = int(ph * tw / pw)
    small = panel.resize((tw, th))
    d = ImageDraw.Draw(small)
    for b, color in zip(boxes, [(220, 30, 30), (30, 90, 220)]):
        d.rectangle([b[0] * tw / pw, b[1] * th / ph, b[2] * tw / pw, b[3] * th / ph],
                    outline=color, width=3)
    crops_scaled = []
    for c in crops:
        cw, ch = c.size
        nw = 380
        crops_scaled.append(c.resize((nw, int(ch * nw / cw))))
    W = tw + 20 + 380 + 20
    H = max(th, sum(c.size[1] + 20 for c in crops_scaled)) + 20
    canvas = Image.new("RGB", (W, H), (255, 255, 255))
    canvas.paste(small, (0, 0))
    y = 0
    for c in crops_scaled:
        canvas.paste(c, (tw + 20, y))
        y += c.size[1] + 20
    fp = OUT / ("preview-%s.png" % sp_id)
    canvas.save(fp)
    return fp


def main(argv):
    sps = {s["sp_id"]: s for s in csv.DictReader(open(DP / "standard-products.csv", encoding="utf-8-sig"))}
    targets = argv[1:] or ["din-933"]
    if targets == ["all"]:
        targets = [k for k, v in sps.items() if v.get("page") == "yes"]
    if targets and targets[0].startswith("part:"):
        _, n, i = targets[0].split(":")
        allsp = [k for k, v in sps.items() if v.get("page") == "yes"]
        targets = allsp[int(i):int(i) + int(n)]
    OUT.mkdir(parents=True, exist_ok=True)
    shared = {}
    for k, v in sps.items():
        if v.get("page") != "yes":
            continue
        for e in (v.get("evidence_ids") or "").split("|"):
            shared.setdefault(e, []).append(k)
    records = []
    for sp_id in targets:
        sp = sps[sp_id]
        d = OUT / sp_id
        d.mkdir(parents=True, exist_ok=True)
        found, boxes, crops = {}, [], []
        acc, panel_path, page_no = {}, {}, {}
        for eid in sp["evidence_ids"].split("|"):
            panel, pg = load_panel(eid)
            if not panel or not panel.get("panel_image"):
                continue
            ip = ROOT / panel["panel_image"]
            if not ip.exists():
                continue
            arr = np.asarray(Image.open(ip).convert("L"))
            small = arr[::2, ::2]
            groups, info = figure_groups(small)
            groups = [((g[0] * 2, g[1] * 2, g[2] * 2, g[3] * 2), cls) for g, cls in groups]
            if not groups:
                print("%s %s: no figure band (table_top=%s)" % (sp_id, eid, info.get("table_top")))
                continue
            order = shared.get(eid, [])
            if len(order) > 1 and sp_id in order:
                cl = split_clusters(groups, len(order))
                idx = order.index(sp_id)
                groups = cl[idx] if idx < len(cl) else []
                if not groups:
                    print("%s %s: shared panel, cluster %d/%d empty" % (sp_id, eid, idx + 1, len(order)))
                    continue
            panel_path[eid] = ip
            page_no[eid] = pg
            for g, cls in groups:
                print("%s %s bbox=%s %dx%d -> %s" % (
                    sp_id, eid, g, g[2] - g[0], g[3] - g[1], cls))
                acc.setdefault((eid, cls), []).append(g)
        for t, role in (("product_photo", "product_photo"), ("main_drawing", "main_drawing")):
            cand = [(eid, bs) for (eid, tt), bs in acc.items() if tt == t]
            if not cand:
                print("%s: MISSING %s" % (sp_id, t))
                continue
            eid, bs = cand[0]
            g = (min(b[0] for b in bs), min(b[1] for b in bs),
                 max(b[2] for b in bs), max(b[3] for b in bs))
            img = Image.open(panel_path[eid]).convert("RGB").crop(g)
            cp = d / ("%s.png" % t)
            img.save(cp)
            records.append({"sp_id": sp_id, "asset_type": t, "asset_role": role,
                            "source_panel": eid, "source_page": page_no[eid],
                            "source_bbox": "%d %d %d %d" % g,
                            "crop_path": str(cp.relative_to(ROOT)).replace("\\", "/")})
            found[t] = (eid, g)
            boxes.append(g)
            crops.append(img)
        if crops:
            first = "product_photo" if "product_photo" in found else "main_drawing"
            pimg = panel_path[found[first][0]]
            print("preview:", build_preview(pimg, boxes, crops, sp_id).relative_to(ROOT))
    mp = OUT / "assets-v2.csv"
    existing = []
    if mp.exists():
        existing = [r for r in csv.DictReader(open(mp, encoding="utf-8-sig"))
                    if r["sp_id"] not in set(targets)]
    with open(mp, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=CSV_COLS)
        w.writeheader()
        for r in existing + records:
            w.writerow(r)
    print("written", mp.relative_to(ROOT), "rows", len(existing) + len(records))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
