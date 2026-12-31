// A demo player for the undead: raises every kind of ghost, shows each of their powers, and wins.
import { REWARDS, TECHS, TRAINABLE, unitDef } from './rules.js';
import { apply, at, cheb, cityAt, citiesOf, def, explored, has, isWater, moves, otherHalf, targets, preview, techCost, techOpen, trainables, unitActions, unitsOf } from './engine.js';
import { aiStep } from './ai.js';

const N = t => unitDef(t, 'phidip').name;
export const deadGoals = () => ({
  ...Object.fromEntries(TRAINABLE.map(t => ['t:' + t, 'ปลุก' + N(t)])), giant: 'ปลุกมังกรกระดูก',
  sick: 'กัดติดเชื้อ', ghoul: 'ศัตรูตายแล้วลุกเป็นผีคลาน', rise: 'ลุกจากหลุม', drain: 'ดูดวิญญาณ', split: 'กระสือถอดหัว', spit: 'หัวกระสือพ่นไฟ', join: 'ต่อหัวกลับ', breath: 'มังกรพ่นไฟวิญญาณ', take: 'ยึดเมืองศัตรู',
});

/** goals an action will tick off for player p, found by playing it on a copy; works for enemy turns too (graves open then) */
export function deadKeys(S, a, p) {
  const C = JSON.parse(JSON.stringify(S)), u = a.u && S.units.find(q => q.id === a.u), mine = S.cur === p, ev = apply(C, a), k = new Set(), own = id => C.units.find(q => q.id === id)?.p === p;
  if (mine && a.k === 'train') k.add('t:' + a.type); if (mine && (a.k === 'split' || a.k === 'join')) k.add(a.k);
  if (mine && a.k === 'attack' && !isWater(at(S, u.x, u.y))) { if (u.type === 'head') k.add('spit'); if (u.type === 'giant') k.add('breath'); }
  if (mine && a.k === 'capture' && cityAt(S, u.x, u.y)) k.add('take');
  for (const e of ev) { if (e.e === 'sick' && !own(e.u)) k.add('sick'); if (e.e === 'spawn' && own(e.u)) { if (e.big) k.add('giant'); else if (e.rise) k.add(C.units.find(q => q.id === e.u).type === 'spirit' ? 'ghoul' : 'rise'); } if (e.e === 'heal' && e.drain && own(e.u)) k.add('drain'); }
  return [...k];
}
const ORDER = ['riding', 'hunting', 'organization', 'archery', 'climbing', 'forestry', 'mining', 'mathematics', 'strategy', 'smithery', 'faith', 'chivalry'];

export function deadStep(S, ctx, done) {
  const p = S.cur, P = S.players[p], n = S.size, mine = unitsOf(S, p), cs = citiesOf(S, p), want = k => !done.has(k); ctx.done ||= new Set();
  if (P.pending.length) { const l = Math.min(5, P.pending[0].level), r = { 2: 'workshop', 3: 'stars', 4: 'growth', 5: 'giant' }[l]; return { k: 'reward', id: REWARDS[l].some(q => q[0] === r) ? r : REWARDS[l][0][0] }; }
  const foes = S.units.filter(e => e.p !== p && explored(S, p, e.x, e.y)), danger = cs.some(c => foes.some(e => cheb(e, c) <= 2));
  for (const u of mine) {
    const acts = unitActions(S, u), T = targets(S, u);
    if ((want('spit') && u.type === 'head' || want('breath') && u.type === 'giant') && T.length) return { k: 'attack', u: u.id, d: T.sort((a, b) => preview(S, u, b).dmg - preview(S, u, a).dmg)[0].id };
    if (want('split') && acts.includes('split') && foes.some(e => cheb(e, u) <= 4)) return { k: 'split', u: u.id };
    if (want('join') && !want('spit') && acts.includes('join')) return { k: 'join', u: u.id };
    if (want('join') && !want('spit') && u.type === 'head' && u.mv && !ctx.done.has(u.id)) { const h = otherHalf(S, u); if (h && cheb(h, u) > 1) { const k = [...moves(S, u).keys()].sort((a, b) => cheb({ x: a % n, y: Math.floor(a / n) }, h) - cheb({ x: b % n, y: Math.floor(b / n) }, h))[0]; if (k !== undefined && cheb({ x: k % n, y: Math.floor(k / n) }, h) < cheb(u, h)) return { k: 'move', u: u.id, x: k % n, y: Math.floor(k / n) }; } }
  }
  let a = aiStep(S, ctx);
  const missing = Object.keys(deadGoals()).filter(k => want(k) && k !== 'take');
  for (let i = 0; i < 20 && missing.length && S.turn < 55 && ['move', 'capture'].includes(a.k); i++) {      // the last enemy city waits for the show
    const u = S.units.find(q => q.id === a.u), c = a.k === 'move' ? cityAt(S, a.x, a.y) : cityAt(S, u.x, u.y); if (!c || c.p === p || S.cities.filter(q => q.p !== p).length > 1) break; ctx.done.add(u.id); a = aiStep(S, ctx);
  }
  if (['tech', 'train', 'tile', 'end'].includes(a.k)) {
    for (const c of cs) { const q = trainables(S, c).filter(z => z.ok && want('t:' + z.type)).sort((x, y) => y.cost - x.cost)[0]; if (q) return { k: 'train', city: c.id, type: q.type }; }
    if (S.turn > 4 && cs.length > 1 && !danger && mine.length > cs.length) {
      const id = ORDER.find(k => !has(S, p, k) && techOpen(S, p, k)); if (id && P.stars >= techCost(S, p, id)) return { k: 'tech', id };
      if (id && S.turn > 14 && a.k !== 'end' && a.k !== 'tile' && P.stars < techCost(S, p, id) + 4) return { k: 'end' };
    }
  }
  return a;
}
