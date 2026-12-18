# 07 · P3-A 正式产品数据模型与现有系统适配

> **基准**：`P2-FREEZE-1`（`03` 冻结：**6 Category / 22 Family / 61 标准产品（60 extracted + 1 pending_review）/ 39 仅索引记录（not_covered）= 100 条**；`verified` = 0）。
> **本文件只做设计**：不改 `data/products/**`、不改 `src/**`、不生成页面、不跑 `gen:products` / build、不对任何 URL 做变更。
> 勘察对象（只读）：`03` / `06` / `00` · `data/products/*.csv` 表结构 · `scripts/gen-products.mjs`（38 KB，闸门 E000–E035 + 产物）· `scripts/lib/assets.mjs`（素材扫描）· `src/data/products/{types.ts,index.ts,routes.json}` · `src/pages/products/**`。

---

## 0. 先给四个结论（A–D）

| 问题 | 结论 |
| --- | --- |
| **A. 新目录能否直接接入现有产品生成系统？** | **不能直接接入，但可低成本接入。** 现有系统的页面单位是 **Family**（两层：`category → family`），CSV 没有 **Standard Product** 实体，也没有 `evidence` / `revision` / `verification` 字段；61 个 SP 与 39 条索引记录无处安放。需新增 **2 个 CSV** + **1 个可选映射表**，并给生成器加 **约 8 处小改动**（不改架构、不改页面组件）。 |
| **B. 需新增哪些 CSV？哪些旧 CSV 将来替换？** | **新增**：`standard-products.csv`（61 行）、`index-records.csv`（39 行）；P3-C 再增 `models.csv` 与 `specifications/<sp_id>.csv`；P3-D 增 `sp-assets.csv`（证据↔图片映射）。**替换**：`categories.csv`（6 行）、`families.csv`（22 行）、`management.csv`（22 行）、`standards.csv`（新标准 id + `revision` 列）。**保留字典**：`materials.csv`/`finishes.csv`/`param-schema.csv`/`sku-codes.csv`。**停用**：`dimensions/*.csv`（15 份旧矩阵）、`dimension-library.csv`、`bossard-*.csv`（来源纪律：不得继承）。 |
| **C. 是否需要改生成器？改哪些文件？** | **需要**。`scripts/gen-products.mjs`：读 2 个新 CSV、产出 `standard-products.ts` / `index-records.ts`、扩展 `category-view.ts`（加 `spPath` 与每族 SP 列表）、把 SP 路由并入 `routes.json` 现有 `published`/`draft` 数组（**`astro.config.mjs` 不用改**）、放宽 E015/E022（无矩阵的新族不再报错）、新增闸门 E036–E042。`scripts/lib/assets.mjs`：允许 SP 级文件名（可选，P3-D 才需要）。**页面**（P3-D）：新增 `src/pages/products/[category]/[family]/[sp].astro`。`src/data/products/types.ts` 增类型。 |
| **D. 能否在不破坏现有 RFQ 的前提下完成迁移？** | **能。** RFQ 链路 `FamilyInquiry.astro → InquiryForm(client:load) → public/api/submit-inquiry.php` 与 `INQUIRY.endpoint` 配置**一行不动**；新 SP 页复用同一个岛，只需在 props 与 `#inquiry?sku=&standard=&thread=&length=` hash 里追加 `sp_id`（岛在提交瞬间现读 hash，不缓存）。 |

---

## 1. 现状：现有系统契约（只读勘察）

### 1.1 输入（`data/products/*.csv`，`scripts/gen-products.mjs` 强校验）

| 文件 | 必需列（缺失报 E001） | 现有行数 |
| --- | --- | --- |
| `materials.csv` | `id,name,density_g_cm3,corrosion_1_5,proof_strength_mpa,tensile_mpa,max_temp_c` | — |
| `finishes.csv` | `id,name,spec` | — |
| `standards.csv` | `id,label,din,iso,title,type,auto` | 40+ |
| `param-schema.csv` | `type,param,label,unit,required,key,order` | — |
| `categories.csv` | `id,name,description,image,order` | 6 |
| `families.csv` | `family_id,name,category,type,standards,materials,finishes,description,image` | 15 |
| `management.csv` | `family_id,status,moq,packaging,lead_time,price_from,price_to,price_currency,price_unit` | 15 |
| `dimensions/<family_id>.csv` | 首列 `standard` + 该族 type 的 param 列 | 15 份 |
| `dimension-library.csv` | 工程尺寸库（Bossard 派生） | — |

### 1.2 输出（生成物，页面只从 `@data/products` 导入）

`families.ts` · `dimensions/<family_id>.ts` · `categories.ts` · `standards.ts` · `materials.ts` · `finishes.ts` · `param-schema.ts` · `assets.ts` · `search-index.ts` · `category-view.ts`（`PRODUCT_ROUTE_BASE` / `familyPath(category,id)` / `categoryPath(id)` / `CATEGORY_CARDS` / `FILTER_GROUPS` / `ALL_PRODUCTS` / `HAS_PUBLISHED` / `CATEGORY_VIEWS`）· **`routes.json`**（`{draft[], published[], draftCategories[], publishedCategories[], draftOverview[]}`，只被 `astro.config.mjs` sitemap filter 与少量手写页引用）· `index.ts`（汇总 + `skuRows()` 派生）。

### 1.3 路由与页面（现状）

| 层 | 路由 | 文件 |
| --- | --- | --- |
| 总览 | `/products/` | `src/pages/products/index.astro` |
| 分类 | `/products/<category>/`（2 段） | `[category]/index.astro` |
| **族（页面单位）** | `/products/<category>/<family_id>/`（3 段） | `[category]/[family].astro` |

族页＝SEO 主体：`FamilyHero` + `FamilySpecTable`（行来自 `DIMENSIONS[family_id]`）+ `FamilyInquiry`（询盘岛）+ JSON-LD `ProductGroup` + `hasVariant[]`。

### 1.4 SKU 与素材规则

- **SKU = `TI-` + `family_id` 大写**（族级、唯一、稳定；`E029` 兜底）。**没有 SP 级 SKU**。
- 素材：`public/images/products/<SKU>-<原名>.<ext>`（最长前缀匹配）· 序号取尾部 `-NN`（无则 99）· 孤儿 E030 / 命名不合 E031 · `_inbox/` 整目录跳过。

### 1.5 闸门（错误码，全量 E）

`E000` 缺文件 · `E001` 缺列 · `E002` id 重复 · `E003` param-schema 无 key 参数 · `E010` type 不在 param-schema · `E011` status 非法 · `E012–E014` 未知 standard/material/finish · **`E015` 缺矩阵文件** · `E016` 矩阵含未知列 · `E017` 矩阵缺 standard 列 · `E018` 行的 standard 不在族 standards 内 · `E019` 缺必填参数 · `E020` mm 非数值 · `E021` 重复规格组合 · **`E022` 矩阵无数据行** · `E023` 行业页不存在 · `E024` 未知 category · `E025` 未指定 category · `E026/E027/E028` 价格校验 · `E029` SKU 重复 · `E030/E031` 素材 · `E034` 缺管理记录 · `E035` 孤儿管理记录 · `W001` 缺主图 · `W002` 缺工程尺寸。

> **关键约束（对本设计的硬影响）**：`E015` + `E022` 意味着「**families.csv 里新增一条族，就必须给一份有数据行的 `dimensions/<family_id>.csv`**」。新目录 22 族里多数还没有已核验规格 → 不改闸门，P3-B 的 `gen:products` 直接失败。

---

## 2. 目标实体模型（P3 正式口径）

```
Category (6)
└─ Family (22)                         ← 对外导航层 + 资产/SEO 锚点
   └─ Standard Product (61)            ← 页面单位（page=yes）；一标准一页
      ├─ Model (P3-C)                  ← 螺纹/长度档（可为空）
      └─ Specification (P3-C)          ← 参数行（param/symbol/unit/value/min/max/tol/raw）

Index Record (39)  ← 独立实体集合：仅索引列出，无页面、无规格
```

| 实体 | 行数 | 是否生成页面 | 归属规则（来自 `03`） |
| --- | --- | --- | --- |
| Category | **6** | 是（`/products/<category>/`） | `bolts / screws / nuts / washers / studs / rivets` |
| Family | **22** | 是（`/products/<category>/<family>/`） | `03` §2 的 22 个族 id |
| Standard Product | **61** | **是**（`/products/<category>/<family>/<sp_id>/`），`page=no` 者除外 | `03` §3 逐行（含 `family`、`standard`、`revision`、`evidence`） |
| Index Record | **39** | **否** | `03` §4（ASME 15 / ISO 18 / DIN 2 / 其他 4） |
| Model | 0（P3-C） | 否（页内表格行） | 48 个 OCR 型号候选，仍 `pending_review` |
| Specification | 0（P3-C） | 否（页内表格行） | 21 张表格裁切 + 2 structured，仍待核验 |

**内部状态（不建页、不进导航）**：`unclassified`、`pending-classification`（冻结目录中 1 条 SP：`gb-1220-stud`，`07` 不为其建 route）。

---

## 3. CSV 文件拆分方案

| 文件 | 层 | 冻结行数 | 本阶段 | 说明 |
| --- | --- | --- | --- | --- |
| `categories.csv` | Category | 6 | **替换**（列不变） | 新 6 类；`pins`/`securing` 不再写入 |
| `families.csv` | Family | 22 | **替换**（列不变） | `family_id` = `03` 的族 id；`type` 需在 `param-schema.csv` 命中；`standards` 填该族 SP 的 standard id 并集 |
| **`standard-products.csv`** | Standard Product | **61** | **新增** | 本设计的核心新表（见 §4.1） |
| **`index-records.csv`** | Index Record | **39** | **新增** | 只存数据、不生成路由（见 §4.2） |
| `standards.csv` | 字典 | 61 行（+ 可选保留旧行） | **替换 + 加列** | 新增 `revision` 列（可选，`E001` 不校验多余列）；id 规范化见 §5.2；39 条索引标准**不进**本字典 |
| `management.csv` | 管理 | 22 | **替换** | 列不变：`status=draft|published` + 商务（D3 口径：MOQ 100 件起批 / 包装可定制 / 交期询盘商定 / 价格留空）。**SP 级可见性不用它**，用 `standard-products.publication` |
| `materials.csv` / `finishes.csv` | 字典 | 不变 | 保留 | 新材料牌号**暂不写入**（Grade↔GB 映射未确认） |
| `param-schema.csv` | 字典 | +`rivet` 类型（若缺） | 保留 + 追加 | 仅当 `families.type` 用到新 type 时追加 |
| `sku-codes.csv` | 字典 | 不变 | 保留 | 短码字典 |
| `dimensions/<family_id>.csv` | 旧矩阵 | 15 份 | **停用** | P3-D 页面改列 SP 后不再使用；旧 15 族随 D9 退役 |
| `models.csv` | Model | 0 → P3-C | **新增（P3-C）** | 见 §7.1 |
| `specifications/<sp_id>.csv` | Specification | 0 → P3-C | **新增（P3-C）** | 长表格式，见 §7.2 |
| `sp-assets.csv` | 证据↔图片 | 0 → P3-D | **新增（P3-D）** | `asset_id,sp_id,file,type,evidence_id,bbox,status` |
| `dimension-library.csv` · `bossard-*.csv` | 历史 | 不变 | **冻结** | 来源纪律：不得作为新目录规格来源（D2/D4 + `01` R1） |

---

## 4. 字段字典与必填规则

### 4.1 `standard-products.csv`（61 行）

| 列 | 必填 | 类型 / 枚举 | 取值来源（`03`） |
| --- | --- | --- | --- |
| `sp_id` | ✅ | kebab 唯一（PK，同时是 URL 片段） | `03` §3 `sp_id`（如 `din-912`、`gbt-5782`、`din-912-tap`） |
| `family_id` | ✅ | FK → `families.csv`；唯一例外：`pending-classification`（仅 `page=no` 行） | `03` §3 `族` 列 |
| `name_en` | ✅ | 文本 | `03` §3 英文名 |
| `name_zh` | — | 文本 | `03` §3 中文名 |
| `standard_id` | ✅ | FK → `standards.csv` | §5.2 规范化规则 |
| `standard_revision` | — | 文本 / 空（`revision` 可选，PDF 未标即空） | `03` §3 版本列（`—` 写空） |
| `evidence_status` | ✅ | `extracted` / `pending_review` / `verified` / `not_covered` / `supplier_confirmation_required` | `03` §0（60 extracted + 1 pending_review） |
| `supplier_confirmation_status` | ✅ | `to_confirm`（全量，D2） / `confirmed_available` / `confirmed_unavailable` | 冻结口径：61 行全部 `to_confirm` |
| `publication` | ✅ | `draft` / `published`（页面可见性，独立于 evidence_status） | 60 条 SP：`draft`（P3-D 前）→ 上线时切 `published`；`gb-1220-stud`：`draft` |
| `page` | ✅ | `yes` / `no`（是否生成详情页路由） | 60 条 `yes`；`gb-1220-stud` 为 `no` |
| `evidence_ids` | ✅ | `\|` 分隔，值必须是 `logical-pages.json` 里存在的 `evidence_id` | `03` §3 `证据` 列 |
| `source_pdf_pages` | — | `\|` 分隔整数 | `03` §3 物理页 |
| `source_printed_pages` | — | `\|` 分隔文本（`none` 写空） | `03` §3 印刷页 |
| `spec_file` | — | 相对路径 / 空（P3-C 填 `specifications/<sp_id>.csv`） | P3-C |
| `image` | — | `public/` 下主图路径 / 空 | P3-D |
| `notes` | — | 文本（保留 P2 裁决标记，如混合面板 / Q-A16 / Q-B1 / Q-B2） | `03` 备注逐条 |
| `order` | — | 整数（族内排序，默认按 `03` 顺序） | 生成时自动 |

**硬规则**：`page=no` ⇒ `publication` 必须 `draft` 且 `evidence_status` 不得为 `extracted/pending_review` 以外的已发布态；`evidence_status=draft/verified` 之类混写由闸门拦截（§9）。**禁止**把 39 条 Index Record 写进本表。

### 4.2 `index-records.csv`（39 行）

| 列 | 必填 | 枚举 / 说明 |
| --- | --- | --- |
| `record_id` | ✅ | 唯一（`03` §4 的 `sp_id`，如 `asme-b18-2-1-t2`、`iso-4014`、`din-660`、`other-jbt-1120`） |
| `system` | ✅ | `ASME` / `ISO` / `DIN` / `OTHER` |
| `standard_label` | ✅ | 原文标准号（如 `ASME B18.2.1`、`ISO 4014`；未识别写空） |
| `standard_revision` | — | 如 `2010`、`R2016`、空 |
| `table_ref` | — | 如 `TABLE 2`（同一标准多表时区分） |
| `name_hint` | — | 索引页原文名称（中/英） |
| `printed_page` | — | 索引页印刷页码（如 `80`；`110,111` 用 `\|` 分隔） |
| `evidence_id` | ✅ | 索引页面板（`P004-L` / `P004-R` / `P003-R`） |
| `evidence_status` | ✅ | 固定 `not_covered`（无详情页证据） |
| `supplier_confirmation_status` | ✅ | 固定 `to_confirm` |
| `notes` | — | 待人工确认标记（如 p91 编号块未识别、p86/p99 同行配对） |

**硬规则**：本表**不产生路由、不进 `search-index.ts`、不进分类视图**；只由 `@data/products` 导出为 `INDEX_RECORDS`，供 P3-D 之后的「标准索引 / 待补充需求」页使用。

---

## 5. 61 条标准产品的数据映射规则

### 5.1 逐行取数（`03` §3 → `standard-products.csv`）

1. `sp_id` = `03` §3 第 1 列（去掉反引号）；`name_en` / `name_zh` = 第 3 / 4 列；`family_id` = 第 5 列；
2. `evidence_ids` = 第 6 列（`,` → `|`）；`source_pdf_pages` = 第 7 列（`,` → `|`）；`source_printed_pages` = 第 8 列（`none` → 空）；
3. `standard_revision` = 第 2 列版本部分（`—` → 空）；`standard_id` = §5.2 规范化（**必须**与 `03` §3 的标准号一一对应）；
4. `evidence_status` = `03` §3 第 13 列（`extracted` 60 条 / `pending_review` 1 条）；
5. `page`：`evidence_status ∈ {extracted, pending_review}` 且 `family_id ≠ pending-classification` → `yes`；`gb-1220-stud` → `no`（其族为 `pending-classification`，冻结口径不建页）；
6. `publication`：P3-B 全部写 `draft`（页面尚未建）；P3-D 上线时对 60 条 `page=yes` 切 `published`；
7. `supplier_confirmation_status` = `to_confirm`（61/61，D2：资料列出 ≠ 可供）；
8. `notes` = `03` 备注逐条（混合面板 / Q-A16 / Q-B1 / Q-B2 / 同面板合并标准 等）；
9. `materials` 归属：**不写入 SP 表**，暂留空（`families.csv` 的 `materials` 也留空）——中央牌号与 Grade 映射未确认（`06` Q-B5）。

### 5.2 `standard_id` 规范化（唯一规则，写入生成脚本）

| `03` 标准号 | `standard_id` | | `03` 标准号 | `standard_id` |
| --- | --- | --- | --- | --- |
| `GB/T 5782` | `gbt-5782` | | `DIN 931-1` | `din-931-1` |
| `GB/T 70.1` → `GB/T 70.3` | `gbt-70-1` … `gbt-70-3` | | `DIN 912` / `DIN 912 TAP` | `din-912` / `din-912-tap` |
| `GB/T 819.1` | `gbt-819-1` | | `DIN 125-1` | `din-125-1` |
| `GB/T 2671.1` / `.2` | `gbt-2671-1` / `gbt-2671-2` | | `DIN 439-2` | `din-439-2` |
| `GB/T 6172.1` / `.2` | `gbt-6172-1` / `gbt-6172-2` | | `JB/ZQ 4321` | `jbzq-4321` |
| `GB/T 6177.1` | `gbt-6177-1` | | `JB/T 1119` | `jbt-1119` |
| `GB/T 96.1` / `GB/T 97.1` | `gbt-96-1` / `gbt-97-1` | | `GB/T 1220` | `gbt-1220` |

规则：小写 → `GB/T`→`gbt`、`JB/T`→`jbt`、`JB/ZQ`→`jbzq` → 空格与 `//` 去 → `/` 与 `.` 转 `-` → 连续 `-` 收敛；保留 `-tap`、`-1`、`-2` 这类版次/变体后缀（**不得**把 `din-125-1` 简写成 `din-125`，也不得把 `din-931-1` 写成 `din-931`——那是 `06`/`05` 的老名字，已随 D9 作废）。

### 5.3 分布对账（P3-B 写完后必须成立）

| Category | Family | SP | 其中 `page=yes` | `page=no` |
| --- | --- | --- | --- | --- |
| bolts | 4 | 11 | 11 | 0 |
| screws | 8 | 24 | 24 | 0 |
| nuts | 5 | 11 | 11 | 0 |
| washers | 2 | 6 | 6 | 0 |
| studs | 2 | 6 | 6 | 0 |
| rivets | 1 | 2 | 2 | 0 |
| **unclassified（不建页）** | 1 | 1 | 0 | **1** |
| **合计** | **23（22 正式 + 1 待归类）** | **61** | **60** | **1** |

加总校验：`61 SP (60 extracted + 1 pending_review)` + `39 index-records` = **100 条目录记录**；`verified` 仍为 **0**；61 条 SP 与 61 个 `standard_id` 一一对应（无共享、无遗漏）。

---

## 6. 39 条索引记录的数据保存规则

1. 逐行落 `index-records.csv`（§4.2），行数校验：`ASME 15 + ISO 18 + DIN 2 + OTHER 4 = 39`；
2. **不建路由**：生成器不为其产生页面、不写入 `routes.json`、不进入 `MODELS`/`SPEC` 任何下游；
3. **不建规格**：`spec_file` 一律空；页面端未来只做「标准索引条目」展示（可标注"仅索引列出，规格待补"），不得出现尺寸表；
4. **证据可追溯**：每条 `evidence_id` 指向 `P004-L` / `P004-R` / `P003-R`，`printed_page` 保留印刷页码；
5. 3 处已知待人工确认（`asme-spring-washer-p91` 编号块未识别、`asme-b18-3-t2a` 与 `iso-10642` 同行配对、`other-*` 其他标准条目）在 `notes` 原样保留，不擅自修正；
6. **供应商确认状态** = `to_confirm`（39/39）——与 61 条 SP 同口径：`资料列出 ≠ 可供`。

---

## 7. Model / Specification 的后续扩展方式（P3-C）

### 7.1 `models.csv`（Model 层）

`sp_id`（FK）+ `model_id`（PK，如 `din-912-m6`）+ `designation_raw`（OCR 原文，如 `M12×80`、`M6`）+ `thread` + `length` + `evidence_id` + `ocr_score` + `verification_status`（`pending_review` 默认）+ `notes`。
- 数据来源：`data/catalog-staging/ocr/*.json` 的型号候选（48 个去重值，跨 SP 共享）+ `manifest/pages/*.json` 的每面板 `models[]`；
- **只搬原文与坐标**，不把 `M12×80` 拆成「数值 + 单位」写进 `length` 除非人工核验后（`verified`）；缺失字段留空。

### 7.2 `specifications/<sp_id>.csv`（Specification 层，长表）

`sp_id | model_id | param | symbol | unit | value | min | max | tolerance | raw_cell | source_evidence | source_bbox | verification_status | notes`
- 与现有 `dimensions/<family_id>.csv` **不同构**：旧表是 `param-schema` 驱动的**宽表**，只能放单值；新需 `min/max/tolerance/raw_cell/evidence`，必须走**长表**；
- **不把 `multi` 值/`max`/`min` 压成单值**；OCR 原文进 `raw_cell`，归一化值另列；
- 现状：`structured 2 / 21`，其余从 `tables/crops/*.png` + `tables/ocr/*.json` 逐表核验后填入（P3-C），**未核验不写 `value`**（可写 `raw_cell` + `verification_status=pending_review`）。

### 7.3 与页面渲染的关系（P3-D）

- 现有 `FamilySpecTable.astro` 读宽表（`DIMENSIONS[family_id]`）→ **新目录不使用它**（保留不动，旧 15 族退役后自然不引用）；
- 新增 `StandardsProductSpecTable`（长表渲染：横向滚动、单位、min/max/tolerance 分列、手机可读）；
- SP 页在无 `specifications/*` 时渲染「规格待核验 · 以询盘确认为准」块（不虚构数值）——`evidence_status=pending_review` 的 SP 同理。

---

## 8. 现有 Astro 生成系统兼容方案

### 8.1 生成器改动清单（`scripts/gen-products.mjs`，编号 G1–G9）

| # | 改动 | 说明 |
| --- | --- | --- |
| G1 | 新增读 `standard-products.csv` / `index-records.csv`（**存在才处理**）+ 列校验 | P3-B 之前文件不存在 → 行为与现状一致（不破坏现有构建） |
| G2 | 新增产物 `standard-products.ts`（`STANDARD_PRODUCTS` / `spById` / `spByFamily`）与 `index-records.ts`（`INDEX_RECORDS`） | 带 BANNER；页面只从 `@data/products` 导入 |
| G3 | `category-view.ts` **追加** `spPath(category, family, sp)` 与每族 `standardsProducts[]`（additive，不改既有字段） | `PRODUCT_ROUTE_BASE` / `familyPath` / `categoryPath` **不动** |
| G4 | `routes.json`：把 60 条 SP 路径按 `publication` 写入**现有的** `published[]` / `draft[]`（`/products/<cat>/<family>/<sp>/`） | **`astro.config.mjs` 无需改动**（sitemap filter 就是对这两个数组做 `includes` 匹配） |
| G5 | **放宽 E015 / E022**：若某族存在 `page=yes` 的 SP 行，则缺 `dimensions/<family_id>.csv` 或空矩阵不再报 E，改为 `W003 该族无规格矩阵，改由 SP 列表渲染` | 不改闸门则 P3-B 必失败（§1.5） |
| G6 | 新增闸门（见 §9）`E036–E044` + `W003` | 拦住状态混写 / 索引记录跑进路由 / 悬空引用 |
| G7 | `type` 校验沿用 `E010`：22 个新族的 `type` 必须能在 `param-schema.csv` 命中 | 若含 `rivet` 则需先追加该 type 的参数集 |
| G8 | `scripts/lib/assets.mjs`（P3-D 才做）：接受 SP 级素材前缀（`<SP_ID>-NN.webp`）并经 `sp-assets.csv` 归属到 SP；**既有 `<SKU>-<原名>` 规则与 E030/E031 不变** | 族级 SKU（`TI-<family_id>`）继续保留，不新增 SP 级 SKU 规则 |
| G9 | `types.ts` 增 `StandardProduct` / `IndexRecord` / `SpAsset` 接口；`index.ts` 导出 | 类型契约仍是唯一结构来源 |

### 8.2 页面（P3-D，不在本轮）

- **新增** `src/pages/products/[category]/[family]/[sp].astro`（4 段）→ SP 详情页：复用 `SiteHeader / MegaMenu / SiteFooter / CookieConsent / BackToTop / FamilyInquiry`；新组件 `SpHero`、`StandardsProductSpecTable`（长表）、`SpEvidenceFacts`。
- `[category]/[family].astro` 改为**族聚合页**：列本族 SP 卡（数据来自 `CATEGORY_VIEWS`）。`[category]/index.astro` / `index.astro` 数据源不变（additive 字段）。
- **实测项**：`[category]/[family].astro` 与 `[category]/[family]/[sp].astro` 并存（Astro 允许同参名「文件 + 目录」共存；若报冲突则把族页移到 `[category]/[family]/index.astro`，URL 不变）。

### 8.3 RFQ 兼容（D 结论的落地）

| 环节 | 是否改 | 说明 |
| --- | --- | --- |
| `public/api/submit-inquiry.php` / `inquiry-admin.php` | **不改** | `npm run check:php` 闸门保持 |
| `src/config/site.ts → INQUIRY.endpoint` | **不改** | 空则 mailto 的降级逻辑保持 |
| `InquiryForm.tsx`（`client:load` 岛） | **不改** | 已实现「渲染与提交瞬间现读 `window.location.hash`」 |
| `FamilyInquiry.astro` | **不改**（P3-D 复用） | SP 页传入 props：`{ family, sp }`，hash 追加 `&sp=<sp_id>` |
| JSON-LD | **不改口径** | 无 Offer / 价格 / 库存 / 评分；SP 页只输出有证据的属性 |

### 8.4 明确不动的全局

`src/styles/global.css` · `BaseLayout.astro` · `SiteHeader.astro` / `MegaMenu.astro` / `SiteFooter.astro` / `CookieConsent.astro` / `BackToTop.astro` · Schema · Sitemap 配置 · 部署方式（GitHub Actions + FTP）。**不执行任何 301**（D9）。

---

## 9. 数据验证规则（闸门 + 断言）

**新增闸门（写入 G6）**

| 码 | 级别 | 含义 |
| --- | --- | --- |
| `E036` | error | `standard-products.csv` 缺必需列 |
| `E037` | error | `sp_id` 重复 |
| `E038` | error | `page=yes` 的 `family_id` 不在 `families.csv` |
| `E039` | error | `standard_id` 不在 `standards.csv` |
| `E040` | error | `evidence_ids` 为空或含非法字符 |
| `E041` | error | `page=no` 却 `publication=published` |
| `E042` | error | `evidence_status` / `supplier_confirmation_status` 不在枚举内 |
| `E043` | error | `index-records.csv` 的 `record_id` 重复 |
| `E044` | error | `index-records.csv` 缺列，或 `evidence_status≠not_covered` |
| `W003` | warn | 族无规格矩阵（由 SP 列表渲染）——替代旧 E015/E022 的误杀 |

**计数断言（P3-B 完成时必须成立，可写成 `tools/catalog-import/validate_p3.py` 只读检查）**

`categories=6` · `families=22`（+1 待归类组不落 families.csv）· `standard-products=61`（`page=yes` 60 / `page=no` 1）· `evidence_status`: extracted 60 + pending_review 1 + verified **0** · `supplier_confirmation_status=to_confirm` 61/61 · `index-records=39`（ASME 15 / ISO 18 / DIN 2 / OTHER 4）· `standards=61`（与 SP 一一对应）· 100 条目录记录合计。

**引用完整性**：`sp.family_id ∈ families ∪ {pending-classification}`；`sp.standard_id ∈ standards`；`sp.evidence_ids ⊆ logical-pages.json` 的 `evidence_id` 集合（非空白页）；`index.evidence_id ∈ logical-pages`。

**禁止性检查**：index-record 进路由 = fail；`page=no` 进 routes = fail；`materials` 非空但无来源 = fail（P3-B 全部留空）；`bossard-*` / `dimension-library` 的值出现在新表 = fail。

---

## 10. P3-B 批量导入计划（下一步）

| 步 | 动作 | 产物 |
| --- | --- | --- |
| 1 | 写 `tools/catalog-import/emit_p3b.py`（数据源 = `build_p1b.py` 的 `SP_*` / `INDEX_ONLY` / `LEGACY` 表 + `03`，不重新 OCR） | 生成 6 个 CSV |
| 2 | 旧 CSV 归档到 `data/products/_legacy/`（**不删除**，git 留历史；D9 的删除属支线） | 归档目录 |
| 3 | 写入 `categories.csv`(6) · `families.csv`(22) · `management.csv`(22) · `standards.csv`(61+`revision`) · `standard-products.csv`(61) · `index-records.csv`(39)；`param-schema.csv` 按需追加 `rivet` | CSV |
| 4 | 落地 G1–G3、G5–G7、G9（生成器改动 + 闸门 + 类型） | 代码 |
| 5 | 运行 `npm run gen:products`（**P3-B 唯一一次闸门验证**）→ 修到 0 errors | 生成的 `.ts` + 闸门输出 |
| 6 | 跑计数/引用断言（§9） | 校验输出 |
| 7 | 交接 P3-C（models / specifications） | — |

回滚：`git checkout -- data/products src/data/products scripts`，零数据损失（旧 CSV 在 `_legacy/` 与 git 历史中）。

---

## 11. 待确认但不阻塞（不重开已冻结项）

1. `materials` 留空到业务给出 ASTM Grade ↔ GB 牌号对应（`06` Q-B5 已决议保留原页）。
2. SP 详情的最终 URL 模板（`03` §6 草案 `/products/<cat>/<family>/<sp>/`）在 P3-D 定稿。
3. SP 主图：128 张裁切 `pending_review`，P3-D 前人工选主图并写 `sp-assets.csv`。
4. `param-schema.csv` 是否需要 `rivet` 类型（`rivets` 族 2 条 SP）。
5. `gb-1220-stud`（`page=no`）保持 `draft`，不建页，等待标准归属确认（Q-B1 已关闭为 pending）。

---

## 12. 本轮变更记录

- **仅新增** `docs/catalog-rebuild/07-p3-data-model.md`（本文件）。
- **未改**：`data/products/**`、`src/**`、`scripts/**`、`astro.config.mjs`、`04`/`05`/`06`、URL / Sitemap / Schema / RFQ；未跑 `gen:products`、未跑 build、未重跑 OCR / 审计。
- 上游：`03`（`P2-FREEZE-1`）· `06` §0.2–§0.5 · `00` D1–D9 · `docs/PRODUCT-DATA.md`（现有数据层契约）。



