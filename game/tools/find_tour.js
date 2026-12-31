// Searches for a map where the demo player shows every command and wins: node tools/find_tour.js [seconds] [workers] [tribe]
import { Worker, isMainThread, workerData, parentPort } from 'node:worker_threads';
import { newGame, apply } from '../src/engine.js'; import { aiStep } from '../src/ai.js'; import { MAP_SIZE, TRIBE_IDS } from '../src/rules.js'; import { tourStep, keyOf, goalsOf } from '../src/tour.js';
export function run(o) {   // same order of calls as watch() in main.js, so the same seed replays there
  const S = newGame({ size: MAP_SIZE[o.foes.length], tribes: [o.tribe, ...o.foes], human: 0, diff: o.diff, seed: o.seed }), done = new Set(); let ctx = {}, acts = 0;
  while (!S.over && S.turn <= 75) { const k = S.cur, a = k === 0 ? tourStep(S, ctx, done) : aiStep(S, ctx); if (k === 0) { done.add(keyOf(S, a)); acts++; } if (!apply(S, a).length) throw Error('illegal ' + JSON.stringify(a)); if (S.cur !== k || a.k === 'end') ctx = {}; }
  const miss = Object.keys(goalsOf(o.tribe)).filter(k => !done.has(k)); return { ...o, turn: S.turn, win: S.over?.winner === 0, acts, miss };
}
if (isMainThread) {
  const [sec = 40, n = 9, tribe = 'takhon'] = process.argv.slice(2), all = []; let left = +n;
  for (let w = 0; w < n; w++) new Worker(new URL(import.meta.url), { workerData: { w, sec: +sec, tribe } }).on('message', m => all.push(...m)).on('error', e => console.log(String(e.stack))).on('exit', () => { if (--left) return;
    const c = {}; all.forEach(r => r.miss.forEach(k => (c[k] = (c[k] || 0) + 1))); all.sort((a, b) => a.miss.length + (a.win ? 0 : 6) - b.miss.length - (b.win ? 0 : 6) || a.acts - b.acts);
    console.log(all.length, 'games, wins', all.filter(r => r.win).length, 'complete', all.filter(r => r.win && !r.miss.length).length); all.slice(0, 8).forEach(r => console.log(JSON.stringify(r))); console.log(JSON.stringify(Object.entries(c).sort((a, b) => b[1] - a[1]).slice(0, 14))); });
} else {
  const { w, sec, tribe } = workerData, end = Date.now() + sec * 1000, out = []; let seed = w * 100000 + 1;
  while (Date.now() < end) { const others = TRIBE_IDS.filter(t => t !== tribe), k = seed % 4, foes = seed % 3 ? [others[k], others[(k + 1) % 4]] : [others[k]]; out.push(run({ tribe, foes, diff: 'normal', seed: seed++ })); }
  parentPort.postMessage(out);
}
