/**
 * src/data/entity.ts — 全站实体（Entity）唯一真相源。
 *
 * WHY
 * ---
 * 本仓此前有多套各说各话的 Organization：contact.astro、industries-application.ts、
 * fastener-coatings/jsonld.ts 以及若干产品页各自内联了一份，name / description / @id
 * 写法都不一样。搜索引擎看到的因此不是「一个钛紧固件工厂」，而是「几个互不相干的组织」。
 *
 * 这里给出唯一一份实体定义，全站 JSON-LD 只描述一个主体：
 *
 *   本站（钛紧固件） → parentOrganization: BOZE CNC Ti（www.bozemetal.com，集团母体）
 *                     → sameAs: 三个站点的规范 URL（告诉搜索引擎「这三个是同一主体的门面」）
 *
 * 边界：
 *   · 不改路由、不改全局 CSS、不改产品数据；
 *   · legalName 取 SITE.legalName（法定主体改名属另一轮，本轮不擅自改名）；
 *   · 全站 Organization 的 @id 统一为 `<SITE.url>/#organization`。
 */
import { FOOTER_CONTACT, GROUP_SITES, SITE } from '@config/site';

/** 全站唯一的 Organization 节点 @id（页面级 JSON-LD 用 { '@id': ... } 引用它）。 */
export const ORGANIZATION_ID = `${SITE.url}/#organization`;

/** 全站唯一的 WebSite 节点 @id。 */
export const WEBSITE_ID = `${SITE.url}/#website`;

/** 集团母体（BOZE CNC Ti / www.bozemetal.com）的节点 @id。 */
export const PARENT_ORGANIZATION_ID = 'https://www.bozemetal.com/#organization';

/**
 * 集团母体节点 —— 「三站同属一个主体」的机器可读表达。
 *
 * fastener 站通过 parentOrganization 指向它；www.bozemetal.com 通过 sameAs
 * 覆盖三个站点的规范 URL。
 */
export function buildParentOrganization(): Record<string, unknown> {
	return {
		'@type': 'Organization',
		'@id': PARENT_ORGANIZATION_ID,
		name: 'BOZE CNC Ti',
		legalName: 'Baoji Boze Metal Products Co., Ltd.',
		url: 'https://www.bozemetal.com/',
		description:
			'Titanium parts manufacturer in Baoji, Shaanxi — CNC machining, forged and turned ' +
			'fasteners, additive manufacturing and surface treatment, supplying aerospace, ' +
			'medical, semiconductor and industrial buyers.',
		sameAs: GROUP_SITES.map((site) => site.url),
	};
}

/**
 * 本站（钛紧固件）的 Organization 节点 —— 全站 JSON-LD 里的唯一组织实体。
 *
 * name                = 站点品牌名（SITE.name）
 * legalName           = 运营主体（沿用 SITE.legalName —— 企业实体全称）
 * parentOrganization  = 集团母体 BOZE CNC Ti
 * sameAs              = 三个站点的规范 URL
 * contactPoint        = 全站统一的销售联系点（与页脚 /contact/ 页同一份数据）
 */
export function buildOrganization(): Record<string, unknown> {
	return {
		'@type': 'Organization',
		'@id': ORGANIZATION_ID,
		name: SITE.name,
		legalName: SITE.legalName,
		url: `${SITE.url}/`,
		email: FOOTER_CONTACT.email,
		description:
			'Titanium fastener manufacturer producing standard and custom titanium bolts, ' +
			'screws, studs, nuts and washers to DIN, ISO, ASTM F467 / F468 and ASME, M1.6-M36, ' +
			'in CP Grade 2 and Grade 5 Ti-6Al-4V, with EN 10204 3.1 material certification.',
		address: {
			'@type': 'PostalAddress',
			streetAddress:
				'C4 Workshop, North Area of High Tech Auto Parts, Business Incubation Base, ' +
				'FengHuang 10th Road, High Tech Development Zone',
			addressLocality: 'Baoji',
			addressRegion: 'Shaanxi',
			postalCode: '721013',
			addressCountry: 'CN',
		},
		contactPoint: {
			'@type': 'ContactPoint',
			contactType: 'sales',
			email: FOOTER_CONTACT.email,
			telephone: FOOTER_CONTACT.whatsapp,
			availableLanguage: ['English'],
			areaServed: ['Europe', 'North America', 'Asia'],
		},
		brand: {
			'@type': 'Brand',
			name: 'BOZE',
		},
		parentOrganization: { '@id': PARENT_ORGANIZATION_ID },
		sameAs: GROUP_SITES.map((site) => site.url),
	};
}

/** 本站 WebSite 节点 —— publisher 指回唯一的 Organization。 */
export function buildWebSite(): Record<string, unknown> {
	return {
		'@type': 'WebSite',
		'@id': WEBSITE_ID,
		url: `${SITE.url}/`,
		name: SITE.name,
		description: SITE.description,
		publisher: { '@id': ORGANIZATION_ID },
		inLanguage: SITE.locale,
	};
}

/** 全站基础图谱 —— 无页面级 JSON-LD 时的默认注入内容。 */
export function buildBaseGraph(): Record<string, unknown>[] {
	return [buildParentOrganization(), buildOrganization(), buildWebSite()];
}

/** 身份字段 —— 出现同 @id 的页面节点时，这些字段一律以本文件为准。 */
const IDENTITY_KEYS = [
	'@type',
	'@id',
	'name',
	'legalName',
	'url',
	'brand',
	'parentOrganization',
	'sameAs',
	'publisher',
	'inLanguage',
] as const;

/** @id 别名 —— 旧代码里 Organization 的 @id 写法不统一（有无尾部斜杠两种）。 */
const ORGANIZATION_ID_ALIASES = new Set([`${SITE.url}/#organization`, `${SITE.url}#organization`]);

function isType(node: Record<string, unknown>, type: string): boolean {
	const value = node['@type'];
	if (Array.isArray(value)) return value.includes(type);
	return value === type;
}

/**
 * 判断一个节点描述的是否就是「本站这个组织」。
 *
 * 命中条件（任一）：
 *   · @id 等于本站 Organization 的任一别名；
 *   · @type 是 Organization 且 url 指向本站域名；
 *   · @type 是 Organization 且没有 @id、但 name 与本站品牌名一致。
 */
function isOurOrganization(node: Record<string, unknown>): boolean {
	if (!isType(node, 'Organization')) return false;
	const id = node['@id'];
	if (typeof id === 'string' && ORGANIZATION_ID_ALIASES.has(id)) return true;
	const url = node['url'];
	if (typeof url === 'string' && url.startsWith(SITE.url)) return true;
	if (!id && node['name'] === SITE.name) return true;
	return false;
}

/**
 * 递归清洗页面节点：把内嵌的「本站 Organization」对象换成对规范节点的引用。
 *
 * 页面里常见写法：provider: { '@type': 'Organization', name: SITE.name } ——
 * 这类内嵌声明如果不换掉，同一页会出现第二个组织实体，实体关系仍然是散的。
 */
function sanitizeNested(value: unknown): unknown {
	if (Array.isArray(value)) return value.map((item) => sanitizeNested(item));
	if (!value || typeof value !== 'object') return value;

	const obj = value as Record<string, unknown>;
	if (isOurOrganization(obj)) return { '@id': ORGANIZATION_ID };

	const out: Record<string, unknown> = {};
	for (const [key, item] of Object.entries(obj)) {
		out[key] = sanitizeNested(item);
	}
	return out;
}

/**
 * 把页面自带的 jsonLd 拆成节点数组。
 *
 * 页面传入的结构有四种形态，全部要兼容：
 *   ① 顶层数组（每项自带 @context）—— 例：首页
 *   ② { '@context', '@graph': [...] } —— 例：/contact/、行业页
 *   ③ { '@context', '@type': ... } 单节点 —— 例：部分产品页
 *   ④ undefined
 *
 * 节点内的 '@context' 会被剥掉：合并后的文档顶层已有唯一的 @context，
 * 节点内再带一份属于冗余，部分解析器会因此报错。
 */
function toNodes(input: unknown): Record<string, unknown>[] {
	if (!input) return [];
	if (Array.isArray(input)) return input.flatMap((item) => toNodes(item));
	if (typeof input !== 'object') return [];

	const obj = input as Record<string, unknown>;
	if (Array.isArray(obj['@graph'])) {
		return (obj['@graph'] as unknown[]).flatMap((item) => toNodes(item));
	}

	const { '@context': _context, ...rest } = obj;
	return Object.keys(rest).length ? [rest] : [];
}

/**
 * 合并页面级 jsonLd 与全站基础图谱，输出**唯一一个** @graph。
 *
 * 合并规则：
 *   · 页面节点就是本站 Organization → 与规范节点合并：身份字段（name / legalName /
 *     url / brand / parentOrganization / sameAs）以规范节点为准，页面额外的
 *     address / contactPoint / email / description 保留；
 *   · 页面节点内嵌了本站 Organization → 换成 { '@id': ORGANIZATION_ID } 引用；
 *   · 其他节点（FAQPage / ItemList / Product / BreadcrumbList …）→ 原样保留。
 */
export function buildJsonLdGraph(pageJsonLd?: unknown): Record<string, unknown> {
	const canonical = buildBaseGraph();
	const merged = [...canonical];
	const canonicalById = new Map(
		canonical.map((node) => [String(node['@id']), node] as const),
	);

	for (const raw of toNodes(pageJsonLd)) {
		// ① 本站的 Organization（不论 @id 写法）→ 与规范节点合并
		if (isOurOrganization(raw)) {
			const combined: Record<string, unknown> = { ...canonical[1], ...raw };
			for (const key of IDENTITY_KEYS) {
				combined[key] = canonical[1][key];
			}
			combined['@id'] = ORGANIZATION_ID;
			merged[1] = combined;
			continue;
		}

		// ② 与规范节点同 @id（如首页自带的 WebSite）→ 就地合并，不产生第二个节点
		const id = typeof raw['@id'] === 'string' ? raw['@id'] : '';
		const base = id ? canonicalById.get(id) : undefined;
		if (base) {
			const combined: Record<string, unknown> = { ...base, ...raw };
			for (const key of IDENTITY_KEYS) {
				if (key in base) combined[key] = base[key];
			}
			const index = merged.findIndex((item) => item['@id'] === id);
			merged[index] = combined;
			continue;
		}

		// ③ 其余节点原样保留（内嵌的本站 Organization 换成引用）
		merged.push(sanitizeNested(raw) as Record<string, unknown>);
	}

	return {
		'@context': 'https://schema.org',
		'@graph': merged,
	};
}
