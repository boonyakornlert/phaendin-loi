// A demo player with a love of the sea: builds harbours and a fleet, hunts enemy ships, lands troops, and wins.
import { REWARDS, SHIPS } from './rules.js';
import { around, at, base, boatOf, cheb, cityAt, citiesOf, def, explored, has, isWater, moves, preview, shipOptions, targets, techCost, techOpen, tileActions, tileOwner, unitActions, unitsOf } from './engine.js';
import { aiStep } from './ai.js';

export const navyGoals = tribe => ({
  port: 'สร้างท่าเรือ', raft: 'ลงแพที่ท่าเรือ', 'b:scout': 'ต่อเรือสอดแนม', 'b:rammer': 'ต่อเรือกระแทก', 'b:bomber': 'ต่อเรือปืนใหญ่', jug: 'ยักษ์ลงเรือ', sail: 'แล่นเรือ', deep: 'ออกทะเลลึก',
  'f:scout': 'เรือสอดแนมยิงธนู', 'f:rammer': 'เรือกระแทกพุ่งชน', 'f:bomber': 'เรือปืนใหญ่ยิงถล่ม', 'f:jug': 'เรือยักษ์บดศัตรู', sink: 'จมเรือศัตรู', land: 'ยกพลขึ้นบก', take: 'ยึดเมืองศัตรู',
});
const near = (S, p, u, x, y) => S.units.some(e => e.p !== p && cheb(e, { x, y }) <= 1);

/** goals an action ticks off; call before applying it */
export function navyKeys(S, a) {
  const u = a.u && S.units.find(q => q.id === a.u), b = u && boatOf(S, u), k = [];
  if (a.k === 'tile' && a.id === 'port') k.push('port');
  if (a.k === 'ship') k.push('b:' + a.id);
  if (a.k === 'move') { const t = at(S, a.x, a.y); if (isWater(t)) { k.push(b ? 'sail' : u.type === 'giant' ? 'jug' : 'raft'); if (t.t === 'ocean') k.push('deep'); } else if (b) k.push('land'); if (b === 'jug' && near(S, u.p, u, a.x, a.y)) k.push('f:jug'); }
  if (a.k === 'attack' && b) { const d = S.units.find(q => q.id === a.d); k.push('f:' + b); if (boatOf(S, d) && preview(S, u, d).kill) k.push('sink'); }
  if (a.k === 'capture' && cityAt(S, u.x, u.y)) k.push('take');
  return k;
}
/** worth watching at normal pace */
export const atSea = (S, a) => { const u = a.u && S.units.find(q => q.id === a.u); return a.k === 'ship' || a.k === 'tile' && a.id === 'port' || !!u && (!!boatOf(S, u) || a.k === 'move' && isWater(at(S, a.x, a.y)) || a.k === 'attack' && !!boatOf(S, S.units.find(q => q.id === a.d))); };

/** steps over water to a tile from which an enemy can be hit at this range */
function course(S, p, range, foes, jug) {
  const n = S.size, d = new Array(n * n).fill(999), q = [], deep = has(S, p, 'rafting'), wet = t => isWater(t) && (t.t !== 'ocean' || deep);
  for (const t of S.tiles) if (wet(t) && explored(S, p, t.x, t.y) && foes.some(e => { const c = cheb(e, t); return c <= range && (jug || c > 0); })) { d[t.y * n + t.x] = 0; q.push(t); }
  while (q.length) { const c = q.shift(), v = d[c.y * n + c.x] + 1; for (const t of around(S, c.x, c.y)) { const i = t.y * n + t.x; if (wet(t) && explored(S, p, t.x, t.y) && v < d[i]) { d[i] = v; q.push(t); } } }
  return d;
}

export function navyStep(S, ctx, done) {
  const p = S.cur, P = S.players[p], n = S.size, mine = unitsOf(S, p), cs = citiesOf(S, p), want = k => !done.has(k), all = Object.keys(navyGoals()); ctx.done ||= new Set();
  if (P.pending.length) { const l = Math.min(5, P.pending[0].level), r = { 2: 'workshop', 4: 'growth', 5: 'giant' }[l]; return r ? { k: 'reward', id: REWARDS[l].some(q => q[0] === r) ? r : REWARDS[l][0][0] } : aiStep(S, ctx); }
  const foes = S.units.filter(e => e.p !== p && explored(S, p, e.x, e.y)), danger = cs.some(c => foes.some(e => cheb(e, c) <= 2)), ships = mine.filter(u => boatOf(S, u)), moveTo = (u, k) => ({ k: 'move', u: u.id, x: k % n, y: Math.floor(k / n) });
  for (const u of mine) if (unitActions(S, u).includes('capture')) return { k: 'capture', u: u.id };
  // 1. guns first
  for (const u of ships) {
    const b = boatOf(S, u), T = targets(S, u); if (!T.length) continue;
    const v = e => { const r = preview(S, u, e); return r.dmg + (r.kill ? 12 : 0) - (r.dies ? 30 : r.back) + (boatOf(S, e) ? 9 : 0); }, d = T.sort((x, y) => v(y) - v(x))[0]; if (v(d) > 0 || want('f:' + b)) return { k: 'attack', u: u.id, d: d.id };
  }
  // 2. rebuild rafts: whatever has not been seen yet, then a mix
  for (const u of ships) {
    const o = shipOptions(S, u).filter(q => q.ok); if (!o.length) continue; const cnt = k => ships.filter(q => q.boat === k).length, q = o.find(z => want('b:' + z.id)) || (P.stars > 12 && o.sort((x, y) => cnt(x.id) - cnt(y.id))[0]);
    if (q) return { k: 'ship', u: u.id, id: q.id };
  }
  // 3. the fleet sails towards something it can hit, or puts its crew ashore in an enemy city
  for (const u of ships) {
    if (!u.mv || ctx.done.has(u.id)) continue; const b = boatOf(S, u), mv = moves(S, u), here = u.y * n + u.x;
    const city = [...mv.keys()].find(k => { const c = cityAt(S, k % n, Math.floor(k / n)); return c && c.p !== p; }); if (city !== undefined && !base(S, u).skills.has('nocap') && b !== 'bomber' && (b !== 'jug' || !want('f:jug'))) return moveTo(u, city);
    if (b === 'raft') { if ([...SHIPLIST].some(k => has(S, p, SHIPS[k].tech)) && tileOwner(S, S.tiles[here]) === p) { ctx.done.add(u.id); continue; } continue; }
    const prey = foes.filter(e => boatOf(S, e)), f = course(S, p, def(S, u).range, prey.length ? prey : [...foes, ...S.cities.filter(c => c.p !== p && explored(S, p, c.x, c.y))], b === 'jug'), g = prey.length && f[here] > 900 ? course(S, p, def(S, u).range, foes, b === 'jug') : f;
    const edge = k => (g[k] < 900 ? g[k] : 60 - [...around(S, k % n, Math.floor(k / n), 2)].filter(t => !explored(S, p, t.x, t.y)).length);
    const o = [...mv.keys()].filter(k => isWater(S.tiles[k])).sort((x, y) => edge(x) - edge(y))[0]; if (o !== undefined && (edge(o) < edge(here) || b === 'jug' && want('f:jug') && near(S, p, u, o % n, Math.floor(o / n)))) return moveTo(u, o);
    if (g[here] < 900) ctx.done.add(u.id);          // in position: hold and fire next turn
  }
  // 4. harbours, and crews for them
  for (const t of S.tiles) if (tileOwner(S, t) === p && !danger && S.turn > 3 && !S.tiles.some(q => q.owner === t.owner && q.b === 'port')) { const a = tileActions(S, p, t.x, t.y).find(q => q.id === 'port' && q.ok); if (a && [...around(S, t.x, t.y, 2)].filter(isWater).length > 6) return { k: 'tile', x: t.x, y: t.y, id: 'port' }; }
  const ports = S.tiles.filter(t => t.b === 'port' && tileOwner(S, t) === p && !S.units.some(q => q.x === t.x && q.y === t.y)), full = SHIPLIST.every(k => has(S, p, SHIPS[k].tech));
  if (ports.length && !danger) {
    const far = u => Math.min(...ports.map(t => cheb(t, u))), go = u => { const k = [...moves(S, u).keys()].map(i => S.tiles[i]).sort((a, b) => far(a) - far(b))[0]; return k && far(k) < far(u) ? { k: 'move', u: u.id, x: k.x, y: k.y } : null; };
    const g = mine.find(u => u.type === 'giant' && u.mv && !boatOf(S, u) && far(u) <= 8); if (g && (want('jug') || want('f:jug') && !ships.some(u => u.type === 'giant'))) { const a = go(g); if (a) return a; }
    const cap = SHIPLIST.some(k => want('f:' + k) || want('b:' + k)) ? 5 : 3;
    if (ships.length < cap && (full || SHIPLIST.some(k => has(S, p, SHIPS[k].tech) && want('b:' + k))) && P.stars >= 5 && !ships.some(u => u.boat === 'raft') && mine.length > cs.length) {
      const u = mine.filter(q => q.mv && !boatOf(S, q) && q.type !== 'giant' && !q.life && far(q) <= 6 && !(cityAt(S, q.x, q.y) && foes.some(e => cheb(e, q) <= 4))).sort((a, b) => far(a) - far(b) || b.hp - a.hp)[0], a = u && go(u); if (a) return a;
    }
  }
  // 5. sea research as soon as the economy stands
  if (S.turn > 5 && cs.length > 1 && !danger) { const id = ['fishing', 'rafting', 'ramming', 'navigation'].find(k => !has(S, p, k)); if (id && techOpen(S, p, id) && P.stars >= techCost(S, p, id)) return { k: 'tech', id }; }
  let a = aiStep(S, ctx);
  // the last enemy city waits until the fleet has shown everything
  const missing = all.filter(want).filter(k => k !== 'take');
  for (let i = 0; i < 20 && missing.length && S.turn < 60 && ['move', 'capture', 'attack'].includes(a.k); i++) {
    const u = S.units.find(q => q.id === a.u), c = a.k === 'move' ? cityAt(S, a.x, a.y) : cityAt(S, u.x, u.y); if (!c || c.p === p || S.cities.filter(q => q.p !== p).length > 1) break; ctx.done.add(u.id); a = aiStep(S, ctx);
  }
  // keep enough in the purse for the ship that is still missing
  if (['train', 'tile'].includes(a.k) && !danger && mine.length > cs.length + 2 && want('b:bomber') && has(S, p, 'navigation') && ships.some(u => u.boat === 'raft')) return { k: 'end' };
  return a;
}
const SHIPLIST = ['scout', 'rammer', 'bomber'];
