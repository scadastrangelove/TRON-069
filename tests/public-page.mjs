// The public page and its data files must fit the 2 MB that search crawlers read.
// Run: node --test tests/public-page.mjs
import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import test from 'node:test';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';
import { readAtlasData } from './atlas-data.mjs';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const LIMIT = 2_000_000;
const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const sources = [...html.matchAll(/<script src="([^"?]+)\?v=[0-9a-f]{12}"><\/script>/g)].map(m => m[1]);
const start = html.indexOf('function joinDataParts('), join = vm.runInNewContext(`(${html.slice(start, html.indexOf('\n}\n', start) + 2)})`);

test('page and data files stay below the crawler limit', () => {
  assert.ok(sources.length > 0);
  for (const name of ['index.html', ...sources]) assert.ok(fs.statSync(path.join(root, name)).size < LIMIT, name);
  assert.deepEqual(fs.readdirSync(path.join(root, 'atlas/data')).sort(), sources.map(s => path.basename(s)).sort());
});
test('joined data files equal the data in the offline copy, including key order', () => {
  assert.equal(JSON.stringify(readAtlasData(path.join(root, 'index.html'))), JSON.stringify(readAtlasData(path.join(root, 'atlas/tr-atlas.html'))));
});
test('a missing data file is reported instead of drawing a partial atlas', () => {
  for (const parts of [undefined, [], [{ lines: {} }]]) assert.equal(join(parts, 2), null);
  assert.equal(JSON.stringify(join([{ a: 1, d: { x: 1 } }, { d: { y: 2 } }], 2)), '{"a":1,"d":{"x":1,"y":2}}');
});
test('key text is in the HTML before any script runs', () => {
  const body = html.slice(html.indexOf('<body'), html.indexOf('<script src='));
  const data = readAtlasData(path.join(root, 'index.html'));
  const escape = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;').replace(/'/g, '&#x27;');
  for (const line of Object.values(data.lines)) assert.ok(body.includes(escape(line.name)), line.name);
  for (const item of data.news.slice(0, 5)) assert.ok(body.includes(escape(item.title.en)), item.id);
  assert.match(html, /^<!doctype html>\n<html lang="en">/);
});
