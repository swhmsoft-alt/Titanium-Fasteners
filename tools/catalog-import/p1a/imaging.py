"""页面渲染、空白判定、双栏切分、p41 色彩空间抢救。

所有函数只做确定性图像处理，不做语义判断。
"""
from typing import Dict, List, Optional, Tuple

import cv2
import fitz  # PyMuPDF（pymupdf 模块别名）
import numpy as np

INK_TH = 242  # 灰度 < 242 视为有墨


def ink_ratio(bgr: np.ndarray) -> float:
    if bgr is None or bgr.size == 0:
        return 0.0
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    return float((gray < INK_TH).mean())


def render_page(page: "fitz.Page", dpi: int,
                colorspace: Optional[int] = None) -> Tuple[Optional[np.ndarray], Optional[str]]:
    """渲染一页为 BGR ndarray；失败返回 (None, 错误描述)。"""
    try:
        cs = fitz.csRGB if colorspace is None else colorspace
        pix = page.get_pixmap(dpi=dpi, colorspace=cs, alpha=False)
        arr = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
        if pix.n >= 3:
            arr = arr[:, :, :3]
            bgr = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
        else:  # 灰度
            bgr = cv2.cvtColor(arr[:, :, 0], cv2.COLOR_GRAY2BGR)
        return bgr, None
    except Exception as exc:  # noqa: BLE001
        return None, "%s: %s" % (type(exc).__name__, exc)


def rescue_render(doc: "fitz.Document", page: "fitz.Page", dpi: int,
                  out_path) -> Tuple[Optional[np.ndarray], Dict]:
    """p41 抢救：依次尝试 RGB → GRAY → 直接抽取内嵌图像对象。

    返回 (bgr, 抢救记录)。全部失败时 bgr 为 None。
    """
    log: Dict = {"attempts": []}

    for label, cs in (("colorspace_rgb", fitz.csRGB), ("colorspace_gray", fitz.csGRAY)):
        bgr, err = render_page(page, dpi, cs)
        ratio = ink_ratio(bgr) if bgr is not None else 0.0
        log["attempts"].append({"step": label, "error": err, "ink_ratio": round(ratio, 5)})
        if bgr is not None and ratio > 0.001:
            cv2.imwrite(str(out_path), bgr)
            log["result"] = "ok:" + label
            return bgr, log

    # 直接抽取内嵌图像（绕过页面色彩空间解析）
    for img in page.get_images(full=True):
        xref = img[0]

        # 最先尝试：取图像对象的「原始编码流」（不经过色彩空间解码）
        try:
            raw = doc.xref_stream_raw(xref)
            if raw:
                head = bytes(raw[:4])
                ext = ".jpg" if head[:2] == b"\xff\xd8" else (".png" if head[:4] == b"\x89PNG" else ".bin")
                tmp = str(out_path) + ".xref" + ext
                with open(tmp, "wb") as fh:
                    fh.write(raw)
                bgr = cv2.imread(tmp)
                if bgr is None and ext != ".bin":
                    try:
                        from PIL import Image
                        im = Image.open(tmp).convert("RGB")
                        bgr = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
                    except Exception as exc2:  # noqa: BLE001
                        log["attempts"].append({"step": "xref_stream_pil_%d" % xref,
                                                "error": "%s: %s" % (type(exc2).__name__, exc2)})
                if bgr is not None and ink_ratio(bgr) > 0.001:
                    cv2.imwrite(str(out_path), bgr)
                    log["result"] = "ok:xref_stream_raw_%d" % xref
                    log["attempts"].append({"step": "xref_stream_raw_%d" % xref, "error": None})
                    return bgr, log
                log["attempts"].append({"step": "xref_stream_raw_%d" % xref,
                                        "error": "decoded_but_blank" if bgr is not None else "undecodable"})
        except Exception as exc:  # noqa: BLE001
            log["attempts"].append({"step": "xref_stream_raw_%d" % xref,
                                    "error": "%s: %s" % (type(exc).__name__, exc)})

        log["attempts"].append({"step": "extract_image_xref_%d" % xref, "error": None})
        try:
            pix = fitz.Pixmap(doc, xref)
            if pix.n - pix.alpha >= 4:
                pix = fitz.Pixmap(fitz.csRGB, pix)
            pix.save(str(out_path))
            bgr = cv2.imread(str(out_path))
            if bgr is not None and ink_ratio(bgr) > 0.001:
                log["result"] = "ok:extract_image_xref_%d" % xref
                return bgr, log
        except Exception as exc:  # noqa: BLE001
            log["attempts"].append({"step": "pixmap_xref_%d" % xref, "error": "%s: %s" % (type(exc).__name__, exc)})
        try:
            info = doc.extract_image(xref)
            raw = info.get("image")
            if raw:
                tmp = str(out_path) + ".raw" + ("." + info.get("ext", "png"))
                with open(tmp, "wb") as fh:
                    fh.write(raw)
                bgr = cv2.imread(tmp)
                if bgr is not None and ink_ratio(bgr) > 0.001:
                    cv2.imwrite(str(out_path), bgr)
                    log["result"] = "ok:extract_image_bytes_%d" % xref
                    return bgr, log
        except Exception as exc:  # noqa: BLE001
            log["attempts"].append({"step": "extract_image_%d" % xref, "error": "%s: %s" % (type(exc).__name__, exc)})

    log["result"] = "failed"
    return None, log


def split_panels(bgr: np.ndarray) -> List[Dict]:
    """横向页按中缝空白带切左右面板；判定失败则返回单个 full 面板。

    返回 [{"panel": "left|right|full", "box": [x0,y0,x1,y1], "split": bool}]
    box 为页面像素坐标。
    """
    h, w = bgr.shape[:2]
    full = [{"panel": "full", "box": [0, 0, w, h], "split": False}]
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    ink = (gray < INK_TH).astype(np.uint8)
    if ink.mean() < 0.004 or w <= h * 1.05:
        return full

    col = ink.mean(axis=0)
    lo, hi = int(w * 0.34), int(w * 0.66)
    band = col[lo:hi]
    best_len, best_gx0, best_gx1 = 0, None, None
    run_start = None
    for i, val in enumerate(band):
        if val < 0.012:
            if run_start is None:
                run_start = i
        elif run_start is not None:
            if i - run_start > best_len:
                best_len, best_gx0, best_gx1 = i - run_start, run_start + lo, i + lo
            run_start = None
    if run_start is not None and len(band) - run_start > best_len:
        best_len, best_gx0, best_gx1 = len(band) - run_start, run_start + lo, len(band) + lo

    if best_len < max(10, int(w * 0.008)) or best_gx0 is None:
        return full
    left_ink = ink[:, :best_gx0].mean()
    right_ink = ink[:, best_gx1:].mean()
    if left_ink < 0.01 or right_ink < 0.01:
        return full
    return [
        {"panel": "left", "box": [0, 0, int(best_gx0), h], "split": True},
        {"panel": "right", "box": [int(best_gx1), 0, w, h], "split": True},
    ]


def tight_bbox(bgr: np.ndarray, pad: int = 12) -> List[int]:
    """面板内有效内容外接框（用于裁切与证据区域标注）。"""
    h, w = bgr.shape[:2]
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    ink = (gray < INK_TH)
    if not ink.any():
        return [0, 0, w, h]
    ys, xs = np.where(ink)
    x0, x1 = max(0, int(xs.min()) - pad), min(w, int(xs.max()) + pad)
    y0, y1 = max(0, int(ys.min()) - pad), min(h, int(ys.max()) + pad)
    return [x0, y0, x1, y1]


def crop(bgr: np.ndarray, box: List[int]) -> np.ndarray:
    x0, y0, x1, y1 = box
    return bgr[max(0, y0):max(0, y1), max(0, x0):max(0, x1)]
