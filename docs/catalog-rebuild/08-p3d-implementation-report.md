# 08 · P3-D 实施报告（生成器改造 + 新目录页面落地）

> 基准 `P2-FREEZE-1` · 数据来自 P3-B/P3-C（`data/catalog-staging/p3/`）。
> 结论：**新目录已由正式数据生成并构建通过**（`npm run gen:products` 0 errors；`npm run build` **168 pages / Complete!**）。

## 1. 实际修改文件

| 类别 | 文件 | 说明 |
| --- | --- | --- |
| 生成器 | `scripts/gen-products.mjs` | 读 `standard-products.csv`/`models.csv`/`specifications/*.csv`/`index-records.csv`/`sp-assets.csv`；新增产物 `standard-products.ts` `sp-models.ts` `sp-specs.ts` `index-records.ts`；routes.json 并入 SP 路由；**放宽 E015/E022 → W003**；新增门禁 **E037–E045**（注：E036 已存在＝family/category 同名冲突，故编号从 E037 起） |
| 页面 | `src/pages/products/[category]/[family]/[sp].astro` | **新增** SP 详情页（60 页）：名称 / 标准+版本 / 分类+族 / 来源页码 / 规格状态说明 / RFQ（复用 `FamilyInquiry`，不改岛与后端）/ `Product`+`BreadcrumbList` JSON-LD（无 Offer/价格/库存） |
| 页面 | `src/pages/products/[category]/[family].astro` | 追加「Standard products in this family」SP 列表（读 `spsByFamily`/`spPath`） |
| 数据 | `data/products/{categories,families,management,standards,param-schema}.csv` | **旧行保留** + 追加新行（旧 CSV 已备份到 `data/products/_legacy_pre_p3d/`） |
| 数据 | `data/products/{standard-products,index-records,models}.csv`、`specifications/*.csv`(61)、`sp-assets.csv`(表头) | 新增 |
| 脚本 | `tools/catalog-import/switch_data_source.py` | 幂等的数据源切换脚本（备份只首次执行；合并去重；`rivets` 族改名） |

**两处必须说明的偏差**
1. **`family_id` 冲突**：`P2-FREEZE-1` 中 category `rivets` 与 family `rivets` 同名 → E036 拦下。保留 category=`rivets`，**family 改为 `solid-rivets`**（展示名仍 Rivets）。URL `/products/rivets/solid-rivets/<sp>/`。
2. **`plain-washers` 同名**：新目录族 id 与旧站 15 族之一重名 → 由**旧行承接新 SP**（不新增重复族），`/products/washers/plain-washers/` 同时承载旧矩阵与新 SP 列表。

## 2. 数据接入结果（data/products/）

`categories` 8（旧 6 + studs/rivets）· `families` **36**（旧 15 + 新 21；plain-washers 合并）· `management` 36（新族全 `draft`）· `standards` **89**（旧 44 + 新 45，旧行补 `revision`）· `param-schema` 29（追加 `rivet` 类型）· `standard-products` **61** · `index-records` **39** · `models` **681** · `specifications` **61 文件 / 439 行** · `sp-assets` 表头（0 行）。

## 3. 生成与构建

- `npm run gen:products`：**0 errors**；`families 36 / standards 89 / sp 61(page=yes 60；draft 60) / records 39 / models 681 / specs 439`；WARN：W001（新族缺主图）+ W003（无矩阵的新族改由 SP 列表渲染）。
- `npm run build`：`check:php` OK（两个 PHP 文件 parsed clean）→ **168 pages / Complete!**，无 error。
- 产物计数：**SP 页 60**、**族页 36**（15 旧 + 21 新）、分类页 6（`/products/<cat>/`）+ 5 张静态产品页仍生成；旧族页（如 `hex-socket-head-bolts-fully-threaded`）**仍在**。
- Sitemap：`sitemap-0.xml` 不含任何新 SP（draft）→ `sitemap_has_new_sp=0`；旧 published 族仍在 sitemap。
- SP 页抽样（`din-912`）：`id="inquiry"` 存在、`noindex` 存在（draft）、JSON-LD 中 **`"offers"/priceCurrency/"price"` 命中 0**。

## 4. 旧系统兼容性

| 项 | 结果 |
| --- | --- |
| 旧页面 | 15 个旧族页 + 5 张静态页 + 2 个旧空分类目录（pins/securing 未出页，因 0 族）保持可访问 |
| RFQ | `submit-inquiry.php`/`inquiry-admin.php`/`INQUIRY.endpoint`/`InquiryForm.tsx` **未改**；`check:php` 通过；SP 页复用 `FamilyInquiry`（`id="inquiry"` 存在） |
| 生成器旧闸门 | E000–E035 全保留；仅 E015/E022 对「有 SP 的族」降级为 W003 |
| 未动全局 | `global.css`、`BaseLayout`、`SiteHeader/MegaMenu/SiteFooter/CookieConsent/BackToTop`、`astro.config.mjs`、Sitemap 配置 |
| 旧 CSV | **未删除**（备份在 `_legacy_pre_p3d/`）；`bossard-*` / `dimension-library` 未用于新目录 |

## 5. 遗留问题

1. **sp-assets.csv 为空**：128 张 OCR 裁切不作商业图（按规则不分配）→ 新 SP 页无图，P3-E 前建议选主图；页面当前不渲染图片区块（不造假图）。
2. **新族/SP 全 `draft`**：页面 noindex、不进 sitemap；P3-E 需切 `publication=published`（SP）与 `management.status=published`（族）后才可索引。
3. **新族无目录图片**（W001 21 条）：族页/分类卡片无主图。
4. `families.description` 自动文案「1 standard products」等复数措辞待润色。
5. 681 型号 / 439 规格全 `pending_review`，SP 页只显示计数与「规格待核验」说明，未渲染规格表（符合门禁）。
6. `gb-1220-stud` 无页面（page=no）、`solid-rivets` 为新 id（与 03 的 `rivets` 差异需同步到文档口径）。

## 6. P3-E 上线验收清单

1. 主图：为 60 个 SP 选图 → 写 `sp-assets.csv`（`image_path` 指向 `public/...`）→ 重跑 `gen:products`。
2. 发布开关：将 60 条 `standard-products.publication` 改 `published`；新 21 族 `management.status` 改 `published`；重跑 `gen:products` + `build`。
3. Sitemap 复核：`sitemap-0.xml` 应新增 60 SP + 21 族；draft 路由不再出现。
4. 抽查 5 个 SP 页：H1/标准号/面包屑/RFQ/JSON-LD（无 Offer）。
5. 旧 URL 决策（D9 支线，另行授权）：旧 15 族 + pins/securing + 5 静态页保留或下线。
6. `astro check` 存量 error 清单与新页面 0 新增项对比。
7. 移动端抽查族页 SP 列表与 SP 页版式。

---

## 7. P3-D2（版式对齐旧族页）

**动因**：用户要求 SP 详情页必须像旧族页 `/products/screws/hex-socket-head-cap-screw/`，不能是纯文本。

| 项 | 内容 |
| --- | --- |
| 新组件 | `src/components/sections/product-sp/SpHero.astro`（镜像 FamilyHero：面包屑 + `ProductFigure` 方形主图 + H1 + 标准行 + 描述 + 属性列表 + Request a quote CTA）· `SpDesignations.astro`（镜像 FamilySpecTable：`<details open>` 卡片 + 静态表 + 行末 mail 图标 → `#inquiry?sp=<sp_id>&designation=<x>`）· `SpCatalogueExtract.astro`（`raw_cell` 摘录表，仅 3 个 SP 有） |
| 图片 | `tools/catalog-import/build_sp_assets.py`：61/61 SP 均有候选 → 选 1 主图（`product_photo` > `technical_drawing` > `other`）+ 最多 2 gallery，转 webp（长边 ≤900）写入 `public/images/products/sp/<SP_ID>-NN.webp`，共 **116 张**；`data/products/sp-assets.csv` 116 行（含 `asset_id / source_evidence / image_role / verification_status / notes`，全部 `pending_review`）。旧族页素材未受影响（`assets.mjs` 扫描跳过子目录） |
| 页面 | `[sp].astro` 改为 `SpHero` → `SpDesignations`（681 条 designation 按 SP 展示，整表标 *catalogue source · pending verification*）→ `SpCatalogueExtract`（439 条 raw cell，仅 3 SP，标 *not verified as supply dimensions*）→ `FamilyInquiry` |
| 证据标注 | 主图下方 `Catalogue image · source page N · pending verification`；属性列表含 `Verification: pending review`；无 Offer/价格/库存/供货声明 |
| 验证 | `gen:products` 0 errors；`build` **168 pages Complete!**；`din-912` 页实测：图片 1、Designations 表 1、`#inquiry?sp=din-912` 链接存在、`id="inquiry"` 存在、H1 唯一 |
| 口径 | 裁切图为目录资料图（非 BOZE 实拍），页面已标注来源与待核验；designation / raw cell 一律不作已确认规格 |
