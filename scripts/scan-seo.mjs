/**
 * scan-seo — 列出每个 .astro 页面的 <BaseLayout> 开标签（title / description 落点）
 * 与 <h1> 落点，供 TDK 批量改造时定位。一次性排查工具，不参与构建。
 */
import { readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { join, relative, resolve } from 'node:path';

const ROOT = resolve(process.cwd());
const SRC = join(ROOT, 'src');

function walk(dir) {
	const out = [];
	for (const name of readdirSync(dir)) {
		const p = join(dir, name);
		if (statSync(p).isDirectory()) out.push(...walk(p));
		else if (name.endsWith('.astro')) out.push(p);
	}
	return out;
}

const rows = [];
for (const file of walk(SRC).sort()) {
	const src = readFileSync(file, 'utf8');
	const lines = src.split('\n');
	lines.forEach((line, i) => {
		if (/<BaseLayout/.test(line) || /<h1[\s>]/.test(line)) {
			const text = line.replace(/\s+/g, ' ').trim().slice(0, 150);
			rows.push(`${relative(ROOT, file)}:${i + 1} :: ${text}`);
		}
	});
}
writeFileSync('_seo_scan.txt', rows.join('\n'), 'utf8');
console.log('rows', rows.length);
