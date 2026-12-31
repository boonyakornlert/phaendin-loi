// Searches for a map where the fleet demo shows every ship in action and wins: node tools/find_navy.js [seconds] [workers] [first seed]
import { Worker, isMainThread, workerData, parentPort } from 'node:worker_threads';
import { newGame, apply } from '../src/engine.js'; import { aiStep } from '../src/ai.js'; import { MAP_SIZE, TRIBE_IDS } from '../src/rules.js'; import { navyStep, navyKeys, navyGoals, atSea } from '../src/navy.js';
export function run(o) {   // same order of calls as watch() in main.js, so the same seed replays there
  const S = newGame({ size: MAP_SIZE[o.foes.length], tribes: [o.tribe, ...o.foes], human: 0, diff: 'normal', seed: o.seed }), done = new Set(); let ctx = {}, acts = 0, sea = 0, fights = 0, sunk = 0;
  while (!S.over && S.turn <= 70) {
    const k = S.cur, a = k === 0 ? navyStep(S, ctx, done) : aiStep(S, ctx);
    if (k === 0) { const ks = navyKeys(S, a); ks.forEach(q => done.add(q)); acts++; if (atSea(S, a)) sea++; if (ks.some(q => q.startsWith('f:'))) fights++; if (ks.includes('sink')) sunk++; }
    if (!apply(S, a).length) throw Error('illegal ' + JSON.stringify([o, S.turn, a])); if (S.cur !== k || a.k === 'end') ctx = {};
  }
  return { ...o, turn: S.turn, win: S.over?.winner === 0, acts, sea, fights, sunk, miss: Object.keys(navyGoals()).filter(k => !done.has(k)) };
}
if (isMainThread) {
  const [sec = 40, n = 8, from = 1] = process.argv.slice(2), all = []; let left = +n;
  for (let w = 0; w < n; w++) new Worker(new URL(import.meta.url), { workerData: { w, sec: +sec, from: +from } }).on('message', m => all.push(...m)).on('error', e => console.log(String(e.stack))).on('exit', () => { if (--left) return;
    const c = {}; all.forEach(r => r.miss.forEach(k => (c[k] = (c[k] || 0) + 1))); const v = r => r.miss.length * 5 + (r.win ? 0 : 30) + r.turn * .25 + r.acts * .01 - Math.min(16, r.fights) * .5 - Math.min(6, r.sunk); all.sort((a, b) => v(a) - v(b));
    console.log(all.length, 'games, wins', all.filter(r => r.win).length, 'complete', all.filter(r => r.win && !r.miss.length).length); all.slice(0, 9).forEach(r => console.log(JSON.stringify(r))); console.log(JSON.stringify(Object.entries(c).sort((a, b) => b[1] - a[1]).slice(0, 12))); });
} else {
  const { w, sec, from } = workerData, end = Date.now() + sec * 1000, out = [], T = TRIBE_IDS.filter(t => t !== 'phidip'); let seed = w * 100000 + from;
  while (Date.now() < end) { const tribe = T[seed % 5], o = T.filter(t => t !== tribe), k = (seed >> 3) % 4; out.push(run({ tribe, foes: seed % 2 ? [o[k], o[(k + 1) % 4]] : [o[k]], seed: seed++ })); }
  parentPort.postMessage(out);
}
