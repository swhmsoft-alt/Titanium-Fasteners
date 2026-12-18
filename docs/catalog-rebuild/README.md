# docs/catalog-rebuild · 产品目录重建文档索引

> 本项目以**《金海源产品宣传册.pdf》**为唯一标准件产品目录基准，重建产品数据体系。
> 文档更新规则：**事实（A）· 业务决策（B）· 待 PDF 核验（C）· 待业务确认（D）四层分开写，不互相冒充。**

## 文件清单

| 文件 | 阶段 | 状态 | 内容 |
| --- | --- | --- | --- |
| `00-business-decisions.md` | — | ✅ 2026-12-17 | 业务口径确认台账 D1–D8（问题 / 答复 / 落地口径） |
| `01-project-audit.md` | P0 | ✅ v3（2026-12-17 修订） | 项目勘察结论 + 事实分层 + URL 原则 + 风险 + P1-A / P1-B 计划 |
| `01-existing-url-inventory.csv` | P0 | ✅ 27 条已核实 | 旧 URL 全集（总览 1 + 分类 6 + 族 15 + 手写静态页 5） |
| `02-pdf-evidence-index.md` | P1-A | ✅ 已生成（96 逻辑页 / 21 表 / 128 图 / 128 标准候选） | PDF 页码 ↔ 区域 ↔ 提取产物的证据台账 |
| `03-master-product-catalog.md` | P1-B | ✅ **冻结 v1.1（`P2-FREEZE-1`）**：61 个标准产品（60 extracted + 1 pending_review）+ 39 仅索引 / 22 族（+1 待归类）/ 6 类（+1 待归类桶） | 金海源标准件产品主目录（Category→Family→Standard Product→Model→Specification） |
| `04-legacy-product-coverage.csv` | P1-B | ✅ v1（141 行） | 旧产品 ↔ 新产品覆盖矩阵（允许一对多 / 多对一） |
| `05-url-migration-plan.csv` | P1-B | ✅ v1（27 条旧 URL 全覆盖） | 27 条旧 URL 的迁移建议（只建议，不执行） |
| `06-p2-business-decisions.md` | P2 | ✅ **已关闭**：6 问已裁决 + 冻结声明 `P2-FREEZE-1`（旧问答项按 D9 作废） | P2 裁决记录、目录冻结声明、P3 输入清单 |
| `07-p3-data-model.md` | P3-A | ✅ 设计已成（P3-B 已按此落盘） | P3 正式数据模型、CSV 拆分、字段字典、生成器/页面/RFQ 兼容方案、验证规则 |
| `08-p3d-implementation-report.md` | P3-D | ✅ 已实施（构建 168 页 Complete） | 生成器改造、SP 页面、数据接入、旧系统兼容、遗留与 P3-E 验收清单 |

---

## `04-legacy-product-coverage.csv` 字段字典

粒度：**一行 = 一个（旧产品 / 型号 / 规格 ↔ 新产品）映射单元**。同一 `legacy_url` 可有多行，禁止把一个产品族的多个产品与规格压成一条。
复合去重键：`legacy_url` + `legacy_product_id` + `legacy_specification`。

| 字段 | 说明 |
| --- | --- |
| `direction` | `legacy_to_new`（旧→新，按旧族×标准×螺纹逐行） / `new_to_legacy`（新→旧，新目录中旧站无对应者） |
| `legacy_url` | 旧 URL（必须来自 `01-existing-url-inventory.csv`，不得新造） |
| `legacy_family_id` | 旧族 id（`data/products/families.csv` 的 `family_id`；总览/分类/静态页留空） |
| `legacy_product_id` | 旧产品实体标识（族内产品级粒度，如旧站某族下的具体产品形态） |
| `legacy_model` | 旧型号/档位（如 `M6×20`）；无可分型号时写 `none` |
| `legacy_specification` | 旧规格参数单元（如 `d=6`、`k=4`）；无则写 `none` |
| `legacy_name` | 旧展示名 |
| `legacy_standard` | 旧标准 id（沿用 `families.csv` 的 standards id，原样，不翻译） |
| `new_category` | 新主目录 Category（引 `03` 的 `category_id`） |
| `new_family` | 新主目录 Family |
| `new_standard_product` | 新主目录 Standard Product（`product_id`） |
| `new_product_id` | 新目录中的目标实体 id（可为 Standard Product / Model 级） |
| `mapping_type` | `one_to_one` / `one_to_many` / `many_to_one` / `many_to_many` / `rename` / `recategorize` / `split` / `merged` / `no_match` |
| `coverage_status` | `covered` / `partially_covered` / `not_covered_pending_business` / `new_in_catalog` |
| `evidence_id` | 引 `02` 的 `evidence_id`（多个用 `|` 分隔）；无证据写 `none` |
| `spec_evidence_status` | `evidence_present_pending_review` / `not_covered` / `legacy_only`（**不得填入 `verified`**；`verified` 仅由人工核验产生） |
| `pending_questions` | 待业务确认事项 |
| `decision_owner` | 该行结论的责任人/角色（占位） |
| `notes` | 备注（含「不得自动合并」等限定） |

**生成逻辑（P1-B）**：旧侧 = `families.csv` 15 族 + 5 张手写静态页的产品事实；新侧 = `03` 主目录；双向映射；`new_in_catalog`（金海源新增、旧站没有）也必须有行（旧侧字段留空 / 写 `none`）。**映射只提候选，不得自动合并或删除。**

---

## `05-url-migration-plan.csv` 字段字典

**强制覆盖 27 条旧 URL，一条都不能少**（总览 1 · 分类 6 含 `pins` `securing` · 产品族 15 · 手写静态页 5）；无对应新页也必须写一行（`action=no_target`）。

| 字段 | 说明 |
| --- | --- |
| `old_url` | 旧 URL（`01-existing-url-inventory.csv` 全集） |
| `new_url` | 建议的新 URL（无目标留空） |
| `product_id` | 对应新目录实体 id（`03` / `04`，无则留空） |
| `mapping_type` | **映射关系**：`one_to_one` / `one_to_many` / `many_to_one` / `many_to_many` / `rename` / `recategorize` / `split` / `merged` / `no_match` |
| `action` | **URL 处理动作**：`keep` / `update` / `redirect_301` / `keep_as_landing` / `remove_after_review` / `no_target` |
| `redirect_status` | `not_planned` / `proposed` / `approved` / `implemented`（本轮恒为 `proposed` 或 `not_planned`） |
| `search_value_evidence` | 业务方已确认**无此数据**（D1，2026-12-17），统一填 `not_required_by_business`；迁移判定以映射关系为准 |
| `reason` | 判定依据 |
| `risk` | 风险（如重定向链、丢失旧需求覆盖） |
| `decision_owner` | 责任人/角色 |
| `status` | `proposed` / `approved` / `executed` |

**`mapping_type`（映射关系）与 `action`（处理动作）是两个独立维度，禁止相互替代或混填。**

**约束**：禁止重定向链与循环；无真实替代页不得强制 301；不得为减少 URL 数量合并不同产品意图；**本轮与 P1-B 均不执行任何重定向**。

---

## 关键纪律（跨文件）

1. 金海源 PDF 是唯一证据；**Bossard 数据不是证据**，尺寸矩阵不得继承
2. `01-existing-url-inventory.csv` 是旧 URL 唯一输入，**不回写**（搜索价值类字段一律写入 `05`）
3. 目录内容与图片**可完整复制**（D2 / D4 授权，去品牌标记）；对外**一律 BOZE**，JHY 企业名/商标/资质主体/水印不得复制；`supply_confirmation` 必带，缺省 `listed_in_catalog`
4. 对外身份已裁决为 **BOZE**（D8）；**不阻塞** P1-B 内部目录建模，对外口径在页面发布前单独把关
5. 未通过核验的产品不得进入发布数据集；`verified` 才允许发布
6. `[D]` 待确认项一律登记到 `00-business-decisions.md`（含答复原文与落地口径），不散写在其他文件
7. P1-A 证据冻结：`data/catalog-staging/**` 只读；衍生文档（02/03/04/05）由脚本生成，不手改产物。

---

## P1-B 生成脚本

| 脚本 | 作用 |
| --- | --- |
| `tools/catalog-import/analyze_p1b.py` | 只读 P1-A 证据 → `data/catalog-staging/analysis/p1b-panel-digest.md`（逐面板摘要）与 `p1b-legacy-digest.md`（旧站族×矩阵结构） |
| `tools/catalog-import/build_p1b.py` | 由「人工归类表 + 证据回填校验」生成 `03` / `04` / `05`；校验每个 `sp_id` 的 `evidence_id` 存在、非空白页，并标注标准号来源（OCR 候选 / 标题行） |
| `tools/catalog-import/audit_p1a.py` | P1-A 只读验收审计（生成 `data/catalog-staging/reports/p1a-final-acceptance.md`） |
| `tools/catalog-import/emit_p3b.py` | P3-B：从 P2-FREEZE-1 冻结表生成 6 份正式 CSV → `data/catalog-staging/p3/`（不碰 `data/products/**`） |
| `tools/catalog-import/validate_p3b.py` | P3-B：只读校验（24 项）→ `data/catalog-staging/p3/reports/p3b-validation.md` |
| `tools/catalog-import/build_p3c.py` | P3-C：models.csv + 61 份 `specifications/<sp_id>.csv` + 共享面板候选台账（不写 verified、value 留空） |
| `tools/catalog-import/validate_p3c.py` | P3-C：只读校验（15 项）→ `data/catalog-staging/p3/reports/p3c-validation.md` |

重跑：`python tools/catalog-import/build_p1b.py`（幂等，仅重写 `03/04/05`，不碰 `data/products/**` 与 `src/**`）。
