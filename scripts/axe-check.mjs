// axe-check.mjs — onda 6 (16/12/2026): axe-core real sobre docs/index.html
// (jsdom), sem mudar a interface (pausa design). Ferramentas pinadas
// instaladas pelo job do CI em tools-axe/:
//   npm install --prefix tools-axe axe-core@4.14.1 jsdom@27.4.0
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { join } from 'node:path';
const require = createRequire(join(process.cwd(), 'tools-axe', 'package.json'));
const { JSDOM } = require('jsdom');
const axe = require('axe-core');
const html = readFileSync('docs/index.html', 'utf8');
const dom = new JSDOM(html, { url: 'https://exemplo.local/' });
const resultado = await axe.run(dom.window.document.documentElement, {
  rules: { 'color-contrast': { enabled: false } },
});
const graves = resultado.violations.filter(
  (v) => ['critical', 'serious'].includes(v.impact));
if (graves.length) {
  console.error('axe: violacoes critical/serious:', graves.map((v) => v.id).join(', '));
  process.exit(1);
}
console.log('axe: 0 violacoes critical/serious;', resultado.violations.length, 'menores registradas');
