"""可替换 OCR 引擎接口（业务代码不依赖具体实现）。

优先级：paddleocr（目标引擎）→ rapidocr_onnxruntime（Python 3.14 降级方案）。
两者都返回统一的 OcrItem 列表：text / score / box(x0,y0,x1,y1)。
"""
from dataclasses import dataclass
from typing import Any, List, Tuple


@dataclass
class OcrItem:
    text: str
    score: float
    box: Tuple[int, int, int, int]


class OcrEngine:
    name = "abstract"
    version = "0"

    def run(self, image: Any) -> List[OcrItem]:  # image: path str | Path | ndarray
        raise NotImplementedError

    def info(self) -> dict:
        return {"engine": self.name, "version": self.version}


def _norm(box) -> Tuple[int, int, int, int]:
    xs = [float(p[0]) for p in box]
    ys = [float(p[1]) for p in box]
    return (int(min(xs)), int(min(ys)), int(max(xs)), int(max(ys)))


class RapidOcrEngine(OcrEngine):
    def __init__(self) -> None:
        from rapidocr_onnxruntime import RapidOCR
        import onnxruntime
        import rapidocr_onnxruntime as rr

        kwargs = {}
        for key, val in (("det_limit_side_len", 1536), ("det_limit_type", "max")):
            kwargs[key] = val
        try:
            self._engine = RapidOCR(**kwargs)
        except Exception:
            self._engine = RapidOCR()
        self.name = "rapidocr_onnxruntime"
        self.version = "%s / onnxruntime %s" % (
            getattr(rr, "__version__", "unknown"), onnxruntime.__version__)

    def run(self, image: Any) -> List[OcrItem]:
        res, _elapse = self._engine(image)
        out: List[OcrItem] = []
        for item in (res or []):
            try:
                box, text, score = item[0], item[1], item[2]
            except Exception:
                continue
            if not str(text).strip():
                continue
            out.append(OcrItem(text=str(text).strip(), score=float(score), box=_norm(box)))
        return out


class PaddleOcrEngine(OcrEngine):
    def __init__(self) -> None:
        from paddleocr import PaddleOCR
        import paddleocr as po

        self._engine = PaddleOCR(lang="ch", use_angle_cls=True, show_log=False)
        self.name = "paddleocr"
        self.version = getattr(po, "__version__", "unknown")

    def run(self, image: Any) -> List[OcrItem]:
        res = self._engine.ocr(str(image) if not isinstance(image, str) else image, cls=True)
        out: List[OcrItem] = []
        for page in (res or []):
            for row in (page or []):
                box, (text, score) = row[0], row[1]
                if not str(text).strip():
                    continue
                out.append(OcrItem(text=str(text).strip(), score=float(score), box=_norm(box)))
        return out


def get_engine() -> OcrEngine:
    """按优先级取第一个可用引擎；都不可用时抛错（不静默降级为无 OCR）。"""
    errors = []
    for cls in (PaddleOcrEngine, RapidOcrEngine):
        try:
            return cls()
        except Exception as exc:  # noqa: BLE001
            errors.append("%s: %s: %s" % (cls.__name__, type(exc).__name__, exc))
    raise RuntimeError("no OCR engine available -> " + " | ".join(errors))
