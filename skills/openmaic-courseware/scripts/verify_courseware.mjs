#!/usr/bin/env node
/**
 * Zero-dependency offline HTML5 courseware quality gate for `openmaic-courseware`.
 * Checks:
 *   1. File size & line count summary
 *   2. Zero external HTTP(S) asset/CDN/font links (strictly offline-ready)
 *   3. Inline <script> syntax validation via Node vm.Script
 *   4. Presence of <canvas> and all 5 required classroom modules
 *   5. Heuristic audit for Canvas arc negative-angle / overflow hazards
 *
 * Usage:
 *   node scripts/verify_courseware.mjs path/to/courseware.html
 */

import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';

const target = process.argv[2];
if (!target) {
  console.error('Usage: node scripts/verify_courseware.mjs <courseware.html>');
  process.exit(2);
}

const fullPath = path.resolve(target);
if (!fs.existsSync(fullPath)) {
  console.error(`File not found: ${fullPath}`);
  process.exit(2);
}

const html = fs.readFileSync(fullPath, 'utf8');
const bytes = Buffer.byteLength(html, 'utf8');
const lines = html.split(/\r?\n/).length;

const errors = [];
const warnings = [];

// 1. Check zero external resource URLs (src/href/url()/import)
const extAttrRe = /(?:src|href)\s*=\s*["']\s*(https?:\/\/[^"'\s]+|\/\/[^"'\s]+)/gi;
const extCssUrlRe = /url\(\s*["']?\s*(https?:\/\/[^)"'\s]+|\/\/[^)"'\s]+)/gi;
const extImportRe = /@import\s+(?:url\()?["']\s*(https?:\/\/[^)"'\s]+|\/\/[^)"'\s]+)/gi;

const externalRefs = new Set();
for (const re of [extAttrRe, extCssUrlRe, extImportRe]) {
  let m;
  while ((m = re.exec(html)) !== null) {
    externalRefs.add(m[1]);
  }
}
if (externalRefs.size > 0) {
  errors.push(`Found external network links (breaks offline classroom use): ${[...externalRefs].join(', ')}`);
}

// 2. Validate every inline <script> block syntax with vm.Script
const scriptRe = /<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)<\/script>/gi;
let scriptCount = 0;
let sm;
while ((sm = scriptRe.exec(html)) !== null) {
  scriptCount += 1;
  const code = sm[1];
  if (!code.trim()) continue;
  try {
    new vm.Script(code, { filename: `${path.basename(fullPath)}#script-${scriptCount}` });
  } catch (err) {
    errors.push(`JS syntax error in <script #${scriptCount}>: ${err.message}`);
  }
}
if (scriptCount === 0) {
  errors.push('No inline <script> block found (interactive simulation missing).');
}

// 3. Check <canvas> & required 5 modules
const canvasMatches = html.match(/<canvas\b/gi) || [];
if (canvasMatches.length === 0) {
  errors.push('No <canvas> element found (real-time physics/science lab required).');
}

const moduleChecks = [
  { name: 'AI 微课 / 语音讲解', re: /(微课|speechSynthesis|朗读|讲解)/i },
  { name: '虚拟实验台 / 滑块仿真', re: /(type\s*=\s*["']range["']|实验台|仿真)/i },
  { name: '三关调参闯关', re: /(闯关|挑战|第[一1]关|靶区)/i },
  { name: '4角色课堂讨论', re: /(讨论|圆桌|提问|多智能体)/i },
  { name: '随堂测验 / 批改', re: /(测验|小测|交卷|批改|勋章)/i },
];
for (const mc of moduleChecks) {
  if (!mc.re.test(html)) {
    warnings.push(`Module signal not clearly detected: ${mc.name}`);
  }
}

// 4. Heuristic Canvas anti-pitfall checks (from Pitfall #3)
if (/\.arc\([^)]*-\s*0?\.\d+\s*\*\s*Math\.PI/i.test(html)) {
  errors.push('Detected suspicious negative Math.PI angle inside Canvas .arc(); ensure endAngle > startAngle (e.g. 0.82*Math.PI -> 2.18*Math.PI).');
}
if (!/overflow\s*:\s*hidden/i.test(html)) {
  warnings.push('No `overflow: hidden` found in CSS; verify Canvas containers cannot overflow or clip.');
}

console.log(`=== openmaic-courseware verification ===`);
console.log(`File   : ${fullPath}`);
console.log(`Size   : ${(bytes / 1024).toFixed(1)} KB (${lines} lines)`);
console.log(`Scripts: ${scriptCount} inline block(s), Canvas: ${canvasMatches.length} element(s)`);

if (warnings.length > 0) {
  console.log('\nWarnings:');
  for (const w of warnings) console.log(`  [WARN] ${w}`);
}
if (errors.length > 0) {
  console.log('\nErrors:');
  for (const e of errors) console.log(`  [FAIL] ${e}`);
  process.exit(1);
}

console.log('\nResult : PASS (zero JS syntax errors, zero external links)');
console.log('Reminder: Always double-click open in browser and manually drag sliders + test gauges.');
