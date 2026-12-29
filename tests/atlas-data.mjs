// Read atlas data the way each entry point does: embedded, or joined from its data files.
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';

export function readAtlasData(file) {
  const html = fs.readFileSync(file, 'utf8');
  const value = html.match(/^const DATA = (.*);$/m)[1];
  if (value.startsWith('{')) return JSON.parse(value);
  const context = vm.createContext({ window: {} });
  for (const [, src] of html.matchAll(/<script src="([^"?]+)\?v=[0-9a-f]{12}"><\/script>/g))
    vm.runInContext(fs.readFileSync(path.join(path.dirname(file), src), 'utf8'), context);
  const start = html.indexOf('function joinDataParts('), end = html.indexOf('\n}\n', start) + 2;
  return JSON.parse(vm.runInContext(`${html.slice(start, end)};JSON.stringify(${value})`, context));
}
