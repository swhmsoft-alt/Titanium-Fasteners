# 03 · 金海源标准件产品主目录（P1-B v1）

> 状态：**P1-B 第一版**（业务评审前的候选目录）。由 `tools/catalog-import/build_p1b.py` 从 P1-A 证据 + 人工归类表生成；**不做 OCR、不改证据**。
> 证据唯一来源：`docs/catalog-rebuild/02-pdf-evidence-index.md` 与 `data/catalog-staging/**`。
> 生成校验：标准产品 61（详情页证据）+ 39（仅索引列出）= 100；归类问题 0 条。

## 0. 状态词定义（统一口径，含 P1-A 审计遗留 A4）

| 状态 | 含义 | 本版数量 |
| --- | --- | --- |
| `extracted` | 已从 PDF 提取到证据（OCR/图像/表格块），**未**人工核验 | 60 条标准产品 |
| `pending_review` | 待人工核验（标准号/归类/型号/参数表/图像） | 标准产品 1 条 + 全部型号与图像 |
| `verified` | 人工核验通过，内容与原始资料一致 | **0**（本版尚无） |
| `not_covered` | 现有资料未覆盖（详情页缺失或未出现） | 39 条 |
| `supplier_confirmation_required` | 需供应方确认可供（资料列出 ≠ 可供） | 全量待确认 |

## 1. 概览

| 指标 | 数值 |
| --- | --- |
| Category 产品大类 | 7 |
| Family 产品族 | 23 |
| Standard Product（有详情页证据） | 61（extracted 60 + pending_review 1） |
| Standard Product（仅索引页列出） | 39 |
| Model 型号候选（OCR 原文去重） | 48 |
| Specification 参数表（P1-A structured） | 2 张（其余 19 张待核验） |
| 图像资产（pending_review） | 128 |

| Category | 族数 | 标准产品数 |
| --- | --- | --- |
| Bolts 螺栓 | 4 | 11 |
| Screws 螺钉 | 8 | 24 |
| Nuts 螺母 | 5 | 11 |
| Washers 垫圈 | 2 | 6 |
| Studs & Threaded Rods 螺柱/牙条 | 2 | 6 |
| Rivets 铆钉 | 1 | 2 |
| （待归类） | 1 | 1 |

## 2. 产品层级树

### 2.1 Bolts 螺栓（4 族）

- **clip-bolts**（1）：JB/T 1119-1999
- **hex-flange-bolts**（3）：GB/T 5787-1986 · GB/T 5789-1986 · DIN 6921-1983
- **hex-head-bolts**（6）：GB/T 5782-2000 · GB/T 5783-2000 · GB/T 5785-2000 · DIN 931-1-1987 · DIN 933-1987 · DIN 960-1990
- **u-bolts**（1）：JB/ZQ 4321-1997

### 2.2 Screws 螺钉（8 族）

- **cross-recessed-screws**（3）：GB/T 818-2000 · GB/T 819.1-2016 · DIN 965-1990
- **hexalobular-screws**（4）：GB/T 2671.1-2004 · GB/T 2671.2-2004 · GB/T 2672-2017 · GB/T 2673-2007
- **set-screws**（4）：GB/T 73-1985 · GB/T 77-2000 · DIN 551 · DIN 913-1980
- **slotted-screws**（5）：GB/T 67-2000 · GB/T 68-2000 · DIN 84-1990 · DIN 85 · DIN 963-1990
- **socket-button-head-screws**（1）：GB/T 70.2-2008
- **socket-countersunk-screws**（2）：GB/T 70.3-2008 · DIN 7991-1986
- **socket-head-cap-screws**（3）：GB/T 70.1-2008 · DIN 912-1983 · DIN 912 TAP
- **socket-low-head-screws**（2）：DIN 6912-1985 · DIN 7984-2009

### 2.3 Nuts 螺母（5 族）

- **acorn-nuts**（2）：GB/T 923-1988 · DIN 1587-1987
- **flange-nuts**（2）：GB/T 6177.1-2000 · DIN 6923-1983
- **hex-nuts**（2）：GB/T 6170-2000 · DIN 934-1987
- **lock-nuts**（3）：GB/T 6172.2-2000 · DIN 985-1987 · DIN 6927-1983
- **thin-nuts**（2）：GB/T 6172.1-2000 · DIN 439-2-1987

### 2.4 Washers 垫圈（2 族）

- **plain-washers**（4）：GB/T 97.1-2002 · GB/T 96.1-2002 · DIN 125-1-1990 · DIN 9021-1990
- **spring-lock-washers**（2）：GB/T 93-1987 · DIN 127-1987

### 2.5 Studs & Threaded Rods 螺柱/牙条（2 族）

- **double-end-studs**（5）：GB/T 897-1988 · GB/T 898-1988 · GB/T 901-1988 · DIN 938-1995 · DIN 939-1995
- **threaded-rods**（1）：DIN 975-1986

### 2.6 Rivets 铆钉（1 族）

- **rivets**（2）：GB/T 867-1986 · GB/T 869-1986

### 2.7 （待归类）（1 族）

- **pending-classification**（1）：GB/T 1220-1992

## 3. 标准产品明细表（61）

| sp_id | 标准(版本) | 英文名 | 中文名 | 族 | 证据 | 物理页 | 印刷页 | 型号候选 | 图 | 表 | 标准号来源 | 状态 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `gb-5782` | GB/T 5782 2000 | Hexagon Head Bolts — Product Grade A | 六角头螺栓 A级/B级 | hex-head-bolts | P012-L | 12 | 18 | 14 | 3 | 0 | ocr_candidate | extracted |
| `gb-5783` | GB/T 5783 2000 | Hexagon Head Bolts — Full Thread | 全螺纹六角头螺栓 | hex-head-bolts | P012-R | 12 | 19 | 14 | 3 | 0 | ocr_candidate | extracted |
| `gb-5785` | GB/T 5785 2000 | Hexagon Head Bolts with Fine Pitch Thread | 细牙六角头螺栓 | hex-head-bolts | P013-L | 13 | 20 | 9 | 2 | 0 | ocr_candidate | extracted |
| `gb-5787` | GB/T 5787 1986 | Hexagon Flange Bolts — Product Grade B | B级六角头法兰面螺栓 | hex-flange-bolts | P013-R | 13 | 21 | 7 | 3 | 0 | ocr_candidate | extracted |
| `gb-5789` | GB/T 5789 1986 | Hexagon Flange Bolts — Heavy Series | B级加大系列六角头法兰面螺栓 | hex-flange-bolts | P014-L | 14 | 22 | 8 | 2 | 0 | ocr_candidate | extracted |
| `gb-70-1` | GB/T 70.1 2008 | Hexagon Socket Head Cap Screws | 内六角圆柱头螺钉 | socket-head-cap-screws | P014-R | 14 | 23 | 10 | 2 | 0 | ocr_title_line | extracted |
| `gb-70-2` | GB/T 70.2 2008 | Hexagon Socket Head Cap Screws — Pan Head | 内六角平圆头螺钉 | socket-button-head-screws | P015-L | 15 | 10 | 8 | 2 | 0 | ocr_title_line | extracted |
| `gb-70-3` | GB/T 70.3 2008 | Hexagon Socket Countersunk Head Screws | 内六角沉头螺钉 | socket-countersunk-screws | P015-R | 15 | 25 | 10 | 3 | 0 | ocr_title_line | extracted |
| `gb-67` | GB/T 67 2000 | Slotted Pan Head Screws | 开槽盘头螺钉 | slotted-screws | P016-L | 16 | 26 | 10 | 2 | 0 | ocr_title_line | extracted |
| `gb-68` | GB/T 68 2000 | Slotted Countersunk Head Screws | 开槽沉头螺钉 | slotted-screws | P016-R | 16 | 27 | 10 | 3 | 0 | ocr_title_line | extracted |
| `gb-818` | GB/T 818 2000 | Cross Recessed Pan Head Screws | 十字槽盘头螺钉 | cross-recessed-screws | P017-L | 17 | 25 | 10 | 2 | 0 | ocr_candidate | extracted |
| `gb-819-1` | GB/T 819.1 2016 | Cross Recessed Countersunk Head Screws | 十字槽沉头螺钉 | cross-recessed-screws | P017-R | 17 | 29 | 11 | 2 | 0 | ocr_candidate | extracted |
| `gb-2671-1` | GB/T 2671.1 2004 | Hexalobular Socket Thin Head Cap Screws | 内六角花形(梅花槽)矮圆柱头螺钉 | hexalobular-screws | P018-L | 18 | 30 | 8 | 3 | 0 | ocr_candidate | extracted |
| `gb-2671-2` | GB/T 2671.2 2004 | Hexalobular Socket Head Cap Screws | 内六角花形(梅花槽)圆柱头螺钉 | hexalobular-screws | P018-R | 18 | 16 | 13 | 3 | 0 | ocr_candidate | extracted |
| `gb-2672` | GB/T 2672 2017 | Hexalobular Socket Pan Head Screws | 内六角花形(梅花槽)盘头螺钉 | hexalobular-screws | P019-L | 19 | 32 | 9 | 2 | 0 | ocr_candidate | extracted |
| `gb-2673` | GB/T 2673 2007 | Hexalobular Socket Countersunk Head Screws | 内六角花形沉头螺钉 | hexalobular-screws | P019-R | 19 | 33 | 7 | 2 | 0 | ocr_candidate | extracted |
| `gb-73` | GB/T 73 1985 | Slotted Set Screws with Flat Point | 开槽平端紧定螺钉 | set-screws | P020-L | 20 | 34 | 11 | 2 | 0 | ocr_title_line | extracted |
| `gb-77` | GB/T 77 2000 | Hexagon Socket Set Screws with Flat Point | 内六角平端紧定螺钉 | set-screws | P020-R | 20 | 35 | 13 | 2 | 0 | ocr_title_line | extracted |
| `gb-897` | GB/T 897 1988 | Double End Studs bm=1d | 双头螺柱 bm=1d | double-end-studs | P021-L | 21 | 10 | 17 | 1 | 0 | ocr_candidate | extracted |
| `gb-898` | GB/T 898 1988 | Double End Studs bm=1.25d | 双头螺柱 bm=1.25d | double-end-studs | P021-R | 21 | 37 | 17 | 2 | 0 | ocr_candidate | extracted |
| `gb-901` | GB/T 901 1988 | Double End Studs (Clamping Type) | B级等长双头螺柱 | double-end-studs | P022-L | 22 | 12 | 20 | 1 | 0 | ocr_candidate | extracted |
| `gb-6170` | GB/T 6170 2000 | Hexagon Nuts — Style 1 | 1型六角螺母 | hex-nuts | P022-R | 22 | 39 | 26 | 1 | 0 | ocr_candidate | extracted |
| `gb-6172-1` | GB/T 6172.1 2000 | Hexagon Thin Nuts | 六角薄螺母 | thin-nuts | P023-L | 23 | 40 | 28 | 1 | 0 | ocr_candidate | extracted |
| `gb-6172-2` | GB/T 6172.2 2000 | Prevailing Torque Type Hexagon Thin Nuts | 非金属嵌件六角锁紧薄螺母 | lock-nuts | P023-R | 23 | 41 | 11 | 2 | 0 | ocr_candidate | extracted |
| `gb-6177-1` | GB/T 6177.1 2000 | Hexagon Flange Nuts — Style 2 | 2型六角法兰面螺母 | flange-nuts | P024-L | 24 | 42 | 7 | 1 | 0 | ocr_candidate | extracted |
| `gb-923` | GB/T 923 1988 | Acorn Nuts | 盖型螺母 | acorn-nuts | P024-R | 24 | 43 | 12 | 2 | 0 | ocr_candidate | extracted |
| `gb-97-1` | GB/T 97.1 2002 | Plain Washers — Product Grade A | A级平垫圈 | plain-washers | P025-L | 25 | 44 | 0 | 2 | 0 | ocr_title_line | extracted |
| `gb-96-1` | GB/T 96.1 2002 | Plain Washers — Large Series | A级大平垫圈 | plain-washers | P025-R | 25 | 45 | 0 | 1 | 0 | ocr_title_line | extracted |
| `gb-93` | GB/T 93 1987 | Single Coil Spring Lock Washers | 标准型弹簧垫圈 | spring-lock-washers | P026-L | 26 | 46 | 0 | 1 | 0 | ocr_title_line | extracted |
| `gb-867` | GB/T 867 1986 | Round Head Rivets | 半圆头铆钉 | rivets | P026-R | 26 | 47 | 0 | 1 | 0 | ocr_candidate | extracted |
| `gb-869` | GB/T 869 1986 | Countersunk Head Rivets | 沉头铆钉 | rivets | P027-L | 27 | 48 | 0 | 1 | 0 | ocr_candidate | extracted |
| `jbzq-4321` | JB/ZQ 4321 1997 | Bolts — Type U | U型螺栓 | u-bolts | P027-R | 27 | 49 | 4 | 2 | 0 | ocr_title_line | extracted |
| `din-931-1` | DIN 931-1 1987 | Hexagon Head Bolts — Strength Shank | 六角头粗杆半牙螺栓 | hex-head-bolts | P028-L,P028-R | 28 | 50,51 | 21 | 4 | 0 | ocr_candidate | extracted |
| `din-933` | DIN 933 1987 | Hexagon Head Bolts — Full Thread | 全螺纹六角头螺栓 | hex-head-bolts | P029-L,P029-R | 29 | 52,53 | 26 | 3 | 0 | ocr_candidate | extracted |
| `din-960` | DIN 960 1990 | Hexagon Head Bolts — Reduced Shank — Fine Thread | 六角头短杆细牙螺栓 | hex-head-bolts | P030-L,P030-R | 30 | 54,55 | 25 | 3 | 0 | ocr_candidate | extracted |
| `din-6921` | DIN 6921 1983 | Hexagon Flange Bolts | 六角头法兰面螺栓 | hex-flange-bolts | P031-L | 31 | 56 | 8 | 3 | 0 | ocr_candidate | extracted |
| `din-912` | DIN 912 1983 | Hexagon Socket Head Cap Screws | 内六角圆柱头螺钉 | socket-head-cap-screws | P031-R | 31 | 57 | 14 | 2 | 0 | ocr_candidate | extracted |
| `din-6912` | DIN 6912 1985 | Hexagon Socket Thin Head Cap Screws with Guide Hole | 内六角矮圆柱头带导向孔螺钉 | socket-low-head-screws | P032-L | 32 | 58 | 8 | 2 | 0 | ocr_candidate | extracted |
| `din-912-tap` | DIN 912 TAP — | Hexagon Socket Tapered Cap Screws | 锥形头内六角螺钉 | socket-head-cap-screws | P032-R | 32 | 59 | 0 | 1 | 1 | ocr_candidate | extracted |
| `din-7984` | DIN 7984 2009 | Hexagon Socket Thin Head Cap Screws | 内六角矮圆柱头螺钉 | socket-low-head-screws | P033-L | 33 | 38 | 13 | 1 | 0 | ocr_candidate | extracted |
| `din-84` | DIN 84 1990 | Slotted Head Cap Screws | 开槽圆柱头螺钉 | slotted-screws | P033-R | 33 | 61 | 14 | 2 | 0 | ocr_candidate | extracted |
| `din-85` | DIN 85 — | Slotted Pan Head Screws | 开槽盘头螺钉 | slotted-screws | P033-R | 33 | 61 | 14 | 2 | 0 | ocr_candidate | extracted |
| `din-963` | DIN 963 1990 | Slotted Countersunk Head Screws | 开槽沉头螺钉 | slotted-screws | P034-L | 34 | 62 | 17 | 2 | 0 | ocr_candidate | extracted |
| `din-965` | DIN 965 1990 | Cross Recessed Countersunk Head Screws | 十字槽沉头螺钉 | cross-recessed-screws | P034-R | 34 | 63 | 14 | 3 | 0 | ocr_candidate | extracted |
| `din-551` | DIN 551 — | Slotted Set Screws with Flat Point | 开槽平端紧定螺钉 | set-screws | P034-R | 34 | 63 | 14 | 3 | 0 | ocr_candidate | extracted |
| `din-7991` | DIN 7991 1986 | Hexagon Socket Countersunk Head Screws | 内六角沉头螺钉 | socket-countersunk-screws | P035-L | 35 | 64 | 12 | 1 | 0 | ocr_candidate | extracted |
| `din-913` | DIN 913 1980 | Hexagon Socket Set Screws with Flat Point | 内六角平端紧定螺钉 | set-screws | P035-R | 35 | 65 | 17 | 2 | 0 | ocr_candidate | extracted |
| `din-975` | DIN 975 1986 | Threaded Rods | 牙条 | threaded-rods | P036-L | 36 | 66 | 23 | 1 | 0 | ocr_candidate | extracted |
| `din-938` | DIN 938 1995 | Double End Studs bm=1d | 双头螺柱 bm=1d | double-end-studs | P036-R | 36 | 67 | 22 | 2 | 0 | ocr_candidate | extracted |
| `din-939` | DIN 939 1995 | Double End Studs bm=1.25d | 双头螺柱 bm=1.25d | double-end-studs | P037-L | 37 | 10 | 20 | 1 | 0 | ocr_candidate | extracted |
| `din-934` | DIN 934 1987 | Hexagon Nuts — Product Grade A and B | A级和B级六角螺母 | hex-nuts | P037-R | 37 | 69 | 31 | 1 | 0 | ocr_candidate | extracted |
| `din-6923` | DIN 6923 1983 | Hexagon Flange Nuts | 六角法兰面螺母 | flange-nuts | P038-L | 38 | 70 | 8 | 1 | 0 | ocr_candidate | extracted |
| `din-439-2` | DIN 439-2 1987 | Chamfered Hexagon Thin Nuts | 带倒角的六角薄螺母 | thin-nuts | P038-R | 38 | 71 | 24 | 1 | 0 | ocr_candidate | extracted |
| `din-985` | DIN 985 1987 | Prevailing Torque Type Hexagon Thin Nuts | 非金属嵌件六角锁紧薄螺母 | lock-nuts | P039-L | 39 | 72 | 21 | 3 | 0 | ocr_candidate | extracted |
| `din-6927` | DIN 6927 1983 | Prevailing Torque Type Hexagon Flange Nuts | 金属锁紧六角法兰面螺母 | lock-nuts | P039-R | 39 | 73 | 7 | 2 | 0 | ocr_candidate | extracted |
| `din-1587` | DIN 1587 1987 | Hexagon Acorn Nuts | 六角盖型螺母 | acorn-nuts | P040-L | 40 | 74 | 6 | 1 | 0 | ocr_candidate | extracted |
| `din-125-1` | DIN 125-1 1990 | Plain Washers — Product Grade A | A级平垫圈 | plain-washers | P040-R | 40 | 75 | 32 | 2 | 0 | ocr_candidate | extracted |
| `din-9021` | DIN 9021 1990 | Plain Washers — Large Series | A级大平垫圈 | plain-washers | P041-F | 41 | 90 | 0 | 1 | 0 | ocr_candidate | extracted |
| `din-127` | DIN 127 1987 | Spring Lock Washers | 弹簧垫圈 | spring-lock-washers | P041-F | 41 | 90 | 0 | 1 | 0 | ocr_candidate | extracted |
| `jbt-1119` | JB/T 1119 1999 | Clip Bolts (Assembly) | 卡子螺栓 | clip-bolts | P058-L,P058-R | 58 | 110,111 | 2 | 3 | 2 | ocr_title_line | extracted |
| `gb-1220-stud` | GB/T 1220 1992 | Studs (OCR 原文「螺柱」) | 螺柱 | pending-classification | P058-R | 58 | 111 | 2 | 1 | 1 | ocr_candidate | pending_review |

> 备注（逐条）：
> - `gb-70-1`：该面板标准号未被正则命中，标准号取自面板 OCR 顶部标题行（P014-R）
> - `gb-70-2`：标准号取自 OCR 顶部标题行
> - `gb-70-3`：标准号取自 OCR 顶部标题行
> - `gb-97-1`：标准号取自 OCR 顶部标题行
> - `gb-96-1`：标准号取自 OCR 顶部标题行
> - `gb-93`：标准号取自 OCR 顶部标题行
> - `jbzq-4321`：标准号取自 OCR 顶部标题行（JB/ZQ 4321-1997）
> - `din-931-1`：P028-R 为标准产品续页（螺纹规格续列），无独立标题
> - `din-933`：P029-R 为续页
> - `din-960`：P030-R 为续页
> - `din-912-tap`：**P2 裁决 Q-A16**：暂独立保留（`din-912-tap`），不与普通 DIN 912 合并，等待产品证据确认；OCR 原文为 `DIN 912 TAP`
> - `din-85`：与 DIN 84 同面板；OCR 候选含 DIN 85，需人工确认
> - `din-551`：与 DIN 965 同面板；OCR 候选含 DIN 551，需人工确认
> - `din-9021`：**混合面板**：P041-F 同时含 DIN 9021（左）与 DIN 127（右），见 p41 审计遗留 A1
> - `din-127`：**混合面板**：P041-F 同时含 DIN 9021（左）与 DIN 127（右），见 p41 审计遗留 A1
> - `jbt-1119`：**P2 裁决 Q-B2**：作为一个组合产品记录，不拆成多个产品。组件（据 P058-L/P058-R OCR 与索引 p110）：卡板、椭圆垫板（GB/T 912-1989）、圆头螺栓、螺母（GB/T 6170-1986）、垫圈（GB/T 96-1985）；型号档 K6A–K14C（P058-R 表含「材质」列，但未识别出牌号值 → 材质待核验）
> - `gb-1220-stud`：**P2 裁决 Q-B1：暂不批准归类（pending_review）**。证据：P058-R 顶部行 `GB/T 1220-1992 ‖ 螺柱 ‖ C1.5`；索引 p110 将 GB/T 1220-1992 标为「圆头螺栓」、p111 标为「螺柱」。GB/T 1220 为**不锈钢棒**标准，不能作钛螺柱的材料/产品标准依据 → 标准归属待业务/供应确认，未新建 special-studs 族

## 4. 索引页列出、详情页缺失（not_covered，39）

> 来源：p3/p4 标准索引页（GB/DIN/ANSI-ASME/ISO），带印刷页码；而物理页 p42–57 在本 PDF 内为空白（`blank_in_source_pdf`），对应印刷页约 78–109。
> 因此这些标准**仅被索引列出**，无规格/图像证据；不得用其他标准或行业常识补全。

> P2 裁决 Q-A17/A18/A19：本表为标准索引记录，**不建规格页**、暂列 `unclassified`；条目由 P004-L / P004-R / P003-R 索引页 OCR 证据直接读取（**取代早先 18 条的正则候选版**，截断项 `ASME B18.2.` 实为 B18.2.1 / B18.2.5M 等多条的正则误报，已移除）。

| sp_id | 体系 | 标准 | 版本 | 名称提示（索引） | 印刷页 | 证据 | 状态 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `asme-b18-2-1-t2` | ASME | ASME B18.2.1 | 2010 | TABLE 2 Hexagon Bolts 六角头螺栓 | 80 | P004-L | not_covered |
| `asme-b18-2-1-t3` | ASME | ASME B18.2.1 | 2010 | TABLE 3 Hexagon Bolts-Heavy Series 重型六角头螺栓 | 81 | P004-L | not_covered |
| `asme-b18-2-1-t8` | ASME | ASME B18.2.1 | 2010 | TABLE 8 Hexagon Flange Screws 六角头法兰面螺钉 | 82 | P004-L | not_covered |
| `asme-b18-2-5m` | ASME | ASME B18.2.5M | 2009 | Metric 12-Point Flange Screws 米制十二角法兰面螺钉 | 83 | P004-L | not_covered |
| `asme-b18-3-t1a` | ASME | ASME B18.3 | 2003 | TABLE 1A Hexagon Socket Head Cap Screws 内六角圆柱头螺钉 | 84 | P004-L | not_covered |
| `asme-b18-3-t3` | ASME | ASME B18.3 | 2003 | TABLE 3 Hexagon Socket Round Head Screws 内六角圆头螺钉 | 85 | P004-L | not_covered |
| `asme-b18-3-t2a` | ASME | ASME B18.3 | 2003 | TABLE 2A（同行中文「内六角沉头螺钉」，与 ISO 10642 配对，需人工确认） | 86 | P004-L | not_covered |
| `asme-b18-6-3-t18` | ASME | ASME B18.6.3 | 2010 | TABLE 18 Cross Recessed Pan Head Screws 十字槽盘头螺钉 | 87 | P004-L | not_covered |
| `asme-b18-6-3-t2` | ASME | ASME B18.6.3 | 2010 | TABLE 2 Cross Recessed Countersunk Head Screws 十字槽沉头螺钉 | 87 | P004-L | not_covered |
| `asme-b18-2-2-t1` | ASME | ASME B18.2.2 | 2010 | TABLE 1 Hexagon Nuts 六角螺母 | 88 | P004-L | not_covered |
| `asme-b18-16-4` | ASME | ASME B18.16.4 | 2008 | Hexagon Flange Nuts 六角法兰面螺母 | 89 | P004-L | not_covered |
| `asme-b18-22-1-t1a` | ASME | ASME B18.22.1 | 1998 | TABLE 1A Plain Washers-Product Grade A A级平垫圈 | 90 | P004-L | not_covered |
| `asme-spring-washer-p91` | ASME | （编号块未识别） | — | Regular Spring Lock Washers 标准弹簧垫圈（p91 条目编号未被 OCR 识别） | 91 | P004-L | not_covered |
| `asme-b18-1-1-t2` | ASME | ASME B18.1.1(R2016)-1972 | R2016 | TABLE 2 Countersunk Head Rivets 沉头实心铆钉 | 92 | P004-L | not_covered |
| `asme-b18-1-1-t3` | ASME | ASME B18.1.1(R2016)-1972 | R2016 | TABLE 3 Round Head Rivets 圆头实心铆钉 | 92 | P004-L | not_covered |
| `iso-4014` | ISO | ISO 4014 | 2011 | Head Bolts-Half Thread-Product Grade A and B 六角头螺栓 | 93 | P004-L | not_covered |
| `iso-4017` | ISO | ISO 4017 | 2011 | Hexagon Head Bolts-Full Thread 全螺纹六角头螺栓 | 94 | P004-L | not_covered |
| `iso-8676` | ISO | ISO 8676 | 2011 | Hexagon Bolts-Fine Pitch Full Thread 全螺纹六角头细牙螺栓 | 95 | P004-L | not_covered |
| `iso-4162` | ISO | ISO 4162 | 2012 | Hexagon Flange Bolts-Small Series 小系列六角头法兰面螺栓 | 96 | P004-L | not_covered |
| `iso-4762` | ISO | ISO 4762 | 2004 | Hexagon Socket Head Cap Screws 内六角圆柱头螺钉 | 97 | P004-L | not_covered |
| `iso-7380` | ISO | ISO 7380 | 2004 | Hexagon Socket Button Head Screws 内六角圆头螺钉 | 98 | P004-L | not_covered |
| `iso-10642` | ISO | ISO 10642 | 2004 | 内六角沉头螺钉（与 ASME B18.3 TABLE 2A 同行，配对需人工确认） | 99 | P004-L | not_covered |
| `iso-14580` | ISO | ISO 14580 | 2011 | Hexalobular Socket Head Cap Screws 梅花槽圆柱头螺钉 | 100 | P004-L | not_covered |
| `iso-14581` | ISO | ISO 14581 | 2013 | Hexalobular Socket Countersunk Head Screws 梅花槽沉头螺钉 | 101 | P004-L | not_covered |
| `iso-14583` | ISO | ISO 14583 | 2011 | Hexalobular Socket Pan Head Screws 梅花槽盘头螺钉 | 102 | P004-R | not_covered |
| `iso-7045` | ISO | ISO 7045 | 2011 | Cross Recessed Pan Head Screws-Product Grade A A级十字槽盘头螺钉 | 103 | P004-R | not_covered |
| `iso-7048` | ISO | ISO 7048 | 2011 | Cross Recessed Head Cap Screws 十字槽圆柱头螺钉 | 104 | P004-R | not_covered |
| `iso-4032` | ISO | ISO 4032 | 1999 | Hexagon Nuts-Style 1 1型六角螺母 | 105 | P004-R | not_covered |
| `iso-4161` | ISO | ISO 4161 | 1999 | Hexagon Flange Nuts 六角法兰面螺母 | 106 | P004-R | not_covered |
| `iso-10511` | ISO | ISO 10511 | 1997 | Prevailing Torque Type Hexagon Thin Nuts-Non-Metallic Insert | 107 | P004-R | not_covered |
| `iso-7040` | ISO | ISO 7040 | 1997 | Prevailing Torque Type Hexagon Nuts-Non-Metallic Insert-Style 1 | 108 | P004-R | not_covered |
| `iso-7089` | ISO | ISO 7089 | 2000 | Plain Washers-Product Grade A A级平垫圈 | 108 | P004-R | not_covered |
| `iso-7093-1` | ISO | ISO 7093-1 | 2000 | Plain Washers-Large Series 大系列平垫圈 | 109 | P004-R | not_covered |
| `din-660` | DIN | DIN 660 | — | 索引条目（DIN 索引页，无详情页） | — | P003-R | not_covered |
| `din-3570` | DIN | DIN 3570 | — | 索引条目（DIN 索引页，无详情页） | — | P003-R | not_covered |
| `other-jbt-1120` | OTHER | JB/T 1120 | 1999 | Double-sided Dismountable Fastenings 双面可拆卸连接件（无详情页） | 111 | P004-R | not_covered |
| `other-gbt-912` | OTHER | GB/T 912 | 1989 | Oval Plate 椭圆垫板（卡子螺栓组合件组件引用） | 110,111 | P004-R | not_covered |
| `other-gbt-96` | OTHER | GB/T 96 | 1985 | 垫圈（索引 111；详情页对应 GB/T 96.1-2002，版本不同） | 111 | P004-R | not_covered |
| `other-gbt-6170` | OTHER | GB/T 6170 | 1986 | 螺母（索引 110/111；详情页对应 GB/T 6170-2000，版本不同） | 110,111 | P004-R | not_covered |

## 5. 证据覆盖情况

- 标准号来源：49/61 由 OCR 标准候选命中；12/61 取自面板标题行（逐条见备注）
- 型号：全部为 OCR 候选（`pending_review`），未归一、未确认；跨标准重复型号未合并
- 规格参数：P1-A 表格 structured 仅 2/21；产品页尺寸表网格未解析 → 参数维度 **P2-C 暂缓**，P3 按产品需要逐表核验
- 图像：128 个裁切资产全部 `pending_review`，已按 evidence 归属到标准产品（图数见明细表）
- p41：`P041-F` 为**混合面板**，已拆为 `din-9021` 与 `din-127` 两条（各自引用同一 evidence，备注已标）
- 索引页列出 39 条（ASME 15 / ISO 18 / DIN 2 / 其他 4）：**仅有索引证据、无详情页** → `not_covered`（P2 裁决 Q-A17/A18）
- `pending_review` 标准产品 1 条：`gb-1220-stud`（Q-B1：GB/T 1220 为不锈钢棒标准，归属待确认）

## 6. 页面类型与 URL 方案（草案，不实施）

| 页面类型 | 建议 URL | 说明 |
| --- | --- | --- |
| 产品总览 | `/products/` | 现有 URL，保留 |
| 分类页 | `/products/<category>/` | 6 类（`unclassified` 待归类桶不建页） |
| 产品族页 | `/products/<category>/<family>/` | 22 族 + 1 待归类组，每族列出旗下标准产品 |
| 标准产品详情页 | `/products/<category>/<family>/<sp_id>/` | **一个标准产品一页**；Model/规格为页内表格 |
| 标准参考页 | `/standards/<system>/` | 可选；P3 阶段决定是否建（旧站页面处置见 D9，与本目录无关） |
| 材料参考页 | 待定 | 需业务确认 ASTM Grade ↔ GB 牌号对应后才建 |

- 型号（M6×20 等）**不单独建页**，作为详情页规格表行。
- 39 条 index-only 标准**不建类型页**（Q-A17），仅作标准索引条目（无规格表）。

## 7. P2 关闭状态（目录冻结 `P2-FREEZE-1`）

- 结构类问题已全部在 P2 关闭；逐条裁决 / 依据 / 落点见 `06-p2-business-decisions.md` §0.2；旧站承接与 301 已按 D9 关闭，不再作为本目录的结构输入。
- 仍为 **P2-C 暂缓**（不阻塞冻结）：参数表结构化 · SKU 编码 · p41 重切分 · 48 型号归一化 · 128 图像审核 · 低置信 OCR。
- 技术性待人工确认（已标注，不阻塞）：`asme-spring-washer-p91` 编号块未识别 · `asme-b18-3-t2a`/`iso-10642` 与 p86/p99 同行配对 · `din-85`/`din-551` 同面板标准 · `jbt-1119` 材质列牌号值。

## 8. 相关文件

- `02-pdf-evidence-index.md`（证据索引）· `06-p2-business-decisions.md`（P2 裁决与冻结声明）
- `04-legacy-product-coverage.csv` / `05-url-migration-plan.csv`：按 D9 保留为历史记录，不再维护
- `README.md`（字段字典与纪律）
