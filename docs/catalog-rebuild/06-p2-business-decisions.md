# 06 · P2 业务裁决清单（产品目录冻结前）

> **本文件只做一件事**：把真正需要业务方决定的事项列出来。**不重新分析、不重跑 OCR、不改 03/04/05 的结论**。
> 读取范围：`00` / `03` / `04` / `05` / `README.md` 与 `data/catalog-staging/analysis/p1b-{panel,legacy}-digest.md`（未回查 staging 原始证据）。
> **口径更正**：`05-url-migration-plan.csv` 的 `action` 实际分布以 CSV 为准 —— **keep 1 · update 5 · redirect_301 13 · keep_as_landing 7 · remove_after_review 1 = 27**。上一轮对话里出现的"update 6 条"是口头表述错误，CSV 与生成脚本一致为 **5**。迁移方案**不等于**迁移授权。

---

## 0. 已关闭事项（不再重复提问）

| 已决事项 | 依据 |
| --- | --- |
| 6 个 Category 暂冻结为基础结构（Bolts / Screws / Nuts / Washers / Studs & Threaded Rods / Rivets） | 业务已认可 |
| 61 个"有详情页证据"与 18 个"仅索引列出"**分开管理**：前者建产品记录，后者保留为待补充、不补造规格表 | 业务已认可 |
| 金海源为基准、现状不作设计依据、Bossard 不继承、对外仅 BOZE、目录/图片可复制但去品牌、MOQ 100 件起批 | `00-business-decisions.md` D1–D8 |
| p41 混合面板按两条（DIN 9021 / DIN 127）处理 | 业务裁决 |
| 规格表结构化 / SKU / 48 型号归一化 / 128 图审核 / p41 重切分 | **P2-C 暂缓**，不阻塞冻结（见 §3） |

---

## 0.1 D9 裁决后的状态（2026-12-17 更新，**本段优先于下文**）

> `00-business-decisions.md` **D9**：旧站产品页面/旧数据可直接删除（支线），**不做 301**；旧站不是新目录的障碍。

| 影响 | 处理 |
| --- | --- |
| `Q-A1`–`Q-A15`、`Q-B3`–`Q-B7`（旧族合并 / 301 目标 / 跨类 / 命名映射 / 未覆盖旧需求 / 静态页 / pins / securing） | **全部作废（closed by D9）**，不再提问、不再讨论 |
| `05-url-migration-plan.csv` | 保留为历史记录，**不再维护、不执行任何 301** |
| `04-legacy-product-coverage.csv` | 仅作旧需求台账保留，不阻塞冻结 |
| **仍待裁决：6 问** | `Q-A16` DIN 912 TAP 单列或并入 · `Q-A17` 18 个仅索引标准保留策略 · `Q-A18` 18 项归类 · `Q-A19` 授权只读查看 `P004-L` 补全截断标准号 · `Q-B1` GB/T 1220 螺柱归类 · `Q-B2` JB/T 1119 组合件处理 |

> 下文 §1–§4 为 2026-12-17 早先版本，保留作审计痕迹；与 D9 冲突之处以本节为准。

---

## 0.2 剩余 6 问的最终裁决（2026-12-17 关闭 · 全部 closed）

| 编号 | 裁决 | 依据 / 证据 | 落点 |
| --- | --- | --- | --- |
| **Q-A16** DIN 912 TAP | **暂独立保留** `din-912-tap`，不与 DIN 912 合并 | P032-R：OCR 标题 `DIN 912 TAP` / 锥形头内六角，独立于 P031-R 的普通 DIN 912 | `03` 明细表 + 备注；`status=extracted`，备注标"等待产品证据确认" |
| **Q-A17** 仅索引标准 | **保留为标准索引记录，不建规格页** | P004-L / P004-R / P003-R 索引页 OCR（含印刷页）；**实际为 39 条**（ASME 15 + ISO 18 + DIN 2 + 其他 4） | `03` §4；`status=not_covered` |
| **Q-A18** 归类 | **暂列 `unclassified`**，不强行归类 | 同上 | `03` 归类桶（族 `index-listed`） |
| **Q-A19** 补全截断标准号 | **已授权并执行（只读）**：读 P004-L / P004-R / P003-R 的 OCR 证据块，**未重跑 OCR** | 截断项 `ASME B18.2.` 实为 B18.2.1(TABLE 2/3/8)、B18.2.5M 等多条的正则误报 → 已移除；早先 18 条来自正则候选，**被索引页证据取代为 39 条**；另 2 处未配对（p91 编号块未识别、p86/p99 同行配对）已标注待人工确认 | `03` §4 表（新增「印刷页」列） |
| **Q-B1** GB/T 1220 螺柱 | **暂不批准归类**（`pending_review`），移出 `double-end-studs` → `unclassified / pending-classification` | ① P058-R 顶部行 `GB/T 1220-1992 ‖ 螺柱 ‖ C1.5`；② 索引 p110 把 `GB/T 1220-1992` 标为「圆头螺栓」、p111 标为「螺柱」；③ **GB/T 1220 是不锈钢棒标准**（非钛、非紧固件）→ 不能作钛螺柱的材料/产品标准依据 | `03` 明细表 `status=pending_review`；未新建 `special-studs` 族 |
| **Q-B2** JB/T 1119 卡子螺栓 | **保留 1 个组合产品记录**（不拆分），组件关系写入备注 | P058-L + P058-R：组件 卡板 / 椭圆垫板（GB/T 912-1989）/ 圆头螺栓 / 螺母（GB/T 6170-1986）/ 垫圈（GB/T 96-1985）；型号档 K6A–K14C；表含「材质」列但牌号值未识别 → 材质待核验 | `03` 备注；`status=extracted` |

> 本轮**没有**任何问题遗留为"未答复"；两处技术性待人工确认（p91 索引编号未识别、p86/p99 同行配对）**不阻塞冻结**（标注即可）。

---

## 0.3 目录冻结声明（版本 `P2-FREEZE-1`，2026-12-17）

| 冻结项 | 内容 | 权威文件 |
| --- | --- | --- |
| Category | **6**：Bolts / Screws / Nuts / Washers / Studs & Threaded Rods / Rivets（+ 1 个 `unclassified` 待归类桶） | `03` §1–§2 |
| Family | **22** 个（+ 1 个 `pending-classification` 待归类组，来自 Q-B1） | `03` §2 |
| Standard Product | **61**（extracted 60 + pending_review 1）+ **39** 仅索引记录（not_covered）= **100 条** | `03` §3 / §4 |
| 证据追溯 | 每条 sp 指向真实 `evidence_id`（非空白页）；标准号来源逐条标注（49/61 OCR 候选，12/61 标题行） | `03` §3、`02` |
| 状态口径 | `extracted` / `pending_review` / `verified`(=0) / `not_covered` / `supplier_confirmation_required` | `03` §0 |

**不在冻结范围（P2-C 暂缓）**：参数表结构化、SKU 编码、p41 重切分、48 型号归一化、128 图像分类审核、低置信 OCR。
**历史资产（不再维护）**：`04-legacy-product-coverage.csv`、`05-url-migration-plan.csv`（按 D9 保留为记录，不作结构输入，不执行 301）。

---

## 0.4 P3 实施所需输入文件清单

| 文件 / 目录 | 用途 | 状态 |
| --- | --- | --- |
| `docs/catalog-rebuild/03-master-product-catalog.md` | 目录结构、61 + 39 标准产品、证据引用（**P3 生成 CSV 的唯一结构源**） | 冻结 |
| `docs/catalog-rebuild/02-pdf-evidence-index.md` | 逐页证据台账（追溯） | 冻结 |
| `data/catalog-staging/manifest/logical-pages.json`、`page-classification.json` | 逻辑页与页面分类 | 冻结 |
| `data/catalog-staging/ocr/*.json`（80 份） | 型号候选、OCR 原文与坐标 | 冻结 |
| `data/catalog-staging/images/raw/*.png` + `reports/image-inventory.csv` | 图像资产与归属（128） | 冻结 |
| `data/catalog-staging/tables/crops/*.png` + `reports/table-inventory.csv` | 参数表原图（需要时核验） | 冻结 |
| `docs/catalog-rebuild/00-business-decisions.md`（D2/D3/D4/D8） | 品牌（BOZE）、图片复用、商务口径（MOQ 100 件起批等） | 生效 |
| `docs/catalog-rebuild/06-p2-business-decisions.md`（本文件） | P2 裁决记录与冻结声明 | 生效 |
| `tools/catalog-import/build_p1b.py` | `03` 生成器（幂等、可复现） | 生效 |

---

## 0.5 阻塞检查（P3 能否放行）

- **阻塞 P3 的问题：无。** 6 问全部关闭；冻结版本号 `P2-FREEZE-1`。
- **P3 首步需自行定义的事项（属 P3 工作，非阻塞）**：新目录的 CSV schema 与 `data/products/*.csv` 的迁移写法（现有 CSV 为旧结构，P3 需设计新表并替换；旧 CSV 的删除按 D9 属支线、且需新数据源接管与构建验证之后才能做）。
- **不得**在 P3 中重新引入 D9 已关闭的旧站承接/301 讨论。

---

## 1. P2-A · 必须裁决（阻塞目录冻结）

### A1 · DIN 912 三个旧族（同一标准，3 条旧 URL）

| 旧族（旧 URL 末段） | 旧分类 | 规格行数 | 螺纹档 | 旧名称中的差异用语 | 新目录目标 SP | 04 mapping | 05 action |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `hex-socket-head-cap-screw` | screws | 34 | M4/M5/M6/M8/M10 | "Screws" + "Full Thread" | `din-912`（P031-R） | one_to_one | redirect_301 |
| `hex-socket-head-cap-bolts-full-thread` | **bolts** | 3 | M4/M5 | "Bolts" + "Full Thread" | `din-912` | many_to_one | redirect_301 |
| `hex-socket-head-cap-bolts` | **bolts** | 6 | M3/M4/M5/M6/M8/M10 | "Bolts"（未写 full thread） | `din-912` | many_to_one | redirect_301 |

**证据现状**：三族的标准号都是 `din-912`；新目录只有一个 DIN 912 标准产品（`din-912`，物理页 p31 右，证据 P031-R，另有锥形头变体 `din-912-tap`）。DIN 912 本身即全螺纹内六角螺钉，旧名称里的 "Full Thread" 属描述冗余；但旧站另有一族**未写** "Full Thread"，是否当年作为"半牙变体"售卖，证据无法证明。

**待裁决（Q-A1/A2/A3/A4/A5）**
- **Q-A1** DIN 912 的三条旧需求：□ 合并为 1 个新标准产品页 ●建议 / □ 保留 3 个独立页面 / □ 部分合并（说明：＿＿）
- **Q-A2** 若合并：旧 URL 是否全部 301 到同一目标（05 第 9/14/18 行）？□ 全部 301 ●建议 / □ 保留其中 1 条做落地页 / □ 其他
- **Q-A3** 其中 2 条旧 URL 在 `/products/bolts/` 下，而新页在 `/products/screws/…`（**跨分类**）：□ 接受跨类 301 ●建议 / □ 需要保留 bolts 侧的入口或别名页
- **Q-A4** `hex-socket-head-cap-bolts`（旧名未标 full thread）是否确认为 DIN 912 同一产品？□ 是 ●建议 / □ 否，曾作为半牙变体售卖（需业务说明）

### A2 · DIN 933 两个旧族

| 旧族 | 旧分类 | 行数 | 螺纹档 | 新目录目标 | 05 action |
| --- | --- | --- | --- | --- | --- |
| `hex-head-bolts-fully-threaded` | bolts | 5 | M6/M8/M10/M12 | `din-933`（P029-L+P029-R） | redirect_301 |
| `hexagon-head-bolts-full-thread` | bolts | 6 | M4/M6/M8/M10/M12/M16 | `din-933` | redirect_301 |

**待裁决（Q-A5 / Q-A6 / Q-A7）**：**Q-A5** □ 合并为 1 页 ●建议 / □ 保留 2 页；**Q-A6** 若合并，两条 URL 是否都 301 到同一目标？□ 是 ●建议 / □ 否；**Q-A7** 两族螺纹档不同（M4–M16 vs M6–M12），合并后新页规格表是否必须覆盖 M4 档（否则丢失旧页长尾）：□ 必须覆盖 ●建议 / □ 否

### A3 · DIN 7991 两个旧族

| 旧族 | 旧分类 | 行数 | 螺纹档 | 新目录目标 | 05 action |
| --- | --- | --- | --- | --- | --- |
| `countersunk-head-cap-screws` | screws | 5 | M4/M5/M6/M8 | `din-7991`（P035-L） | redirect_301 |
| `hex-socket-countersunk-flat-head-bolts` | **bolts** | 5 | M3/M4/M5/M6/M8 | `din-7991` | redirect_301 |

**待裁决（Q-A8 / Q-A9）**：**Q-A8** □ 合并为 1 页 ●建议 / □ 保留 2 页；**Q-A9** 第 2 条在 bolts 分类下、新页在 screws 下（跨类），□ 接受跨类 301 ●建议 / □ 保留 bolts 侧入口

> 说明：以上三组**只按"标准号相同 + 同一详情页证据"提出合并建议**，未自动执行；若业务判定旧页承载了不同采购意图（半牙 / 变体 / 不同描述），则保留独立页并各自承接。

### A4 · 金海源资料未覆盖的旧站需求（15 行 `not_covered`，分布在 4 条旧 URL 与 1 处标准声明）

| 旧需求 | 旧 URL | 旧数据量 | 金海源资料状态 | 近似但**不同标准**的产品（不得替代） | 05 现建议 |
| --- | --- | --- | --- | --- | --- |
| DIN 7380 内六角按钮头 | `/products/bolts/hex-socket-button-head-bolts/` | 5 行（M3–M8） | **未出现**：DIN 索引 28 项不含 7380；26 个 DIN 详情页无 | GB/T 70.2（平圆头）、DIN 7984（矮圆柱头） | keep_as_landing |
| ISO 7380-2 + Custom Torx 法兰头 | `/products/bolts/torx-flange-head-bolts/` | 5 行（iso-7380-2，M4–M10）+ 0 行（custom） | **未出现**：ISO 仅索引列出 8 项、不含 7380-2；p58 特殊件区无 Torx 法兰 | 无 | keep_as_landing |
| DIN 34800 十二角法兰螺栓 | `/products/bolts/12-point-flange-bolts/` | 4 行（M6–M12） | **未出现**：DIN 索引无 34800 | 无 | keep_as_landing |
| DIN 939（`double-end-stud-bolts` 声明了但旧矩阵 0 行） | `/products/bolts/double-end-stud-bolts/` | 0 行 | **已覆盖**：新目录有 `din-939`（P037-L） | — | 该族 301 → `din-938` 单页（one_to_many）|

**待裁决（Q-A10/A11/A12/A13）**：**资料未覆盖 ≠ 产品不存在**，以下属 BOZE 供应决策，不是解析问题：
- **Q-A10** DIN 7380：□ 保留原页待供应确认 ●建议 / □ 找其他供应源后再建页 / □ 授权下架（需说明）
- **Q-A11** ISO 7380-2 / Torx 法兰头：□ 保留原页 ●建议 / □ 拆成"ISO 7380-2"与"Custom Torx"两条需求分别处理
- **Q-A12** DIN 34800：□ 保留原页 ●建议 / □ 其他
- **Q-A13** `double-end-stud-bolts`（一旧族对 DIN 938 + DIN 939 两新 SP）：05 第 22 行只给了 `din-938` 一个目标 → □ 改为两条 301（938 页 / 939 页）●建议 / □ 仍只跳 938 页并在该页并列展示 DIN 939 / □ 其他

### A5 · 标准命名映射（含 DIN 912 变体）

| 旧标称 | 新目录证据 | 需确认 |
| --- | --- | --- |
| `din-125`（plain-washers） | **DIN 125-1**（P040-R，DIN 125-1-1990） | Q-A14 □ 以 PDF 版次命名为准、旧标称作别名 ●建议 / □ 其他 |
| `din-931`（hexagon-head-bolts-partial-thread） | **DIN 931-1**（P028-L+P028-R，DIN 931-1-1987） | Q-A15 同上一并确认 |
| DIN 912 的锥形头变体 | `din-912-tap`（P032-R，OCR 原文 `DIN 912 TAP`） | Q-A16 □ 单列为独立标准产品 ●建议（03 现况）/ □ 并入 `din-912` 页作为变体 / □ 需先人工核对该页标准表述 |

### A6 · 仅索引列出的 18 个标准（`not_covered`）

| 体系 | 数量 | 标准号 | 索引证据 | 详情页证据 | 规格 / 供应确认 | 归类现状 |
| --- | --- | --- | --- | --- | --- | --- |
| ANSI/ASME | 8 | B18.2.1-2010、B18.2.2、**B18.2.（OCR 截断）**、B18.3、B18.6.3、B18.16.4、B18.22.1、B18.1.1 | P004-L | **无**（物理 p42–57 空白） | 无 | unclassified / index-listed |
| ISO | 8 | 4014-2011、8676、14580、14581、14583-2011、7045、4032、7089 | P004-L / P004-R | **无** | 无 | 同上 |
| DIN | 2 | DIN 660、DIN 3570 | P003-R | **无** | 无 | 同上 |

**结论**：这 18 项只能证明"被目录索引列出"，**不能证明规格与供应能力**；也不因缺少详情就从 BOZE 需求中删除。
**待裁决（Q-A17/A18/A19）**
- **Q-A17** □ 保留为"待补充产品记录"、不建规格页 ●建议 / □ 建"标准存在、规格待补"的说明页 / □ 其他
- **Q-A18** □ 暂留 `unclassified`（03 现况）●建议 / □ 由业务指定到现有 22 族之一 / □ 新建"其他标准"族
- **Q-A19** `ASME B18.2.` 被 OCR 截断的标准号：□ 授权人工看 `P004-L` 裁切图补全（**只读，不重跑 OCR**）/ □ 暂不处理

---

## 2. P2-B · 局部裁决

### B1 · `GB/T 1220` 螺柱（P058-R，现状归 `double-end-studs`）
- 证据：面板标题行 `GB/T 1220-1992 ‖ 螺柱 ‖ C1.5`；GB/T 1220 是**钛棒材**标准，不是紧固件产品标准；该页位于"其他标准"区。
- **Q-B1**：□ 新增 `special-studs` 族（不与标准双头螺柱混放）●建议 / □ 保持 `double-end-studs` / □ 其他（＿＿）

### B2 · `JB/T 1119` 卡子螺栓（P058-L，含椭圆垫板 / 圆头螺栓 / 螺母组件）
- 证据：面板标题行 `JB/T1119-1999 ‖ 卡子螺栓`；OCR 另含「椭圆垫板」「圆头螺栓」「螺母」，并引用 `GB/T 912-1989`、`GB/T 6170-1986`。
- **Q-B2**：□ 作为单一标准产品（`clip-bolts` 族）+ 页面注明"含椭圆垫板/螺母组件" ●建议 / □ 拆成组件多产品 / □ 其他

### B3 · 5 张手写静态页的后续定位

| 旧 URL | 05 现建议 | 依据 | 待确认 |
| --- | --- | --- | --- |
| `/products/din-titanium-fasteners/` | **update**（改造为 DIN 标准索引页） | DIN 系 27 个标准产品均有详情页证据 | **Q-B3** □ 同意改造为标准索引页 ●建议 / □ 保持现状 / □ 其他 |
| `/products/astm-asme-titanium-fasteners/` | keep_as_landing | ASME 仅索引列出，详情页缺失 | **Q-B4** □ 保持落地页 ●建议 / □ 改造为"ASME 标准索引（待补充）"页 / □ 其他 |
| `/products/iso-titanium-fasteners/` | keep_as_landing | ISO 仅索引列出，详情页缺失 | 同 Q-B4 |
| `/products/grade-2-fasteners/`、`/products/grade-5-fasteners/` | keep_as_landing | PDF 材料表为**中国牌号**（GB/T 2965-2007 力学性能、GB/T 3620.1-2007 化学成分）；ASTM Grade 2/5 对应关系无证据 | **Q-B5** □ 保留原页 ●建议 / □ 待业务提供 Grade ↔ GB 牌号对应表后再改造（责任人：＿＿） / □ 其他 |

### B4 · 13 条 `redirect_301` 的目标页"语义承接"核对

| 05 行 | 旧 URL 末段 | 目标页（新） | 跨分类 | 新页证据是否覆盖旧页语义 | 关联问题 |
| --- | --- | --- | --- | --- | --- |
| 8 | `securing`（空壳分类，0 族） | `nuts/lock-nuts/` | 是（空壳） | 覆盖"防松"（GB/T 6172.2、DIN 985、DIN 6927） | **Q-B6** |
| 9 | `hex-socket-head-cap-screw` | `screws/socket-head-cap-screws/din-912/` | 否 | 覆盖（DIN 912 内六角圆柱头） | Q-A1/A2 |
| 10 | `hex-nut` | `nuts/hex-nuts/din-934/` | 否 | 覆盖（DIN 934） | — |
| 11 | `countersunk-head-cap-screws` | `screws/socket-countersunk-screws/din-7991/` | 否 | 覆盖（DIN 7991 沉头） | Q-A8 |
| 12 | `hex-head-bolts-fully-threaded` | `bolts/hex-head-bolts/din-933/` | 否 | 覆盖（DIN 933 全牙） | Q-A5 |
| 13 | `plain-washers` | `washers/plain-washers/din-125-1/` | 否 | 覆盖（DIN 125-1） | **执行前需 Q-A14 命名确认** |
| 14 | `hex-socket-head-cap-bolts-full-thread` | `screws/socket-head-cap-screws/din-912/` | **是（bolts→screws）** | 覆盖 | Q-A3 |
| 15 | `hexagon-head-bolts-full-thread` | `bolts/hex-head-bolts/din-933/` | 否 | 覆盖 | Q-A6 |
| 16 | `hexagon-head-bolts-partial-thread` | `bolts/hex-head-bolts/din-931-1/` | 否 | 覆盖（DIN 931-1 半牙） | Q-A15 |
| 17 | `hexagon-flange-bolts` | `bolts/hex-flange-bolts/din-6921/` | 否 | 覆盖（DIN 6921） | — |
| 18 | `hex-socket-head-cap-bolts` | `screws/socket-head-cap-screws/din-912/` | **是（bolts→screws）** | 覆盖（需 Q-A4 确认标准归属） | Q-A3/Q-A4 |
| 20 | `hex-socket-countersunk-flat-head-bolts` | `screws/socket-countersunk-screws/din-7991/` | **是（bolts→screws）** | 覆盖 | Q-A9 |
| 22 | `double-end-stud-bolts` | `studs/double-end-studs/din-938/` | **是（bolts→studs）** | **部分覆盖**：旧族同时含 DIN 939 | **Q-A13** |

> 汇总：13 条中 **4 条跨分类**（14 / 18 / 20 / 22）+ 1 条为空壳分类（8）；`05` 第 22 行还未处理"一旧族对两新 SP"。

### B5 · `/products/pins/` 的 `remove_after_review`
- 证据：旧站 `categories.csv` 有 `pins` 但 **0 个族**，且 `noindex`（P0 勘察 `draftCategories`）；新目录 6 类无 Pins。
- **Q-B7**：□ 允许下线（执行前仍需单独授权）●建议 / □ 保留为分类页并并入其他类 / □ 其他

---

## 3. P2-C · 暂缓（业务已定，不阻塞目录冻结）

| 事项 | 现状 | 处理 |
| --- | --- | --- |
| 21 张表格逐表结构化 | structured 2 / 21；有 OCR 块的 11 张 | 某产品页需要尺寸表时再核验 |
| SKU 编码 | `sku` 可选字段，全库未生成 | P3 后决定 |
| p41 重新切分 | 已拆为 `din-9021` + `din-127`，共用 `P041-F` | 不重切分，保留混合面板标注 |
| 48 个型号候选归一化 | OCR 原文去重、未归一 | P3 按产品需要处理 |
| 128 张图像分类审核 | 全部 `pending_review` | 页面用到时逐张核 |
| 低置信 OCR 块 | 抽样下限 1,349 条 | 不主动清理 |

---

## 4. 问题索引（可按编号直接作答）

**P2-A 必须裁决（19 问）**
- `Q-A1` DIN 912 三族是否合并为 1 个新标准产品页
- `Q-A2` 合并后三条旧 URL 是否都 301 到同一目标
- `Q-A3` DIN 912 的 bolts→screws 跨类 301 是否接受（05 第 14、18 行）
- `Q-A4` 旧名未标 "full thread" 的 `hex-socket-head-cap-bolts` 是否确为 DIN 912
- `Q-A5` DIN 933 两族是否合并为 1 页
- `Q-A6` DIN 933 合并后两条 URL 是否同目标
- `Q-A7` DIN 933 合并后新页是否必须覆盖 M4 档
- `Q-A8` DIN 7991 两族是否合并为 1 页
- `Q-A9` DIN 7991 的 bolts→screws 跨类 301 是否接受（05 第 20 行）
- `Q-A10` DIN 7380：保留原页 / 找供应源 / 授权下架
- `Q-A11` ISO 7380-2 与 Custom Torx：保留一页还是拆两条需求
- `Q-A12` DIN 34800（十二角法兰）：保留原页 / 其他
- `Q-A13` `double-end-stud-bolts` 的 301：拆两条（938/939）还是单页并列
- `Q-A14` `din-125 → DIN 125-1` 命名以 PDF 版次为准？
- `Q-A15` `din-931 → DIN 931-1` 命名以 PDF 版次为准？
- `Q-A16` `DIN 912 TAP`（P032-R）：单列 SP / 并入 DIN 912 页
- `Q-A17` 18 个仅索引标准：保留为待补充记录、不建规格页？
- `Q-A18` 18 项归类：暂留 unclassified / 业务指定族
- `Q-A19` 是否授权只读查看 `P004-L` 裁切图补全截断的 `ASME B18.2.`

**P2-B 局部裁决（7 问）**：`Q-B1` GB/T 1220 螺柱归类 · `Q-B2` JB/T 1119 组合件处理 · `Q-B3` DIN 静态页改造 · `Q-B4` ASME/ISO 静态页 · `Q-B5` Grade 2/5 静态页 · `Q-B6` `securing` 空壳分类 301 · `Q-B7` `pins` 下线

> 编号与正文一致：P2-A 为 `Q-A1`–`Q-A19`，P2-B 为 `Q-B1`–`Q-B7`（共 26 问，其中 A1–A9 共 3 组可直接按组答复）。

---

## 5. 冻结范围与下一步

- **本轮零变更**：未改 `03`/`04`/`05` 结论，未改 `data/products/**`、`src/**`，未执行 301 / 删除 / 页面修改，未运行 `gen:products` / build。
- **答复 P2-A 后即可冻结**：6 Category、22 Family（若 Q-B1 通过则 23 族）、61 + 18 标准产品、`04` 覆盖矩阵、`05` URL 方案。
- **P3 前置条件**：① P2-A 全部答复；② 单独给出 URL 迁移执行授权（含服务端 301 配置方案）；③ 对外品牌口径（BOZE）在页面发布前复核。
- **口径记录**：`05` 的 action 计数以 CSV 为准（keep 1 / update 5 / redirect_301 13 / keep_as_landing 7 / remove_after_review 1 = 27）；前一轮口头"update 6"作废。


