"""P1-A 配置：路径、DPI、常量。

定位：只描述「证据在哪里、产出去哪里」，不含任何产品结论。
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PRIVATE = ROOT / "_private" / "catalog"
PDF_PATH = PRIVATE / "金海源产品宣传册.pdf"

STAGING = ROOT / "data" / "catalog-staging"
MANIFEST = STAGING / "manifest"
PAGE_STATE = MANIFEST / "pages"
RENDERS = STAGING / "page-renders"
PREVIEW = RENDERS / "preview"
HI = RENDERS / "hi"
PANELS = RENDERS / "panels"
OCR_DIR = STAGING / "ocr"
IMAGES = STAGING / "images"
IMG_RAW = IMAGES / "raw"
TABLES = STAGING / "tables"
TABLE_RAW = TABLES / "crops"
TABLE_OCR = TABLES / "ocr"
REPORTS = STAGING / "reports"
DOCS = ROOT / "docs" / "catalog-rebuild"

DPI_PREVIEW = 150
DPI_HI = 300

# A4 业务决策：p42–57 标记为 blank_in_source_pdf（不得推断原册为空白）
BLANK_IN_SOURCE_PDF = set(range(42, 58))
# A4：p41 单独进入色彩空间异常抢救流程
RESCUE_PAGE = 41
# OCR 引擎输入上限（长边像素）—— 控制 CPU 耗时，避免超长边导致检测阶段过度缩放
OCR_MAX_SIDE = 1800
# 表格单元格级 OCR 的规模上限；超过则只做整表 OCR 并标 manual_review
TABLE_CELL_OCR_LIMIT = 180

ALL_DIRS = [PRIVATE, STAGING, MANIFEST, PAGE_STATE, RENDERS, PREVIEW, HI,
            PANELS, OCR_DIR, IMAGES, IMG_RAW, TABLES, TABLE_RAW, TABLE_OCR, REPORTS]


def ensure_dirs() -> None:
    for d in ALL_DIRS:
        d.mkdir(parents=True, exist_ok=True)


def page_file(prefix: str, n: int, ext: str) -> Path:
    return prefix / f"pdf-page-{n:03d}.{ext}"
