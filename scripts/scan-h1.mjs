/**
 * scan-h1 — 列出各页面 <h1> 的实际落点（文件 + 行号 + 文案），用于 TDK 批量比对。
 * 一次性排查工具，不参与构建。
 */
import { readFileSync, readdirSync, statSync } from 'node:fs';
import { join, relative, resolve } from 'node:path';

const ROOT = resolve(process.cwd());
const PAGES = join(ROOT, 'src');

function walk(dir) {
	const out = [];
	for (const name of readdirSync(dir)) {
		const p = join(dir, name);
		if (statSync(p).isDirectory()) out.push(...walk(p));
		else if (name.endsWith('.astro')) out.push(p);
	}
	return out;
}

for (const file of walk(PAGES).sort()) {
	const src = readFileSync(file, 'utf8');
	const lines = src.split('\n');
	lines.forEach((line, i) => {
		if (!/<h1[\s>]/.test(line)) return;
		const text = line.replace(/<[^>]+>/g, ' ').replace(/\{[^}]*\}/g, '<EXPR>').replace(/\s+/g, ' ').trim();
		console.log(`${relative(ROOT, file)}:${i + 1} :: ${text}`);
	});
}
