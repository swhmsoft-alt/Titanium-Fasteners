import {
	CATEGORIES,
	FAMILIES,
	SP_ASSETS,
	SP_ASSETS_V2,
	STANDARD_PRODUCTS,
	spPath,
	type ProductCardView,
} from '@data/products';

export type CatalogCard = ProductCardView & { kind: 'family' | 'product' };

export interface CatalogCollection {
	items: CatalogCard[];
	familyCount: number;
	productCount: number;
}

const productRows = STANDARD_PRODUCTS.filter((sp) => sp.page === 'yes');
const familyIdBySku = new Map(FAMILIES.map((family) => [family.sku, family.family_id]));
const categoryIdByFamily = new Map(FAMILIES.map((family) => [family.family_id, family.category]));
const categoryImageById = new Map(CATEGORIES.map((category) => [category.id, category.image]));

const productPhotoBySp = new Map<string, string>();
for (const asset of SP_ASSETS_V2) {
	if (asset.asset_role === 'product_photo' && asset.image_path) {
		productPhotoBySp.set(asset.sp_id, asset.image_path);
	}
}
for (const asset of SP_ASSETS) {
	if (asset.asset_type === 'product_photo' && asset.image_path && !productPhotoBySp.has(asset.sp_id)) {
		productPhotoBySp.set(asset.sp_id, asset.image_path);
	}
}

const productImageBySp = new Map<string, string>();
const productImageByFamily = new Map<string, string>();
for (const sp of productRows) {
	const image = sp.image || productPhotoBySp.get(sp.sp_id) || '';
	productImageBySp.set(sp.sp_id, image);
	if (image && !productImageByFamily.has(sp.family_id)) {
		productImageByFamily.set(sp.family_id, image);
	}
}

/** Build Family-first cards for the overview or one category. */
export function buildCatalogCollection(
	familyProducts: ProductCardView[],
	categoryId?: string,
): CatalogCollection {
	const scopedProducts = categoryId
		? productRows.filter((sp) => sp.category === categoryId)
		: productRows;

	const familyItems: CatalogCard[] = familyProducts.map((product) => {
		const familyId = familyIdBySku.get(product.sku);
		const productCategoryId = familyId ? categoryIdByFamily.get(familyId) : undefined;
		const image =
			product.image ||
			(familyId ? productImageByFamily.get(familyId) : '') ||
			(productCategoryId ? categoryImageById.get(productCategoryId) : '') ||
			product.image;
		return { ...product, image, kind: 'family' };
	});

	const productItems: CatalogCard[] = scopedProducts.map((sp) => ({
		sku: `SP-${sp.sp_id}`,
		standards: [sp.standard_number],
		title: sp.name_en,
		href: spPath(sp.category, sp.family_id, sp.sp_id),
		image: productImageBySp.get(sp.sp_id) || '',
		alt: sp.name_en,
		description: sp.name_zh,
		material: '',
		status: 'published',
		filters: {
			standard: [sp.standard_id],
			type: [],
			thread: [],
			material: [],
			finish: [],
			length: [],
		},
		kind: 'product',
	}));

	return {
		items: [...familyItems, ...productItems],
		familyCount: familyItems.length,
		productCount: productItems.length,
	};
}
