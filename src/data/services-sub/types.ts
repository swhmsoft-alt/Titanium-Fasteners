/**
 * Shared block types for the current service capability pages.
 *
 * Kept separate from page content so retiring legacy service data never changes
 * the type contract used by ServiceBlocks and capabilities.
 */

export interface SubBreadcrumb {
	label: string;
	href?: string;
}

export interface SubImage {
	src: string;
	alt: string;
	ratio: string;
	width: number;
	height: number;
}

export interface SubBlock {
	kind: string;
	[key: string]: unknown;
}
