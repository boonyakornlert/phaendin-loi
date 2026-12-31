// Tribe balance. node test/balance.js [seconds] [workers] ['{"kacha":{...overrides}}']
// Even games are 5-way on 18x18, odd games 3-way on 16x16; seats and line-ups rotate so no tribe gets a better draw.
import { Worker, isMainThread, workerData, parentPort } from 'node:worker_threads';
import { TRIBES, TRIBE_IDS, unitDef } from '../src/rules.js';

if (isMainThread) {
  const sec = +process.argv[2] || 45, W = +process.argv[3] || 6, over = JSON.parse(process.argv[4] || '{}'), sum = {};
  await Promise.all(Array.from({ length: W }, (_, w) => new Promise((ok, no) => new Worker(new URL(import.meta.url), { workerData: { w, sec, over } }).on('message', r => { for (const k in r) { const s = (sum[k] ||= {}); for (const f in r[k]) s[f] = (s[f] || 0) + r[k][f]; } }).on('error', no).on('exit', ok))));
  const games = TRIBE_IDS.reduce((a, t) => a + sum[t].win, 0), out = {};
  for (const t of TRIBE_IDS) { const s = sum[t], p = s.win / s.exp, se = Math.sqrt(s.exp * .75) / s.exp; out[t] = { strength: +p.toFixed(2), '+-': +se.toFixed(2), five: Math.round(100 * s.w5 / s.g5) + '%', three: Math.round(100 * s.w3 / s.g3) + '%', cities10: +(s.c10 / s.n10).toFixed(1), income10: +(s.i10 / s.n10).toFixed(1), kills: +(s.kills / s.games).toFixed(1), lost: +(s.lost / s.games).toFixed(1) }; }
  console.log('games', games, '(strength 1.00 = fair share of wins)'); console.table(out);
} else {
  const { w, sec, over } = workerData, { newGame, apply, citiesOf, income, score } = await import('../src/engine.js'), { aiStep } = await import('../src/ai.js');
  for (const t in over) for (const k in over[t]) { if (k === 'units') for (const u in over[t].units) Object.assign(unitDef(u, t), over[t].units[u]); else if (k === 'rate') TRIBES[t].rate = { ...TRIBES[t].rate, ...over[t].rate }; else TRIBES[t][k] = over[t][k]; }
  const R = Object.fromEntries(TRIBE_IDS.map(t => [t, { win: 0, exp: 0, games: 0, w5: 0, g5: 0, w3: 0, g3: 0, c10: 0, i10: 0, n10: 0, kills: 0, lost: 0 }])), t0 = Date.now();
  let seed = (w + (+process.env.SEED || 0)) * 100003 + 17; const rnd = () => ((seed = (seed * 48271) % 2147483647) / 2147483647);
  for (let g = 0; Date.now() - t0 < sec * 1000; g++) {
    const five = g % 2 === 0, L = [...TRIBE_IDS]; for (let i = L.length - 1; i > 0; i--) { const j = Math.floor(rnd() * (i + 1)); [L[i], L[j]] = [L[j], L[i]]; } const tribes = L.slice(0, five ? 5 : 3);
    const S = newGame({ size: five ? 18 : 16, tribes, human: -1, seed: Math.floor(rnd() * 1e9) }); let ctx = {}, m = 0;
    while (!S.over && S.turn <= 70) { const c = S.cur; apply(S, aiStep(S, ctx)); if (S.cur !== c) ctx = {}; if (S.turn === 11 && !m) { m = 1; for (const p of S.players) if (p.alive) { const r = R[p.tribe]; r.c10 += citiesOf(S, p.id).length; r.i10 += income(S, p.id); r.n10++; } } }
    // an unfinished game goes to the leader
    const win = S.over ? S.over.winner : S.players.filter(p => p.alive).map(p => p.id).sort((a, b) => score(S, b) - score(S, a))[0];
    for (const p of S.players) { const r = R[p.tribe], x = p.id === win ? 1 : 0; r.games++; r.win += x; r.exp += 1 / tribes.length; r[five ? 'w5' : 'w3'] += x; r[five ? 'g5' : 'g3']++; r.kills += p.kills; r.lost += p.lost; }
  }
  parentPort.postMessage(R);
}
