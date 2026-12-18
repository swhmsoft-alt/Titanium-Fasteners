# 02 · PDF 证据索引（P1-A 生成草稿）

> **状态**：`verification_status=extracted` —— OCR 置信度 ≠ 人工核验通过；**本文件不产出任何产品结论**，仅为「页码 ↔ 区域 ↔ 提取产物」的证据台账。
> 生成时间 2026-12-17T03:51:14+00:00 ｜ 源文件 `_private/catalog/金海源产品宣传册.pdf` ｜ SHA-256 `d26c197f240a6715ec75b4208f670959a32f8942848da0aaa9abf8b7ab7a985d`
> OCR 引擎 {'engine': 'rapidocr_onnxruntime', 'version': 'unknown / onnxruntime 1.32.0'} ｜ OCR 文本块坐标单位为 300 DPI 页渲染像素
> evidence_id 规则：`P<物理页>-<L|R|F>`；图像资产 `A-…`；表格 `T-…`。字段语义见同目录 `README.md`；OCR 原文见 `data/catalog-staging/ocr/<evidence_id>.json`。
> p42–57 为 `blank_in_source_pdf`（业务决策 D5：不得推断原册为空白）。

## 1. 页级索引（60 页 / 逻辑页全量）

| evidence_id | pdf_page | printed | panel | page_class | ocr_blocks | mean_score | tables | images | std_cands | models | extraction_status | ocr_file |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P001-F | 1 | none | full | cover | 24 | 0.820 | 0 | 1 | 0 | 0 | extracted | data/catalog-staging/ocr/pdf-page-001-full.json |
| P002-F | 2 | none | full | technical_table | 7 | 0.780 | 1 | 1 | 0 | 0 | manual_review | data/catalog-staging/ocr/pdf-page-002-full.json |
| P003-L | 3 | 33 | left | standard_product | 108 | 0.848 | 0 | 0 | 21 | 0 | extracted | data/catalog-staging/ocr/pdf-page-003-left.json |
| P003-R | 3 | 54 | right | standard_product | 96 | 0.856 | 0 | 0 | 28 | 0 | extracted | data/catalog-staging/ocr/pdf-page-003-right.json |
| P004-L | 4 | 87 | left | standard_product | 74 | 0.865 | 0 | 0 | 12 | 0 | extracted | data/catalog-staging/ocr/pdf-page-004-left.json |
| P004-R | 4 | 110 | right | standard_product | 67 | 0.807 | 0 | 0 | 7 | 0 | extracted | data/catalog-staging/ocr/pdf-page-004-right.json |
| P005-F | 5 | 05 | full | technical_table | 15 | 0.861 | 2 | 2 | 0 | 0 | manual_review | data/catalog-staging/ocr/pdf-page-005-full.json |
| P006-F | 6 | 07 | full | technical_table | 18 | 0.876 | 2 | 2 | 0 | 0 | manual_review | data/catalog-staging/ocr/pdf-page-006-full.json |
| P007-F | 7 | 60 | full | certification | 68 | 0.840 | 1 | 1 | 0 | 0 | manual_review | data/catalog-staging/ocr/pdf-page-007-full.json |
| P008-F | 8 | 11 | full | technical_table | 24 | 0.890 | 3 | 3 | 0 | 0 | manual_review | data/catalog-staging/ocr/pdf-page-008-full.json |
| P009-L | 9 | 12 | left | material_properties | 116 | 0.763 | 1 | 1 | 2 | 0 | manual_review | data/catalog-staging/ocr/pdf-page-009-left.json |
| P009-R | 9 | 13 | right | material_properties | 217 | 0.796 | 1 | 1 | 2 | 0 | manual_review | data/catalog-staging/ocr/pdf-page-009-right.json |
| P010-L | 10 | 14 | left | material_properties | 33 | 0.887 | 0 | 0 | 0 | 0 | extracted | data/catalog-staging/ocr/pdf-page-010-left.json |
| P010-R | 10 | 15 | right | material_properties | 27 | 0.898 | 0 | 0 | 1 | 2 | extracted | data/catalog-staging/ocr/pdf-page-010-right.json |
| P011-L | 11 | 16 | left | technical_table | 84 | 0.827 | 2 | 0 | 0 | 0 | manual_review | data/catalog-staging/ocr/pdf-page-011-left.json |
| P011-R | 11 | 17 | right | technical_table | 23 | 0.898 | 4 | 3 | 0 | 0 | manual_review | data/catalog-staging/ocr/pdf-page-011-right.json |
| P012-L | 12 | 18 | left | standard_product | 422 | 0.716 | 0 | 3 | 1 | 14 | extracted | data/catalog-staging/ocr/pdf-page-012-left.json |
| P012-R | 12 | 19 | right | standard_product | 347 | 0.728 | 0 | 3 | 1 | 14 | extracted | data/catalog-staging/ocr/pdf-page-012-right.json |
| P013-L | 13 | 20 | left | standard_product | 355 | 0.736 | 0 | 2 | 1 | 9 | extracted | data/catalog-staging/ocr/pdf-page-013-left.json |
| P013-R | 13 | 21 | right | standard_product | 193 | 0.705 | 0 | 3 | 1 | 7 | extracted | data/catalog-staging/ocr/pdf-page-013-right.json |
| P014-L | 14 | 22 | left | standard_product | 197 | 0.709 | 0 | 2 | 1 | 8 | extracted | data/catalog-staging/ocr/pdf-page-014-left.json |
| P014-R | 14 | 23 | right | standard_product | 171 | 0.722 | 0 | 2 | 0 | 10 | extracted | data/catalog-staging/ocr/pdf-page-014-right.json |
| P015-L | 15 | 10 | left | technical_table | 161 | 0.743 | 0 | 2 | 0 | 8 | extracted | data/catalog-staging/ocr/pdf-page-015-left.json |
| P015-R | 15 | 25 | right | technical_table | 168 | 0.739 | 0 | 3 | 0 | 10 | extracted | data/catalog-staging/ocr/pdf-page-015-right.json |
| P016-L | 16 | 26 | left | technical_table | 130 | 0.715 | 0 | 2 | 0 | 10 | extracted | data/catalog-staging/ocr/pdf-page-016-left.json |
| P016-R | 16 | 27 | right | technical_table | 148 | 0.704 | 0 | 3 | 0 | 10 | extracted | data/catalog-staging/ocr/pdf-page-016-right.json |
| P017-L | 17 | 25 | left | standard_product | 80 | 0.729 | 0 | 2 | 1 | 10 | extracted | data/catalog-staging/ocr/pdf-page-017-left.json |
| P017-R | 17 | 29 | right | standard_product | 177 | 0.703 | 0 | 2 | 1 | 11 | extracted | data/catalog-staging/ocr/pdf-page-017-right.json |
| P018-L | 18 | 30 | left | standard_product | 116 | 0.723 | 0 | 3 | 1 | 8 | extracted | data/catalog-staging/ocr/pdf-page-018-left.json |
| P018-R | 18 | 16 | right | standard_product | 117 | 0.715 | 0 | 3 | 1 | 13 | extracted | data/catalog-staging/ocr/pdf-page-018-right.json |
| P019-L | 19 | 32 | left | standard_product | 120 | 0.709 | 0 | 2 | 1 | 9 | extracted | data/catalog-staging/ocr/pdf-page-019-left.json |
| P019-R | 19 | 33 | right | standard_product | 92 | 0.699 | 0 | 2 | 1 | 7 | extracted | data/catalog-staging/ocr/pdf-page-019-right.json |
| P020-L | 20 | 34 | left | technical_table | 105 | 0.728 | 0 | 2 | 0 | 11 | extracted | data/catalog-staging/ocr/pdf-page-020-left.json |
| P020-R | 20 | 35 | right | technical_table | 130 | 0.733 | 0 | 2 | 0 | 13 | extracted | data/catalog-staging/ocr/pdf-page-020-right.json |
| P021-L | 21 | 10 | left | standard_product | 156 | 0.719 | 0 | 1 | 1 | 17 | extracted | data/catalog-staging/ocr/pdf-page-021-left.json |
| P021-R | 21 | 37 | right | standard_product | 154 | 0.717 | 0 | 2 | 1 | 17 | extracted | data/catalog-staging/ocr/pdf-page-021-right.json |
| P022-L | 22 | 12 | left | standard_product | 68 | 0.698 | 0 | 1 | 1 | 20 | extracted | data/catalog-staging/ocr/pdf-page-022-left.json |
| P022-R | 22 | 39 | right | standard_product | 204 | 0.718 | 0 | 1 | 1 | 26 | extracted | data/catalog-staging/ocr/pdf-page-022-right.json |
| P023-L | 23 | 40 | left | standard_product | 327 | 0.736 | 0 | 1 | 1 | 28 | extracted | data/catalog-staging/ocr/pdf-page-023-left.json |
| P023-R | 23 | 41 | right | standard_product | 169 | 0.763 | 0 | 2 | 1 | 11 | extracted | data/catalog-staging/ocr/pdf-page-023-right.json |
| P024-L | 24 | 42 | left | standard_product | 124 | 0.719 | 0 | 1 | 1 | 7 | extracted | data/catalog-staging/ocr/pdf-page-024-left.json |
| P024-R | 24 | 43 | right | standard_product | 134 | 0.678 | 0 | 2 | 1 | 12 | extracted | data/catalog-staging/ocr/pdf-page-024-right.json |
| P025-L | 25 | 44 | left | technical_table | 205 | 0.703 | 0 | 2 | 0 | 0 | extracted | data/catalog-staging/ocr/pdf-page-025-left.json |
| P025-R | 25 | 45 | right | technical_table | 142 | 0.704 | 0 | 1 | 0 | 0 | extracted | data/catalog-staging/ocr/pdf-page-025-right.json |
| P026-L | 26 | 46 | left | standard_product | 233 | 0.710 | 0 | 1 | 0 | 0 | extracted | data/catalog-staging/ocr/pdf-page-026-left.json |
| P026-R | 26 | 47 | right | standard_product | 171 | 0.716 | 0 | 1 | 1 | 0 | extracted | data/catalog-staging/ocr/pdf-page-026-right.json |
| P027-L | 27 | 48 | left | standard_product | 115 | 0.725 | 0 | 1 | 1 | 0 | extracted | data/catalog-staging/ocr/pdf-page-027-left.json |
| P027-R | 27 | 49 | right | standard_product | 168 | 0.666 | 0 | 2 | 0 | 4 | extracted | data/catalog-staging/ocr/pdf-page-027-right.json |
| P028-L | 28 | 50 | left | standard_product | 239 | 0.709 | 0 | 3 | 1 | 11 | extracted | data/catalog-staging/ocr/pdf-page-028-left.json |
| P028-R | 28 | 51 | right | standard_product | 263 | 0.716 | 0 | 1 | 0 | 10 | extracted | data/catalog-staging/ocr/pdf-page-028-right.json |
| P029-L | 29 | 52 | left | standard_product | 273 | 0.715 | 0 | 2 | 1 | 14 | extracted | data/catalog-staging/ocr/pdf-page-029-left.json |
| P029-R | 29 | 53 | right | standard_product | 227 | 0.721 | 0 | 1 | 0 | 12 | extracted | data/catalog-staging/ocr/pdf-page-029-right.json |
| P030-L | 30 | 54 | left | standard_product | 354 | 0.718 | 0 | 2 | 1 | 13 | extracted | data/catalog-staging/ocr/pdf-page-030-left.json |
| P030-R | 30 | 55 | right | standard_product | 232 | 0.718 | 0 | 1 | 0 | 12 | extracted | data/catalog-staging/ocr/pdf-page-030-right.json |
| P031-L | 31 | 56 | left | standard_product | 203 | 0.704 | 0 | 3 | 1 | 8 | extracted | data/catalog-staging/ocr/pdf-page-031-left.json |
| P031-R | 31 | 57 | right | standard_product | 255 | 0.720 | 0 | 2 | 1 | 14 | extracted | data/catalog-staging/ocr/pdf-page-031-right.json |
| P032-L | 32 | 58 | left | standard_product | 140 | 0.721 | 0 | 2 | 1 | 8 | manual_review | data/catalog-staging/ocr/pdf-page-032-left.json |
| P032-R | 32 | 59 | right | standard_product | 182 | 0.646 | 1 | 1 | 1 | 0 | manual_review | data/catalog-staging/ocr/pdf-page-032-right.json |
| P033-L | 33 | 38 | left | standard_product | 202 | 0.717 | 0 | 1 | 1 | 13 | extracted | data/catalog-staging/ocr/pdf-page-033-left.json |
| P033-R | 33 | 61 | right | standard_product | 251 | 0.713 | 0 | 2 | 2 | 14 | extracted | data/catalog-staging/ocr/pdf-page-033-right.json |
| P034-L | 34 | 62 | left | standard_product | 207 | 0.703 | 0 | 2 | 1 | 17 | extracted | data/catalog-staging/ocr/pdf-page-034-left.json |
| P034-R | 34 | 63 | right | standard_product | 220 | 0.711 | 0 | 3 | 2 | 14 | extracted | data/catalog-staging/ocr/pdf-page-034-right.json |
| P035-L | 35 | 64 | left | standard_product | 214 | 0.705 | 0 | 1 | 1 | 12 | extracted | data/catalog-staging/ocr/pdf-page-035-left.json |
| P035-R | 35 | 65 | right | standard_product | 183 | 0.729 | 0 | 2 | 1 | 17 | extracted | data/catalog-staging/ocr/pdf-page-035-right.json |
| P036-L | 36 | 66 | left | standard_product | 61 | 0.716 | 0 | 1 | 1 | 23 | extracted | data/catalog-staging/ocr/pdf-page-036-left.json |
| P036-R | 36 | 67 | right | standard_product | 185 | 0.678 | 0 | 2 | 1 | 22 | extracted | data/catalog-staging/ocr/pdf-page-036-right.json |
| P037-L | 37 | 10 | left | standard_product | 184 | 0.680 | 0 | 1 | 1 | 20 | extracted | data/catalog-staging/ocr/pdf-page-037-left.json |
| P037-R | 37 | 69 | right | standard_product | 268 | 0.722 | 0 | 1 | 1 | 31 | extracted | data/catalog-staging/ocr/pdf-page-037-right.json |
| P038-L | 38 | 70 | left | standard_product | 130 | 0.712 | 0 | 1 | 1 | 8 | extracted | data/catalog-staging/ocr/pdf-page-038-left.json |
| P038-R | 38 | 71 | right | standard_product | 329 | 0.709 | 0 | 1 | 1 | 24 | extracted | data/catalog-staging/ocr/pdf-page-038-right.json |
| P039-L | 39 | 72 | left | standard_product | 286 | 0.707 | 0 | 3 | 1 | 21 | extracted | data/catalog-staging/ocr/pdf-page-039-left.json |
| P039-R | 39 | 73 | right | standard_product | 135 | 0.710 | 0 | 2 | 1 | 7 | extracted | data/catalog-staging/ocr/pdf-page-039-right.json |
| P040-L | 40 | 74 | left | standard_product | 211 | 0.724 | 0 | 1 | 1 | 6 | extracted | data/catalog-staging/ocr/pdf-page-040-left.json |
| P040-R | 40 | 75 | right | standard_product | 286 | 0.705 | 0 | 2 | 1 | 32 | extracted | data/catalog-staging/ocr/pdf-page-040-right.json |
| P041-F | 41 | 90 | full | standard_product | 199 | 0.702 | 0 | 1 | 2 | 0 | extracted | data/catalog-staging/ocr/pdf-page-041-full.json |
| P042-F | 42 | none | full | blank | 0 | 0.000 | 0 | 0 | 0 | 0 | blank_in_source_pdf | - |
| P043-F | 43 | none | full | blank | 0 | 0.000 | 0 | 0 | 0 | 0 | blank_in_source_pdf | - |
| P044-F | 44 | none | full | blank | 0 | 0.000 | 0 | 0 | 0 | 0 | blank_in_source_pdf | - |
| P045-F | 45 | none | full | blank | 0 | 0.000 | 0 | 0 | 0 | 0 | blank_in_source_pdf | - |
| P046-F | 46 | none | full | blank | 0 | 0.000 | 0 | 0 | 0 | 0 | blank_in_source_pdf | - |
| P047-F | 47 | none | full | blank | 0 | 0.000 | 0 | 0 | 0 | 0 | blank_in_source_pdf | - |
| P048-F | 48 | none | full | blank | 0 | 0.000 | 0 | 0 | 0 | 0 | blank_in_source_pdf | - |
| P049-F | 49 | none | full | blank | 0 | 0.000 | 0 | 0 | 0 | 0 | blank_in_source_pdf | - |
| P050-F | 50 | none | full | blank | 0 | 0.000 | 0 | 0 | 0 | 0 | blank_in_source_pdf | - |
| P051-F | 51 | none | full | blank | 0 | 0.000 | 0 | 0 | 0 | 0 | blank_in_source_pdf | - |
| P052-F | 52 | none | full | blank | 0 | 0.000 | 0 | 0 | 0 | 0 | blank_in_source_pdf | - |
| P053-F | 53 | none | full | blank | 0 | 0.000 | 0 | 0 | 0 | 0 | blank_in_source_pdf | - |
| P054-F | 54 | none | full | blank | 0 | 0.000 | 0 | 0 | 0 | 0 | blank_in_source_pdf | - |
| P055-F | 55 | none | full | blank | 0 | 0.000 | 0 | 0 | 0 | 0 | blank_in_source_pdf | - |
| P056-F | 56 | none | full | blank | 0 | 0.000 | 0 | 0 | 0 | 0 | blank_in_source_pdf | - |
| P057-F | 57 | none | full | blank | 0 | 0.000 | 0 | 0 | 0 | 0 | blank_in_source_pdf | - |
| P058-L | 58 | 110 | left | standard_product | 62 | 0.804 | 1 | 2 | 4 | 2 | manual_review | data/catalog-staging/ocr/pdf-page-058-left.json |
| P058-R | 58 | 111 | right | standard_product | 115 | 0.664 | 1 | 1 | 3 | 2 | manual_review | data/catalog-staging/ocr/pdf-page-058-right.json |
| P059-L | 59 | 112 | left | material_properties | 39 | 0.868 | 0 | 1 | 0 | 0 | extracted | data/catalog-staging/ocr/pdf-page-059-left.json |
| P059-R | 59 | 113 | right | material_properties | 39 | 0.898 | 0 | 0 | 0 | 0 | extracted | data/catalog-staging/ocr/pdf-page-059-right.json |
| P060-F | 60 | 115 | full | technical_table | 22 | 0.837 | 1 | 2 | 0 | 0 | manual_review | data/catalog-staging/ocr/pdf-page-060-full.json |

## 2. 表格证据（原始裁切 + 结构 + 单元格 OCR）

| table_id | page | panel | bbox(px) | rows | cols | cells | status | crop | csv |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| T-P002-F-01 | 2 | full | [2122, 2067, 4256, 3074] | 8 | 26 | 0 | manual_review(cells=208>limit=180) | `data/catalog-staging/tables/crops/T-P002-F-01.png` | - |
| T-P005-F-01 | 5 | full | [0, 423, 2546, 1544] | 1 | 17 | 17 | manual_review(empty_cells=100%) | `data/catalog-staging/tables/crops/T-P005-F-01.png` | `data/catalog-staging/tables/T-P005-F-01.csv` |
| T-P005-F-02 | 5 | full | [3189, 727, 4256, 1545] | 1 | 10 | 10 | manual_review(empty_cells=100%) | `data/catalog-staging/tables/crops/T-P005-F-02.png` | `data/catalog-staging/tables/T-P005-F-02.csv` |
| T-P006-F-01 | 6 | full | [2739, 402, 4256, 1545] | 8 | 20 | 160 | manual_review(empty_cells=98%) | `data/catalog-staging/tables/crops/T-P006-F-01.png` | `data/catalog-staging/tables/T-P006-F-01.csv` |
| T-P006-F-02 | 6 | full | [11, 915, 1178, 1516] | 1 | 25 | 25 | manual_review(empty_cells=100%) | `data/catalog-staging/tables/crops/T-P006-F-02.png` | `data/catalog-staging/tables/T-P006-F-02.csv` |
| T-P007-F-01 | 7 | full | [0, 407, 4177, 2029] | 2 | 23 | 46 | manual_review(empty_cells=76%) | `data/catalog-staging/tables/crops/T-P007-F-01.png` | `data/catalog-staging/tables/T-P007-F-01.csv` |
| T-P008-F-01 | 8 | full | [1072, 423, 2531, 915] | 1 | 1 | 1 | manual_review(empty_cells=100%) | `data/catalog-staging/tables/crops/T-P008-F-01.png` | `data/catalog-staging/tables/T-P008-F-01.csv` |
| T-P008-F-02 | 8 | full | [0, 425, 1071, 915] | 10 | 6 | 60 | manual_review(empty_cells=100%) | `data/catalog-staging/tables/crops/T-P008-F-02.png` | `data/catalog-staging/tables/T-P008-F-02.csv` |
| T-P008-F-03 | 8 | full | [3204, 448, 4256, 1545] | 9 | 8 | 72 | manual_review(empty_cells=100%) | `data/catalog-staging/tables/crops/T-P008-F-03.png` | `data/catalog-staging/tables/T-P008-F-03.csv` |
| T-P009-L-01 | 9 | left | [158, 1382, 1399, 2426] | 25 | 6 | 150 | structured | `data/catalog-staging/tables/crops/T-P009-L-01.png` | `data/catalog-staging/tables/T-P009-L-01.csv` |
| T-P009-R-01 | 9 | right | [2363, 1382, 4141, 2424] | 22 | 20 | 440 | manual_review(empty_cells=48%) | `data/catalog-staging/tables/crops/T-P009-R-01.png` | `data/catalog-staging/tables/T-P009-R-01.csv` |
| T-P011-L-01 | 11 | left | [681, 2080, 1894, 2886] | 17 | 13 | 221 | manual_review(empty_cells=98%) | `data/catalog-staging/tables/crops/T-P011-L-01.png` | `data/catalog-staging/tables/T-P011-L-01.csv` |
| T-P011-L-02 | 11 | left | [239, 2451, 688, 2886] | 2 | 5 | 10 | manual_review(empty_cells=100%) | `data/catalog-staging/tables/crops/T-P011-L-02.png` | `data/catalog-staging/tables/T-P011-L-02.csv` |
| T-P011-R-01 | 11 | right | [2406, 755, 4057, 1166] | 3 | 22 | 66 | manual_review(empty_cells=98%) | `data/catalog-staging/tables/crops/T-P011-R-01.png` | `data/catalog-staging/tables/T-P011-R-01.csv` |
| T-P011-R-02 | 11 | right | [2406, 1660, 2944, 1930] | 1 | 9 | 9 | manual_review(empty_cells=100%) | `data/catalog-staging/tables/crops/T-P011-R-02.png` | `data/catalog-staging/tables/T-P011-R-02.csv` |
| T-P011-R-03 | 11 | right | [2406, 2072, 2894, 2409] | 3 | 4 | 12 | manual_review(empty_cells=100%) | `data/catalog-staging/tables/crops/T-P011-R-03.png` | `data/catalog-staging/tables/T-P011-R-03.csv` |
| T-P011-R-04 | 11 | right | [2406, 2526, 3109, 2887] | 1 | 13 | 13 | manual_review(empty_cells=92%) | `data/catalog-staging/tables/crops/T-P011-R-04.png` | `data/catalog-staging/tables/T-P011-R-04.csv` |
| T-P032-R-01 | 32 | right | [2451, 1378, 4055, 2842] | 42 | 8 | 336 | manual_review(empty_cells=47%) | `data/catalog-staging/tables/crops/T-P032-R-01.png` | `data/catalog-staging/tables/T-P032-R-01.csv` |
| T-P058-L-01 | 58 | left | [158, 2139, 1898, 2806] | 10 | 6 | 60 | structured | `data/catalog-staging/tables/crops/T-P058-L-01.png` | `data/catalog-staging/tables/T-P058-L-01.csv` |
| T-P058-R-01 | 58 | right | [2367, 2139, 4102, 2887] | 8 | 18 | 144 | manual_review(empty_cells=36%) | `data/catalog-staging/tables/crops/T-P058-R-01.png` | `data/catalog-staging/tables/T-P058-R-01.csv` |
| T-P060-F-01 | 60 | full | [0, 510, 1072, 1545] | 10 | 9 | 90 | manual_review(empty_cells=100%) | `data/catalog-staging/tables/crops/T-P060-F-01.png` | `data/catalog-staging/tables/T-P060-F-01.csv` |

## 3. 图像资产（全部 pending_review）

| asset_id | page | panel | bbox(px) | type | conf | size | hash | file |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A-P001-F-01 | 1 | full | [120, 312, 3988, 1886] | product_photo | 0.55 | 3868x1574 | 3f7f231ea9ba | `data/catalog-staging/images/raw/A-P001-F-01.png` |
| A-P002-F-01 | 2 | full | [2128, 0, 4256, 2064] | product_photo | 0.55 | 2128x2064 | 46706c34b7be | `data/catalog-staging/images/raw/A-P002-F-01.png` |
| A-P005-F-01 | 5 | full | [2549, 429, 4256, 1537] | product_photo | 0.55 | 1707x1108 | 20e12b46ec68 | `data/catalog-staging/images/raw/A-P005-F-01.png` |
| A-P005-F-02 | 5 | full | [230, 1964, 1834, 2468] | product_photo | 0.55 | 1604x504 | c9528903a0f8 | `data/catalog-staging/images/raw/A-P005-F-02.png` |
| A-P006-F-01 | 6 | full | [0, 429, 2736, 1537] | product_photo | 0.55 | 2736x1108 | 345bdd0e1a5a | `data/catalog-staging/images/raw/A-P006-F-01.png` |
| A-P006-F-02 | 6 | full | [0, 1921, 2060, 2531] | product_photo | 0.55 | 2060x610 | 008137d1c048 | `data/catalog-staging/images/raw/A-P006-F-02.png` |
| A-P007-F-01 | 7 | full | [386, 2372, 1554, 2748] | product_photo | 0.55 | 1168x376 | 9f4acc2d56d0 | `data/catalog-staging/images/raw/A-P007-F-01.png` |
| A-P008-F-01 | 8 | full | [0, 473, 3198, 1537] | product_photo | 0.55 | 3198x1064 | 7c58e547af11 | `data/catalog-staging/images/raw/A-P008-F-01.png` |
| A-P008-F-02 | 8 | full | [235, 1880, 813, 2714] | product_photo | 0.55 | 578x834 | b12e4594a40e | `data/catalog-staging/images/raw/A-P008-F-02.png` |
| A-P008-F-03 | 8 | full | [899, 1887, 1924, 2640] | product_photo | 0.55 | 1025x753 | acf9f681f14f | `data/catalog-staging/images/raw/A-P008-F-03.png` |
| A-P009-L-01 | 9 | left | [282, 665, 1138, 1228] | product_photo | 0.55 | 856x563 | 65093082e648 | `data/catalog-staging/images/raw/A-P009-L-01.png` |
| A-P009-R-01 | 9 | right | [2430, 668, 3501, 1232] | product_photo | 0.55 | 1071x564 | 97adeff6e04e | `data/catalog-staging/images/raw/A-P009-R-01.png` |
| A-P011-R-01 | 11 | right | [2406, 536, 4052, 752] | product_photo | 0.55 | 1646x216 | 0ceb07baef18 | `data/catalog-staging/images/raw/A-P011-R-01.png` |
| A-P011-R-02 | 11 | right | [2406, 1537, 3103, 1923] | product_photo | 0.55 | 697x386 | a7af2534b840 | `data/catalog-staging/images/raw/A-P011-R-02.png` |
| A-P011-R-03 | 11 | right | [2406, 2016, 3103, 2523] | product_photo | 0.55 | 697x507 | bc637822c99e | `data/catalog-staging/images/raw/A-P011-R-03.png` |
| A-P012-L-01 | 12 | left | [255, 722, 836, 1120] | technical_drawing | 0.60 | 581x398 | b1a19fef2914 | `data/catalog-staging/images/raw/A-P012-L-01.png` |
| A-P012-L-02 | 12 | left | [1370, 821, 1803, 1151] | product_photo | 0.55 | 433x330 | ddd94a1af828 | `data/catalog-staging/images/raw/A-P012-L-02.png` |
| A-P012-L-03 | 12 | left | [171, 1381, 1846, 2797] | other | 0.40 | 1675x1416 | f90106428578 | `data/catalog-staging/images/raw/A-P012-L-03.png` |
| A-P012-R-01 | 12 | right | [2406, 729, 3033, 1131] | technical_drawing | 0.60 | 627x402 | 7a8851d9f090 | `data/catalog-staging/images/raw/A-P012-R-01.png` |
| A-P012-R-02 | 12 | right | [3611, 856, 3993, 1119] | product_photo | 0.55 | 382x263 | 0a31a1905fe2 | `data/catalog-staging/images/raw/A-P012-R-02.png` |
| A-P012-R-03 | 12 | right | [2406, 1385, 4092, 2542] | technical_drawing | 0.60 | 1686x1157 | 60864511281d | `data/catalog-staging/images/raw/A-P012-R-03.png` |
| A-P013-L-01 | 13 | left | [256, 743, 894, 1180] | technical_drawing | 0.60 | 638x437 | 8653a761704d | `data/catalog-staging/images/raw/A-P013-L-01.png` |
| A-P013-L-02 | 13 | left | [170, 1385, 1843, 2801] | technical_drawing | 0.60 | 1673x1416 | 7e3993c4c4cf | `data/catalog-staging/images/raw/A-P013-L-02.png` |
| A-P013-R-01 | 13 | right | [2375, 695, 3143, 1190] | technical_drawing | 0.60 | 768x495 | 3da03725c351 | `data/catalog-staging/images/raw/A-P013-R-01.png` |
| A-P013-R-02 | 13 | right | [3237, 792, 3549, 1152] | technical_drawing | 0.60 | 312x360 | e4728d13f620 | `data/catalog-staging/images/raw/A-P013-R-02.png` |
| A-P013-R-03 | 13 | right | [2414, 1385, 4088, 2701] | technical_drawing | 0.60 | 1674x1316 | 1bacac4646c9 | `data/catalog-staging/images/raw/A-P013-R-03.png` |
| A-P014-L-01 | 14 | left | [202, 733, 829, 1137] | technical_drawing | 0.60 | 627x404 | da1cd4f44c0b | `data/catalog-staging/images/raw/A-P014-L-01.png` |
| A-P014-L-02 | 14 | left | [167, 1386, 1840, 2539] | technical_drawing | 0.60 | 1673x1153 | c0f5f2776a42 | `data/catalog-staging/images/raw/A-P014-L-02.png` |
| A-P014-R-01 | 14 | right | [3457, 814, 3830, 1096] | product_photo | 0.55 | 373x282 | 9f35e818983b | `data/catalog-staging/images/raw/A-P014-R-01.png` |
| A-P014-R-02 | 14 | right | [2395, 1386, 4089, 2285] | technical_drawing | 0.60 | 1694x899 | 141bc2300cdf | `data/catalog-staging/images/raw/A-P014-R-02.png` |
| A-P015-L-01 | 15 | left | [173, 719, 736, 1050] | technical_drawing | 0.60 | 563x331 | eb9f2b2e0b7f | `data/catalog-staging/images/raw/A-P015-L-01.png` |
| A-P015-L-02 | 15 | left | [163, 1385, 1870, 2406] | technical_drawing | 0.60 | 1707x1021 | 07cdd7dff4c3 | `data/catalog-staging/images/raw/A-P015-L-02.png` |
| A-P015-R-01 | 15 | right | [2388, 720, 2906, 1136] | technical_drawing | 0.60 | 518x416 | f0a604b7635b | `data/catalog-staging/images/raw/A-P015-R-01.png` |
| A-P015-R-02 | 15 | right | [3550, 828, 3947, 1092] | product_photo | 0.55 | 397x264 | 289e14cba348 | `data/catalog-staging/images/raw/A-P015-R-02.png` |
| A-P015-R-03 | 15 | right | [2388, 1385, 4095, 2248] | other | 0.40 | 1707x863 | 472961ea32f8 | `data/catalog-staging/images/raw/A-P015-R-03.png` |
| A-P016-L-01 | 16 | left | [169, 775, 889, 1121] | technical_drawing | 0.60 | 720x346 | dbab16efa9bf | `data/catalog-staging/images/raw/A-P016-L-01.png` |
| A-P016-L-02 | 16 | left | [171, 1385, 1846, 2077] | technical_drawing | 0.60 | 1675x692 | d2c2318cdc33 | `data/catalog-staging/images/raw/A-P016-L-02.png` |
| A-P016-R-01 | 16 | right | [2488, 719, 3117, 1170] | technical_drawing | 0.60 | 629x451 | b53a333a6368 | `data/catalog-staging/images/raw/A-P016-R-01.png` |
| A-P016-R-02 | 16 | right | [3553, 873, 3950, 1142] | product_photo | 0.55 | 397x269 | 0e0563c9fdb4 | `data/catalog-staging/images/raw/A-P016-R-02.png` |
| A-P016-R-03 | 16 | right | [2406, 1386, 4088, 2135] | technical_drawing | 0.60 | 1682x749 | 59ccdbe704ac | `data/catalog-staging/images/raw/A-P016-R-03.png` |
| A-P017-L-01 | 17 | left | [169, 782, 1092, 1075] | technical_drawing | 0.60 | 923x293 | b47463f495d3 | `data/catalog-staging/images/raw/A-P017-L-01.png` |
| A-P017-L-02 | 17 | left | [171, 1387, 1846, 1825] | other | 0.40 | 1675x438 | 67341c4cf267 | `data/catalog-staging/images/raw/A-P017-L-02.png` |
| A-P017-R-01 | 17 | right | [2406, 709, 2987, 1111] | technical_drawing | 0.60 | 581x402 | bb4f70be8ef4 | `data/catalog-staging/images/raw/A-P017-R-01.png` |
| A-P017-R-02 | 17 | right | [2406, 1387, 4088, 2285] | technical_drawing | 0.60 | 1682x898 | a1275d32b215 | `data/catalog-staging/images/raw/A-P017-R-02.png` |
| A-P018-L-01 | 18 | left | [171, 1385, 1846, 1696] | other | 0.40 | 1675x311 | e91b85809c01 | `data/catalog-staging/images/raw/A-P018-L-01.png` |
| A-P018-L-02 | 18 | left | [1115, 1841, 2239, 1995] | technical_drawing | 0.60 | 1124x154 | cde667e8ccb8 | `data/catalog-staging/images/raw/A-P018-L-02.png` |
| A-P018-L-03 | 18 | left | [0, 1856, 776, 2164] | technical_drawing | 0.60 | 776x308 | f01a80fb6c19 | `data/catalog-staging/images/raw/A-P018-L-03.png` |
| A-P018-R-01 | 18 | right | [2385, 753, 2875, 1054] | technical_drawing | 0.60 | 490x301 | c8be27500401 | `data/catalog-staging/images/raw/A-P018-R-01.png` |
| A-P018-R-02 | 18 | right | [2414, 1386, 4088, 1680] | other | 0.40 | 1674x294 | 98ff07b816d1 | `data/catalog-staging/images/raw/A-P018-R-02.png` |
| A-P018-R-03 | 18 | right | [3358, 1840, 4256, 2148] | technical_drawing | 0.60 | 898x308 | 165787b937cc | `data/catalog-staging/images/raw/A-P018-R-03.png` |
| A-P019-L-01 | 19 | left | [178, 720, 798, 1109] | technical_drawing | 0.60 | 620x389 | e8124ac90bc2 | `data/catalog-staging/images/raw/A-P019-L-01.png` |
| A-P019-L-02 | 19 | left | [171, 1386, 1846, 2081] | technical_drawing | 0.60 | 1675x695 | c9682e37f1b8 | `data/catalog-staging/images/raw/A-P019-L-02.png` |
| A-P019-R-01 | 19 | right | [2406, 720, 2906, 1125] | technical_drawing | 0.60 | 500x405 | f72211a0535e | `data/catalog-staging/images/raw/A-P019-R-01.png` |
| A-P019-R-02 | 19 | right | [2406, 1387, 4088, 2083] | technical_drawing | 0.60 | 1682x696 | ce52442e6550 | `data/catalog-staging/images/raw/A-P019-R-02.png` |
| A-P020-L-01 | 20 | left | [382, 751, 1149, 1063] | technical_drawing | 0.60 | 767x312 | 4ab4749e9a39 | `data/catalog-staging/images/raw/A-P020-L-01.png` |
| A-P020-L-02 | 20 | left | [171, 1386, 1846, 1874] | technical_drawing | 0.60 | 1675x488 | 49476877446d | `data/catalog-staging/images/raw/A-P020-L-02.png` |
| A-P020-R-01 | 20 | right | [2485, 753, 3217, 1097] | technical_drawing | 0.60 | 732x344 | 231f299ea278 | `data/catalog-staging/images/raw/A-P020-R-01.png` |
| A-P020-R-02 | 20 | right | [2406, 1386, 4088, 1924] | other | 0.40 | 1682x538 | 8572ee434fe8 | `data/catalog-staging/images/raw/A-P020-R-02.png` |
| A-P021-L-01 | 21 | left | [171, 1385, 1846, 2419] | technical_drawing | 0.60 | 1675x1034 | d70f8bb3a3dd | `data/catalog-staging/images/raw/A-P021-L-01.png` |
| A-P021-R-01 | 21 | right | [2406, 1386, 4088, 1821] | technical_drawing | 0.60 | 1682x435 | 6392345f127e | `data/catalog-staging/images/raw/A-P021-R-01.png` |
| A-P021-R-02 | 21 | right | [2406, 1928, 4088, 2362] | technical_drawing | 0.60 | 1682x434 | 857e29519746 | `data/catalog-staging/images/raw/A-P021-R-02.png` |
| A-P022-L-01 | 22 | left | [170, 1385, 1844, 1803] | other | 0.40 | 1674x418 | 26e427292cb3 | `data/catalog-staging/images/raw/A-P022-L-01.png` |
| A-P022-R-01 | 22 | right | [2407, 1385, 4088, 2211] | other | 0.40 | 1681x826 | 68ab7b1967e9 | `data/catalog-staging/images/raw/A-P022-R-01.png` |
| A-P023-L-01 | 23 | left | [165, 1385, 1840, 2626] | other | 0.40 | 1675x1241 | 5ff53e5c85c7 | `data/catalog-staging/images/raw/A-P023-L-01.png` |
| A-P023-R-01 | 23 | right | [3438, 858, 3865, 1136] | product_photo | 0.55 | 427x278 | 44329a490bfe | `data/catalog-staging/images/raw/A-P023-R-01.png` |
| A-P023-R-02 | 23 | right | [2406, 1387, 4088, 2028] | other | 0.40 | 1682x641 | 3c61906b92d3 | `data/catalog-staging/images/raw/A-P023-R-02.png` |
| A-P024-L-01 | 24 | left | [170, 1385, 1844, 2128] | technical_drawing | 0.60 | 1674x743 | 85a3894f038c | `data/catalog-staging/images/raw/A-P024-L-01.png` |
| A-P024-R-01 | 24 | right | [2468, 716, 2856, 1117] | technical_drawing | 0.60 | 388x401 | 5645379e2f3f | `data/catalog-staging/images/raw/A-P024-R-01.png` |
| A-P024-R-02 | 24 | right | [2407, 1385, 4088, 2024] | technical_drawing | 0.60 | 1681x639 | 45ceb793b26b | `data/catalog-staging/images/raw/A-P024-R-02.png` |
| A-P025-L-01 | 25 | left | [1181, 764, 1735, 1067] | other | 0.40 | 554x303 | 5cad0366980c | `data/catalog-staging/images/raw/A-P025-L-01.png` |
| A-P025-L-02 | 25 | left | [171, 1385, 1846, 2313] | other | 0.40 | 1675x928 | 26a27b9f6c6e | `data/catalog-staging/images/raw/A-P025-L-02.png` |
| A-P025-R-01 | 25 | right | [2406, 1386, 4090, 2312] | technical_drawing | 0.60 | 1684x926 | 83bad14729f3 | `data/catalog-staging/images/raw/A-P025-R-01.png` |
| A-P026-L-01 | 26 | left | [171, 1386, 1846, 2523] | technical_drawing | 0.60 | 1675x1137 | 225e58491899 | `data/catalog-staging/images/raw/A-P026-L-01.png` |
| A-P026-R-01 | 26 | right | [2406, 1336, 4090, 2419] | technical_drawing | 0.60 | 1684x1083 | 5e8c507f7509 | `data/catalog-staging/images/raw/A-P026-R-01.png` |
| A-P027-L-01 | 27 | left | [171, 1385, 1846, 2211] | technical_drawing | 0.60 | 1675x826 | 1d761da91b38 | `data/catalog-staging/images/raw/A-P027-L-01.png` |
| A-P027-R-01 | 27 | right | [2444, 702, 3140, 1201] | technical_drawing | 0.60 | 696x499 | d1a3a4eb8fcc | `data/catalog-staging/images/raw/A-P027-R-01.png` |
| A-P027-R-02 | 27 | right | [2407, 1385, 4093, 2312] | technical_drawing | 0.60 | 1686x927 | 7088515b1caa | `data/catalog-staging/images/raw/A-P027-R-02.png` |
| A-P028-L-01 | 28 | left | [257, 778, 788, 1142] | technical_drawing | 0.60 | 531x364 | cf787858eec0 | `data/catalog-staging/images/raw/A-P028-L-01.png` |
| A-P028-L-02 | 28 | left | [1319, 866, 1752, 1170] | product_photo | 0.55 | 433x304 | 9eaa8059c6a2 | `data/catalog-staging/images/raw/A-P028-L-02.png` |
| A-P028-L-03 | 28 | left | [170, 1386, 1844, 2698] | technical_drawing | 0.60 | 1674x1312 | 8cc8ae3e57fc | `data/catalog-staging/images/raw/A-P028-L-03.png` |
| A-P028-R-01 | 28 | right | [2415, 1387, 4089, 2699] | technical_drawing | 0.60 | 1674x1312 | aae48ac20a4e | `data/catalog-staging/images/raw/A-P028-R-01.png` |
| A-P029-L-01 | 29 | left | [264, 764, 795, 1128] | technical_drawing | 0.60 | 531x364 | dc134153786f | `data/catalog-staging/images/raw/A-P029-L-01.png` |
| A-P029-L-02 | 29 | left | [171, 1385, 1846, 2441] | technical_drawing | 0.60 | 1675x1056 | e8de9f87efcb | `data/catalog-staging/images/raw/A-P029-L-02.png` |
| A-P029-R-01 | 29 | right | [2413, 1385, 4087, 2438] | technical_drawing | 0.60 | 1674x1053 | 73207a48faf0 | `data/catalog-staging/images/raw/A-P029-R-01.png` |
| A-P030-L-01 | 30 | left | [258, 764, 796, 1132] | technical_drawing | 0.60 | 538x368 | 1bf4079cb727 | `data/catalog-staging/images/raw/A-P030-L-01.png` |
| A-P030-L-02 | 30 | left | [170, 1386, 1844, 2752] | technical_drawing | 0.60 | 1674x1366 | 98e4cacdfbf2 | `data/catalog-staging/images/raw/A-P030-L-02.png` |
| A-P030-R-01 | 30 | right | [2415, 1387, 4089, 2751] | technical_drawing | 0.60 | 1674x1364 | 87bf8bd54f37 | `data/catalog-staging/images/raw/A-P030-R-01.png` |
| A-P031-L-01 | 31 | left | [214, 686, 914, 1139] | technical_drawing | 0.60 | 700x453 | bd2bcffcc193 | `data/catalog-staging/images/raw/A-P031-L-01.png` |
| A-P031-L-02 | 31 | left | [1001, 775, 1287, 1101] | technical_drawing | 0.60 | 286x326 | aeb51ef174ed | `data/catalog-staging/images/raw/A-P031-L-02.png` |
| A-P031-L-03 | 31 | left | [168, 1385, 1842, 2697] | technical_drawing | 0.60 | 1674x1312 | 467f9f763f70 | `data/catalog-staging/images/raw/A-P031-L-03.png` |
| A-P031-R-01 | 31 | right | [2406, 748, 2951, 1053] | technical_drawing | 0.60 | 545x305 | 55b974de75d2 | `data/catalog-staging/images/raw/A-P031-R-01.png` |
| A-P031-R-02 | 31 | right | [2406, 1385, 4090, 2389] | other | 0.40 | 1684x1004 | 3b9a7dc8d74f | `data/catalog-staging/images/raw/A-P031-R-02.png` |
| A-P032-L-01 | 32 | left | [157, 666, 720, 1018] | technical_drawing | 0.60 | 563x352 | 710fa6679b2a | `data/catalog-staging/images/raw/A-P032-L-01.png` |
| A-P032-L-02 | 32 | left | [170, 1385, 1844, 2385] | technical_drawing | 0.60 | 1674x1000 | 3b22ffaf7cf0 | `data/catalog-staging/images/raw/A-P032-L-02.png` |
| A-P032-R-01 | 32 | right | [3472, 769, 3817, 1059] | product_photo | 0.55 | 345x290 | e88459d9072e | `data/catalog-staging/images/raw/A-P032-R-01.png` |
| A-P033-L-01 | 33 | left | [169, 1385, 1843, 2287] | technical_drawing | 0.60 | 1674x902 | 869ff4d3a249 | `data/catalog-staging/images/raw/A-P033-L-01.png` |
| A-P033-R-01 | 33 | right | [2405, 540, 4093, 1510] | technical_drawing | 0.60 | 1688x970 | a1799bfb07ec | `data/catalog-staging/images/raw/A-P033-R-01.png` |
| A-P033-R-02 | 33 | right | [2405, 1954, 4091, 2870] | technical_drawing | 0.60 | 1686x916 | 4cb76b00dbcc | `data/catalog-staging/images/raw/A-P033-R-02.png` |
| A-P034-L-01 | 34 | left | [245, 728, 750, 1089] | technical_drawing | 0.60 | 505x361 | 28e8d973e0c5 | `data/catalog-staging/images/raw/A-P034-L-01.png` |
| A-P034-L-02 | 34 | left | [172, 1484, 1847, 2825] | technical_drawing | 0.60 | 1675x1341 | 53bdd3d3b1b9 | `data/catalog-staging/images/raw/A-P034-L-02.png` |
| A-P034-R-01 | 34 | right | [2406, 1002, 4082, 1592] | technical_drawing | 0.60 | 1676x590 | 369bb8de7ffb | `data/catalog-staging/images/raw/A-P034-R-01.png` |
| A-P034-R-02 | 34 | right | [2574, 2073, 3188, 2326] | technical_drawing | 0.60 | 614x253 | 44a5360eb52a | `data/catalog-staging/images/raw/A-P034-R-02.png` |
| A-P034-R-03 | 34 | right | [2406, 2404, 4084, 2843] | other | 0.40 | 1678x439 | 646d71b50010 | `data/catalog-staging/images/raw/A-P034-R-03.png` |
| A-P035-L-01 | 35 | left | [171, 1386, 1846, 2287] | technical_drawing | 0.60 | 1675x901 | 3b5b196e4580 | `data/catalog-staging/images/raw/A-P035-L-01.png` |
| A-P035-R-01 | 35 | right | [2502, 769, 3087, 1045] | technical_drawing | 0.60 | 585x276 | 6b6d53c8b3c2 | `data/catalog-staging/images/raw/A-P035-R-01.png` |
| A-P035-R-02 | 35 | right | [2406, 1386, 4090, 2521] | technical_drawing | 0.60 | 1684x1135 | 613c8aa9842e | `data/catalog-staging/images/raw/A-P035-R-02.png` |
| A-P036-L-01 | 36 | left | [171, 1386, 1846, 1905] | other | 0.40 | 1675x519 | 239216978e6b | `data/catalog-staging/images/raw/A-P036-L-01.png` |
| A-P036-R-01 | 36 | right | [2406, 774, 2942, 1018] | technical_drawing | 0.60 | 536x244 | 405f4449ea95 | `data/catalog-staging/images/raw/A-P036-R-01.png` |
| A-P036-R-02 | 36 | right | [2406, 1386, 4084, 2519] | technical_drawing | 0.60 | 1678x1133 | 4e3c4131ed08 | `data/catalog-staging/images/raw/A-P036-R-02.png` |
| A-P037-L-01 | 37 | left | [167, 1385, 1841, 2521] | technical_drawing | 0.60 | 1674x1136 | ba0d86bb61a2 | `data/catalog-staging/images/raw/A-P037-L-01.png` |
| A-P037-R-01 | 37 | right | [2405, 1386, 4088, 2623] | other | 0.40 | 1683x1237 | ffb76c283ddc | `data/catalog-staging/images/raw/A-P037-R-01.png` |
| A-P038-L-01 | 38 | left | [171, 1386, 1846, 2234] | technical_drawing | 0.60 | 1675x848 | c9eae368763f | `data/catalog-staging/images/raw/A-P038-L-01.png` |
| A-P038-R-01 | 38 | right | [2406, 1387, 4090, 2903] | technical_drawing | 0.60 | 1684x1516 | feae58ad1a01 | `data/catalog-staging/images/raw/A-P038-R-01.png` |
| A-P039-L-01 | 39 | left | [232, 753, 900, 1112] | technical_drawing | 0.60 | 668x359 | 7f94f2c242ac | `data/catalog-staging/images/raw/A-P039-L-01.png` |
| A-P039-L-02 | 39 | left | [1047, 823, 1428, 1062] | product_photo | 0.55 | 381x239 | 39e698e73573 | `data/catalog-staging/images/raw/A-P039-L-02.png` |
| A-P039-L-03 | 39 | left | [169, 1386, 1843, 2900] | technical_drawing | 0.60 | 1674x1514 | 3e5ba7117f7a | `data/catalog-staging/images/raw/A-P039-L-03.png` |
| A-P039-R-01 | 39 | right | [2406, 733, 2802, 1128] | technical_drawing | 0.60 | 396x395 | 5cd8434d06f9 | `data/catalog-staging/images/raw/A-P039-R-01.png` |
| A-P039-R-02 | 39 | right | [2406, 1385, 4090, 2232] | technical_drawing | 0.60 | 1684x847 | a7f17a886521 | `data/catalog-staging/images/raw/A-P039-R-02.png` |
| A-P040-L-01 | 40 | left | [171, 1386, 1846, 2906] | technical_drawing | 0.60 | 1675x1520 | ed0bd50ffde8 | `data/catalog-staging/images/raw/A-P040-L-01.png` |
| A-P040-R-01 | 40 | right | [3221, 843, 3739, 1153] | other | 0.40 | 518x310 | 54e0cc621136 | `data/catalog-staging/images/raw/A-P040-R-01.png` |
| A-P040-R-02 | 40 | right | [2407, 1386, 4090, 2419] | other | 0.40 | 1683x1033 | 4a8eed654c4c | `data/catalog-staging/images/raw/A-P040-R-02.png` |
| A-P041-F-01 | 41 | full | [0, 1386, 4256, 3074] | product_photo | 0.55 | 4256x1688 | 861706488261 | `data/catalog-staging/images/raw/A-P041-F-01.png` |
| A-P058-L-01 | 58 | left | [860, 293, 1607, 599] | product_photo | 0.55 | 747x306 | 84100a2da0d0 | `data/catalog-staging/images/raw/A-P058-L-01.png` |
| A-P058-L-02 | 58 | left | [204, 1217, 1863, 1607] | other | 0.40 | 1659x390 | ed51c956ff86 | `data/catalog-staging/images/raw/A-P058-L-02.png` |
| A-P058-R-01 | 58 | right | [2406, 233, 4051, 670] | other | 0.40 | 1645x437 | a64969976b88 | `data/catalog-staging/images/raw/A-P058-R-01.png` |
| A-P059-L-01 | 59 | left | [203, 615, 1394, 2868] | technical_drawing | 0.60 | 1191x2253 | 0a623f6291c4 | `data/catalog-staging/images/raw/A-P059-L-01.png` |
| A-P060-F-01 | 60 | full | [0, 429, 4256, 1537] | product_photo | 0.55 | 4256x1108 | bdac5cb1cd56 | `data/catalog-staging/images/raw/A-P060-F-01.png` |
| A-P060-F-02 | 60 | full | [250, 2145, 1697, 2602] | product_photo | 0.55 | 1447x457 | 607a69ea3306 | `data/catalog-staging/images/raw/A-P060-F-02.png` |

## 4. 标准号 / 型号候选（OCR 原文匹配，未归一、未确认）

| evidence_id | page | raw | kind | score | bbox |
| --- | --- | --- | --- | --- | --- |
| P003-L | 3 | GB/T5782-2000 | GB | 0.838 | [204, 560, 537, 607] |
| P003-L | 3 | GB/T5783-2000 | GB | 0.870 | [203, 701, 536, 749] |
| P003-L | 3 | GB/T5785-2000 | GB | 0.786 | [280, 853, 531, 882] |
| P003-L | 3 | GB/T897-1988 | GB | 0.859 | [1062, 848, 1376, 894] |
| P003-L | 3 | GB/T5787-1986 | GB | 0.925 | [278, 993, 536, 1033] |
| P003-L | 3 | GB/T898-1988 | GB | 0.859 | [1060, 990, 1378, 1041] |
| P003-L | 3 | GB/T5789-1986 | GB | 0.856 | [274, 1137, 532, 1171] |
| P003-L | 3 | GB/T901-1988 | GB | 0.909 | [1057, 1133, 1376, 1183] |
| P003-L | 3 | GB/T6170-2000 | GB | 0.935 | [1058, 1275, 1396, 1328] |
| P003-L | 3 | GB/T6172.1-2000 | GB | 0.915 | [1057, 1422, 1427, 1470] |
| P003-L | 3 | GB/T6172.2-2000 | GB | 0.911 | [1060, 1569, 1425, 1613] |
| P003-L | 3 | GB/T6177.1-2000 | GB | 0.889 | [1060, 1712, 1425, 1759] |
| P003-L | 3 | GB/T923-1988 | GB | 0.842 | [1057, 1852, 1378, 1902] |
| P003-L | 3 | GB/T818-2000 | GB | 0.854 | [280, 2004, 510, 2033] |
| P003-L | 3 | GB/T819.1-2016 | GB | 0.930 | [278, 2143, 544, 2184] |
| P003-L | 3 | GB/T2671.1-2004 | GB | 0.919 | [274, 2291, 565, 2327] |
| P003-L | 3 | GB/T2671.2-2004 | GB | 0.849 | [276, 2436, 565, 2471] |
| P003-L | 3 | GB/T867-1986 | GB | 0.912 | [1057, 2428, 1378, 2479] |
| P003-L | 3 | GB/T2672-2017 | GB | 0.829 | [276, 2582, 534, 2616] |
| P003-L | 3 | GB/T869-1986 | GB | 0.913 | [1057, 2575, 1378, 2623] |
| P003-L | 3 | GB/T2673-2007 | GB | 0.870 | [276, 2725, 532, 2759] |
| P003-R | 3 | DIN 931-1 | DIN | 0.909 | [2515, 551, 2844, 609] |
| P003-R | 3 | DIN 938 | DIN | 0.873 | [3363, 546, 3686, 609] |
| P003-R | 3 | DIN 933 | DIN | 0.903 | [2515, 686, 2815, 754] |
| P003-R | 3 | DIN 939 | DIN | 0.863 | [3365, 693, 3684, 751] |
| P003-R | 3 | DIN960 | DIN | 0.905 | [2583, 847, 2810, 884] |
| P003-R | 3 | DIN934 | DIN | 0.924 | [3365, 841, 3684, 896] |
| P003-R | 3 | DIN 6921 | DIN | 0.895 | [2515, 983, 2834, 1043] |
| P003-R | 3 | DIN 6923 | DIN | 0.905 | [3365, 980, 3708, 1041] |
| P003-R | 3 | DIN 912 | DIN | 0.880 | [2586, 1135, 2810, 1174] |
| P003-R | 3 | DIN439-2 | DIN | 0.843 | [3444, 1139, 3717, 1173] |
| P003-R | 3 | DIN 985 | DIN | 0.863 | [3367, 1272, 3683, 1328] |
| P003-R | 3 | DIN6912 | DIN | 0.818 | [2585, 1427, 2829, 1461] |
| P003-R | 3 | DIN 6927 | DIN | 0.888 | [3365, 1414, 3705, 1475] |
| P003-R | 3 | DIN 7984 | DIN | 0.911 | [2515, 1560, 2832, 1618] |
| P003-R | 3 | DIN 1587 | DIN | 0.889 | [3365, 1560, 3705, 1613] |
| P003-R | 3 | DIN 84 | DIN | 0.864 | [2588, 1709, 2789, 1750] |
| P003-R | 3 | DIN125-1 | DIN | 0.873 | [3365, 1702, 3720, 1760] |
| P003-R | 3 | DIN85 | DIN | 0.870 | [2583, 1858, 2788, 1892] |
| P003-R | 3 | DIN 9021 | DIN | 0.893 | [3365, 1847, 3705, 1902] |
| P003-R | 3 | DIN963 | DIN | 0.817 | [2585, 2003, 2810, 2037] |
| P003-R | 3 | DIN127 | DIN | 0.851 | [3444, 2001, 3681, 2035] |
| P003-R | 3 | DIN 965 | DIN | 0.887 | [2515, 2136, 2815, 2196] |
| P003-R | 3 | DIN 660 | DIN | 0.846 | [3365, 2134, 3684, 2192] |
| P003-R | 3 | DIN 7991 | DIN | 0.869 | [2515, 2281, 2836, 2341] |
| P003-R | 3 | DIN 3570 | DIN | 0.900 | [3365, 2279, 3707, 2337] |
| P003-R | 3 | DIN 551 | DIN | 0.887 | [2515, 2419, 2817, 2484] |
| P003-R | 3 | DIN913 | DIN | 0.845 | [2585, 2580, 2810, 2614] |
| P003-R | 3 | DIN 975 | DIN | 0.905 | [2515, 2715, 2815, 2771] |
| P004-L | 4 | ASME B18.2.1 | ANSI/ASME | 0.921 | [199, 558, 828, 609] |
| P004-L | 4 | ISO 8676 | ISO | 0.812 | [1058, 840, 1378, 896] |
| P004-L | 4 | ASME B18.2. | ANSI/ASME | 0.915 | [199, 981, 717, 1040] |
| P004-L | 4 | ASME B18.3 | ANSI/ASME | 0.920 | [199, 1130, 819, 1181] |
| P004-L | 4 | ASMEB18.6.3 | ANSI/ASME | 0.900 | [278, 1572, 845, 1607] |
| P004-L | 4 | ISo 14580 | ISO | 0.813 | [1033, 1562, 1396, 1613] |
| P004-L | 4 | ASME B18.6.3 | ANSI/ASME | 0.917 | [199, 1711, 829, 1764] |
| P004-L | 4 | ISo 14581 | ISO | 0.830 | [1033, 1707, 1396, 1759] |
| P004-L | 4 | ASME B18.2.2 | ANSI/ASME | 0.913 | [199, 1851, 826, 1904] |
| P004-L | 4 | ASME B18.16.4 | ANSI/ASME | 0.938 | [199, 1999, 712, 2051] |
| P004-L | 4 | ASME B18.22.1 | ANSI/ASME | 0.911 | [198, 2133, 870, 2196] |
| P004-L | 4 | ASME B18.1.1 | ANSI/ASME | 0.934 | [198, 2421, 964, 2484] |
| P004-R | 4 | ISo 14583 | ISO | 0.785 | [2486, 551, 2849, 607] |
| P004-R | 4 | ISO 7045 | ISO | 0.848 | [2486, 698, 2829, 751] |
| P004-R | 4 | GB/T912-1989 | GB | 0.853 | [3442, 707, 3686, 741] |
| P004-R | 4 | GB/T1220-1992 | GB | 0.877 | [3447, 850, 3708, 884] |
| P004-R | 4 | ISO 4032 | ISO | 0.857 | [2486, 983, 2832, 1041] |
| P004-R | 4 | GB/T6170-1986 | GB | 0.875 | [3447, 1716, 3708, 1752] |
| P004-R | 4 | ISo 7089 | ISO | 0.802 | [2486, 1560, 2834, 1618] |
| P009-L | 9 | GB/T2965-2007 | GB | 0.943 | [182, 1407, 1371, 1441] |
| P009-L | 9 | GB/T 2965-2007 | GB | 0.932 | [392, 1484, 1162, 1516] |
| P009-R | 9 | GB/T3620.1-2007 | GB | 0.922 | [2602, 1400, 3896, 1436] |
| P009-R | 9 | GB/T 3620.1-2007 | GB | 0.933 | [2858, 1477, 3640, 1509] |
| P010-R | 10 | GB1237 | GB | 0.811 | [3194, 430, 3713, 469] |
| P012-L | 12 | GB/T 5782-2000 | GB | 0.866 | [201, 312, 777, 380] |
| P012-R | 12 | GB/T 5783-2000 | GB | 0.901 | [2416, 314, 2976, 377] |
| P013-L | 13 | GB/T 5785-2000 | GB | 0.902 | [203, 312, 777, 380] |
| P013-R | 13 | GB/T 5787-1986 | GB | 0.912 | [2405, 310, 2979, 379] |
| P014-L | 14 | GB/T 5789-1986 | GB | 0.911 | [199, 309, 777, 382] |
| P017-L | 17 | GB/T 818-2000 | GB | 0.899 | [203, 309, 734, 382] |
| P017-R | 17 | GB/T819.1-2016 | GB | 0.882 | [2412, 314, 3002, 377] |
| P018-L | 18 | GB/T2671.1-2004 | GB | 0.936 | [206, 312, 848, 380] |
| P018-R | 18 | GB/T 2671.2-2004 | GB | 0.935 | [2404, 312, 3048, 380] |
| P019-L | 19 | GB/T 2672-2017 | GB | 0.900 | [203, 312, 775, 380] |
| P019-R | 19 | GB/T 2673-2007 | GB | 0.892 | [2414, 312, 2974, 380] |
| P021-L | 21 | GB/T 897-1988 | GB | 0.827 | [199, 309, 732, 382] |
| P021-R | 21 | GB/T 898-1988 | GB | 0.814 | [2411, 312, 2933, 380] |
| P022-L | 22 | GB/T 901-1988 | GB | 0.892 | [204, 312, 732, 380] |
| P022-R | 22 | GB/T 6170-2000 | GB | 0.807 | [2412, 312, 2977, 380] |
| P023-L | 23 | GB/T 6172.1-2000 | GB | 0.936 | [204, 312, 845, 380] |
| P023-R | 23 | GB/T 6172.2-2000 | GB | 0.891 | [2412, 310, 3046, 380] |
| P024-L | 24 | GB/T 6177.1-2000 | GB | 0.867 | [203, 309, 847, 382] |
| P024-R | 24 | GB/T 923-1988 | GB | 0.811 | [2410, 310, 2934, 380] |
| P026-R | 26 | GB/T 867-1986 | GB | 0.851 | [2409, 309, 2937, 382] |
| P027-L | 27 | GB/T 869-1986 | GB | 0.836 | [203, 309, 736, 382] |
| P028-L | 28 | DIN 931-1 | DIN | 0.819 | [204, 312, 756, 375] |
| P029-L | 29 | DIN 933 | DIN | 0.847 | [203, 314, 681, 375] |
| P030-L | 30 | DIN 960 | DIN | 0.823 | [204, 314, 683, 375] |
| P031-L | 31 | DIN 6921 | DIN | 0.879 | [204, 312, 727, 375] |
| P031-R | 31 | DIN 912 | DIN | 0.828 | [2409, 314, 2885, 375] |
| P032-L | 32 | DIN 6912 | DIN | 0.866 | [204, 309, 730, 375] |
| P032-R | 32 | DIN 912 | DIN | 0.870 | [2411, 314, 2841, 375] |
| P033-L | 33 | DIN 7984 | DIN | 0.847 | [206, 314, 727, 375] |
| P033-R | 33 | DIN 84 | DIN | 0.895 | [2410, 312, 2838, 375] |
| P033-R | 33 | DIN 85 | DIN | 0.877 | [2406, 1699, 2838, 1762] |
| P034-L | 34 | DIN 963 | DIN | 0.898 | [203, 312, 679, 375] |
| P034-R | 34 | DIN 965 | DIN | 0.856 | [2409, 312, 2885, 375] |
| P034-R | 34 | DIN 551 | DIN | 0.839 | [2409, 1806, 2887, 1870] |
| P035-L | 35 | DIN 7991 | DIN | 0.833 | [203, 309, 730, 377] |
| P035-R | 35 | DIN 913 | DIN | 0.859 | [2411, 312, 2885, 375] |
| P036-L | 36 | DIN 975 | DIN | 0.806 | [204, 314, 683, 375] |
| P036-R | 36 | DIN 938 | DIN | 0.853 | [2409, 312, 2887, 375] |
| P037-L | 37 | DIN 939 | DIN | 0.744 | [206, 312, 684, 375] |
| P037-R | 37 | DIN 934 | DIN | 0.830 | [2408, 314, 2883, 375] |
| P038-L | 38 | DIN 6923 | DIN | 0.833 | [206, 314, 729, 375] |
| P038-R | 38 | DIN 439-2 | DIN | 0.858 | [2409, 314, 2957, 375] |
| P039-L | 39 | DIN 985 | DIN | 0.813 | [206, 312, 684, 375] |
| P039-R | 39 | DIN 6927 | DIN | 0.875 | [2411, 314, 2930, 375] |
| P040-L | 40 | DIN 1587 | DIN | 0.856 | [206, 312, 727, 375] |
| P040-R | 40 | DIN 125-1 | DIN | 0.808 | [2410, 314, 2955, 375] |
| P041-F | 41 | DIN9021 | DIN | 0.821 | [203, 314, 728, 378] |
| P041-F | 41 | DIN 127 | DIN | 0.843 | [2407, 314, 2884, 378] |
| P058-L | 58 | GB/T912-1989 | GB | 0.889 | [201, 794, 730, 867] |
| P058-L | 58 | GB/T 1220-1992 | GB | 0.898 | [428, 2392, 589, 2421] |
| P058-L | 58 | GB/T 6170-1986 | GB | 0.921 | [203, 1765, 777, 1834] |
| P058-L | 58 | GB/T 912-1989 | GB | 0.856 | [433, 2635, 582, 2664] |
| P058-R | 58 | GB/T 1220-1992 | GB | 0.918 | [2407, 312, 2978, 380] |
| P058-R | 58 | GB/T 912-1989 | GB | 0.872 | [2406, 799, 2930, 862] |
| P058-R | 58 | GB/T 6170-1986 | GB | 0.885 | [2404, 1764, 2980, 1834] |

> 型号候选未列入本表（数量大且语义弱），见各 `data/catalog-staging/ocr/*.json` 与 `manifest/logical-pages.json`。
