import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';
import vm from 'node:vm';

const root = join(import.meta.dirname, '..', '..');
const pub = join(root, 'site', 'public');
const load = (file, name) => { const self = {}; vm.runInNewContext(readFileSync(join(pub, file), 'utf8'), { self, Uint16Array, Math }); return self[name]; };
const Diff = load('diff.js', 'Diff');
const Rates = load('rates.js', 'Rates');
const plain = (x) => JSON.parse(JSON.stringify(x));

test('the calculator in the browser gives the same ringgit as the Python code', () => {
  const code = `
import json
from watch.offers import OFFERS, pays
print(json.dumps([[o, b, m, t, n, pays(o, b, m, t, n)] for o in OFFERS for b in (1000, 20000, 30000, 100000) for m in (3, 6, 12) for t in (True, False) for n in (True, False)]))`;
  const cases = JSON.parse(execFileSync('python3', ['-c', code], { cwd: root }));
  assert.equal(cases.length, 7 * 4 * 3 * 4);
  for (const [o, b, m, t, n, want] of cases) assert.ok(Math.abs(Rates.pays(o, b, m, t, n) - want) < 1e-6, `${o.id} ${b} ${m} ${t} ${n}`);
});

test('the comparison finds numbers and dates that changed', () => {
  const parts = Diff.compare('Earn 4% on the first RM20,000. Ends on 31 December 2026.', 'Earn 3% on the first RM20,000. Ends on 31 March 2027.');
  assert.deepEqual(plain(Diff.numbers(parts)).map(({ was, now }) => [was, now]), [['4%', '3%'], ['December 2026', 'March 2027']]);
});

test('both texts can be rebuilt from the parts', () => {
  const words = 'the bank pays 3% 4% on RM20,000 when you spend each month until June and then less'.split(' ');
  let seed = 7;
  const pick = () => words[(seed = (seed * 16807) % 2147483647) % words.length];
  for (let k = 0; k < 60; k++) {
    const a = Array.from({ length: k % 23 }, pick).join(' '), b = Array.from({ length: (k * 7) % 19 }, pick).join(' ');
    const parts = Diff.compare(a, b);
    const side = (skip) => parts.filter((p) => p.kind !== skip).flatMap((p) => [...p.words]).join(' ');
    assert.equal(side('new'), a);
    assert.equal(side('old'), b);
  }
});

test('equal texts have no change, and very long ones are refused', () => {
  assert.deepEqual(plain(Diff.numbers(Diff.compare('a 1 b', 'a 1 b'))), []);
  const long = (n) => Array.from({ length: 5000 }, (_, i) => `${n}${i}`).join(' ');
  assert.equal(Diff.compare(long('x'), long('y')), null);
});

test('every link inside the site has a target', () => {
  const pages = Object.fromEntries(readdirSync(pub).filter((f) => f.endsWith('.html')).map((f) => [f.replace('.html', ''), readFileSync(join(pub, f), 'utf8')]));
  assert.equal(Object.keys(pages).length, 7);
  let checked = 0;
  for (const [name, html] of Object.entries(pages)) {
    for (const [, href] of html.matchAll(/(?:href|src)="([^"]+)"/g)) {
      if (/^(https?:|data:)/.test(href)) continue;
      const [path, anchor] = href.split('#');
      const target = path === '' ? name : path === '/' ? 'index' : path.slice(1).split('?')[0];
      if (target === 'report') { assert.ok(existsSync(join(pub, 'report', 'index.html'))); continue; }
      if (pages[target]) { if (anchor) assert.ok(pages[target].includes(`id="${anchor}"`), `${name}: ${href}`); } else assert.ok(existsSync(join(pub, target)), `${name}: ${href}`);
      checked++;
    }
  }
  assert.ok(checked > 100);
});

test('no page loads anything from another host, and none has inline scripts', () => {
  for (const f of readdirSync(pub).filter((x) => x.endsWith('.html'))) {
    const html = readFileSync(join(pub, f), 'utf8');
    assert.doesNotMatch(html, /<(?:script|img|link)[^>]+(?:src|href)="https?:(?!\/\/first-to-notice)/, f);
    assert.doesNotMatch(html, /<script(?![^>]*(?:src=|application\/json))/, f);
  }
});
