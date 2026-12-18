"""A6 提取：OCR 文本 / 型号与标准候选 / 表格网格 / 图像区域。

纪律：
- 只输出「原文 + 坐标 + 置信度」，不做归一化、不做等效判断；
- 低置信 / 结构不确定一律标 manual_review，不猜。
"""
import re
from typing import Dict, List, Tuple

import cv2
import numpy as np

from .imaging import INK_TH, crop
from .ocr_engine import OcrEngine

STANDARD_PATTERNS = [
    ("DIN", r"\bDIN\s*(?:EN\s*)?\d{2,5}(?:[\s-]\d{1,3})?\b"),
    ("ISO", r"\bISO\s*\d{3,5}(?:[\s-]\d{1,3})?\b"),
    ("GB", r"\bGB\s*/?\s*T?\s*\d{3,5}(?:\.\d+)?(?:[\s-]\d{4})?\b"),
    ("ASTM", r"\bASTM\s*[A-Z]\s*\d{2,4}\b"),
    ("ANSI/ASME", r"\b(?:ANSI|ASME)\s*B?\s*[\d.]+\b"),
    ("JIS", r"\bJIS\s*B?\s*\d{4}\b"),
]
MODEL_PATTERNS = [
    r"\bM\s?\d{1,2}(?:\.\d)?\s*[x×X*]\s*\d{1,3}(?:\.\d)?\b",
    r"\bM\s?\d{1,2}(?:\.\d)?\b",
]


def _scale_for_ocr(bgr: np.ndarray, max_side: int) -> Tuple[np.ndarray, float]:
    h, w = bgr.shape[:2]
    longest = max(h, w)
    if longest <= max_side:
        return bgr, 1.0
    scale = max_side / float(longest)
    resized = cv2.resize(bgr, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
    return resized, scale


def ocr_blocks(engine: OcrEngine, bgr: np.ndarray, max_side: int,
               offset: Tuple[int, int] = (0, 0)) -> List[Dict]:
    """对图像做 OCR；坐标换算回页面坐标系（offset = 图像左上角在页面上的坐标）。"""
    img, scale = _scale_for_ocr(bgr, max_side)
    items = engine.run(img)
    out: List[Dict] = []
    ox, oy = offset
    inv = 1.0 / scale if scale else 1.0
    for it in items:
        x0, y0, x1, y1 = it.box
        out.append({
            "text": it.text,
            "score": round(float(it.score), 4),
            "box": [int(x0 * inv) + ox, int(y0 * inv) + oy, int(x1 * inv) + ox, int(y1 * inv) + oy],
        })
    return out


def find_candidates(blocks: List[Dict]) -> Tuple[List[Dict], List[Dict]]:
    """从 OCR 文本里找标准号与型号候选（保留原文与置信度，不做归一）。"""
    std: Dict[str, Dict] = {}
    model: Dict[str, Dict] = {}
    for b in blocks:
        t = b["text"]
        for kind, pat in STANDARD_PATTERNS:
            for m in re.finditer(pat, t, flags=re.IGNORECASE):
                key = m.group(0).strip()
                cur = std.get(key)
                if cur is None or b["score"] > cur["score"]:
                    std[key] = {"raw": key, "kind": kind, "score": b["score"], "box": b["box"]}
        for pat in MODEL_PATTERNS:
            for m in re.finditer(pat, t, flags=re.IGNORECASE):
                key = re.sub(r"\s+", "", m.group(0))
                cur = model.get(key)
                if cur is None or b["score"] > cur["score"]:
                    model[key] = {"raw": key, "score": b["score"], "box": b["box"]}
    return list(std.values()), list(model.values())


def _line_positions(mask: np.ndarray, axis: int, min_frac: float = 0.35) -> List[int]:
    """由横/竖线掩膜求行/列边界位置。axis=1 求行（水平线），axis=0 求列（竖线）。"""
    if mask.size == 0:
        return []
    prof = (mask.mean(axis=1) if axis == 1 else mask.mean(axis=0)) / 255.0
    idx = np.where(prof > min_frac)[0]
    if idx.size == 0:
        return []
    groups, start, prev = [], int(idx[0]), int(idx[0])
    for v in idx[1:]:
        v = int(v)
        if v - prev > 3:
            groups.append((start + prev) // 2)
            start = v
        prev = v
    groups.append((start + prev) // 2)
    return [int(g) for g in groups]


def _grid_masks(bgr: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    bw = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)[1]
    h, w = bw.shape[:2]
    hor = cv2.morphologyEx(bw, cv2.MORPH_OPEN,
                          cv2.getStructuringElement(cv2.MORPH_RECT, (max(18, w // 30), 1)), iterations=2)
    ver = cv2.morphologyEx(bw, cv2.MORPH_OPEN,
                          cv2.getStructuringElement(cv2.MORPH_RECT, (1, max(18, h // 30))), iterations=2)
    return hor, ver


def detect_tables(bgr: np.ndarray, min_w_frac: float = 0.22, min_h_frac: float = 0.07) -> List[Dict]:
    """检测表格网格区域（面板坐标系 bbox）。"""
    h, w = bgr.shape[:2]
    hor, ver = _grid_masks(bgr)
    grid = cv2.add(hor, ver)
    grid = cv2.dilate(grid, cv2.getStructuringElement(cv2.MORPH_RECT, (7, 7)), iterations=2)
    cnts, _ = cv2.findContours(grid, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    out: List[Dict] = []
    for c in sorted(cnts, key=cv2.contourArea, reverse=True):
        x, y, ww, hh = cv2.boundingRect(c)
        if ww < w * min_w_frac or hh < h * min_h_frac:
            continue
        # 真表格必须有 >=2 行且 >=2 列（3 条线以上）；否则只是一圈边框 / logo 框
        sub_hor = hor[y:y + hh, x:x + ww]
        sub_ver = ver[y:y + hh, x:x + ww]
        rows = _line_positions(sub_hor, 1)
        cols = _line_positions(sub_ver, 0)
        if len(rows) < 3 or len(cols) < 3:
            continue
        out.append({"bbox": [int(x), int(y), int(x + ww), int(y + hh)],
                    "grid_rows": len(rows) - 1, "grid_cols": len(cols) - 1})
    out.sort(key=lambda d: (d["bbox"][1], d["bbox"][0]))
    return out


def table_structure(bgr: np.ndarray, bbox: List[int]) -> Dict:
    """求表格行列边界；不可靠时标 manual_review。"""
    region = crop(bgr, bbox)
    if region.size == 0:
        return {"rows": [], "cols": [], "status": "manual_review", "reason": "empty_region"}
    hor, ver = _grid_masks(region)
    rows = _line_positions(hor, axis=1)
    cols = _line_positions(ver, axis=0)
    status, reason = "structured", None
    if len(rows) < 2 or len(cols) < 2:
        status = "manual_review"
        reason = "grid_not_resolved(rows=%d,cols=%d)" % (len(rows), len(cols))
    return {"rows": rows, "cols": cols, "status": status, "reason": reason}


def table_cells(bgr: np.ndarray, bbox: List[int], struct: Dict,
                engine: OcrEngine, max_side: int, cell_limit: int) -> Tuple[List[List[Dict]], str]:
    """逐单元格 OCR；规模超限则返回空矩阵 + manual_review（只保留整表 OCR）。"""
    rows, cols = struct.get("rows") or [], struct.get("cols") or []
    if len(rows) < 2 or len(cols) < 2:
        return [], "manual_review"
    n_cells = (len(rows) - 1) * (len(cols) - 1)
    if n_cells > cell_limit:
        return [], "manual_review(cells=%d>limit=%d)" % (n_cells, cell_limit)
    x0, y0, x1, y1 = bbox
    region = crop(bgr, bbox)
    matrix: List[List[Dict]] = []
    for r in range(len(rows) - 1):
        row_cells: List[Dict] = []
        for c in range(len(cols) - 1):
            cb = [max(0, cols[c] + 3), max(0, rows[r] + 3),
                  min(region.shape[1], cols[c + 1] - 3), min(region.shape[0], rows[r + 1] - 3)]
            page_box = [cb[0] + x0, cb[1] + y0, cb[2] + x0, cb[3] + y0]
            if cb[2] - cb[0] < 6 or cb[3] - cb[1] < 6:
                row_cells.append({"text": "", "score": 0.0, "box": page_box})
                continue
            sub = region[cb[1]:cb[3], cb[0]:cb[2]]
            blocks = ocr_blocks(engine, sub, max_side, offset=(x0 + cb[0], y0 + cb[1]))
            text = " ".join(b["text"] for b in sorted(blocks, key=lambda d: (d["box"][1], d["box"][0]))).strip()
            score = round(max([b["score"] for b in blocks] or [0.0]), 4)
            row_cells.append({"text": text, "score": score, "box": page_box})
        matrix.append(row_cells)
    empty = sum(1 for row in matrix for cc in row if not cc["text"])
    total = max(1, sum(len(row) for row in matrix))
    status = "structured" if empty / float(total) < 0.35 else "manual_review"
    return matrix, status


def assign_cells(struct: Dict, blocks: List[Dict],
                 table_origin: Tuple[int, int]) -> Tuple[List[List[Dict]], str]:
    """用「整表 OCR 的文本块」按几何落入单元格（避免逐格 OCR 的耗时）。"""
    rows, cols = struct.get("rows") or [], struct.get("cols") or []
    if len(rows) < 2 or len(cols) < 2:
        return [], "manual_review"
    ox, oy = table_origin
    n_r, n_c = len(rows) - 1, len(cols) - 1
    bucket: List[List[List[Dict]]] = [[[] for _ in range(n_c)] for _ in range(n_r)]
    for b in blocks:
        x0, y0, x1, y1 = b["box"]
        cx = (x0 + x1) / 2.0 - ox
        cy = (y0 + y1) / 2.0 - oy
        r = next((i for i in range(n_r) if rows[i] <= cy < rows[i + 1]), None)
        c = next((j for j in range(n_c) if cols[j] <= cx < cols[j + 1]), None)
        if r is None or c is None:
            continue
        bucket[r][c].append(b)
    matrix: List[List[Dict]] = []
    for i in range(n_r):
        row: List[Dict] = []
        for j in range(n_c):
            bs = sorted(bucket[i][j], key=lambda d: (d["box"][1], d["box"][0]))
            row.append({
                "text": " ".join(b["text"] for b in bs).strip(),
                "score": round(max([b["score"] for b in bs] or [0.0]), 4),
                "box": [cols[j] + ox, rows[i] + oy, cols[j + 1] + ox, rows[i + 1] + oy]})
        matrix.append(row)
    empty = sum(1 for row in matrix for cc in row if not cc["text"])
    ratio = empty / float(max(1, n_r * n_c))
    status = "structured" if ratio < 0.35 else "manual_review(empty_cells=%d%%)" % int(ratio * 100)
    return matrix, status


def detect_image_regions(bgr: np.ndarray, exclude_boxes: List[List[int]],
                         min_area_frac: float = 0.012) -> List[List[int]]:
    """检测非文字 / 非表格的图块候选（照片 / 工程图 / 示意图）。"""
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    ink = ((gray < INK_TH).astype(np.uint8)) * 255
    h, w = gray.shape[:2]
    mask = ink.copy()
    for bx in exclude_boxes:
        x0, y0, x1, y1 = [int(v) for v in bx]
        mask[max(0, y0 - 3):max(0, y1 + 3), max(0, x0 - 3):max(0, x1 + 3)] = 0
    if mask.max() == 0:
        return []
    closed = cv2.morphologyEx(mask, cv2.MORPH_CLOSE,
                              cv2.getStructuringElement(cv2.MORPH_RECT, (31, 31)), iterations=2)
    n, _labels, stats, _ = cv2.connectedComponentsWithStats(closed, 8)
    regions: List[List[int]] = []
    for i in range(1, n):
        x, y, ww, hh = int(stats[i][0]), int(stats[i][1]), int(stats[i][2]), int(stats[i][3])
        area = int(stats[i][4])
        if area < h * w * min_area_frac:
            continue
        if ww < 60 or hh < 60:
            continue
        regions.append([x, y, x + ww, y + hh])
    regions.sort(key=lambda b: (b[1], b[0]))
    return regions


def classify_asset(bgr: np.ndarray) -> Tuple[str, float, bool]:
    """启发式判定资产类型：返回 (asset_type, confidence, needs_review)。

    只是候选 —— 所有资产一律 verification_status=pending_review。
    """
    if bgr is None or bgr.size == 0:
        return "other", 0.0, True
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    ink = float((gray < INK_TH).mean())
    edges = cv2.Canny(gray, 60, 160)
    edge_density = float((edges > 0).mean())
    colorfulness = float(hsv[:, :, 1].mean()) / 255.0
    if ink < 0.12 and edge_density > 0.008:
        return "technical_drawing", 0.6, True
    if colorfulness > 0.10 or ink > 0.25:
        return "product_photo", 0.55, True
    if ink < 0.02:
        return "other", 0.3, True
    return "other", 0.4, True

