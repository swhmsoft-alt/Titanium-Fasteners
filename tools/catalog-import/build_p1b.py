"""P1-B 建库脚本：由 P1-A 证据 + 人工整理的映射表生成
  docs/catalog-rebuild/03-master-product-catalog.md
  docs/catalog-rebuild/04-legacy-product-coverage.csv
  docs/catalog-rebuild/05-url-migration-plan.csv

纪律：只读 P1-A staging 与 data/products/*.csv（旧站结构）；不写 data/products、不写 src、不跑 build。
每个标准产品必须指向存在的 evidence_id；标准号/型号从证据里自动取，人工只写「归类与命名」。
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ST = ROOT / "data" / "catalog-staging"
DOCS = ROOT / "docs" / "catalog-rebuild"

# ── 标准产品（人工归类 + 命名；标准号/型号由证据回读） ────────────────────
# 字段：sp_id|category|family|standard|revision|name_en|name_zh|evidence_ids|note
SP_GB = """
gb-5782|bolts|hex-head-bolts|GB/T 5782|2000|Hexagon Head Bolts — Product Grade A|六角头螺栓 A级/B级|P012-L|
gb-5783|bolts|hex-head-bolts|GB/T 5783|2000|Hexagon Head Bolts — Full Thread|全螺纹六角头螺栓|P012-R|
gb-5785|bolts|hex-head-bolts|GB/T 5785|2000|Hexagon Head Bolts with Fine Pitch Thread|细牙六角头螺栓|P013-L|
gb-5787|bolts|hex-flange-bolts|GB/T 5787|1986|Hexagon Flange Bolts — Product Grade B|B级六角头法兰面螺栓|P013-R|
gb-5789|bolts|hex-flange-bolts|GB/T 5789|1986|Hexagon Flange Bolts — Heavy Series|B级加大系列六角头法兰面螺栓|P014-L|
gb-70-1|screws|socket-head-cap-screws|GB/T 70.1|2008|Hexagon Socket Head Cap Screws|内六角圆柱头螺钉|P014-R|该面板标准号未被正则命中，标准号取自面板 OCR 顶部标题行（P014-R）
gb-70-2|screws|socket-button-head-screws|GB/T 70.2|2008|Hexagon Socket Head Cap Screws — Pan Head|内六角平圆头螺钉|P015-L|标准号取自 OCR 顶部标题行
gb-70-3|screws|socket-countersunk-screws|GB/T 70.3|2008|Hexagon Socket Countersunk Head Screws|内六角沉头螺钉|P015-R|标准号取自 OCR 顶部标题行
gb-67|screws|slotted-screws|GB/T 67|2000|Slotted Pan Head Screws|开槽盘头螺钉|P016-L|
gb-68|screws|slotted-screws|GB/T 68|2000|Slotted Countersunk Head Screws|开槽沉头螺钉|P016-R|
gb-818|screws|cross-recessed-screws|GB/T 818|2000|Cross Recessed Pan Head Screws|十字槽盘头螺钉|P017-L|
gb-819-1|screws|cross-recessed-screws|GB/T 819.1|2016|Cross Recessed Countersunk Head Screws|十字槽沉头螺钉|P017-R|
gb-2671-1|screws|hexalobular-screws|GB/T 2671.1|2004|Hexalobular Socket Thin Head Cap Screws|内六角花形(梅花槽)矮圆柱头螺钉|P018-L|
gb-2671-2|screws|hexalobular-screws|GB/T 2671.2|2004|Hexalobular Socket Head Cap Screws|内六角花形(梅花槽)圆柱头螺钉|P018-R|
gb-2672|screws|hexalobular-screws|GB/T 2672|2017|Hexalobular Socket Pan Head Screws|内六角花形(梅花槽)盘头螺钉|P019-L|
gb-2673|screws|hexalobular-screws|GB/T 2673|2007|Hexalobular Socket Countersunk Head Screws|内六角花形沉头螺钉|P019-R|
gb-73|screws|set-screws|GB/T 73|1985|Slotted Set Screws with Flat Point|开槽平端紧定螺钉|P020-L|
gb-77|screws|set-screws|GB/T 77|2000|Hexagon Socket Set Screws with Flat Point|内六角平端紧定螺钉|P020-R|
gb-897|studs|double-end-studs|GB/T 897|1988|Double End Studs bm=1d|双头螺柱 bm=1d|P021-L|
gb-898|studs|double-end-studs|GB/T 898|1988|Double End Studs bm=1.25d|双头螺柱 bm=1.25d|P021-R|
gb-901|studs|double-end-studs|GB/T 901|1988|Double End Studs (Clamping Type)|B级等长双头螺柱|P022-L|
gb-6170|nuts|hex-nuts|GB/T 6170|2000|Hexagon Nuts — Style 1|1型六角螺母|P022-R|
gb-6172-1|nuts|thin-nuts|GB/T 6172.1|2000|Hexagon Thin Nuts|六角薄螺母|P023-L|
gb-6172-2|nuts|lock-nuts|GB/T 6172.2|2000|Prevailing Torque Type Hexagon Thin Nuts|非金属嵌件六角锁紧薄螺母|P023-R|
gb-6177-1|nuts|flange-nuts|GB/T 6177.1|2000|Hexagon Flange Nuts — Style 2|2型六角法兰面螺母|P024-L|
gb-923|nuts|acorn-nuts|GB/T 923|1988|Acorn Nuts|盖型螺母|P024-R|
gb-97-1|washers|plain-washers|GB/T 97.1|2002|Plain Washers — Product Grade A|A级平垫圈|P025-L|标准号取自 OCR 顶部标题行
gb-96-1|washers|plain-washers|GB/T 96.1|2002|Plain Washers — Large Series|A级大平垫圈|P025-R|标准号取自 OCR 顶部标题行
gb-93|washers|spring-lock-washers|GB/T 93|1987|Single Coil Spring Lock Washers|标准型弹簧垫圈|P026-L|标准号取自 OCR 顶部标题行
gb-867|rivets|rivets|GB/T 867|1986|Round Head Rivets|半圆头铆钉|P026-R|
gb-869|rivets|rivets|GB/T 869|1986|Countersunk Head Rivets|沉头铆钉|P027-L|
jbzq-4321|bolts|u-bolts|JB/ZQ 4321|1997|Bolts — Type U|U型螺栓|P027-R|标准号取自 OCR 顶部标题行（JB/ZQ 4321-1997）
"""
SP_DIN = """
din-931-1|bolts|hex-head-bolts|DIN 931-1|1987|Hexagon Head Bolts — Strength Shank|六角头粗杆半牙螺栓|P028-L,P028-R|P028-R 为标准产品续页（螺纹规格续列），无独立标题
din-933|bolts|hex-head-bolts|DIN 933|1987|Hexagon Head Bolts — Full Thread|全螺纹六角头螺栓|P029-L,P029-R|P029-R 为续页
din-960|bolts|hex-head-bolts|DIN 960|1990|Hexagon Head Bolts — Reduced Shank — Fine Thread|六角头短杆细牙螺栓|P030-L,P030-R|P030-R 为续页
din-6921|bolts|hex-flange-bolts|DIN 6921|1983|Hexagon Flange Bolts|六角头法兰面螺栓|P031-L|
din-912|screws|socket-head-cap-screws|DIN 912|1983|Hexagon Socket Head Cap Screws|内六角圆柱头螺钉|P031-R|
din-6912|screws|socket-low-head-screws|DIN 6912|1985|Hexagon Socket Thin Head Cap Screws with Guide Hole|内六角矮圆柱头带导向孔螺钉|P032-L|
din-912-tap|screws|socket-head-cap-screws|DIN 912 TAP|—|Hexagon Socket Tapered Cap Screws|锥形头内六角螺钉|P032-R|**P2 裁决 Q-A16**：暂独立保留（`din-912-tap`），不与普通 DIN 912 合并，等待产品证据确认；OCR 原文为 `DIN 912 TAP`
din-7984|screws|socket-low-head-screws|DIN 7984|2009|Hexagon Socket Thin Head Cap Screws|内六角矮圆柱头螺钉|P033-L|
din-84|screws|slotted-screws|DIN 84|1990|Slotted Head Cap Screws|开槽圆柱头螺钉|P033-R|
din-85|screws|slotted-screws|DIN 85|—|Slotted Pan Head Screws|开槽盘头螺钉|P033-R|与 DIN 84 同面板；OCR 候选含 DIN 85，需人工确认
din-963|screws|slotted-screws|DIN 963|1990|Slotted Countersunk Head Screws|开槽沉头螺钉|P034-L|
din-965|screws|cross-recessed-screws|DIN 965|1990|Cross Recessed Countersunk Head Screws|十字槽沉头螺钉|P034-R|
din-551|screws|set-screws|DIN 551|—|Slotted Set Screws with Flat Point|开槽平端紧定螺钉|P034-R|与 DIN 965 同面板；OCR 候选含 DIN 551，需人工确认
din-7991|screws|socket-countersunk-screws|DIN 7991|1986|Hexagon Socket Countersunk Head Screws|内六角沉头螺钉|P035-L|
din-913|screws|set-screws|DIN 913|1980|Hexagon Socket Set Screws with Flat Point|内六角平端紧定螺钉|P035-R|
din-975|studs|threaded-rods|DIN 975|1986|Threaded Rods|牙条|P036-L|
din-938|studs|double-end-studs|DIN 938|1995|Double End Studs bm=1d|双头螺柱 bm=1d|P036-R|
din-939|studs|double-end-studs|DIN 939|1995|Double End Studs bm=1.25d|双头螺柱 bm=1.25d|P037-L|
din-934|nuts|hex-nuts|DIN 934|1987|Hexagon Nuts — Product Grade A and B|A级和B级六角螺母|P037-R|
din-6923|nuts|flange-nuts|DIN 6923|1983|Hexagon Flange Nuts|六角法兰面螺母|P038-L|
din-439-2|nuts|thin-nuts|DIN 439-2|1987|Chamfered Hexagon Thin Nuts|带倒角的六角薄螺母|P038-R|
din-985|nuts|lock-nuts|DIN 985|1987|Prevailing Torque Type Hexagon Thin Nuts|非金属嵌件六角锁紧薄螺母|P039-L|
din-6927|nuts|lock-nuts|DIN 6927|1983|Prevailing Torque Type Hexagon Flange Nuts|金属锁紧六角法兰面螺母|P039-R|
din-1587|nuts|acorn-nuts|DIN 1587|1987|Hexagon Acorn Nuts|六角盖型螺母|P040-L|
din-125-1|washers|plain-washers|DIN 125-1|1990|Plain Washers — Product Grade A|A级平垫圈|P040-R|
din-9021|washers|plain-washers|DIN 9021|1990|Plain Washers — Large Series|A级大平垫圈|P041-F|**混合面板**：P041-F 同时含 DIN 9021（左）与 DIN 127（右），见 p41 审计遗留 A1
din-127|washers|spring-lock-washers|DIN 127|1987|Spring Lock Washers|弹簧垫圈|P041-F|**混合面板**：P041-F 同时含 DIN 9021（左）与 DIN 127（右），见 p41 审计遗留 A1
"""
SP_SPECIAL = """
jbt-1119|bolts|clip-bolts|JB/T 1119|1999|Clip Bolts (Assembly)|卡子螺栓|P058-L,P058-R|**P2 裁决 Q-B2**：作为一个组合产品记录，不拆成多个产品。组件（据 P058-L/P058-R OCR 与索引 p110）：卡板、椭圆垫板（GB/T 912-1989）、圆头螺栓、螺母（GB/T 6170-1986）、垫圈（GB/T 96-1985）；型号档 K6A–K14C（P058-R 表含「材质」列，但未识别出牌号值 → 材质待核验）
gb-1220-stud|unclassified|pending-classification|GB/T 1220|1992|Studs (OCR 原文「螺柱」)|螺柱|P058-R|**P2 裁决 Q-B1：暂不批准归类（pending_review）**。证据：P058-R 顶部行 `GB/T 1220-1992 ‖ 螺柱 ‖ C1.5`；索引 p110 将 GB/T 1220-1992 标为「圆头螺栓」、p111 标为「螺柱」。GB/T 1220 为**不锈钢棒**标准，不能作钛螺柱的材料/产品标准依据 → 标准归属待业务/供应确认，未新建 special-studs 族
"""
# 索引页列出、详情页在源 PDF 中缺失（物理 p42–57 空白 → 印刷 ~78–109）
# P2 裁决 Q-A17/A18/A19：保留为标准索引记录、不建规格页、暂列 unclassified；
# 下列 39 条由 P004-L / P004-R / P003-R 索引页 OCR 证据直接读取（取代早先 18 条的正则候选）
# sp_id|system|standard|revision|name_hint|evidence|printed
INDEX_ONLY = """
asme-b18-2-1-t2|ASME|ASME B18.2.1|2010|TABLE 2 Hexagon Bolts 六角头螺栓|P004-L|80
asme-b18-2-1-t3|ASME|ASME B18.2.1|2010|TABLE 3 Hexagon Bolts-Heavy Series 重型六角头螺栓|P004-L|81
asme-b18-2-1-t8|ASME|ASME B18.2.1|2010|TABLE 8 Hexagon Flange Screws 六角头法兰面螺钉|P004-L|82
asme-b18-2-5m|ASME|ASME B18.2.5M|2009|Metric 12-Point Flange Screws 米制十二角法兰面螺钉|P004-L|83
asme-b18-3-t1a|ASME|ASME B18.3|2003|TABLE 1A Hexagon Socket Head Cap Screws 内六角圆柱头螺钉|P004-L|84
asme-b18-3-t3|ASME|ASME B18.3|2003|TABLE 3 Hexagon Socket Round Head Screws 内六角圆头螺钉|P004-L|85
asme-b18-3-t2a|ASME|ASME B18.3|2003|TABLE 2A（同行中文「内六角沉头螺钉」，与 ISO 10642 配对，需人工确认）|P004-L|86
asme-b18-6-3-t18|ASME|ASME B18.6.3|2010|TABLE 18 Cross Recessed Pan Head Screws 十字槽盘头螺钉|P004-L|87
asme-b18-6-3-t2|ASME|ASME B18.6.3|2010|TABLE 2 Cross Recessed Countersunk Head Screws 十字槽沉头螺钉|P004-L|87
asme-b18-2-2-t1|ASME|ASME B18.2.2|2010|TABLE 1 Hexagon Nuts 六角螺母|P004-L|88
asme-b18-16-4|ASME|ASME B18.16.4|2008|Hexagon Flange Nuts 六角法兰面螺母|P004-L|89
asme-b18-22-1-t1a|ASME|ASME B18.22.1|1998|TABLE 1A Plain Washers-Product Grade A A级平垫圈|P004-L|90
asme-spring-washer-p91|ASME|（编号块未识别）|—|Regular Spring Lock Washers 标准弹簧垫圈（p91 条目编号未被 OCR 识别）|P004-L|91
asme-b18-1-1-t2|ASME|ASME B18.1.1(R2016)-1972|R2016|TABLE 2 Countersunk Head Rivets 沉头实心铆钉|P004-L|92
asme-b18-1-1-t3|ASME|ASME B18.1.1(R2016)-1972|R2016|TABLE 3 Round Head Rivets 圆头实心铆钉|P004-L|92
iso-4014|ISO|ISO 4014|2011|Head Bolts-Half Thread-Product Grade A and B 六角头螺栓|P004-L|93
iso-4017|ISO|ISO 4017|2011|Hexagon Head Bolts-Full Thread 全螺纹六角头螺栓|P004-L|94
iso-8676|ISO|ISO 8676|2011|Hexagon Bolts-Fine Pitch Full Thread 全螺纹六角头细牙螺栓|P004-L|95
iso-4162|ISO|ISO 4162|2012|Hexagon Flange Bolts-Small Series 小系列六角头法兰面螺栓|P004-L|96
iso-4762|ISO|ISO 4762|2004|Hexagon Socket Head Cap Screws 内六角圆柱头螺钉|P004-L|97
iso-7380|ISO|ISO 7380|2004|Hexagon Socket Button Head Screws 内六角圆头螺钉|P004-L|98
iso-10642|ISO|ISO 10642|2004|内六角沉头螺钉（与 ASME B18.3 TABLE 2A 同行，配对需人工确认）|P004-L|99
iso-14580|ISO|ISO 14580|2011|Hexalobular Socket Head Cap Screws 梅花槽圆柱头螺钉|P004-L|100
iso-14581|ISO|ISO 14581|2013|Hexalobular Socket Countersunk Head Screws 梅花槽沉头螺钉|P004-L|101
iso-14583|ISO|ISO 14583|2011|Hexalobular Socket Pan Head Screws 梅花槽盘头螺钉|P004-R|102
iso-7045|ISO|ISO 7045|2011|Cross Recessed Pan Head Screws-Product Grade A A级十字槽盘头螺钉|P004-R|103
iso-7048|ISO|ISO 7048|2011|Cross Recessed Head Cap Screws 十字槽圆柱头螺钉|P004-R|104
iso-4032|ISO|ISO 4032|1999|Hexagon Nuts-Style 1 1型六角螺母|P004-R|105
iso-4161|ISO|ISO 4161|1999|Hexagon Flange Nuts 六角法兰面螺母|P004-R|106
iso-10511|ISO|ISO 10511|1997|Prevailing Torque Type Hexagon Thin Nuts-Non-Metallic Insert|P004-R|107
iso-7040|ISO|ISO 7040|1997|Prevailing Torque Type Hexagon Nuts-Non-Metallic Insert-Style 1|P004-R|108
iso-7089|ISO|ISO 7089|2000|Plain Washers-Product Grade A A级平垫圈|P004-R|108
iso-7093-1|ISO|ISO 7093-1|2000|Plain Washers-Large Series 大系列平垫圈|P004-R|109
din-660|DIN|DIN 660|—|索引条目（DIN 索引页，无详情页）|P003-R|—
din-3570|DIN|DIN 3570|—|索引条目（DIN 索引页，无详情页）|P003-R|—
other-jbt-1120|OTHER|JB/T 1120|1999|Double-sided Dismountable Fastenings 双面可拆卸连接件（无详情页）|P004-R|111
other-gbt-912|OTHER|GB/T 912|1989|Oval Plate 椭圆垫板（卡子螺栓组合件组件引用）|P004-R|110,111
other-gbt-96|OTHER|GB/T 96|1985|垫圈（索引 111；详情页对应 GB/T 96.1-2002，版本不同）|P004-R|111
other-gbt-6170|OTHER|GB/T 6170|1986|螺母（索引 110/111；详情页对应 GB/T 6170-2000，版本不同）|P004-R|110,111
"""
# 旧站产品族 × 标准 → 新目录标准产品（人工裁决候选；只提候选不合并）
# family_id|legacy_standard|new_sp_ids|mapping_type|coverage_status|spec_evidence_status|pending_questions
LEGACY_MAP = """
hex-socket-head-cap-screw|din-912|din-912|one_to_one|covered|pdf_confirmed|
hex-nut|din-934|din-934|one_to_one|covered|pdf_confirmed|
countersunk-head-cap-screws|din-7991|din-7991|many_to_one|covered|pdf_confirmed|与 hex-socket-countersunk-flat-head-bolts 同为 DIN 7991，是否合并为同一产品页待业务裁决
hex-head-bolts-fully-threaded|din-933|din-933|many_to_one|covered|pdf_confirmed|与 hexagon-head-bolts-full-thread 同为 DIN 933，是否合并待裁决
plain-washers|din-125|din-125-1|one_to_one|covered|pdf_confirmed|旧站标准 id 为 din-125，PDF 为 DIN 125-1，命名映射待确认
hex-socket-head-cap-bolts-full-thread|din-912|din-912|many_to_one|covered|pdf_confirmed|旧站第 2 个 DIN 912 族（screws 分类外的 bolts 分类）
hexagon-head-bolts-full-thread|din-933|din-933|many_to_one|covered|pdf_confirmed|旧站第 2 个 DIN 933 族
hexagon-head-bolts-partial-thread|din-931|din-931-1|one_to_one|covered|pdf_confirmed|旧站 din-931，PDF 为 DIN 931-1，版本命名待确认
hexagon-flange-bolts|din-6921|din-6921|one_to_one|covered|pdf_confirmed|
hex-socket-head-cap-bolts|din-912|din-912|many_to_one|covered|pdf_confirmed|旧站第 3 个 DIN 912 族
hex-socket-button-head-bolts|din-7380||no_match|not_covered|not_covered|金海源资料未覆盖 DIN 7380；不得用 CT 70.2 或 DIN 7984 替代（标准不同）
hex-socket-countersunk-flat-head-bolts|din-7991|din-7991|many_to_one|covered|pdf_confirmed|
torx-flange-head-bolts|iso-7380-2||no_match|not_covered|not_covered|ISO 7380-2 未见索引也未见图文详情页；不得用其他标准替代
torx-flange-head-bolts|custom||no_match|not_covered|not_covered|按图定制（custom）对应 p58 特殊件区，但无 Torx 法兰头对应标准
double-end-stud-bolts|din-938|din-938|one_to_many|covered|pdf_confirmed|旧站同一家庭同时声明 din-938 与 din-939
double-end-stud-bolts|din-939|din-939|one_to_many|covered|not_covered|旧站声明了 din-939 但规格矩阵仅有 din-938 5 行（din-939:0）
12-point-flange-bolts|din-34800||no_match|not_covered|not_covered|DIN 索引页（P003-R）未出现 DIN 34800，金海源资料未覆盖
"""

# 27 条旧 URL 的迁移建议（只建议，不执行）
# old_path|new_path|product_id|mapping_type|action|reason
URL_PLAN = """
/products/|/products/|new-catalog|one_to_many|keep|产品总览页保留，内容改为新分类体系（6 个类别 / 22 族 / 61 个标准产品）
/products/screws/|/products/screws/|screws|one_to_many|update|分类 URL 保留；新目录螺钉类含 8 个族 / 24 个标准产品（GB 17 + DIN 7）
/products/bolts/|/products/bolts/|bolts|one_to_many|update|分类 URL 保留；新目录螺栓类含 4 个族（含 GB 六角头/法兰面、U 型螺栓、卡子螺栓）
/products/nuts/|/products/nuts/|nuts|one_to_many|update|分类 URL 保留；新目录螺母类含 5 个族 / 11 个标准产品
/products/washers/|/products/washers/|washers|one_to_many|update|分类 URL 保留；新目录垫圈类含 2 个族 / 6 个标准产品
/products/pins/|/products/pins/||no_match|remove_after_review|新目录无 Pins 类别；旧站也无族（0 族，noindex 空壳），无证据支持保留
/products/securing/|/products/nuts/lock-nuts/|lock-nuts|recategorize|redirect_301|新目录中「防松」落到 nuts/lock-nuts（GB/T 6172.2、DIN 985、DIN 6927）；旧站为空壳分类
/products/screws/hex-socket-head-cap-screw/|/products/screws/socket-head-cap-screws/din-912/|din-912|one_to_one|redirect_301|旧站 DIN 912 全牙内六角；新目录对应 DIN 912（P031-R，证据齐全）
/products/nuts/hex-nut/|/products/nuts/hex-nuts/din-934/|din-934|one_to_one|redirect_301|旧站 DIN 934 六角螺母；新目录对应 DIN 934（P037-R）
/products/screws/countersunk-head-cap-screws/|/products/screws/socket-countersunk-screws/din-7991/|din-7991|one_to_one|redirect_301|旧站 DIN 7991 沉头；新目录对应 DIN 7991（P035-L）
/products/bolts/hex-head-bolts-fully-threaded/|/products/bolts/hex-head-bolts/din-933/|din-933|one_to_one|redirect_301|旧站 DIN 933 全牙六角头；新目录对应 DIN 933（P029-L/P029-R）
/products/washers/plain-washers/|/products/washers/plain-washers/din-125-1/|din-125-1|one_to_one|redirect_301|旧站 DIN 125 平垫圈；PDF 为 DIN 125-1（P040-R），命名映射待业务确认后执行
/products/bolts/hex-socket-head-cap-bolts-full-thread/|/products/screws/socket-head-cap-screws/din-912/|din-912|many_to_one|redirect_301|旧站第 2 个 DIN 912 族（bolts 分类）→ 与新目录同一个 DIN 912 标准产品
/products/bolts/hexagon-head-bolts-full-thread/|/products/bolts/hex-head-bolts/din-933/|din-933|many_to_one|redirect_301|旧站第 2 个 DIN 933 族 → 与新目录同一个 DIN 933
/products/bolts/hexagon-head-bolts-partial-thread/|/products/bolts/hex-head-bolts/din-931-1/|din-931-1|one_to_one|redirect_301|旧站 DIN 931 半牙；新目录为 DIN 931-1（P028-L+P028-R）
/products/bolts/hexagon-flange-bolts/|/products/bolts/hex-flange-bolts/din-6921/|din-6921|one_to_one|redirect_301|旧站 DIN 6921 法兰螺栓；新目录对应 DIN 6921（P031-L）
/products/bolts/hex-socket-head-cap-bolts/|/products/screws/socket-head-cap-screws/din-912/|din-912|many_to_one|redirect_301|旧站第 3 个 DIN 912 族 → 与新目录同一个 DIN 912
/products/bolts/hex-socket-button-head-bolts/|||no_match|keep_as_landing|金海源资料未覆盖 DIN 7380（按钮头）；保留原页作为落地页，待供应方确认后再定
/products/bolts/hex-socket-countersunk-flat-head-bolts/|/products/screws/socket-countersunk-screws/din-7991/|din-7991|many_to_one|redirect_301|旧站第 2 个 DIN 7991 族 → 与新目录同一个 DIN 7991
/products/bolts/torx-flange-head-bolts/|||no_match|keep_as_landing|ISO 7380-2 / 定制 Torx 法兰头在金海源资料中无对应；保留原页
/products/bolts/double-end-stud-bolts/|/products/studs/double-end-studs/din-938/|din-938|one_to_many|redirect_301|旧站一个族同时对应 DIN 938 与 DIN 939（P036-R / P037-L）
/products/bolts/12-point-flange-bolts/|||no_match|keep_as_landing|DIN 34800 未在金海源索引/详情页出现；保留原页
/products/astm-asme-titanium-fasteners/||asme-index-listed|one_to_many|keep_as_landing|ASME 标准仅在索引页（P004-L）被列出，详情页位于源 PDF 空白区间（p42–57）；无规格证据
/products/din-titanium-fasteners/|/products/din-titanium-fasteners/|din-index|many_to_one|update|建议改造为 DIN 标准索引页（DIN 系 27 个标准产品均可从详情页举证）
/products/iso-titanium-fasteners/||iso-index-listed|one_to_many|keep_as_landing|ISO 仅在索引页（P004-L/R）列出，详情页缺失
/products/grade-2-fasteners/|||no_match|keep_as_landing|PDF 材料表为中国牌号（GB/T 2965-2007 力学性能、GB/T 3620.1-2007 化学成分）；ASTM Grade 2 对应关系待业务确认
/products/grade-5-fasteners/|||no_match|keep_as_landing|同上；Grade 5 与 TC4 的对应关系不得自行等同
"""


BASE = "https://fastener.bozemetal.com"


def rows_of(text):
    out = []
    for line in text.strip().splitlines():
        if line.strip():
            out.append([c.strip() for c in line.split("|")])
    return out


def load_evidence():
    lp = {p["evidence_id"]: p for p in json.loads(
        (ST / "manifest/logical-pages.json").read_text(encoding="utf-8"))["logical_pages"]}
    panels = {}
    for f in sorted((ST / "manifest/pages").glob("pdf-page-*.json")):
        s = json.loads(f.read_text(encoding="utf-8"))
        for p in s["panels"]:
            panels[p["evidence_id"]] = (s, p)
    return lp, panels


def norm(s):
    return "".join(ch for ch in s.upper() if ch.isalnum() or ch == ".")


def write_03(sps, fams, idx_only, issues, stat_rows, cat_order, n_models):
    cat_cn = {"bolts": "Bolts 螺栓", "screws": "Screws 螺钉", "nuts": "Nuts 螺母",
              "washers": "Washers 垫圈", "studs": "Studs & Threaded Rods 螺柱/牙条", "rivets": "Rivets 铆钉",
              "unclassified": "（待归类）"}
    n_ext = sum(1 for s in sps if s["status"] == "extracted")
    n_pend = sum(1 for s in sps if s["status"] == "pending_review")
    L = ["# 03 · 金海源标准件产品主目录（P1-B v1）", ""]
    L.append("> 状态：**P1-B 第一版**（业务评审前的候选目录）。由 `tools/catalog-import/build_p1b.py` 从 P1-A 证据 + 人工归类表生成；**不做 OCR、不改证据**。")
    L.append("> 证据唯一来源：`docs/catalog-rebuild/02-pdf-evidence-index.md` 与 `data/catalog-staging/**`。")
    L.append("> 生成校验：标准产品 %d（详情页证据）+ %d（仅索引列出）= %d；归类问题 %d 条。" % (len(sps), len(idx_only), len(sps) + len(idx_only), len(issues)))
    L.append("")
    L.append("## 0. 状态词定义（统一口径，含 P1-A 审计遗留 A4）")
    L.append("")
    L.append("| 状态 | 含义 | 本版数量 |")
    L.append("| --- | --- | --- |")
    L.append("| `extracted` | 已从 PDF 提取到证据（OCR/图像/表格块），**未**人工核验 | %d 条标准产品 |" % n_ext)
    L.append("| `pending_review` | 待人工核验（标准号/归类/型号/参数表/图像） | 标准产品 %d 条 + 全部型号与图像 |" % n_pend)
    L.append("| `verified` | 人工核验通过，内容与原始资料一致 | **0**（本版尚无） |")
    L.append("| `not_covered` | 现有资料未覆盖（详情页缺失或未出现） | %d 条 |" % len(idx_only))
    L.append("| `supplier_confirmation_required` | 需供应方确认可供（资料列出 ≠ 可供） | 全量待确认 |")
    L.append("")
    L.append("## 1. 概览")
    L.append("")
    L.append("| 指标 | 数值 |")
    L.append("| --- | --- |")
    L.append("| Category 产品大类 | %d |" % len(stat_rows))
    L.append("| Family 产品族 | %d |" % len(fams))
    L.append("| Standard Product（有详情页证据） | %d（extracted %d + pending_review %d） |" % (len(sps), n_ext, n_pend))
    L.append("| Standard Product（仅索引页列出） | %d |" % len(idx_only))
    L.append("| Model 型号候选（OCR 原文去重） | %d |" % n_models)
    L.append("| Specification 参数表（P1-A structured） | 2 张（其余 19 张待核验） |")
    L.append("| 图像资产（pending_review） | 128 |")
    L.append("")
    L.append("| Category | 族数 | 标准产品数 |")
    L.append("| --- | --- | --- |")
    for cat, nf, nsp in stat_rows:
        L.append("| %s | %d | %d |" % (cat_cn.get(cat, cat), nf, nsp))
    L.append("")
    L.append("## 2. 产品层级树")
    L.append("")
    for cat in cat_order:
        fns = sorted([f for (c, f) in fams if c == cat])
        L.append("### 2.%d %s（%d 族）" % (cat_order.index(cat) + 1, cat_cn.get(cat, cat), len(fns)))
        L.append("")
        for f in fns:
            items = fams[(cat, f)]
            L.append("- **%s**（%d）：%s" % (f, len(items), " · ".join(
                "%s-%s" % (x["standard"], x["revision"]) if x["revision"] not in ("", "—") else x["standard"] for x in items)))
        L.append("")
    L.append("## 3. 标准产品明细表（%d）" % len(sps))
    L.append("")
    L.append("| sp_id | 标准(版本) | 英文名 | 中文名 | 族 | 证据 | 物理页 | 印刷页 | 型号候选 | 图 | 表 | 标准号来源 | 状态 |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for sp in sps:
        L.append("| `%s` | %s %s | %s | %s | %s | %s | %s | %s | %d | %d | %d | %s | %s |" % (
            sp["sp_id"], sp["standard"], sp["revision"], sp["name_en"], sp["name_zh"], sp["family"],
            ",".join(sp["evidence"]), ",".join(str(x) for x in sp["pdf_pages"]),
            ",".join(sp["printed_pages"]) or "none", len(sp["models"]), sp["images"], sp["tables"],
            "ocr_candidate" if sp["std_candidate_hit"] else "ocr_title_line", sp["status"]))
    L.append("")
    L.append("> 备注（逐条）：")
    for sp in sps:
        if sp["note"]:
            L.append("> - `%s`：%s" % (sp["sp_id"], sp["note"]))
    L.append("")
    L.append("## 4. 索引页列出、详情页缺失（not_covered，%d）" % len(idx_only))
    L.append("")
    L.append("> 来源：p3/p4 标准索引页（GB/DIN/ANSI-ASME/ISO），带印刷页码；而物理页 p42–57 在本 PDF 内为空白（`blank_in_source_pdf`），对应印刷页约 78–109。")
    L.append("> 因此这些标准**仅被索引列出**，无规格/图像证据；不得用其他标准或行业常识补全。")
    L.append("")
    L.append("> P2 裁决 Q-A17/A18/A19：本表为标准索引记录，**不建规格页**、暂列 `unclassified`；条目由 P004-L / P004-R / P003-R 索引页 OCR 证据直接读取（**取代早先 18 条的正则候选版**，截断项 `ASME B18.2.` 实为 B18.2.1 / B18.2.5M 等多条的正则误报，已移除）。")
    L.append("")
    L.append("| sp_id | 体系 | 标准 | 版本 | 名称提示（索引） | 印刷页 | 证据 | 状态 |")
    L.append("| --- | --- | --- | --- | --- | --- | --- | --- |")
    for it in idx_only:
        L.append("| `%s` | %s | %s | %s | %s | %s | %s | not_covered |" % (
            it["sp_id"], it["system"], it["standard"], it["revision"], it["name_hint"],
            it["printed"], ",".join(it["evidence"])))
    L.append("")
    L.append("## 5. 证据覆盖情况")
    L.append("")
    L.append("- 标准号来源：%d/%d 由 OCR 标准候选命中；%d/%d 取自面板标题行（逐条见备注）" % (
        sum(1 for s in sps if s["std_candidate_hit"]), len(sps),
        sum(1 for s in sps if not s["std_candidate_hit"]), len(sps)))
    L.append("- 型号：全部为 OCR 候选（`pending_review`），未归一、未确认；跨标准重复型号未合并")
    L.append("- 规格参数：P1-A 表格 structured 仅 2/21；产品页尺寸表网格未解析 → 参数维度 **P2-C 暂缓**，P3 按产品需要逐表核验")
    L.append("- 图像：128 个裁切资产全部 `pending_review`，已按 evidence 归属到标准产品（图数见明细表）")
    L.append("- p41：`P041-F` 为**混合面板**，已拆为 `din-9021` 与 `din-127` 两条（各自引用同一 evidence，备注已标）")
    L.append("- 索引页列出 %d 条（ASME 15 / ISO 18 / DIN 2 / 其他 4）：**仅有索引证据、无详情页** → `not_covered`（P2 裁决 Q-A17/A18）" % len(idx_only))
    L.append("- `pending_review` 标准产品 1 条：`gb-1220-stud`（Q-B1：GB/T 1220 为不锈钢棒标准，归属待确认）")
    L.append("")
    L.append("## 6. 页面类型与 URL 方案（草案，不实施）")
    L.append("")
    L.append("| 页面类型 | 建议 URL | 说明 |")
    L.append("| --- | --- | --- |")
    L.append("| 产品总览 | `/products/` | 现有 URL，保留 |")
    L.append("| 分类页 | `/products/<category>/` | 6 类（`unclassified` 待归类桶不建页） |")
    L.append("| 产品族页 | `/products/<category>/<family>/` | 22 族 + 1 待归类组，每族列出旗下标准产品 |")
    L.append("| 标准产品详情页 | `/products/<category>/<family>/<sp_id>/` | **一个标准产品一页**；Model/规格为页内表格 |")
    L.append("| 标准参考页 | `/standards/<system>/` | 可选；P3 阶段决定是否建（旧站页面处置见 D9，与本目录无关） |")
    L.append("| 材料参考页 | 待定 | 需业务确认 ASTM Grade ↔ GB 牌号对应后才建 |")
    L.append("")
    L.append("- 型号（M6×20 等）**不单独建页**，作为详情页规格表行。")
    L.append("- %d 条 index-only 标准**不建类型页**（Q-A17），仅作标准索引条目（无规格表）。" % len(idx_only))
    L.append("")
    L.append("## 7. P2 关闭状态（目录冻结 `P2-FREEZE-1`）")
    L.append("")
    L.append("- 结构类问题已全部在 P2 关闭；逐条裁决 / 依据 / 落点见 `06-p2-business-decisions.md` §0.2；旧站承接与 301 已按 D9 关闭，不再作为本目录的结构输入。")
    L.append("- 仍为 **P2-C 暂缓**（不阻塞冻结）：参数表结构化 · SKU 编码 · p41 重切分 · 48 型号归一化 · 128 图像审核 · 低置信 OCR。")
    L.append("- 技术性待人工确认（已标注，不阻塞）：`asme-spring-washer-p91` 编号块未识别 · `asme-b18-3-t2a`/`iso-10642` 与 p86/p99 同行配对 · `din-85`/`din-551` 同面板标准 · `jbt-1119` 材质列牌号值。")
    L.append("")
    L.append("## 8. 相关文件")
    L.append("")
    L.append("- `02-pdf-evidence-index.md`（证据索引）· `06-p2-business-decisions.md`（P2 裁决与冻结声明）")
    L.append("- `04-legacy-product-coverage.csv` / `05-url-migration-plan.csv`：按 D9 保留为历史记录，不再维护")
    L.append("- `README.md`（字段字典与纪律）")
    (DOCS / "03-master-product-catalog.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    return len(L)


def main():
    lp, panels = load_evidence()
    sps = []
    issues = []
    for block, src in ((SP_GB, "GB"), (SP_DIN, "DIN"), (SP_SPECIAL, "SPECIAL")):
        for r in rows_of(block):
            sp = {"sp_id": r[0], "category": r[1], "family": r[2], "standard": r[3],
                  "revision": r[4], "name_en": r[5], "name_zh": r[6],
                  "evidence": [e for e in r[7].split(",") if e], "note": r[8] if len(r) > 8 else "",
                  "section": src, "status": "extracted"}
            if sp["family"] == "pending-classification":
                sp["status"] = "pending_review"
            sps.append(sp)
    ids = [s["sp_id"] for s in sps]
    dup = [k for k, v in Counter(ids).items() if v > 1]
    if dup:
        issues.append("duplicate sp_id: %s" % dup)

    # 证据回填 + 校验
    for sp in sps:
        models, pdfs, printed, imgs, tbls, cand_hit = [], [], [], 0, 0, False
        for eid in sp["evidence"]:
            if eid not in panels:
                issues.append("%s: evidence_id not found: %s" % (sp["sp_id"], eid))
                continue
            s, p = panels[eid]
            if s.get("blank_in_source_pdf"):
                issues.append("%s: evidence is blank page: %s" % (sp["sp_id"], eid))
            pdfs.append(s["page"])
            meta = lp.get(eid, {})
            if meta.get("printed_page_number", "none") != "none":
                printed.append(meta["printed_page_number"])
            for m in p.get("models", []):
                if m["raw"] not in models:
                    models.append(m["raw"])
            imgs += len(p["images"])
            tbls += len(p["tables"])
            for c in p.get("standards", []):
                if norm(sp["standard"]).startswith(norm(c["raw"])[:8]) or norm(c["raw"]).startswith(norm(sp["standard"])[:8]):
                    cand_hit = True
        sp["models"] = models
        sp["pdf_pages"] = sorted(set(pdfs))
        sp["printed_pages"] = printed
        sp["images"] = imgs
        sp["tables"] = tbls
        sp["std_candidate_hit"] = cand_hit
        if not sp["evidence"]:
            issues.append("%s: no evidence" % sp["sp_id"])

    idx_only = []
    for r in rows_of(INDEX_ONLY):
        eid = r[5]
        if eid not in panels:
            issues.append("index-only evidence missing: %s" % eid)
        idx_only.append({"sp_id": r[0], "system": r[1], "standard": r[2], "revision": r[3],
                         "name_hint": r[4], "evidence": [eid],
                         "printed": r[6] if len(r) > 6 else "—", "status": "not_covered"})

    # 汇总统计
    cat_order = ["bolts", "screws", "nuts", "washers", "studs", "rivets"]
    fams = defaultdict(list)
    for sp in sps:
        fams[(sp["category"], sp["family"])].append(sp)
    stat_rows = []
    for cat in cat_order:
        fns = [f for (c, f) in fams if c == cat]
        n_sp = sum(len(fams[(cat, f)]) for f in fns)
        stat_rows.append((cat, len(fns), n_sp))
    oth = [f for (c, f) in fams if c not in cat_order]
    if oth:
        cat_order = cat_order + [c for c in dict.fromkeys(k[0] for k in fams) if c not in cat_order]
        for cat in [c for c in cat_order if c not in dict.fromkeys(r[0] for r in stat_rows)]:
            fns = [f for (c, f) in fams if c == cat]
            stat_rows.append((cat, len(fns), sum(len(fams[(cat, f)]) for f in fns)))
    n_models = len({m for sp in sps for m in sp["models"]})
    print("SP", len(sps), "index_only", len(idx_only), "families", len(fams), "unique_model_candidates", n_models)
    print("std_candidate_hit", sum(1 for s in sps if s["std_candidate_hit"]), "/", len(sps))
    print("issues", len(issues))
    for i in issues[:20]:
        print("  !", i)
    return sps, fams, idx_only, issues, stat_rows, cat_order, n_models


SPEC_TR = {"pdf_confirmed": "evidence_present_pending_review"}


def write_04(sps, idx_only):
    by_id = {s["sp_id"]: s for s in sps}
    fams = {r["family_id"]: r for r in csv.DictReader(
        open(ROOT / "data/products/families.csv", encoding="utf-8"))}
    inv = list(csv.DictReader(open(DOCS / "01-existing-url-inventory.csv", encoding="utf-8-sig")))
    url_by_fid = {r["url"].rstrip("/").split("/")[-1]: r["url"] for r in inv
                  if r["page_type"] == "product_family"}
    header = ["direction", "legacy_url", "legacy_family_id", "legacy_product_id", "legacy_model",
              "legacy_specification", "legacy_name", "legacy_category", "legacy_standard",
              "new_category", "new_family", "new_standard_product", "new_product_id", "mapping_type",
              "coverage_status", "evidence_id", "spec_evidence_status", "pending_questions",
              "decision_owner", "notes"]
    rows, mapped = [], set()
    for m in rows_of(LEGACY_MAP):
        fid, lstd, new_ids, mtype, cov, spec, pend = m
        f = fams.get(fid)
        if f is None:
            rows.append(["legacy_to_new"] + [""] * 19)
            continue
        dim = ROOT / "data/products/dimensions" / (fid + ".csv")
        drows = list(csv.DictReader(open(dim, encoding="utf-8"))) if dim.exists() else []
        sel = [r for r in drows if (r.get("standard") or "").strip() == lstd]
        threads = []
        for r in sel:
            t = (r.get("thread") or "").strip() or "none"
            if t not in threads:
                threads.append(t)
        if not threads:
            threads = ["none"]
        nids = [x for x in new_ids.split(",") if x]
        sp = by_id.get(nids[0]) if nids else None
        if sp:
            mapped.add(sp["sp_id"])
        for t in threads:
            n = len([r for r in sel if ((r.get("thread") or "").strip() or "none") == t])
            rows.append([
                "legacy_to_new", url_by_fid.get(fid, ""), fid, "%s#%s" % (fid, lstd), t,
                "%d spec rows (thread %s) in data/products/dimensions/%s.csv" % (n, t, fid),
                f["name"], f["category"], lstd,
                sp["category"] if sp else "none", sp["family"] if sp else "none",
                sp["standard"] if sp else "none", nids[0] if nids else "",
                mtype, cov, ",".join(sp["evidence"]) if sp else "",
                SPEC_TR.get(spec, spec), pend,
                "business+supplier" if cov == "not_covered" else ("business" if pend else "catalog-owner"),
                "mapping只提候选，未合并、未删除旧页"])
    for it in idx_only:
        rows.append(["new_to_legacy", "", "none", "none", "none", "none", "none", "none", "none",
                     "unclassified", "index-listed", it["standard"], it["sp_id"], "no_match",
                     "new_in_catalog", ",".join(it["evidence"]), "not_covered",
                     "仅索引页列出、详情页缺失；是否建页/可供待确认",
                     "business+supplier", "index-listed only"])
    for sp in sps:
        if sp["sp_id"] in mapped:
            continue
        rows.append(["new_to_legacy", "", "none", "none", "none", "none", "none", "none", "none",
                     sp["category"], sp["family"], sp["standard"], sp["sp_id"], "no_match",
                     "new_in_catalog", ",".join(sp["evidence"]), "evidence_present_pending_review",
                     "旧站无对应产品需求；新增产品线后续裁决",
                     "catalog-owner", ""])
    with open(DOCS / "04-legacy-product-coverage.csv", "w", newline="", encoding="utf-8-sig") as fh:
        wr = csv.writer(fh)
        wr.writerow(header)
        wr.writerows(rows)
    return len(rows)


RISK = {
    "keep": "无（URL 不变，仅内容重建）",
    "update": "同 URL 内容重建：需保证旧页主题连续，避免流量抖动",
    "redirect_301": "需确认旧页搜索意图与新标准产品一致；禁止重定向链与循环",
    "keep_as_landing": "旧需求未被金海源资料覆盖；下架将丢失覆盖，需业务/供应确认",
    "remove_after_review": "删除前需评审；无产品需求与证据支撑",
    "no_target": "无对应目标页",
}


def write_05():
    inv = list(csv.DictReader(open(DOCS / "01-existing-url-inventory.csv", encoding="utf-8-sig")))
    inv_urls = [r["url"] for r in inv]
    header = ["old_url", "new_url", "product_id", "mapping_type", "action", "redirect_status",
              "search_value_evidence", "reason", "risk", "decision_owner", "status"]
    seen, rows = set(), []
    for old_path, new_path, pid, mtype, action, reason in rows_of(URL_PLAN):
        old_url = BASE + old_path
        seen.add(old_url)
        owner = "business+supplier" if action == "keep_as_landing" else (
            "business" if action == "remove_after_review" else "catalog-owner")
        rows.append([old_url, (BASE + new_path) if new_path else "", pid, mtype, action,
                     "proposed" if action == "redirect_301" else "not_planned",
                     "not_required_by_business", reason, RISK.get(action, ""), owner, "proposed"])
    missing = [u for u in inv_urls if u not in seen]
    extra = [u for u in seen if u not in set(inv_urls)]
    with open(DOCS / "05-url-migration-plan.csv", "w", newline="", encoding="utf-8-sig") as fh:
        wr = csv.writer(fh)
        wr.writerow(header)
        wr.writerows(rows)
    print("05 rows", len(rows), "missing_old_urls", len(missing), "extra", len(extra))
    for u in missing:
        print("  ! missing", u)
    return len(rows)


def run():
    sps, fams, idx_only, issues, stat_rows, cat_order, n_models = main()
    n03 = write_03(sps, fams, idx_only, issues, stat_rows, cat_order, n_models)
    n04 = n05 = 0
    if "--only-03" not in sys.argv:
        n04 = write_04(sps, idx_only)
        n05 = write_05()
    print("WRITTEN 03_lines=%d 04_rows=%d 05_rows=%d" % (n03, n04, n05))


if __name__ == "__main__":
    run()



