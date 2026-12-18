# 01 · P0 项目勘察与保护报告（v3 · 业务决策修订版）

> **版本**：v3 · 2026-12-17。v1（同日 P0 勘察原稿）的**客观数据结论全部保留、未被推翻**；v2 追加事实分层（§0）、改写 URL 原则（§3.2）、重编风险（§8）、将 P1 拆为 **P1-A / P1-B**（§9）；v3 追加业务方答复归档（§11 + `00-business-decisions.md`），据此调整 §2.2 / §3.2 / §6 / §8。
> **本轮边界**：只修订文档 + 落盘 4 份交付物的结构定义。**未执行** OCR / 依赖安装 / PDF 渲染 / `data/products/*.csv` 修改 / `src/**` 修改 / 页面与 URL 修改 / Sitemap·Schema·RFQ 修改 / 301 / 页面删除 / P2。
> **行内标注**：`[A]` 客观事实 · `[B]` 业务决策 · `[C]` 待 PDF 核验 · `[D]` 待业务确认。

---

## 0. 事实分层（阅读约定）

| 层 | 含义 | 措辞底线 |
| --- | --- | --- |
| **A · 客观事实** | P0 实测或文件读取所得，可复现 | 「实测」「已核实」 |
| **B · 业务决策** | 业务方 2026-12-17 确认的产品目录原则 | 「业务方确认」——**不得**写成技术已完成 |
| **C · 待 PDF 核验** | 产品身份 / 标准 / 型号 / 规格 / 尺寸 / 图片归属 | 「待 P1-A 证据」，禁止推测补齐 |
| **D · 待业务确认** | 供应能力、商务字段、旧 URL 搜索价值、对外身份口径 | 「待业务确认」，带 `decision_owner` |

---

## 1. `[A]` Astro 项目真实结构（已核实）

| 项 | 实测结果 |
| --- | --- |
| 框架 | Astro `^5.16.0`（锁文件 5.18.2）· `output: 'static'` · `trailingSlash: 'always'` · `site: https://fastener.bozemetal.com` |
| UI | React 19（询盘岛等）· Tailwind CSS 4 · sharp |
| 构建 | `npm run build` = `check:php` + `node scripts/astro-build.mjs`（**不可**退回裸 `astro build`：Windows 盘符大小写会致 CSS 被当孤儿资源删除） |
| 闸门脚本 | `gen:products` · `grep` · `budget` · `check:links` / `check:404` / `check:ai-source` / `tokens:verify` |
| 部署 | GitHub Actions（`deploy.yml`、`deploy-ftp.yml`）+ `scripts/deploy-ftp-ci.mjs`（basic-ftp）→ **FTP 主机**；**不是**旧任务书假设的 Cloudflare Pages，勘察未见 `wrangler.toml`。目录重构**不改动**部署方式 |
| 路径别名 | `@/* @layouts/* @components/* @assets/* @config/* @utils/* @data/* @lib/*` |
| 既有文档 | `docs/PRODUCT-DATA.md`、`docs/PRODUCT-MANUAL.md`、`docs/redirects-industries.md`、`HANDOFF.md`、`qa/` |

`src/pages/products/` 落点：`index.astro`（总览）· `[category]/index.astro`（分类）· `[category]/[family].astro`（族详情）· 5 张**手写**静态页（`astm-asme-` / `din-` / `iso-` / `grade-2-` / `grade-5-fasteners`）。

---

## 2. 现状产品数据：`[A]` 已核实事实 · `[B]` 是否仍作设计依据

### 2.1 `[A]` 现状（已核实，仅作事实记录）

- 唯一可编辑源 `data/products/*.csv`：`families.csv` 15 行（15 族，**全 published**）· `management.csv` 15 行（`moq/packaging/lead_time/price_*` **全空**）· `categories.csv` 6 行（screws / bolts / nuts / washers / `pins` 0 族 / `securing` 0 族）· `materials.csv`、`finishes.csv`、`standards.csv`、`param-schema.csv`、`sku-codes.csv`、`dimension-library.csv`、`dimensions/<family_id>.csv`（15 份）
- 生成物 `src/data/products/**`（BANNER，禁手改）+ `routes.json`；页面只从 `@data/products` 导入
- `docs/PRODUCT-DATA.md` 自述：**当前矩阵为占位测试数据**，客户未交付正式数据
- **尺寸来源**：`dimension-library.csv` 由 `scripts/gen-bossard-dimensions.mjs` 从 **Bossard 公开 Algolia 索引**抽取（标准公称值）；另有 `bossard-selection.csv`、`bossard-bn-map.csv`
- **疑似重复族**（事实记录）：`din-912` × 3（`hex-socket-head-cap-screw` / `hex-socket-head-cap-bolts-full-thread` / `hex-socket-head-cap-bolts`）· `din-933` × 2 · `din-7991` × 2 · `iso-7380-2|custom` 挂 `torx-flange-head-bolts`；`families.csv` 的 standards 取值仅 13 个 id，**无 GB 标准、无 ANSI/ASME 族**

### 2.2 `[B]` 业务方已确认的原则（2026-12-17）

1. **金海源是标准件基准**：金海源（JHY）为宝鸡钛紧固件制造商，其产品宣传册是本项目标准件产品体系的**核心资料来源**；新目录以金海源实际产品体系为基础重建。
2. **现状不再是设计依据**：当前网站的分类、产品族、页面数量、Bossard 尺寸库**均不得**作为新目录的设计依据。
3. **网站允许全面重构**：产品分类、产品族、产品详情页、产品数据模型、标准-型号-规格的组织关系、产品 URL 与页面结构，均可重新设计；现有产品页面**不是**必须保留的业务结构。
4. **覆盖范围须全量承接**：现有线上产品可以全部覆盖 → 必须建立**新旧产品覆盖矩阵**，识别：① 已有对应的旧产品；② 需调整名称/分类/族归属的旧产品；③ 金海源资料未明确覆盖、待业务确认的旧产品；④ 金海源新增、旧站没有的产品。
5. **数据来源纪律**：Bossard 数据**不是**金海源产品证据，其尺寸矩阵**不得继承**为正式规格；不得按相似标准/型号/行业惯例推测缺失规格；PDF 未覆盖即标「待确认」，不得静默补齐；**资料列出 ≠ 工厂已确认可供**。
6. **重要限定**：业务方确认「覆盖范围可以实现」**不等于** PDF 已提供全部规格证据 —— 未验证的规格一律为 `[C]` 待核验。
7. **对外身份口径 = BOZE**（D8）：全站对外一律以 BOZE 名义；JHY 企业名/商标/资质主体/素材水印不得出现。
8. **目录内容与图片可完整复制**（D2 / D4）：PDF 内产品信息、产品图、工程图允许复制复用（去除品牌标记），后期再替换自有实拍；**授权不再阻塞**，但图片↔产品的对应关系仍须核验。
9. **无搜索价值数据**（D1）：旧 URL 处理不依赖 GSC/GA4；新体系为全新标准体系，旧 URL 可保留 / 可删除 / 可并入新页面。
10. **商务字段口径已定**（D3）：MOQ 100 件起批 / 包装可定制 / 交期询盘商定 / 价格询盘商定。
11. 以上逐条见 `docs/catalog-rebuild/00-business-decisions.md`（业务口径确认台账 D1–D8）。

> 由 2.2 派生：§2.1 的 15 个族与 Bossard 矩阵，自本轮起仅作为 **`04-legacy-product-coverage.csv` 的旧侧输入**，不再作为新目录模板。

---

## 3. 现有路由与 URL：`[A]` 清单 · `[B]` 迁移原则（撤销「零重定向」假设）

### 3.1 `[A]` 现有产品区 27 条 URL（已核实）

| 类型 | 路由形态 | 条数 | 索引状态 |
| --- | --- | --- | --- |
| 产品总览 | `/products/` | 1 | 进 sitemap |
| 分类页 | `/products/<category_id>/` | 6（4 published + 2 draft：`pins`、`securing`，0 族） | published 进 sitemap；draft 输出 `noindex` 且被 sitemap 过滤 |
| 产品族页 | `/products/<category_id>/<family_id>/` | 15（全 published） | 全部进 sitemap |
| 手写静态页 | `/products/<slug>/` | 5 | 进 sitemap |

- 明细：`docs/catalog-rebuild/01-existing-url-inventory.csv`（27 行 = 总览 1 + 分类 6 + 族 15 + 手写静态页 5）
- **该 CSV 是旧 URL 的唯一输入**：`04` / `05` 均以其为旧侧全集；**不得删除、伪造或改动其已核实数据**；搜索价值类字段一律写入 `05`，**不回写**本文件
- `astro.config.mjs → redirects` 现状：仅 7 条 `/industries/*` 旧 URL（`noindex + canonical + meta-refresh` 静态存根，非 HTTP 301）——与产品区无关，保持不动

### 3.2 `[B]` URL 迁移原则（**撤销**此前「产品区零重定向＝长期固定纪律」的假设）

1. 现有 URL 是 **迁移资产**，必须先盘点 → 按新旧产品映射关系评估内容 → 再决定处理方式，而不是「一律不动」或「一律重定向」
2. 新目录可采用更合理的 URL 结构；**不得**为了减少 URL 数量而合并不同产品意图
3. 对有明确替代页面的旧 URL，提出 `redirect_301` **建议**；对无对应页面者，单独提出保留 / 落地页 / 下线等建议（`action`：`keep` / `update` / `redirect_301` / `keep_as_landing` / `remove_after_review` / `no_target`）
4. 禁止重定向链与循环；禁止把无关产品当跳转目标
5. **本轮与 P1-B 只输出建议**（`05-url-migration-plan.csv`），**不执行**任何重定向、不删除任何页面
6. **`[B]` 业务方确认无搜索价值数据**（D1，2026-12-17）：迁移判定不以 GSC/GA4/外链为依据，`05.search_value_evidence` 统一填 `not_required_by_business`；动作集放开为 `keep` / `update` / `redirect_301` / `keep_as_landing` / `remove_after_review` / `no_target`，仍禁止重定向链与循环、禁止合并不同产品意图、仍只建议不执行

---

## 4. `[A]` RFQ 实现位置及工作方式（重构期受保护，不修改）

- 链路：`[category]/[family].astro` → `FamilyInquiry.astro` → React 岛 `InquiryForm`（`client:load`，禁 `client:visible`）
- 产品上下文构建期 props 注入；规格上下文链接带 `#inquiry?sku=&standard=&thread=&length=`，岛在渲染/提交瞬间现读 `window.location.hash`（不缓存）
- 端点 `public/api/submit-inquiry.php`（+ `inquiry-admin.php`），文件名固定，构造前经 `npm run check:php`；配置 `src/config/site.ts → INQUIRY.endpoint`，空则降级 mailto；蜜罐 `website`；落盘 `.boze-secure/`（已 gitignore + robots Disallow）
- **5 张手写静态页与 4 张已发布分类页未挂 `InquiryForm`**（grep 无命中，仅 `jsonLd`）

---

## 5. `[A]` SEO / Sitemap / 结构化数据（迁移决策前保持不动）

- `@astrojs/sitemap`；`public/robots.txt` 指向 `sitemap-index.xml`；过滤按 `src/data/products/routes.json` 剔除 draft 族 / 空分类 / 空总览（当前 `draft` 与 `draftOverview` 为空）
- `BaseLayout.astro` 内置 `canonicalPath` + `jsonLd`
- 族页 JSON-LD：`ProductGroup` + `hasVariant[]` + `BreadcrumbList`；分类页：`CollectionPage` + `ItemList` + `BreadcrumbList`；**无 Offer / 价格 / 库存 / 评分**
- 可复用检查：`npm run check:ai-source`、`qa/ai-source-audit-2026-11-26.md`

---

## 6. `[A]` PDF 实测（PyMuPDF 1.28.2，逐页 36 DPI 渲染）

| 项 | 实测值 |
| --- | --- |
| 路径 | `标准模型/金海源产品宣传册.pdf`（旧任务书假设的 `_private/catalog/` 目录不存在） |
| 体积 / 页数 | **138.81 MB / 60 页** |
| 页面尺寸 | p1–40、p58–60 = 1021×737 pt（横向双栏）；p42–57 = 612×792 pt |
| 可提取文字 | **60/60 页文字层长度 0** → OCR 是唯一路径 |
| 嵌入图像 | p1–40、p58–60 每页 1 张整页 JPEG；p42–57 = 0 张 |
| **p41** | `syntax error: could not parse color space (521 0 R)`，渲染 ink=0.0 → 渲染失败页 |
| **p42–57（16 页）** | 无图无字 ink=0.0 → 真空白页 |
| 有效待处理 | 43 页可用 + p41 待抢救 + 16 页空白登记 |

`[B]` 已按业务答复归档（D5 / D6）：p42–57 按「原册即空白」默认登记、**不阻塞 P1**（如手上有纸质册可用印刷页码对照确认一次）；p41 在 P1-A 走降级抢救分支，成功则正常提取、失败落 `extraction-errors.json`；`standard.revision` 保留为**可选**字段，PDF 未标注写 `null`，**不作发布门禁**。

---

## 7. `[A]` Python / OCR 环境（P1-A 前置，本轮不安装）

| 组件 | 状态 |
| --- | --- |
| PyMuPDF | ✅ `1.28.2`（新代码用 `import pymupdf`） |
| Pillow | ✅ `12.3.0` |
| OpenCV / PaddleOCR / paddlepaddle / Pydantic | ❌ 均未安装 |
| 硬件 | 10 逻辑核 · RAM 15.4 GB · GPU 未探测 |
| Python 版本 | 可用（版本号待 P1-A 首步复核并写入 manifest） |

---

## 8. 风险清单（v2 重编号）

| # | 风险 | 等级 | 层 | 说明 |
| --- | --- | --- | --- | --- |
| R1 | 旧规格数据不得继承 | 高 | B | 现有 15 族规格源自 Bossard 公开索引，非金海源证据；P1-B 覆盖矩阵落地前不得作为新目录数据 |
| R2 | URL 迁移无搜索价值证据 | 低 | B | 业务方已确认无 GSC/GA4 数据（D1）；迁移以映射关系为准，`search_value_evidence=not_required_by_business`，风险转为「按映射判定是否失真」 |
| R3 | PDF 落位与体积 | 高 | A | 仍在 `标准模型/`（已加 gitignore），尚未移入 `_private/catalog/`（P1-A 第 1 步） |
| R4 | 旧站标准覆盖偏窄 | 中 | A | 旧站仅 13 个 standards id、无 GB、无 ANSI/ASME 族；与金海源目录体系差异可能很大 |
| R5 | 疑似重复族 | 中 | A | `din-912`×3、`din-933`×2、`din-7991`×2、`iso-7380-2\|custom`；转入 `04` 作映射候选，**禁止自动合并** |
| R6 | 手写静态页与族页意图重叠 | 中 | A | `/products/din-titanium-fasteners/` 等 5 页与生成族页并存，需在 `05` 中定夺 |
| R7 | 空分类 pins / securing | 低 | A | 0 族、noindex 空壳，`05` 中给出保留或下线建议 |
| R8 | p41 色彩空间异常 | 中 | A | 可能丢失 1 页产品内容，P1-A 走降级抢救分支并留痕 |
| R9 | p42–57 空白 16 页 | 低/中 | A | 实测文件内无内容（D5）；默认登记 `blank`，若确为缺页则相应产品记 `not_covered` |
| R10 | OCR 依赖未安装 + CPU 耗时 | 中 | A | PaddleOCR/OpenCV/Pydantic 待在 P1-A 安装锁版；44 物理页 ≈ 88 逻辑页 |
| R11 | **覆盖遗漏风险** | 高 | B | 不得因金海源分类方式不同而丢失旧站已有产品需求；由 `04` 覆盖矩阵逐条兜底 |
| R12 | 品牌元素残留 | 中 | B | 业务方确认目录内容可完全复制（D2/D4）；风险转为**必须清除 JHY 品牌标识**（企业名/商标/资质主体/水印），`supply_confirmation` 缺省 `listed_in_catalog` |
| R13 | 企业身份边界（JHY / BOZE） | 低 | B | **已裁决：对外一律 BOZE**（D8）；JHY 工厂/设备/产能/资质不得写成 BOZE 事实；不阻塞 P1-B 内部建模 |
| R14 | 部署为 FTP，无 Cloudflare Preview | 低/中 | A | 后续发布验收改为本地 `npm run preview` + FTP 灰度目录 |
| R15 | 商务字段落地 | 低 | B | 口径已定（D3）：MOQ 100 件起批 / 包装可定制 / 交期询盘商定 / 价格询盘商定；落 `management.csv` 与页面渲染需后续单独立项 |

---

## 9. 执行计划（v2 重写：P1-A / P1-B）

> 拆成两段的原因：**先拿证据，再建目录** —— P1-A 只产证据，不下产品结论；P1-B 只建模与映射，不改网站。

### P1-A · 金海源 PDF 数字化与证据提取

| # | 动作 | 产出 |
| --- | --- | --- |
| A1 | PDF 原件移入 `_private/catalog/`，保留原件，记录 SHA-256 与页数/体积校验 | `_private/catalog/金海源产品宣传册.pdf` |
| A2 | 锁定 Python / OCR 依赖版本，记录 Python 版本、OCR 模型版本、运行环境与硬件 | `tools/catalog-import/requirements.txt` + manifest 环境段 |
| A3 | 60 页全量渲染（150 DPI 预览 / 300 DPI OCR 图，单页处理及时释放内存）+ 页面检测与分类 | `manifest/pdf-manifest.json`、`page-classification.json`、`page-renders/` |
| A4 | 异常处理：p41 色彩空间降级抢救；p42–57 空白登记；失败落错误日志，**零静默丢页** | `manifest/extraction-errors.json`、`reports/blank-pages-report.md` |
| A5 | 双栏切分：中缝空白带投影 → 左右独立裁切 → 各自标题 / 标准号 / 印刷页码 → 左右各自成逻辑页 | `manifest/logical-pages.json`（`pdf_page_number` + `printed_page_number` + `panel_position`） |
| A6 | 提取：OCR 原文与坐标置信度（抽象 `OcrEngine` 接口）、图片走「渲染 + 区域裁切」、表格恢复行列结构（低置信标 `manual_review`）、型号原文 | `ocr/`、`images/`、`tables/` |
| A7 | 证据关联：页码 ↔ 图像区域 ↔ 表格区域 ↔ 提取产物，全部可回溯 | **`02-pdf-evidence-index.md`**（草稿 → 人工核验 → 冻结） |
| A8 | 数字化质量报告与 P1-A 验收 | `reports/pdf-extraction-report.md`、`image-inventory.csv`、`table-inventory.csv` |

**P1-A 验收**：60 页逐页有记录；每有效页有渲染状态；p41 与 p42–57 有显式记录；双栏正确分区；所有资产可回溯页码与 bbox；无静默丢页。
**P1-A 停止点**：只交证据与报告，**不生成任何产品结论、不建页面**。

### P1-B · 全新产品目录建模与覆盖分析

| # | 动作 | 产出 |
| --- | --- | --- |
| B1 | 由 `02` 证据识别金海源完整产品分类（形态为主分类，标准体系为交叉维度） | `03` 的 Category / Family 候选 |
| B2 | 建立 分类 → 族 → 标准产品 → 型号 → 规格 的关系模型（`sku` 可选） | `03-master-product-catalog.md` |
| B3 | 三态标注：PDF 已确认 / OCR 待核验 / 资料未覆盖；**禁止推测补齐** | `03` 的 `status` + 四项 confidence |
| B4 | 现有网站全部产品（15 族 + 5 张手写静态页的产品事实）与新目录**双向映射** | `04-legacy-product-coverage.csv`（允许一对多 / 多对一） |
| B5 | 识别新目录所需页面类型与 URL 结构 | `01` 后续补节 / 设计草案 |
| B6 | 27 条旧 URL 的迁移建议（只建议，不执行） | `05-url-migration-plan.csv`（27 条全覆） |

**P1-B 验收**：`04` 覆盖 `families.csv` 15 族与 5 张静态页的产品事实，无产品被压缩成一条；`05` 覆盖 27 条旧 URL 无缺行；`mapping_type` 与 `action` 未混用；所有 `verified` 记录可回溯 `evidence_id`。
**P1-B 停止点**：只交目录与建议，**不改 `data/products/*.csv`、不改 `src/**`、不改 URL、不执行 301**。

---

## 10. 变更记录

**v1 · 2026-12-17（P0 勘察）**
- 新增 `01-project-audit.md`、`01-existing-url-inventory.csv`；`.gitignore` 新增 `标准模型/金海源产品宣传册.pdf` 与 `_private/catalog/`
- 客观结论：27 条旧 URL、15 族全 published、Bossard 尺寸来源、RFQ 链路、PDF 60 页 / p41 异常 / p42–57 空白、OCR 依赖缺失
- 探针文件 `_p0probe.py` / `_p0probe.txt` / `_p0gen.txt` 已删除；未执行 build

**v2 · 2026-12-17（业务决策修订，本轮）**
- 新增 §0 事实分层；§2 增加 `[B]` 业务原则（金海源为基准、现状不作设计依据、覆盖全量承接、Bossard 非证据、资料列出≠可供）
- §3.2 **撤销**「产品区零重定向＝固定纪律」假设，改为「先盘点→评估→建议」；`01-existing-url-inventory.csv` **未改动任何数据行**
- §8 风险重编号 R1–R15（新增覆盖遗漏 R11、资料列出≠可供 R12、身份边界 R13 移出 P1-B 阻塞）
- §9 P1 整节重写为 **P1-A / P1-B** 两阶段
- 新增交付物（仅结构、字段与生成逻辑，**无数据**）：`02-pdf-evidence-index.md`、`03-master-product-catalog.md`、`04-legacy-product-coverage.csv`（仅表头）、`05-url-migration-plan.csv`（仅表头）、`README.md`（字段字典与纪律）
- 未执行：OCR / 依赖安装 / PDF 渲染 / CSV 数据修改 / `src/**` 修改 / URL 修改 / 301 / 页面删除 / P2

**v3 · 2026-12-17（业务答复归档）**
- 新增 `00-business-decisions.md`（D1–D8 决策台账）
- §2.2 追加口径：对外仅 BOZE、目录/图片可复制但不复制品牌、无搜索数据、商务字段取值
- §3.2 迁移判定改为以映射关系为准（`search_value_evidence=not_required_by_business`）
- §6 `revision` 降为可选；p41 / p42–57 默认按原册登记（不阻塞 P1）
- §8 风险重定级：R2 / R9 / R12 / R13 / R15 降级并改述
- §11 改写为「答复归档 + 残留待确认」
- 未执行：OCR / 依赖安装 / PDF 渲染 / CSV 数据修改 / `src/**` 修改 / URL 修改 / 301 / 页面删除 / P2

**v4 · 2026-12-17（P1-A 验收通过 + P1-B v1 建模）**
- P1-A 只读验收：**PASS WITH NOTES**（`data/catalog-staging/reports/p1a-final-acceptance.md`）；证据底座冻结（不再重跑 OCR/渲染）
- 业务裁决：p41 按混合面板处理（DIN 9021 + DIN 127）；10 张表 OCR 空块保留原图；印刷页码 `none` 更正为 18；状态词定义在 P1-B 文档统一
- P1-B v1 交付：`03-master-product-catalog.md`（6 类 / 22 族 / 61 个有详情页标准产品 + 18 个仅索引列出）、`04-legacy-product-coverage.csv`（141 行）、`05-url-migration-plan.csv`（27 条全覆盖）；新增脚本 `analyze_p1b.py` / `build_p1b.py`
- 关键发现：p3/p4 为标准索引页，印刷页 ~78–109 对应物理页 p42–57（**源 PDF 空白**）→ ASME / ISO 详情页缺失，仅索引列出（`not_covered`）
- 未执行：`data/products/*.csv`、`gen:products`、`src/**`、URL/301、页面修改

---

## 11. 业务资料状态（v3 · 答复归档）

**已答复（`[B]`，详见 `00-business-decisions.md` D1–D8）**

| 原问题 | 答复 | 落地 |
| --- | --- | --- |
| D1 旧 URL 搜索价值数据 | 全新标准体系，旧 URL 可保留 / 可删除 / 可并入新页面 | 迁移判定以映射关系为准，`search_value_evidence=not_required_by_business` |
| D2 资料列出 ≠ 可供 | 可以完全复制，但不复制品牌信息 | `supply_confirmation` 缺省 `listed_in_catalog`；JHY 品牌元素一律不复制 |
| D3 商务字段 | MOQ 100 件起批 / 包装可定制 / 交期询盘商定 / 价格询盘商定 | 口径已定；落 CSV 与页面渲染后续单独立项 |
| D4 图片与工程图授权 | 完全复制复用，后期再实拍 | 授权不再阻塞；图片↔产品对应关系仍须核验 |
| D5 p41 / p42–57 | 反问「PDF 不是给了吗」 | 已说明：文件内 p42–57 无内容、p41 色彩空间异常；默认按原册登记，不阻塞 P1 |
| D6 revision | 反问「有必要吗」 | 保留为可选字段，未标注写 `null`，不作门禁 |
| D7 15 族承接优先级 | 反问「想表达什么」 | 已解释；默认 15 族 + 5 静态页主题全部视为需承接，映射后逐条确认 |
| D8 对外身份口径 | BOZE | 全站对外仅 BOZE；JHY 企业名 / 商标 / 资质主体不得出现 |

**一、残留待确认（不阻塞 P1-A）**
1. p42–57 是否确为原册空白（可选：用纸质册印刷页码对照）
2. P1-B 覆盖矩阵产出后，`not_covered_pending_business` 行需逐条业务确认（D7）
3. 商务字段落 `management.csv` + 页面渲染区块的实现时机（默认排到 P6 前单独立项，D3）
4. P1-B 后是否设业务评审冻结点（覆盖矩阵签字）再进 P2

**二、待裁决（仍开放）**
1. PDF 移入 `_private/catalog/` 的执行时机（P1-A 第 1 步 vs 现在就做）
2. 5 张手写静态页与 2 个空分类的默认倾向（保留落地页 vs 允许下线）
3. 无对应新页的旧 URL 是否允许「保留原页 + 标注升级中」


