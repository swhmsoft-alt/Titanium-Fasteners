BOZE Fastener 产品中心重建项目
这次我建议不要给 Cline 一条简单的“解析 PDF 并生成产品页面”的指令，而是给它一套完整的、可以分阶段执行和验收的工程任务书。

项目目标已经明确：

**以《金海源产品宣传册.pdf》为唯一产品目录数据源，重建 BOZE Fastener 的产品数据体系，并最终替换现有产品分类和产品详情页。**

目标网站：[fastener.bozemetal.com](https://fastener.bozemetal.com/)

技术环境沿用现有项目：

- Astro 5.x / SSG
- React 19（仅在现有项目确实需要时使用）
- Tailwind CSS 4
- Cloudflare Pages
- Cline 执行开发任务
- JSON 作为产品数据主档

这不是新建一个独立网站，也不是简单地把 PDF 转换成 HTML。

## **一、先确定工程原则**

我建议采用以下五条硬约束：

1. PDF 是产品目录的原始证据，不能让 AI 根据行业常识补充不存在的数据。
2. 产品数据与网站页面分离，JSON 是唯一产品数据源。
3. 产品识别、规格提取、图片提取必须相互关联，并保留 PDF 页码。
4. 旧网站产品分类和详情页可以重建，但必须先建立 URL 迁移清单。
5. 未通过数据审核的产品不得进入正式发布数据集。

还有一个身份边界：PDF 中的 JHY（金海源）企业信息、工厂照片、生产能力和资质，不得直接转换成 BOZE 的企业事实。产品目录数据可以作为 BOZE 产品供应体系的依据，但产品实际制造主体、资质归属和供应关系需要单独确认。

## **二、完整工程流程**

## **BOZE Fastener Product Center Rebuild**

完整交付链路 · 8 个阶段

1. **项目勘察与保护**

   不修改线上网站

   检查 Astro 项目、现有 URL、产品数据、组件、RFQ 和 PDF 环境。
2. **PDF 全量解析**

   页面检测、文字提取、图片提取、表格识别、页面分类。
3. **产品实体识别**

   识别 GB、DIN、ANSI/ASME、ISO 等标准产品，区分产品、标准和规格。
4. **产品数据库构建**

   产品主档、规格数据、图片资源、标准关联、来源证据。
5. **数据质量审核**

   数字核验、图片匹配、重复检测、缺失数据、异常数据报告。
6. **新产品信息架构**

   产品分类、产品系列、详情页、标准索引、URL 迁移规划。
7. **Astro 网站重建**

   分类页、详情页、规格表、图片、RFQ、SEO Metadata。
8. **发布验收**

   静态构建、URL 检查、旧 URL 重定向、结构化数据、Sitemap。

关键是：前五个阶段完成后，应该已经得到一套独立、可复用的产品数据库。即使暂时不重建网站，产品数据也已经具有独立价值。

## **三、针对这份实际 PDF，有一个必须写进任务书的技术要求**

我进一步检查了原始文件，而不只是根据页面截图推断。

**PDF 实际检测结果**

# **60**

PDF 物理页数

# **145.56 MB**

文件大小

# **0**

抽查页面可提取原生文字数量

# **42–57**

发现疑似空白的连续页面

**实际技术判断**

- PDF 前 41 页及末尾部分页面主要是整页 JPEG 图片。
- 抽查的页面没有可用的原生文本层。
- PDF 中间第 42–57 页渲染结果为空白，需要作为异常单独报告。
- 因此必须以页面渲染和 OCR 为核心，不能依赖普通 PDF 文本提取。

这也意味着：之前设想的“直接提取文字、表格和图片”需要调整为：

**页面渲染 → 页面分区 → OCR → 表格识别 → 图片区域裁切 → 产品实体关联。**

另外，产品页面通常左右并排展示。必须识别左右两个产品区域，不能把一张双栏页面直接当成一个产品页面。

这两个问题如果不提前解决，后面的产品数据库很容易发生错配。

# **四、交给 Cline 的完整工程任务书**

下面这份可以直接交给 Cline。要求它先勘察现有项目，再分阶段实施，不能跳过数据验收直接改网站。

# BOZE Fastener 产品中心重建项目

## Cline 完整工程实施任务书

**项目名称：** BOZE Fastener Product Catalog Digitization & Website Rebuild

**目标网站：** [https://fastener.bozemetal.com/](https://fastener.bozemetal.com/)

**产品目录原件：** 标准模型/BOZE Fastener 产品中心重建项目.md （约145.6MB，60个PDF物理页面）

**技术栈：** Astro SSG / React / Tailwind CSS / Cloudflare Pages

---

# 0. 项目目标与执行边界

本项目以《金海源产品宣传册.pdf》为产品数据源，建立完整的钛紧固件产品数据库，并以此为基础重建 BOZE Fastener 网站的产品分类体系和产品详情页。

最终目标：

1. 识别 PDF 中全部独立标准产品。
2. 建立统一的产品分类和产品系列。
3. 提取产品名称、标准编号、标准版本、产品图、工程图和尺寸参数。
4. 建立结构化 JSON 产品数据库。
5. 将产品数据库接入现有 Astro 网站。
6. 重建产品分类页和产品详情页。
7. 保留并正确迁移现有有效 URL。
8. 保留现有 RFQ 功能。
9. 生成完整的 SEO Metadata、Canonical、Sitemap 和必要的 301 重定向。

## 0.1 强制执行原则

- PDF 是产品数据的原始证据。
- 禁止根据行业常识补充 PDF 没有提供的产品规格。
- 禁止猜测材料、等级、公差、尺寸和表面处理。
- 不允许将不同标准产品仅因为名称相似就合并。
- 不允许将不同标准版本视为同一个标准版本。
- 产品尺寸数据必须保留原始数值和单位。
- 所有产品、规格和图片必须能够追溯到 PDF 物理页码及印刷页码（如果存在）。
- AI 识别结果必须与 OCR 原始结果分开保存。
- 未审核数据不得自动发布。
- 不得把 JHY（金海源）的工厂、设备、认证、生产能力和企业身份描述成 BOZE 自身事实。
- 不得直接覆盖线上网站现有产品数据。
- 不得未经 URL 迁移规划批量删除旧页面。

## 0.2 项目执行方式

分阶段执行。

每个阶段结束后：

1. 生成实际交付文件。
2. 生成阶段报告。
3. 列出异常和未解决问题。
4. 明确下一阶段是否具备执行条件。

禁止一次性执行全部工程。

---

# 1. P0：现有项目勘察与保护

本阶段只读，不修改网站。

## 1.1 检查现有 Astro 项目

检查：

- package.json
- astro.config.mjs
- tsconfig.json
- src/pages/
- src/components/
- src/content/
- src/data/
- public/
- 现有产品 JSON 或 TypeScript 数据
- 产品分类页面
- 产品详情页
- RFQ 组件
- Header 和 Footer
- SEO Metadata 组件
- Sitemap 配置
- Redirect 配置
- 现有 JSON-LD

不要假设以上目录全部存在。

根据实际项目结构建立现状报告。

## 1.2 建立现有 URL 清单

扫描现有产品页面和分类页面。

输出：

docs/catalog-rebuild/01-existing-url-inventory.csv

字段：

- url
- page_type
- product_name
- category
- standard
- data_source
- has_rfq
- canonical
- sitemap_status

记录现有 URL，不做删除或修改。

## 1.3 检查 PDF 文件

用户将原始文件放置于：

\_private/catalog/金海源产品宣传册.pdf

此目录必须加入 .gitignore。

禁止将 145MB 原始 PDF 放进 Astro public 目录或部署产物。

如果文件不存在，停止 PDF 处理并明确提示用户提供本地路径。禁止自行寻找其他 PDF 替代。

## 1.4 交付物

docs/catalog-rebuild/01-project-audit.md

docs/catalog-rebuild/01-existing-url-inventory.csv

本阶段完成后停止，汇报项目结构、数据现状和风险。

---

# 2. P1：PDF 全量解析系统

建立独立 Python 工具，不依赖 Astro 网站运行。

建议目录：

tools/catalog-import/

\_private/catalog/

data/catalog-staging/

docs/catalog-rebuild/

## 2.1 技术依赖

优先使用：

- Python 3.11 或项目环境兼容版本
- PyMuPDF：PDF 页面读取及渲染
- Pillow：图像处理
- OpenCV：页面分区、表格网格和图片区域检测
- PaddleOCR：中英文 OCR 和表格结构识别
- Pydantic：数据结构验证

依赖必须锁定版本，记录 Python 版本、模型版本和运行环境。

OCR 引擎采用可替换接口，不要让业务代码直接依赖某一个 OCR 实现。

先检测本机 CPU、内存和 GPU 环境。优先支持 CPU 运行，GPU 作为可选加速。

不要在没有必要的情况下安装大型深度学习环境。

## 2.2 PDF 页面检测

对全部 60 个物理页面执行检测。

需要检测：

- 页面尺寸
- 页面方向
- 页面是否为空白
- 页面是否包含嵌入图像
- 页面是否包含可提取文字
- 页面渲染是否成功
- 页面图像分辨率
- 是否存在异常色彩空间
- 页面是否存在左右双栏排版

特别注意：

已知该 PDF 的部分页面是整页 JPEG 图像，不存在可用的原生文字层。

此前检测还发现：

- PDF 第 1–41 页主要是整页图片。
- PDF 第 42–57 页在抽样渲染中显示为空白。
- PDF 第 58–60 页存在整页图片。
- 第 41 页曾出现图片色彩空间解析错误。

必须重新对全部页面进行实际渲染验证，不得直接认定上述异常页面可以忽略。

如果页面渲染失败，保留原始页并输出异常日志。

## 2.3 页面渲染

所有有效页面统一生成：

- 150 DPI 预览图
- 300 DPI OCR 图
- 必要时 400 DPI 高清表格裁切图

文件命名：

pdf-page-001.jpg

pdf-page-002.jpg

...

禁止一次性将全部高清图片载入内存。

采用逐页处理、及时释放内存的方式。

## 2.4 页面分类

建立页面分类：

- cover
- contents
- company_profile
- certification
- material_properties
- marking_guide
- manufacturing_process
- standard_product
- technical_table
- appendix
- blank
- unknown

每个页面必须保存分类结果和置信度。

## 2.5 双栏页面识别

本 PDF 中存在左右两个产品页面并排的版式。

必须支持：

1. 检测页面有效内容区域。
2. 检测中间分隔区域。
3. 将左右区域独立裁切。
4. 识别每个区域的标题。
5. 识别每个区域的标准编号。
6. 识别印刷页码。
7. 将左右区域分别作为独立的逻辑页面记录。

注意：

PDF 物理页码不等于印刷页码。

必须同时保存：

- pdf_page_number
- printed_page_number
- panel_position（left/right/full）

不得将左右两种产品合并为一个产品实体。

不得假设每一页都一定是左右双栏。根据页面实际内容判断。

## 2.6 OCR 提取

对有效页面和逻辑页面进行 OCR。

分别保存：

- 原始 OCR 文本
- 文字坐标
- 文字识别置信度
- 语言
- 页面区域
- OCR 引擎及模型版本

文件：

data/catalog-staging/ocr/

禁止直接使用 AI 改写后的文本覆盖 OCR 原文。

## 2.7 图片提取

识别并裁切：

- product_photo
- technical_drawing
- dimension_diagram
- manufacturing_photo
- certification_image
- other

每张图片记录：

- asset_id
- source_pdf_page
- printed_page_number
- panel_position
- bounding_box
- asset_type
- original_filename
- image_width
- image_height
- image_hash

产品实物图与工程图必须分开保存。

对于整页扫描 PDF，不要仅依赖 get_images() 提取图片。优先通过页面渲染和区域裁切获取图片。

保留原始裁切图，不要只保存压缩后的 WebP。

## 2.8 表格提取

重点识别尺寸规格表。

技术路线：

1. 检测表格区域。
2. 输出高清表格裁切图。
3. OCR 识别表头和单元格。
4. 识别行列结构。
5. 输出 CSV 和 JSON。
6. 保留原始表格图片。
7. 保存单元格位置和 OCR 置信度。

必须支持：

- 横向尺寸表
- 纵向参数表
- 合并单元格
- 多级表头
- 最小值 / 最大值
- 公差
- 多种规格型号
- 中英文混合表格

不能将 OCR 输出的一串文字直接当作规格表。

对于无法可靠识别的表格，标记为 manual_review。

## 2.9 P1 输出

data/catalog-staging/

├── manifest/\
│   ├── pdf-manifest.json\
│   ├── page-classification.json\
│   ├── logical-pages.json\
│   └── extraction-errors.json\
│\
├── page-renders/\
│\
├── ocr/\
│\
├── images/\
│\
├── tables/\
│\
└── reports/\
├── pdf-extraction-report.md\
├── blank-pages-report.md\
├── image-inventory.csv\
└── table-inventory.csv

P1 验收：

- 60 页全部有检测记录。
- 每个有效页面有渲染状态。
- 空白页和异常页有明确报告。
- 双栏页面正确分区。
- 所有提取资源能够追溯原始页码。
- 无静默丢页。

完成后停止，报告实际处理结果。

---

# 3. P2：产品实体识别与分类

本阶段将 OCR 和图片数据转化为产品实体。

禁止直接生成 Astro 页面。

## 3.1 建立产品实体识别规则

产品实体必须至少包含：

- 产品标准编号
- 产品标准版本
- 产品英文名称或可确认的产品名称
- 产品结构类型
- 来源页面

识别标准体系：

- GB / GB-T
- DIN
- ANSI / ASME
- ISO
- 其他实际出现的标准

标准编号与产品类别是两个不同维度。

例如：

DIN 933 和 ISO 4017 都可能属于 Hex Head Bolts，但必须分别保留标准实体。

除非原始资料明确证明等效关系，否则不得自动合并。

## 3.2 产品分类原则

建立两套独立的分类维度：

A. 产品形态分类：

- Bolts
- Screws
- Nuts
- Washers
- Studs & Threaded Rods
- 其他经目录证实的产品类别

以上只是候选项，必须根据 PDF 实际产品确定。

B. 标准分类：

- GB
- DIN
- ANSI / ASME
- ISO
- Other Standards

标准分类可以作为产品筛选和关联入口，但不能代替产品形态分类。

不要根据目录的标准排列顺序直接生成网站产品分类。

## 3.3 产品系列识别

例如：

- Hex Head Bolts
- Fully Threaded Hex Head Bolts
- Hexagon Socket Head Cap Screws
- Hexagon Cap Nuts
- Plain Washers

必须区分：

- 产品类别
- 产品系列
- 标准产品
- 规格型号

一个产品的 M6、M8、M10 等尺寸通常属于同一个标准产品的规格选项，而不是多个独立产品页面。

不同结构、不同标准、不同产品用途不能仅为了减少页面而合并。

## 3.4 重复产品检测

建立重复检测机制。

检测维度：

- 标准编号
- 标准版本
- 产品名称
- 产品结构
- 尺寸范围
- 工程图
- 图片指纹

重复检测只能提出候选，不得自动删除。

输出重复产品候选清单，等待审核。

## 3.5 产品数据置信度

分开记录：

- identity_confidence
- title_confidence
- specification_confidence
- image_mapping_confidence

置信度必须来自实际识别结果和证据，不得由 AI 随意编造。

## 3.6 P2 输出

data/catalog-staging/products/

├── product-candidates.json\
├── category-candidates.json\
├── standards.json\
├── duplicate-candidates.json\
└── product-identification-report.md

本阶段重点验收：

1. 独立产品总数。
2. 产品类别数量。
3. 产品系列数量。
4. 标准体系分布。
5. 重复产品候选数量。
6. 无法识别的产品数量。

---

# 4. P3：建立正式产品数据库

采用 JSON 作为产品主数据格式。

数据结构必须稳定、可扩展、可验证。

建议：

data/catalog-staging/database/

├── categories.json\
├── standards.json\
├── products.json\
├── specifications/\
├── assets.json\
└── schema/

## 4.1 Product Schema

每个产品至少包括：

{\
"id": "din-933-hex-head-bolts",\
"slug": "hex-head-bolts-fully-threaded",\
"name": "Hex Head Bolts Fully Threaded",\
"category_id": "bolts",\
"product_family": "hex-head-bolts",\
"standard": {\
"code": "DIN 933",\
"revision": null\
},\
"description": null,\
"material_grades": [],\
"surface_finishes": [],\
"thread_types": [],\
"size_range": {},\
"specification_file": "specifications/din-933.json",\
"assets": [],\
"source": {\
"pdf_page": null,\
"printed_page": null,\
"panel": null\
},\
"verification": {\
"identity": "pending",\
"specifications": "pending",\
"images": "pending",\
"overall": "pending"\
},\
"publication_status": "draft"\
}

注意：

以上是结构示范。

不能将 DIN 933 的现有网站信息自动当成 PDF 已经确认的数据。

## 4.2 Specification Schema

规格表必须支持：

- 参数名称
- 参数符号
- 单位
- 规格型号
- 数值
- 最小值
- 最大值
- 公差
- 原始单元格内容
- 来源页码
- 核验状态

禁止将不同单位的数据直接混合。

禁止将最大值和最小值错误地当作同一个数值。

保留原始字符串，以便纠正 OCR 错误。

## 4.3 Asset Schema

每个产品可以关联多张图片。

图片类型：

- product_photo
- technical_drawing
- dimension_diagram

每张图片必须有：

- asset_id
- product_id
- source_pdf_page
- printed_page
- file_path
- type
- verification_status

没有确认关联关系的图片进入待审核资源池。

## 4.4 数据校验

使用 Pydantic 或 JSON Schema。

至少实现：

- ID 唯一性
- slug 唯一性
- 标准编号格式检查
- 数值类型检查
- 单位检查
- 图片文件存在性
- JSON 引用关系检查
- 来源页码完整性
- 产品规格表结构检查
- 分类 ID 有效性

产品身份、规格、图片审核状态不能相互替代。

## 4.5 数据状态

统一使用：

- extracted
- normalized
- pending_review
- verified
- published
- rejected

只有 verified 的产品才允许进入正式发布数据集。

---

# 5. P4：数据审核系统

本阶段不要求开发复杂后台。

先建立可人工审核的数据包和报告。

## 5.1 审核清单

输出：

docs/catalog-rebuild/04-product-review\.csv

字段：

- product_id
- product_name
- standard
- source_page
- image_status
- drawing_status
- table_status
- identity_status
- specification_status
- review_notes
- publication_status

## 5.2 重点审核

A. 产品身份

确认标准编号、产品名称、结构图对应关系。

B. 图片

确认实物照片和工程图是否属于同一个产品。

C. 尺寸

对照原始表格检查所有数字、单位、最大值、最小值、公差。

D. 产品重复

确认相同产品是否在不同标准中重复出现。

E. 材料

只允许使用有来源依据的材料和等级。

## 5.3 质量门禁

出现以下问题的产品不得发布：

- 标准编号无法确认。
- 产品身份无法确认。
- 规格表存在未解决的关键数字错误。
- 图片对应关系不明确。
- 材料或表面处理被 AI 推测。
- 原始数据来源无法追溯。

P4 完成后，输出已审核产品数据库。

---

# 6. P5：产品信息架构和 URL 迁移规划

在开始修改 Astro 页面之前完成。

## 6.1 建立新产品分类

以产品形态为主分类。

标准体系作为交叉维度。

最终分类必须依据已审核产品数据，而不是预先固定。

## 6.2 产品详情页原则

一个明确的标准产品实体对应一个产品详情页。

规格尺寸作为详情页内的规格表。

不为同一个产品的 M6、M8、M10 等尺寸分别生成重复页面。

不同标准产品不能在没有依据的情况下合并。

## 6.3 URL 规划

优先评估保留现有有效 URL。

建立：

docs/catalog-rebuild/05-url-migration.csv

字段：

- old_url
- new_url
- product_id
- action
- redirect_status
- reason

action：

- keep
- update
- redirect_301
- remove_after_review

规则：

1. 同一产品尽量保留旧 URL。
2. 产品分类改变时评估分类 URL。
3. 新旧产品一一对应时允许 301。
4. 没有真实替代产品时，不得强制重定向到不相关产品。
5. 不允许产生重定向链。
6. 不允许产生循环重定向。
7. 未完成 URL 映射不得删除旧页面。

## 6.4 SEO 信息架构

每个产品页面至少规划：

- 唯一 H1
- 唯一 Title
- Meta Description
- Canonical
- Breadcrumb
- Product Schema（仅输出有证据支持的属性）
- 内部链接
- 分类归属
- 相关标准关联

不得虚构库存、价格、交货时间、认证或生产能力。

---

# 7. P6：Astro 产品中心重建

只有 P0–P5 验收通过后才允许实施。

## 7.1 先检查现有代码

复用现有：

- Header
- Footer
- Layout
- SEO 组件
- Breadcrumb
- RFQ
- 表单处理
- 设计系统

不重复创建已有功能。

不无故更换框架。

不迁移到 WordPress。

不改变现有 Cloudflare Pages 部署方式。

## 7.2 数据接入

产品数据作为唯一数据源。

根据现有 Astro 项目架构选择合适的数据位置。

禁止在 Astro 页面组件中重复硬编码产品规格。

## 7.3 页面类型

A. 产品总览页

/products/

展示实际产品分类。

B. 产品分类页

/products/bolts/

/products/screws/

/products/nuts/

/products/washers/

最终 URL 以审核后的分类体系为准。

C. 产品详情页

/products/bolts/hex-head-bolts-fully-threaded/

每个产品详情页包括：

- Product Name
- Applicable Standard
- Product Image
- Technical Drawing
- Product Overview
- Material（有证据时）
- Available Sizes
- Dimensional Specifications
- Related Standards
- Related Products
- RFQ CTA

D. 标准索引页

如果数据量和用户搜索需求支持，可以建立：

/standards/din/

/standards/iso/

/standards/gb/

标准页必须提供真实产品关联，不能只是空分类页。

## 7.4 规格表组件

建立可复用的 SpecificationTable 组件。

要求：

- 支持横向滚动。
- 手机端可阅读。
- 保留单位。
- 表头清晰。
- 最小值、最大值、公差区分明确。
- 不因响应式布局丢失数据。
- 不使用图片代替可索引的规格数据。

## 7.5 产品图片组件

建立 ProductGallery。

支持：

- 实物照片
- 工程图
- 尺寸图

图片必须使用正确的产品关联。

不得将整页 PDF 截图直接作为所有产品的主图。

## 7.6 RFQ

保留现有 RFQ 实现。

检查：

- 产品名称传递
- 产品 URL 传递
- 产品标准传递
- 表单提交
- 附件能力（如果现有实现支持）
- 成功和失败状态

不要在本项目中擅自更改现有邮件或后端处理方式。

---

# 8. P7：SEO 与发布验收

## 8.1 SEO 验收

检查：

- 产品页面 Title
- Meta Description
- H1
- Canonical
- Robots
- Breadcrumb
- Product JSON-LD
- Sitemap
- 内部链接
- 图片 Alt
- 重复页面
- 404
- 301

Product JSON-LD 不得输出没有依据的 Offer、价格、库存、评分和品牌关系。

## 8.2 技术验收

执行：

- JSON Schema 校验
- 产品 ID 唯一性检查
- 产品 URL 唯一性检查
- 图片引用检查
- 规格数据校验
- 内部链接检查
- 构建检查
- Sitemap 检查
- 重定向检查

只在相关阶段执行一次完整构建检查，不要反复执行无意义的 build。

## 8.3 发布策略

先在本地和 Cloudflare Preview 环境验收。

禁止直接覆盖生产环境。

发布前备份：

- 原产品 JSON
- 原产品页面 URL 清单
- 原分类 URL
- 原重定向配置
- 原 Sitemap

发布后检查：

- 产品分类
- 产品详情页
- RFQ
- 301
- Canonical
- Sitemap
- 页面图片
- 手机端规格表

最终输出：

docs/catalog-rebuild/07-release-report.md

---

# 9. 项目总交付物

最终必须形成以下资产：

1. PDF 原始解析工具。
2. PDF 页面清单。
3. 页面分类数据库。
4. OCR 原始文本。
5. 产品图片资源库。
6. 工程图资源库。
7. 产品规格表数据库。
8. 产品主数据 JSON。
9. 标准数据库。
10. 产品分类数据库。
11. 产品与标准关联数据。
12. 产品与图片关联数据。
13. 数据质量审核报告。
14. 新产品分类架构。
15. 新旧 URL 映射。
16. Astro 产品分类页面。
17. Astro 产品详情页面。
18. 产品规格表组件。
19. 产品图片组件。
20. SEO 和发布验收报告。

---

# 10. Cline 执行纪律

1. 先阅读现有项目结构，不猜测目录。
2. 不要一次性改造整个网站。
3. 不要将 PDF 原件复制到 public。
4. 不要把 OCR 和 AI 归一化结果混在一起。
5. 不要为了提高自动化比例而降低数据准确性。
6. 不要未经授权修改现有 RFQ。
7. 不要自动删除现有 URL。
8. 不要擅自改变 BOZE 的企业身份。
9. 不要将 JHY 的企业资质直接用于 BOZE。
10. 每个阶段必须有实际文件交付和验收报告。
11. 对不确定数据明确标记，不要猜测。
12. 遇到 PDF 解析异常，先保存证据和错误日志，不得静默跳过。
13. 优先使用本地 Python 工具完成确定性处理，AI 只负责语义识别、归一化和疑难辅助判断。
14. 不要为了生成产品页面而生成没有独立搜索价值的薄内容页面。

---

# 11. 当前立即执行的任务

现在只执行 P0。

不要提前执行 P1–P7。

P0 完成后，向用户汇报：

1. Astro 项目真实目录结构。
2. 当前产品数据存储方式。
3. 当前产品分类和详情页路由。
4. 现有产品页面总数。
5. RFQ 实现位置及工作方式。
6. SEO 和 Sitemap 实现情况。
7. PDF 文件是否成功定位。
8. Python 环境和 OCR 环境是否具备。
9. 项目实施风险。
10. P1 的具体执行计划。

等待用户确认后再执行 P1。

**项目最终验收标准：**

所有已发布产品均能追溯至原始产品目录；产品身份、标准、规格和图片之间的关联正确；产品分类和详情页由统一产品数据库驱动；原有有效 URL 和 RFQ 功能得到合理保护；整个产品中心可以通过更新结构化产品数据持续扩展，而不需要每增加一个产品就手工编写一套页面。

## **五、我对这个项目还有三个关键建议**

这三个决定会直接影响最后的网站质量。

### **1. 不要把 GB、DIN、ISO 直接做成一级产品分类**

目录按标准排列，是为了方便查阅；网站应该按采购者寻找产品的方式组织。

例如：

**Bolts**

产品形态主分类

- Hex Head Bolts
  - GB/T 5782
  - GB/T 5783
  - DIN 933
  - DIN 931
  - ISO 4014
  - ISO 4017
- Flange Bolts
- 其他实际存在的产品系列

  **Standards**

  独立的交叉索引维度
- DIN
- ISO
- GB
- ANSI / ASME

这是产品分类与标准体系之间的关系，不代表上述标准都已完成 PDF 核验。

### **2. 不要让 AI 负责识别全部尺寸**

建议采用：

- OCR 负责初步识别。
- 表格识别程序负责恢复行列。
- AI 负责理解参数含义和归一化。
- 原始表格图片负责最终核验。

尤其是螺栓尺寸表，一旦把 `d`、`k`、`s`、`b` 这些参数错位，整个产品规格就失去可信度。

### **3. 先建立产品数据库，再考虑页面数量**

不要以生成了多少个 URL 作为项目进度。

真正应该关注的是：

- 独立产品实体数量。
- 标准产品数量。
- 可用规格数据数量。
- 已正确关联的产品图片数量。
- 已审核产品数量。
- 可发布产品数量。

这几个数字比页面数量更有价值。

**我的最终建议：先把上面任务书交给 Cline，只让它执行 P0。**

等它把现有 Astro 项目、旧产品数据、RFQ 和 URL 全部摸清楚，再执行 PDF 解析。这样可以避免 Cline 一边解析产品、一边猜测网站结构，最后造成大量返工。