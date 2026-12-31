// A demo player: plays to win like the bot, but goes out of its way to use every command once.
import { SHIPS, TECHS, TECH_IDS, ACTIONS, REWARDS, TRAINABLE, SUMMON_COST, HAUNT_COST, unitDef } from './rules.js';
import { at, cheb, cityAt, citiesOf, unitsOf, def, explored, has, isWater, moves, tileActions, trainables, unitActions, shipOptions, hauntTargets, techCost, techOpen, tileOwner } from './engine.js';
import { aiStep } from './ai.js';

/** everything the demo has to show, in Thai */
export const goalsOf = tribe => ({
  move: 'เดินทัพ', attack: 'โจมตีประชิด', shoot: 'ยิงระยะไกล', found: 'ตั้งเมืองใหม่', take: 'ยึดเมืองศัตรู', ruin: 'สำรวจซากโบราณ', heal: 'พักฟื้น', promote: 'เลื่อนขั้น', disband: 'ปลดประจำการ',
  raft: 'ลงแพ', sail: 'ล่องแพ', land: 'ขึ้นฝั่ง', sea: 'รบทางน้ำ', ...Object.fromEntries(Object.entries(SHIPS).filter(([, s]) => s.tech).map(([k, s]) => ['b:' + k, 'ต่อ' + s.name])), ...(tribe === 'takhon' ? { summon: 'เรียกภูต', haunt: 'หลอกหลอน' } : {}),
  ...Object.fromEntries(TRAINABLE.map(t => ['t:' + t, 'ฝึก' + unitDef(t, tribe).name])), ...Object.fromEntries(Object.entries(ACTIONS).map(([k, a]) => ['g:' + k, a.name.replace(/ \(.*/, '')])), 'g:deep': 'ประมงน้ำลึก',
  ...Object.fromEntries(Object.values(REWARDS).flat().map(([k, n]) => ['r:' + k, 'ของขวัญ: ' + n])), ...Object.fromEntries(TECH_IDS.filter(k => TECHS[k]).map(k => ['s:' + k, 'วิจัย: ' + TECHS[k].name])),
});

/** which entry of the list an action ticks off; call before applying it */
export function keyOf(S, a) {
  const u = a.u && S.units.find(q => q.id === a.u);
  if (a.k === 'move') { const w = isWater(at(S, u.x, u.y)), v = isWater(at(S, a.x, a.y)); return v ? (w ? 'sail' : 'raft') : w ? 'land' : 'move'; }
  if (a.k === 'ship') return 'b:' + a.id;
  if (a.k === 'attack' && isWater(at(S, u.x, u.y))) return 'sea';
  if (a.k === 'attack') return cheb(u, S.units.find(q => q.id === a.d)) > 1 ? 'shoot' : 'attack';
  if (a.k === 'capture') return cityAt(S, u.x, u.y) ? 'take' : 'found';
  if (a.k === 'train') return 't:' + a.type; if (a.k === 'reward') return 'r:' + a.id; if (a.k === 'tech') return 's:' + a.id;
  if (a.k === 'tile') return a.id === 'fish' && at(S, a.x, a.y).t === 'ocean' ? 'g:deep' : 'g:' + a.id;
  return a.k;
}
const ORDER = ['organization', 'hunting', 'climbing', 'meditation', 'philosophy', 'fishing', 'rafting', 'archery', 'farming', 'forestry', 'mining', 'construction', 'mathematics', 'riding', 'smithery', 'roads', 'faith', 'strategy', 'trade', 'navigation', 'ramming', 'chivalry', 'spiritualism', 'medicine'];

export function tourStep(S, ctx, done) {
  const p = S.cur, P = S.players[p], mine = unitsOf(S, p), cs = citiesOf(S, p), all = Object.keys(goalsOf(P.tribe)), missing = all.filter(k => !done.has(k));
  if (P.pending.length) { const o = REWARDS[Math.min(5, P.pending[0].level)].find(r => !done.has('r:' + r[0])); return o ? { k: 'reward', id: o[0] } : aiStep(S, ctx); }
  const seen = S.units.filter(e => e.p !== p && explored(S, p, e.x, e.y)), danger = cs.some(c => seen.some(e => cheb(e, c) <= 2)), want = k => !done.has(k);
  for (const u of mine) {
    const acts = unitActions(S, u);
    for (const k of ['promote', 'heal', 'summon']) if (want(k) && acts.includes(k)) return { k, u: u.id };
    if (want('haunt') && acts.includes('haunt') && P.souls >= HAUNT_COST) return { k: 'haunt', u: u.id, d: hauntTargets(S, u)[0].id };
    if (want('disband') && acts.includes('disband') && mine.length > 5 && u.type === 'warrior' && !danger) return { k: 'disband', u: u.id };
  }
  for (const u of mine) { const o = shipOptions(S, u).find(q => q.ok && want('b:' + q.id)); if (o) return { k: 'ship', u: u.id, id: o.id }; }
  const ports = S.tiles.filter(t => t.b === 'port' && tileOwner(S, t) === p && !S.units.some(q => q.x === t.x && q.y === t.y));
  if (ports.length && !danger && (want('raft') || Object.keys(SHIPS).some(k => SHIPS[k].tech && has(S, p, SHIPS[k].tech) && want('b:' + k)))) {     // walk one soldier to the harbour
    const far = u => Math.min(...ports.map(t => cheb(t, u))), u = mine.filter(q => q.mv && !isWater(at(S, q.x, q.y)) && !cityAt(S, q.x, q.y) && ['warrior', 'archer', 'defender', 'swordsman'].includes(q.type)).sort((a, b) => far(a) - far(b))[0];
    if (u && far(u) <= 6 && !mine.some(q => q.boat === 'raft')) { const k = [...moves(S, u).keys()].map(i => S.tiles[i]).sort((a, b) => far(a) - far(b))[0]; if (k && far(k) < far(u)) return { k: 'move', u: u.id, x: k.x, y: k.y }; }
  }
  if (has(S, p, 'fishing') && !danger) for (const u of mine) {
    if (!u.mv || cityAt(S, u.x, u.y) && !want('raft')) continue; const w = isWater(at(S, u.x, u.y)), need = !w ? 'raft' : want('sail') ? 'sail' : 'land'; if (!want(need)) continue;
    const k = [...moves(S, u).keys()].filter(i => isWater(S.tiles[i]) === (need !== 'land')); if (k.length) return { k: 'move', u: u.id, x: k[0] % S.size, y: Math.floor(k[0] / S.size) };
  }
  let tile = null; for (const t of S.tiles) if (tileOwner(S, t) === p) for (const a of tileActions(S, p, t.x, t.y)) {
    if (!a.ok) continue; const k = keyOf(S, { k: 'tile', x: t.x, y: t.y, id: a.id }); if (!want(k)) continue; if (['clear', 'burn'].includes(a.id) && t.res) continue;
    if (!tile || a.cost < tile.c) tile = { c: a.cost, a: { k: 'tile', x: t.x, y: t.y, id: a.id } };
  }
  if (tile && !(danger && tile.c > 5)) return tile.a;
  for (const c of cs) for (const q of trainables(S, c)) if (q.ok && want('t:' + q.type)) return { k: 'train', city: c.id, type: q.type };
  let a = aiStep(S, ctx);
  // the last enemy city can wait until everything has been shown
  for (let i = 0; i < 20 && a.k === 'capture' && missing.length && S.turn < 60; i++) { const u = S.units.find(q => q.id === a.u), c = cityAt(S, u.x, u.y); if (!c || S.cities.filter(q => q.p !== p).length > 1) break; ctx.done.add(u.id); a = aiStep(S, ctx); }
  if (['tech', 'train', 'tile', 'end'].includes(a.k)) {
    const tech = ORDER.filter(id => techOpen(S, p, id)).sort((x, y) => techCost(S, p, x) - techCost(S, p, y) || 0), first = ORDER.find(id => techOpen(S, p, id)), pick = first && techCost(S, p, first) <= P.stars ? first : null;
    const thin = mine.length < cs.length + 2;
    if (!danger && !(thin && a.k === 'train') && pick) return { k: 'tech', id: pick };
    if (a.k === 'tech') return !danger || !tech.length ? { k: 'end' } : a;
    // save up for the temples once the research is done
    if (!tech.length && !danger && !thin && ['train', 'tile'].includes(a.k) && missing.some(k => k.endsWith('temple'))) return { k: 'end' };
  }
  return a;
}
