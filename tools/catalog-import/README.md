# tools/catalog-import · P1-A PDF 数字化与证据提取

> 只做**证据提取**：页码 ↔ 区域 ↔ OCR 原文 / 图像裁切 / 表格结构 / 型号候选。
> **不产出产品结论、不写 `data/products/*.csv`、不写 `src/**`。**

## 用法（仓库根目录）

```
python tools/catalog-import/run_p1a.py --pages 1,41        # 试跑指定页
python tools/catalog-import/run_p1a.py                     # 全量 60 页（已跑页自动跳过）
python tools/catalog-import/run_p1a.py --pages 5 --force   # 强制重跑某页
python tools/catalog-import/run_p1a.py --merge-only        # 只合并已有逐页结果 + 出报告
```

依赖：`pip install -r tools/catalog-import/requirements.txt`（版本锁定见 `manifest/pdf-manifest.json → env`）。

## 模块

| 文件 | 职责 |
| --- | --- |
| `p1a/config.py` | 路径、DPI、空白页与抢救页常量 |
| `p1a/ocr_engine.py` | `OcrEngine` 抽象 + PaddleOCR / RapidOCR 适配器（业务不依赖具体实现） |
| `p1a/imaging.py` | 渲染、ink 比、空白判定、双栏切分、p41 色彩空间抢救（含 `xref_stream_raw` 绕行） |
| `p1a/extract.py` | OCR 坐标换算、标准/型号候选正则、表格网格、单元格归位、图像区域与资产类型 |
| `p1a/report.py` | manifest 合并、清单 CSV、质量报告、`02-pdf-evidence-index.md` 生成 |
| `run_p1a.py` | 编排：A1→A8，逐页缓存（`manifest/pages/pdf-page-XXX.json`） |

## 输出（`data/catalog-staging/`）

- `manifest/pdf-manifest.json` `page-classification.json` `logical-pages.json` `extraction-errors.json`
- `page-renders/preview/pdf-page-XXX.jpg`（150 DPI）· `page-renders/hi/`（300 DPI）· `page-renders/panels/`（双栏裁切）
- `ocr/pdf-page-XXX-<L|R|F>.json`（原文 + bbox + score + 引擎版本）
- `images/raw/<asset_id>.png`（原始裁切，全部 `pending_review`）
- `tables/crops/` `tables/ocr/` `tables/<table_id>.csv`
- `reports/pdf-extraction-report.md` `blank-pages-report.md` `image-inventory.csv` `table-inventory.csv`

## 关键纪律

1. 60 页逐页有记录，禁止静默丢页；异常写入 `extraction-errors.json`
2. 每条结果带 `evidence_id` + 页码 + bbox，可回溯
3. OCR 原文与归一化分离：staging 只存原文，归一化在 P1-B 的 `03`
4. OCR 置信度 ≠ 人工核验；所有资产 `verification_status=pending_review`
5. p42–57 记 `blank_in_source_pdf`（不得推断原册为空白）；p41 走抢救分支并留痕
