// Pure game logic: no DOM, no Three.js. State is plain JSON so it can be saved.
import { TRIBES, unitDef, shipDef, SHIPS, TRAINABLE, TECHS, ACTIONS, REWARDS, DIFF, SOUL_MAX, SUMMON_COST, HAUNT_COST, SPIRIT_LIFE, SPLIT, TWIN, POWERS, powerId, rewardsFor, ZONE_TURNS, SEAL_DMG, PULL, DUEL, isGiant, FIRE_TURNS, FIRE_DMG, KINDS, GROW, LEGEND, GROW_TURNS, ROCK_TURNS, BURN, isBeast } from './rules.js';

export const cheb = (a, b) => Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y));
export const at = (S, x, y) => (x < 0 || y < 0 || x >= S.size || y >= S.size ? null : S.tiles[y * S.size + x]);
export const unitAt = (S, x, y) => S.units.find(u => u.x === x && u.y === y);
export const cityOf = (S, id) => S.cities.find(c => c.id === id);
export const cityAt = (S, x, y) => S.cities.find(c => c.x === x && c.y === y);
export const has = (S, p, tech) => p >= 0 && S.players[p].techs.includes(tech);
const tribeOf = (S, p) => (p < 0 ? 'phran' : S.players[p].tribe);      // wild beasts belong to nobody and wear the hunters' models
/** beasts nobody has caught yet; they live outside S.units with p = -1 and only strike back */
export const wildAt = (S, x, y) => (S.wild || []).find(w => w.x === x && w.y === y);
export const wildOf = (S, id) => (S.wild || []).find(w => w.id === id);
export const rockAt = (S, x, y) => (S.rocks || []).find(r => r.x === x && r.y === y);
/** land the sun eater has bitten off: { p, u, x, y, t, tiles, units } */
export const holeAt = (S, x, y) => (S.belly || []).find(b => b.tiles.some(([a, c]) => a === x && c === y));
const vacant = (S, x, y) => !unitAt(S, x, y) && !wildAt(S, x, y) && !rockAt(S, x, y) && !holeAt(S, x, y);
export const base = (S, u) => unitDef(u.type, tribeOf(S, u.p));      // the unit itself, whatever it stands on
export const boatOf = (S, u) => (isWater(at(S, u.x, u.y)) ? u.boat || (isGiant(u.type) ? 'jug' : 'raft') : null);
export const def = (S, u) => { const b = boatOf(S, u); return b ? shipDef(b, u.type, tribeOf(S, u.p)) : base(S, u); };
export const citiesOf = (S, p) => S.cities.filter(c => c.p === p);
export const unitsOf = (S, p) => S.units.filter(u => u.p === p);
export const isWater = t => t.t === 'water' || t.t === 'ocean';
export const explored = (S, p, x, y) => p < 0 || !!S.players[p].seen[y * S.size + x];
const ghost = (S, p) => tribeOf(S, p) === 'takhon';
const undead = (S, p) => tribeOf(S, p) === 'phidip';
const flies = (S, u) => ghost(S, u.p) || def(S, u).skills.has('fly');
export const graveAt = (S, x, y) => (S.graves || []).find(g => g.x === x && g.y === y);
export const fireAt = (S, x, y) => (S.fires || []).find(f => f.x === x && f.y === y);
export const sealAt = (S, x, y) => (S.seals || []).find(f => f.x === x && f.y === y);
/** domains opened by the masters: { u, p, x, y, r, kind, t, hp } */
export const zoneOf = (S, u) => (S.zones || []).find(z => z.u === u.id);
const sturdy = u => u.type === 'defender' || u.type === 'bdefender';
export const healing = (S, u) => (ownerOf(S, at(S, u.x, u.y)) === u.p ? 4 : 2) * (has(S, u.p, 'medicine') ? 2 : 1) / (undead(S, u.p) ? 2 : 1);
const ownerOf = (S, t) => (t.owner < 0 ? -1 : cityOf(S, t.owner).p);
export const tileOwner = ownerOf;

export function rand(S) {
  let t = (S.rng = (S.rng + 0x6D2B79F5) | 0);
  t = Math.imul(t ^ (t >>> 15), t | 1);
  t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
  return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
}
const pick = (S, a) => a[Math.floor(rand(S) * a.length)];

export function* around(S, x, y, r = 1) {
  for (let j = y - r; j <= y + r; j++) for (let i = x - r; i <= x + r; i++) {
    if ((i !== x || j !== y) && i >= 0 && j >= 0 && i < S.size && j < S.size) yield S.tiles[j * S.size + i];
  }
}

// ------------------------------------------------------------ map generation
export function newGame({ size = 14, tribes = ['kacha', 'hemman'], human = 0, mode = 'conquest', diff = 'normal', seed = Date.now() | 0 }) {
  const S = { v: 1, size, mode, diff, turn: 1, cur: 0, rng: seed | 0, seed, nextId: 1, tiles: [], units: [], cities: [], graves: [], fires: [], players: [], over: null, limit: 30 };
  S.players = tribes.map((tribe, id) => ({
    id, tribe, human: Array.isArray(human) ? human.includes(id) : id === human, alive: true, stars: TRIBES[tribe].stars ?? 5, souls: 0, kills: 0, lost: 0,
    techs: TRIBES[tribe].tech ? [TRIBES[tribe].tech] : [], seen: new Array(size * size).fill(0), pending: [],
  }));
  const n = size, P = S.players.length;
  // capitals: one per map sector
  const g = P <= 4 ? 2 : 3, sectors = [];
  for (let j = 0; j < g; j++) for (let i = 0; i < g; i++) sectors.push([i, j]);
  for (let i = sectors.length - 1; i > 0; i--) { const j = Math.floor(rand(S) * (i + 1)); [sectors[i], sectors[j]] = [sectors[j], sectors[i]]; }
  if (P === 2) sectors.splice(1, sectors.length, [1 - sectors[0][0], 1 - sectors[0][1]]);
  const w = n / g;
  const caps = S.players.map((_, i) => {
    const f = v => Math.max(2, Math.min(n - 3, Math.floor(v * w + w * (.32 + rand(S) * .36))));
    return { x: f(sectors[i][0]), y: f(sectors[i][1]) };
  });
  // biome = nearest capital with jitter; height field decides lakes
  const pts = Array.from({ length: Math.round(n * n / 16) }, () => ({ x: rand(S) * n, y: rand(S) * n, h: rand(S) }));
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    let bi = 0, bd = 1e9;
    caps.forEach((c, i) => { const d = Math.hypot(c.x - x, c.y - y) + rand(S) * 1.6; if (d < bd) { bd = d; bi = i; } });
    let sw = 0, sh = 0;
    for (const p of pts) { const k = 1 / (.4 + (p.x - x) ** 2 + (p.y - y) ** 2) ** 1.6; sw += k; sh += k * p.h; }
    S.tiles.push({ x, y, t: 'field', biome: S.players[bi].tribe, h: sh / sw, res: null, b: null, road: false, owner: -1, village: false, ruin: false });
  }
  const T = S.tiles, near = (t, r) => caps.some(c => cheb(c, t) <= r);
  const cut = [...T].sort((a, b) => a.h - b.h)[Math.floor(n * n * .2)].h;
  for (const t of T) if (t.h < cut && !near(t, 1)) t.t = 'water';
  for (const t of T) {
    if (t.t === 'water') continue;
    const r = TRIBES[t.biome].rate, m = .14 * (r.mountain || 1), f = .36 * (r.forest || 1), q = rand(S);
    t.t = q < m ? 'mountain' : q < m + f ? 'forest' : 'field';
  }
  // villages, never on the rim, always 3+ apart
  const sites = caps.map(c => ({ ...c }));
  const order = T.filter(t => t.x > 0 && t.y > 0 && t.x < n - 1 && t.y < n - 1).map(t => [rand(S) + (t.t === 'water' ? .6 : 0), t]).sort((a, b) => a[0] - b[0]);
  for (const [, t] of order) {
    if (sites.length >= P + Math.round(n * n / 15)) break;
    if (sites.every(s => cheb(s, t) >= 3)) { sites.push({ x: t.x, y: t.y }); t.t = 'field'; t.village = true; }
  }
  for (const c of caps) at(S, c.x, c.y).t = 'field';
  // land bridge from every site to the first capital so nobody is stranded
  for (const s of sites.slice(1)) carve(S, s, caps[0]);
  for (const t of T) if (t.t === 'water') {
    const land = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([a, b]) => { const q = at(S, t.x + a, t.y + b); return q && !isWater(q); });
    if (!land) t.t = 'ocean';
  }
  // resources close to cities and villages
  for (const t of T) {
    const d = Math.min(...sites.map(s => cheb(s, t)));
    if (d === 0 || d > 2) continue;
    const r = TRIBES[t.biome].rate, inn = d === 1, q = rand(S);
    if (t.t === 'field') { const f = (inn ? .36 : .12) * (r.fruit || 1), c = (inn ? .36 : .12) * (r.crop || 1); t.res = q < f ? 'fruit' : q < f + c ? 'crop' : null; }
    else if (t.t === 'forest') t.res = q < (inn ? .5 : .16) * (r.animal || 1) ? 'animal' : null;
    else if (t.t === 'mountain') t.res = q < (inn ? .75 : .25) * (r.metal || 1) ? 'metal' : null;
    else t.res = q < .5 ? 'fish' : null;
  }
  // every capital gets a fair and generous opening: three fruit, three animals, and two of whatever its first technology works on
  for (const c of caps) {
    const ring = [...around(S, c.x, c.y)], count = k => ring.filter(t => t.res === k).length;
    for (const [res, terrain, want] of [['fruit', 'field', 3], ['animal', 'forest', 3]]) {
      let guard = 0;
      while (count(res) < want && guard++ < 30) {
        const t = pick(S, ring.filter(q => (!q.res || q.res === 'crop') && q.t !== 'mountain' || guard > 20 && q.res !== 'fruit' && q.res !== 'animal'));
        if (!t) break;
        t.t = terrain; t.res = res;
      }
    }
  }
  // the first technology of a tribe is useful from the first turn on, just outside the ring
  caps.forEach((c, i) => { const [res, terrain] = { climbing: ['metal', 'mountain'], organization: ['crop', 'field'] }[TRIBES[S.players[i].tribe].tech] || ['crop', 'field'], out = [...around(S, c.x, c.y, 2)].filter(t => cheb(t, c) === 2 && !isWater(t) && !t.village); let n = out.filter(t => t.res === res).length; for (const t of out.filter(t => !t.res)) { if (n >= 2) break; if (rand(S) < .5) continue; t.t = terrain; t.res = res; n++; } });
  // ruins
  let ruins = Math.max(3, Math.round(n * n / 42));
  for (const [, t] of order) {
    if (!ruins) break;
    if (!isWater(t) && !t.res && !t.village && sites.every(s => cheb(s, t) >= 2) && !T.some(q => q.ruin && cheb(q, t) < 3)) { t.ruin = true; ruins--; }
  }
  for (const t of T) delete t.h;
  S.players.forEach((p, i) => {
    const c = found(S, p.id, caps[i].x, caps[i].y, true);
    spawn(S, TRIBES[p.tribe].unit || 'warrior', p.id, c.x, c.y, c.id);
    if (TRIBES[p.tribe].start === 'spirit') p.souls = 1;
    reveal(S, p.id, c.x, c.y, 2);
  });
  if (tribes.includes('phran')) stock(S, caps);
  startTurn(S, [], true);
  return S;
}

// ------------------------------------------------------------ wild beasts, only in games with the hunters
const lair = (S, t) => !isWater(t) && t.t !== 'mountain' && !t.village && !t.ruin && vacant(S, t.x, t.y) && !graveAt(S, t.x, t.y) && S.cities.every(c => cheb(c, t) > 1);
function beast(S, type, t) { const d = unitDef(type, 'phran'), w = { id: S.nextId++, type, p: -1, x: t.x, y: t.y, hp: d.hp, max: d.hp, kills: 0, vet: false, mv: false, at: false, fresh: false, home: -1, haunt: false, sick: 0 }; (S.wild ||= []).push(w); return w; }
const herd = S => Math.round(S.size * S.size / 42);
function stock(S, caps) {
  const bag = []; const kind = () => { if (!bag.length) { bag.push(...KINDS); for (let i = 4; i > 0; i--) { const j = Math.floor(rand(S) * (i + 1)); [bag[i], bag[j]] = [bag[j], bag[i]]; } } return 'k' + bag.pop(); };
  const spots = (a, b, from) => S.tiles.filter(t => lair(S, t) && from.some(c => cheb(c, t) >= a && cheb(c, t) <= b) && !(S.wild || []).some(w => cheb(w, t) < 2));
  for (const p of S.players) if (p.tribe === 'phran') for (let i = 0; i < 2; i++) { const t = pick(S, spots(2, 3, [caps[p.id]])); if (t) beast(S, kind(), t); }      // two cubs within reach of every hunters' camp
  for (let n = herd(S); n > 0; n--) { const t = pick(S, spots(3, 99, caps).filter(q => caps.every(c => cheb(c, q) > 2))); if (t) beast(S, kind(), t); }
  const far = S.tiles.filter(t => lair(S, t)).map(t => [Math.min(...caps.map(c => cheb(c, t))) - Math.hypot(t.x - S.size / 2, t.y - S.size / 2) * .5 + rand(S), t]).sort((a, b) => b[0] - a[0])[0]; if (far) beast(S, LEGEND, far[1]);
}
/** once a round the wild ones lick their wounds and wander; every fifth round another cub turns up */
function prowl(S, ev) {
  if (!S.wild) return;
  for (const w of S.wild) { const calm = w.hp === w.max; w.hp = Math.min(w.max, w.hp + 1); if (!calm || w.type === LEGEND || rand(S) > .28) continue; const t = pick(S, [...around(S, w.x, w.y)].filter(q => lair(S, q) && q.owner < 0)); if (t) { const from = [w.x, w.y]; w.x = t.x; w.y = t.y; ev.push({ e: 'move', u: w.id, path: [from, [t.x, t.y]] }); } }
  if (S.turn % 5 === 0 && S.wild.length < herd(S)) { const t = pick(S, S.tiles.filter(q => lair(S, q) && q.owner < 0 && S.units.every(u => cheb(u, q) > 2))); if (t) ev.push({ e: 'wild', u: beast(S, 'k' + pick(S, KINDS), t).id }); }
}
/** how many beasts a camp can keep, and how many it has */
export const packMax = (S, p) => 2 + citiesOf(S, p).length, pack = (S, p) => S.units.filter(u => u.p === p && !u.fake && isBeast(u.type)).length + (S.belly || []).reduce((a, b) => a + b.units.filter(u => u.p === p && isBeast(u.type)).length, 0);
export const catchable = (S, u) => (S.wild || []).filter(w => cheb(w, u) <= 1 && w.hp * 2 <= w.max);
/** striking a wild beast: it hits back but never joins a war; the one who fells it is paid in stars */
function hunt(S, u, w, ev) {
  const r = preview(S, u, w), A = def(S, u), far = cheb(u, w) > 1 || A.range > 1; u.at = false; u.fresh = false; u.mv = A.skills.has('escape'); w.hp -= r.dmg; ev.push({ e: 'attack', u: u.id, d: w.id, dmg: r.dmg, far });
  if (r.kill) { const n = w.type === LEGEND ? 10 : 3; S.wild.splice(S.wild.indexOf(w), 1); S.players[u.p].stars += n; S.players[u.p].kills++; u.kills++; ev.push({ e: 'die', u: w.id, x: w.x, y: w.y }, { e: 'text', x: w.x, y: w.y, text: `+${n} ดาว` }); if (GROW[u.type]) grown(S, u, ev); }
  else if (r.back) { u.hp -= r.back; ev.push({ e: 'attack', u: w.id, d: u.id, dmg: r.back, far, back: true }); if (u.hp <= 0) kill(S, u, -1, ev); }
  if (A.skills.has('crack') && S.units.includes(u)) { u.hp -= 2; ev.push({ e: 'hurt', u: u.id, dmg: 2, crack: true }); if (u.hp <= 0) kill(S, u, -1, ev); }
}
function grown(S, u, ev) { const k = u.hp / u.max; reshape(S, u, GROW[u.type], k); u.hp = Math.min(u.max, u.hp + 3); delete u.age; ev.push({ e: 'grow', u: u.id }); moved(S, u, ev); }
/** the tiles a straight skill runs over */
export const ray = (S, u, e, n = 3) => { const dx = Math.sign(e.x - u.x), dy = Math.sign(e.y - u.y), L = []; for (let i = 1; i <= n; i++) { const t = at(S, u.x + dx * i, u.y + dy * i); if (!t) break; L.push(t); } return L; };
const inline = (u, e) => { const a = Math.abs(e.x - u.x), b = Math.abs(e.y - u.y); return !a || !b || a === b; };
const dry = (S, e) => !isWater(at(S, e.x, e.y)) && !cityAt(S, e.x, e.y);
/** the 3 x 3 bite: never a city, a village, a friend or the beast itself */
export const biteOf = (S, u, e) => [at(S, e.x, e.y), ...around(S, e.x, e.y)].filter(t => { const q = unitAt(S, t.x, t.y); return !cityAt(S, t.x, t.y) && !t.village && !(q && q.p === u.p) && !wildAt(S, t.x, t.y) && !rockAt(S, t.x, t.y) && !holeAt(S, t.x, t.y); });
/** the other enemy a victim is thrown against */
const partner = (S, from, e, p, r) => S.units.filter(q => q.p !== p && q !== e && cheb(q, from) <= r && dry(S, q) && explored(S, p, q.x, q.y)).sort((a, b) => cheb(a, e) - cheb(b, e) || a.id - b.id)[0];
function fling(S, e, o, ev, how) { const t = cheb(e, o) <= 1 ? null : [...around(S, o.x, o.y)].filter(q => footing(S, e, q)).sort((a, b) => cheb(a, e) - cheb(b, e) || a.y - b.y || a.x - b.x)[0]; if (t) { e.x = t.x; e.y = t.y; e.fresh = false; delete e.boat; moved(S, e, ev); } return [e.x, e.y]; }
function beastPower(S, u, e, L, ev, hurt) {
  const p = u.p, R = ['gcrag', 'gforge'].includes(u.type) ? ray(S, u, e) : [];
  switch (u.type) {
    case 'gcrag': for (const t of R) {
      const q = unitAt(S, t.x, t.y); if (q && q.p !== p && !hurt(q, 5) && !isGiant(q.type) && !cityAt(S, q.x, q.y) && !isWater(t)) { const dx = Math.sign(e.x - u.x), dy = Math.sign(e.y - u.y), s = [[-dy, dx], [dy, -dx]].map(([a, b]) => at(S, q.x + a, q.y + b)).find(z => footing(S, q, z)); if (s) { const from = [q.x, q.y]; shove(S, q, s, ev, 'push'); if (S.seals?.length) spring(S, q, [from, [q.x, q.y]], ev); } }
      if (vacant(S, t.x, t.y) && !isWater(t) && t.t !== 'mountain' && !cityAt(S, t.x, t.y) && !t.village && !t.ruin) (S.rocks ||= []).push({ x: t.x, y: t.y, p, t: ROCK_TURNS });
    } break;
    case 'gforge': for (const t of R) { const q = unitAt(S, t.x, t.y); if (q && q.p !== p) hurt(q, 5); } S.fires ||= []; for (const t of R) { if (isWater(t) || holeAt(S, t.x, t.y)) continue; const f = fireAt(S, t.x, t.y), v = { p, t: FIRE_TURNS, lava: true }; if (f) Object.assign(f, v); else S.fires.push({ x: t.x, y: t.y, ...v }); } break;
    case 'gwhale': { const o = partner(S, e, e, p, 3), from = [e.x, e.y]; let to = from; if (o) to = fling(S, e, o, ev); else { const t = [...around(S, e.x, e.y, 2)].filter(q => footing(S, e, q)).sort((a, b) => cheb(b, u) - cheb(a, u) || a.y - b.y || a.x - b.x)[0]; if (t) { e.x = t.x; e.y = t.y; e.fresh = false; moved(S, e, ev); to = [t.x, t.y]; } } ev.push({ e: 'spew', u: u.id, d: e.id, o: o?.id, from, to }); hurt(e, 5); if (o) hurt(o, 4); break; }
    case 'giant': { const o = partner(S, u, e, p, 3), from = [e.x, e.y], at2 = o && [o.x, o.y]; const to = o ? fling(S, e, o, ev) : from; ev.push({ e: 'clap', u: u.id, d: e.id, o: o?.id, from, to, at: at2 }); if (!hurt(e, o ? 6 : 7) && !o && !sturdy(e)) { e.haunt = true; ev.push({ e: 'haunt', u: u.id, d: e.id }); } if (o) hurt(o, 6); break; }
    case 'gcat': {
      const s = [...around(S, u.x, u.y)].filter(t => footing(S, u, t)), F = []; for (let i = 0; i < 2 && s.length; i++) { const t = s.splice(Math.floor(rand(S) * s.length), 1)[0], f = { ...u, id: S.nextId++, x: t.x, y: t.y, fake: u.id, life: 2, mv: false, at: false, fresh: false, kills: 0, vet: false }; delete f.cool; delete f.last; S.units.push(f); F.push(f); moved(S, f, ev); }
      const k = Math.floor(rand(S) * (F.length + 1)); if (k) { const f = F[k - 1]; [u.x, f.x] = [f.x, u.x]; [u.y, f.y] = [f.y, u.y]; } ev.push({ e: 'veil', u: u.id, who: F.map(f => f.id) }); break;
    }
    case 'ggrove': for (const q of L) { if (q.p === p) { const n = Math.min(4, q.max - q.hp); q.sick = 0; if (n > 0) { q.hp += n; ev.push({ e: 'heal', u: q.id, n }); } } else { q.haunt = true; ev.push({ e: 'haunt', u: u.id, d: q.id, root: true }); } } break;
    case 'catapult': e.mv = e.at = true; ev.push({ e: 'ready', u: e.id, both: true }); break;
    case LEGEND: {
      const T = biteOf(S, u, e), V = T.map(t => unitAt(S, t.x, t.y)).filter(Boolean), B = { p, u: u.id, x: e.x, y: e.y, t: 2, tiles: T.map(t => [t.x, t.y]), units: [] };
      ev.push({ e: 'bite', u: u.id, x: e.x, y: e.y, tiles: B.tiles, who: V.map(q => q.id), dmg: BURN }); for (const q of V) { if (q.fake) { kill(S, q, p, ev); continue; } S.units.splice(S.units.indexOf(q), 1); B.units.push(q); } (S.belly ||= []).push(B); digest(S, B, u, ev); break;
    }
  }
}
/** everyone in the stomach burns */
function digest(S, B, u, ev) { const out = []; for (const q of [...B.units]) { q.hp -= BURN; if (q.hp > 0) continue; B.units.splice(B.units.indexOf(q), 1); S.units.push(q); q.gone = true; if (u) u.kills++; out.push(q); kill(S, q, B.p, ev); } if (out.length && u) ev.push({ e: 'text', x: u.x, y: u.y, text: `เผาในท้อง ${out.length} ตัว` }); }
/** the land comes back with whoever is left on it */
function spit(S, B, ev) {
  S.belly.splice(S.belly.indexOf(B), 1); const L = B.units.filter(q => S.players[q.p].alive);
  for (const q of L) { q.mv = q.at = q.fresh = false; if (q.home >= 0 && cityOf(S, q.home)?.p !== q.p) q.home = -1; S.units.push(q); } ev.push({ e: 'spit', x: B.x, y: B.y, tiles: B.tiles, who: L.map(q => q.id) });
}
/** if the sun eater falls, its stomach opens at once */
function settleBelly(S, ev) { for (const B of [...(S.belly || [])]) { const o = S.units.find(q => q.id === B.u); if (!o || o.p !== B.p) spit(S, B, ev); } }

function carve(S, from, to) {
  // cheapest path where water is expensive; water on the path becomes land
  const n = S.size, dist = new Array(n * n).fill(1e9), prev = {}, open = [[0, from.y * n + from.x]];
  dist[open[0][1]] = 0;
  while (open.length) {
    open.sort((a, b) => b[0] - a[0]);
    const [d, i] = open.pop();
    if (d > dist[i]) continue;
    const c = S.tiles[i];
    if (c.x === to.x && c.y === to.y) break;
    for (const t of around(S, c.x, c.y)) {
      const k = t.y * n + t.x, nd = d + (t.t === 'water' ? 6 : t.t === 'mountain' ? 3 : 1);
      if (nd < dist[k]) { dist[k] = nd; prev[k] = i; open.push([nd, k]); }
    }
  }
  for (let i = to.y * n + to.x; i !== undefined; i = prev[i]) {
    const t = S.tiles[i];
    if (t.t === 'water' || t.t === 'mountain') t.t = 'field';
  }
}

// ------------------------------------------------------------ helpers that change state
function spawn(S, type, p, x, y, home = -1, ready = true) {
  const d = unitDef(type, S.players[p].tribe);
  const u = { id: S.nextId++, type, p, x, y, hp: d.hp, max: d.hp, kills: 0, vet: false, mv: ready, at: ready, fresh: ready, home, haunt: false, sick: 0 };
  if (type === 'spirit') u.life = d.life ?? SPIRIT_LIFE;
  S.units.push(u);
  return u;
}

function found(S, p, x, y, capital = false) {
  const used = S.cities.map(c => c.name), names = TRIBES[S.players[p].tribe].cities;
  const c = { id: S.nextId++, p, x, y, level: 1, pop: 0, capital, capOf: capital ? p : -1, wall: S.players[p].tribe === 'rachan', workshop: false, parks: 0, border: 1, conn: false,
    name: names.find(n => !used.includes(n)) || names[S.cities.length % names.length] + ' ' + S.nextId };
  S.cities.push(c);
  const t = at(S, x, y);
  Object.assign(t, { t: 'field', village: false, res: null, owner: c.id, ruin: false });
  claim(S, c);
  return c;
}
function claim(S, c) { for (const t of around(S, c.x, c.y, c.border)) if (t.owner < 0 && !t.village) t.owner = c.id; }

export function reveal(S, p, x, y, r) {
  const s = S.players[p].seen, out = [];
  for (let j = y - r; j <= y + r; j++) for (let i = x - r; i <= x + r; i++) {
    if (i < 0 || j < 0 || i >= S.size || j >= S.size || s[j * S.size + i]) continue;
    s[j * S.size + i] = 1; out.push([i, j]);
  }
  return out;
}
const sight = (S, u) => { const k = def(S, u).skills; return at(S, u.x, u.y).t === 'mountain' || k.has('super') || k.has('scout') ? 2 : 1; };

export function techCost(S, p, id) {
  const c = TECHS[id].tier * Math.max(1, citiesOf(S, p).length) + 4;
  return has(S, p, 'philosophy') ? Math.ceil(c * .67) : c;
}
export const techOpen = (S, p, id) => !has(S, p, id) && (!TECHS[id].from || has(S, p, TECHS[id].from));

const LEVELLED = { sawmill: ['lumber', 1], windmill: ['farm', 1], forge: ['mine', 2] };
const mine = (S, p, t) => ownerOf(S, t) === p;
export function buildingLevel(S, t) {
  const L = LEVELLED[t.b]; if (!L) return 0;
  const p = ownerOf(S, t);
  return [...around(S, t.x, t.y)].filter(q => q.b === L[0] && mine(S, p, q)).length;
}
export function marketIncome(S, t, p = ownerOf(S, t)) {
  let s = 0;
  for (const q of around(S, t.x, t.y)) if (LEVELLED[q.b] && mine(S, p, q)) s += buildingLevel(S, q);
  return Math.min(8, s);
}
export function besieged(S, c) { const u = unitAt(S, c.x, c.y); return !!u && u.p !== c.p; }
export function cityIncome(S, c) {
  if (besieged(S, c)) return 0;
  let s = c.level + (c.workshop ? 1 : 0) + c.parks + (c.capOf === c.p ? 1 : 0);
  for (const t of S.tiles) if (t.owner === c.id && t.b === 'market') s += marketIncome(S, t);
  return s;
}
export function income(S, p) {
  return Math.max(0, citiesOf(S, p).reduce((a, c) => a + cityIncome(S, c), 0) + (S.players[p].human ? 0 : DIFF[S.diff].bonus));
}
export const supported = (S, c) => S.units.filter(u => u.home === c.id).length + (S.belly || []).reduce((a, b) => a + b.units.filter(u => u.home === c.id).length, 0);
export const capacity = c => c.level + 1;

export function score(S, p) {
  const P = S.players[p];
  let s = P.seen.reduce((a, b) => a + b, 0) * 5 + P.techs.reduce((a, t) => a + TECHS[t].tier * 100, 0);
  for (const u of S.units) if (u.p === p && !u.fake) s += unitDef(u.type, P.tribe).cost * 5;
  for (const c of S.cities) if (c.p === p) s += 100 + 50 * (c.level - 1) + c.parks * 250 + c.pop * 5;
  for (const t of S.tiles) if (ownerOf(S, t) === p) { s += 20; if (t.b === 'temple') s += 100 * Math.min(5, 1 + Math.floor((S.turn - t.built) / 3)); }
  return s;
}

function addPop(S, c, n, ev) {
  c.pop += n;
  while (c.pop >= c.level + 1) {
    c.pop -= c.level + 1; c.level++;
    S.players[c.p].pending.push({ city: c.id, level: c.level });
    ev.push({ e: 'level', city: c.id, level: c.level });
  }
}

function connect(S, p, ev) {
  const cap = S.cities.find(c => c.p === p && c.capOf === p); if (!cap) return;
  const link = t => t.road || S.cities.some(c => c.x === t.x && c.y === t.y && c.p === p);
  const seen = new Set([cap.y * S.size + cap.x]), q = [at(S, cap.x, cap.y)];
  while (q.length) {
    const c = q.pop();
    for (const t of around(S, c.x, c.y)) {
      const k = t.y * S.size + t.x, o = ownerOf(S, t);
      if (!seen.has(k) && link(t) && (o === p || o < 0)) { seen.add(k); q.push(t); }
    }
  }
  for (const c of citiesOf(S, p)) if (c !== cap && !c.conn && seen.has(c.y * S.size + c.x)) {
    c.conn = true; ev.push({ e: 'text', x: c.x, y: c.y, text: 'เชื่อมเมืองหลวง' });
    addPop(S, c, 1, ev); addPop(S, cap, 1, ev);
  }
}

// ------------------------------------------------------------ movement
export function moves(S, u) {
  const out = new Map(); if (!u.mv) return out;
  const n = S.size, d = def(S, u), start = at(S, u.x, u.y), sea = isWater(start), g = !sea && flies(S, u);
  const deep = has(S, u.p, 'rafting'), dock = has(S, u.p, 'fishing'), climb = g || has(S, u.p, 'climbing');
  const occ = new Map(S.units.map(q => [q.y * n + q.x, q]));
  const solid = new Set([...(S.wild || []), ...(S.rocks || [])].map(q => q.y * n + q.x)); for (const b of S.belly || []) for (const [x, y] of b.tiles) solid.add(y * n + x);
  const total = d.mv;
  const roadlike = t => t.road && [u.p, -1].includes(ownerOf(S, t)) || S.cities.some(c => c.x === t.x && c.y === t.y && c.p === u.p);
  const zoc = t => !g && [...around(S, t.x, t.y)].some(q => { const e = occ.get(q.y * n + q.x); return e && e.p !== u.p; });
  const best = new Map([[u.y * n + u.x, total]]), prev = new Map(), open = [[total, start]];
  while (open.length) {
    open.sort((a, b) => a[0] - b[0]);
    const [left, c] = open.pop(), ck = c.y * n + c.x;
    if (left < best.get(ck) || left <= 0) continue;
    for (const t of around(S, c.x, c.y)) {
      const k = t.y * n + t.x, e = occ.get(k);
      if (!explored(S, u.p, t.x, t.y) || (e && e.p !== u.p) || solid.has(k)) continue;
      if (isWater(t) && (isWater(c) ? t.t === 'ocean' && !deep : !(dock && t.b === 'port' && ownerOf(S, t) === u.p))) continue;   // the only way onto the water is a port of your own
      if (t.t === 'mountain' && !climb) continue;
      const road = roadlike(c) && roadlike(t);
      let rest = left - (road ? .5 : 1);
      if (rest < 0) rest = 0;
      if (isWater(t) !== isWater(c)) rest = 0;
      if (!road && !g && (t.t === 'forest' || t.t === 'mountain')) rest = 0;
      if (zoc(t)) rest = 0;
      if (!best.has(k) || rest > best.get(k)) { best.set(k, rest); prev.set(k, ck); open.push([rest, t]); }
    }
  }
  for (const k of best.keys()) if (k !== u.y * n + u.x && !occ.has(k)) {
    const path = []; for (let i = k; i !== undefined; i = prev.get(i)) path.unshift([i % n, Math.floor(i / n)]);
    out.set(k, path);
  }
  return out;
}

export function targets(S, u, x = u.x, y = u.y) {
  if (!u.at) return [];
  const w = def(S, { ...u, x, y }), r = w.range; if (!w.atk) return [];
  const L = S.units.filter(e => e.p !== u.p && cheb({ x, y }, e) <= r && explored(S, u.p, e.x, e.y));
  if (S.wild) for (const e of S.wild) if (cheb({ x, y }, e) <= r && explored(S, u.p, e.x, e.y)) L.push(e);
  return L;
}

export function defBonus(S, u) {
  const t = at(S, u.x, u.y), c = cityAt(S, u.x, u.y);
  let b = 1;
  if (c && c.p === u.p) b = def(S, u).skills.has('fortify') ? (c.wall ? 4 : 2) : 1.3;      // owner, 2027-01-02: whoever holds a city felt a little weak (was 1.5, and nothing for units without fortify)
  else if (!ghost(S, u.p) && (t.t === 'forest' && (has(S, u.p, 'archery') || tribeOf(S, u.p) === 'jamlaeng') || t.t === 'mountain' && has(S, u.p, 'climbing'))) b = 1.5;
  return b * (u.haunt ? .5 : 1) * (u.guard ? 1.5 : 1);
}

/** villagers hit harder when hurt, and shoulder to shoulder */
export const spirit = (S, u, x = u.x, y = u.y) => (S.players[u.p].tribe !== 'rachan' ? 1 : (u.hp <= u.max / 2 ? 1.5 : 1) * (1 + .1 * Math.min(3, S.units.filter(q => q.p === u.p && q !== u && q.id !== u.id && cheb(q, { x, y }) === 1).length)));
export function preview(S, a, d, ax = a.x, ay = a.y) {
  const A = def(S, { ...a, x: ax, y: ay }), D = def(S, d), k = spirit(S, a, ax, ay) * (A.skills.has('combo') && a.last === d.id ? 1.5 : 1) * (A.skills.has('oath') && a.mv && ax === a.x && ay === a.y ? 1.4 : 1), atk = A.atk * k, af = atk * a.hp / a.max, df = D.def * d.hp / d.max * defBonus(S, d), tot = af + df;
  const ward = !D.skills.has('ward') && S.units.some(q => q.p === d.p && q !== d && q.type === 'defender' && S.players[q.p].tribe === 'yantra' && !boatOf(S, q) && cheb(q, d) <= 1);
  const dmg = Math.max(A.atk ? 1 : 0, Math.round(af / tot * atk * 4.5 * (ward ? .75 : 1))), kill = dmg >= d.hp;
  const reach = cheb({ x: ax, y: ay }, d) <= D.range && explored(S, d.p, ax, ay) && !D.skills.has('stiff');
  const back = kill || !reach ? 0 : Math.round(df / tot * D.def * 4.5 * (d.type === 'defender' || d.type === 'bdefender' ? .5 : .8));      // striking back is weaker than in the original, for shield bearers most of all (owner, 2026-12-31)
  return { dmg, back, kill, dies: back >= a.hp };
}

// ------------------------------------------------------------ what can be done where
export function tileActions(S, p, x, y) {
  const t = at(S, x, y), out = []; if (!t || t.village || t.ruin || cityAt(S, x, y) || holeAt(S, x, y) || !explored(S, p, x, y)) return out;
  const o = ownerOf(S, t), ring = [...around(S, x, y)];
  for (const [id, a] of Object.entries(ACTIONS)) {
    if (!has(S, p, a.tech)) continue;
    if (id === 'road') { if (t.road || !(o === p || o < 0) || !a.on.includes(t.t)) continue; if (o < 0 && !ring.some(q => q.road || cityAt(S, q.x, q.y)?.p === p)) continue; }
    else {
      if (o !== p) continue;
      if (a.res && (t.res !== a.res || t.b)) continue;
      if (a.res === 'fish' && t.t === 'ocean' && !has(S, p, 'navigation')) continue;
      if (a.on && (!a.on.includes(t.t) || t.b)) continue;
      if (a.near && !ring.some(q => q.b === a.near && mine(S, p, q))) continue;
      if (id === 'market' && !marketIncome(S, t, p)) continue;
      if ((a.near || id === 'market') && S.tiles.some(q => q.owner === t.owner && q.b === a.build)) continue;
      if ((id === 'grow' || id === 'port') && t.res) continue;
    }
    const pop = a.near ? ring.filter(q => q.b === a.near && mine(S, p, q)).length * a.per : a.pop || 0;
    out.push({ id, name: a.name, cost: a.cost, pop, stars: id === 'market' ? marketIncome(S, t, p) : 0, ok: S.players[p].stars >= a.cost });
  }
  return out;
}

export function trainables(S, c) {
  const p = c.p, full = supported(S, c) >= capacity(c), busy = !!unitAt(S, c.x, c.y);
  return TRAINABLE.map(type => {
    const d = unitDef(type, S.players[p].tribe);
    return { type, name: d.name, cost: d.cost, locked: !!d.tech && !has(S, p, d.tech), full, busy, ok: !full && !busy && S.players[p].stars >= d.cost && (!d.tech || has(S, p, d.tech)) };
  });
}

/** warships a raft can be rebuilt into, in friendly waters */
export function shipOptions(S, u) {
  const t = at(S, u.x, u.y); if (boatOf(S, u) !== 'raft' || ownerOf(S, t) !== u.p || base(S, u).skills.has('static')) return [];
  return Object.entries(SHIPS).filter(([, s]) => s.tech && has(S, u.p, s.tech)).map(([id, s]) => ({ id, name: s.name, cost: s.cost, ok: S.players[u.p].stars >= s.cost }));
}
export function unitActions(S, u) {
  const out = [], P = S.players[u.p], t = at(S, u.x, u.y), c = cityAt(S, u.x, u.y), d = base(S, u);
  if (u.fake) return out;
  if (P.tribe === 'phran' && u.type === 'warrior' && u.at && !isWater(t) && pack(S, u.p) < packMax(S, u.p) && catchable(S, u).length) out.push('catch');
  if (u.fresh) {
    if (!d.skills.has('nocap') && (t.village || c && c.p !== u.p)) out.push('capture');
    if (t.ruin) out.push('ruin');
    if (u.hp < u.max) out.push('heal');
  }
  if (u.kills >= 3 && !u.vet && !d.skills.has('super') && !d.skills.has('static')) out.push('promote');
  if (P.tribe === 'takhon' && (u.at || u.fresh)) {
    if (P.souls >= SUMMON_COST && summonSpot(S, u)) out.push('summon');
    if (P.souls >= HAUNT_COST && hauntTargets(S, u).length) out.push('haunt');
  }
  if (P.tribe === 'phidip' && u.at && !isWater(t)) {
    if (u.type === SPLIT && summonSpot(S, u)) out.push('split');
    const q = otherHalf(S, u); if (q && cheb(q, u) <= 1) out.push('join');
  }
  if (powerId(u.type, P.tribe) && u.at && !u.cool && !isWater(t) && powerOn(S, u).length) out.push('power');
  if (P.tribe === 'jamlaeng' && TWIN[u.type] && !u.shift && !isWater(t)) out.push('shift');
  if (has(S, u.p, 'faith') && (u.fresh) && u.type !== 'spirit') out.push('disband');
  return out;
}
/** everyone a beast's skill would touch right now */
export function powerOn(S, u) {
  const foe = r => S.units.filter(e => e.p !== u.p && cheb(e, u) <= r && explored(S, u.p, e.x, e.y)), pal = S.units.filter(e => e.p === u.p && cheb(e, u) <= 1);
  if (S.players[u.p].tribe === 'yantra') switch (u.type) {
    case 'archer': { const t = foe(4).length && trapSpot(S, u); return t ? [t] : []; }
    case 'giant': return foe(PULL).filter(e => !isWater(at(S, e.x, e.y)) && !cityAt(S, e.x, e.y)).sort((a, b) => def(S, b).cost - def(S, a).cost || cheb(a, u) - cheb(b, u) || a.id - b.id);
    case 'giant2': return zoneOf(S, u) ? [] : foe(2);
  }
  if (S.players[u.p].tribe === 'phran') switch (u.type) {
    case 'gcrag': case 'gforge': return foe(3).filter(e => inline(u, e));
    case 'gwhale': return foe(2).filter(e => dry(S, e) && !isGiant(e.type));
    case 'giant': return foe(3).filter(e => dry(S, e));
    case 'gcat': return foe(4).length && !S.units.some(q => q.fake === u.id) && [...around(S, u.x, u.y)].some(t => footing(S, u, t)) ? [u] : [];
    case 'ggrove': { const a = foe(2).filter(e => !e.haunt), b = S.units.filter(e => e.p === u.p && !e.fake && cheb(e, u) <= 2 && (e.hp < e.max || e.sick)); return a.length || b.length > 1 ? [...a, ...b] : []; }
    case 'catapult': return pal.filter(e => e !== u && isBeast(e.type) && !e.fake && !e.mv && !e.at && !e.haunt).sort((a, b) => base(S, b).cost - base(S, a).cost || a.id - b.id);
    case LEGEND: return holeAt(S, u.x, u.y) || (S.belly || []).some(b => b.u === u.id) ? [] : foe(4).filter(e => cheb(e, u) > 0 && !cityAt(S, e.x, e.y));
    default: return [];
  }
  switch (u.type) {
    case 'bwarrior': return u.mv ? [] : [u];
    case 'barcher': return pal.filter(e => e.hp < e.max || e.sick);
    case 'brider': return pal.filter(e => e !== u && !e.mv && !e.haunt).sort((a, b) => b.at - a.at || a.id - b.id).slice(0, 2);
    case 'bdefender': return foe(3).length ? pal.filter(e => !e.guard) : [];
    case 'bswordsman': return foe(1).sort((a, b) => a.hp - b.hp || a.id - b.id).slice(0, 1);
    case 'bcatapult': return foe(2);
    case 'bknight': return foe(1).filter(e => !e.haunt);
    case 'bgiant': return foe(2);
  }
  return [];
}
export const hauntTargets = (S, u) => S.units.filter(e => e.p !== u.p && !e.haunt && cheb(e, u) <= 2 && explored(S, u.p, e.x, e.y));
/** head <-> headless body */
export const otherHalf = (S, u) => (u.type === 'head' ? S.units.find(q => q.id === u.half && q.type === 'husk') : u.type === 'husk' ? S.units.find(q => q.half === u.id && q.type === 'head') : undefined);
function reshape(S, u, type, k) { u.type = type; u.max = base(S, u).hp + (u.vet ? 5 : 0); u.hp = Math.max(1, Math.min(u.max, Math.ceil(u.max * k - 1e-6))); }
/** the free tile beside the caster that lies closest to the enemy */
function trapSpot(S, u) { const foe = S.units.filter(e => e.p !== u.p && explored(S, u.p, e.x, e.y)), near = t => Math.min(99, ...foe.map(e => cheb(e, t) * 10 + Math.abs(e.x - t.x) + Math.abs(e.y - t.y))); return [...around(S, u.x, u.y)].filter(t => !isWater(t) && vacant(S, t.x, t.y) && !cityAt(S, t.x, t.y) && !t.village && !sealAt(S, t.x, t.y)).sort((a, b) => near(a) - near(b) || a.y - b.y || a.x - b.x)[0]; }
/** where a unit may be pulled or pushed to */
const footing = (S, e, t) => t && !isWater(t) && (t.t !== 'mountain' || has(S, e.p, 'climbing') || flies(S, e)) && vacant(S, t.x, t.y) && !cityAt(S, t.x, t.y) && !t.village && !t.ruin;
function shove(S, e, t, ev, how) { const from = [e.x, e.y]; e.x = t.x; e.y = t.y; e.fresh = false; ev.push({ e: 'move', u: e.id, path: [from, [t.x, t.y]], how }); moved(S, e, ev); }
/** hidden paper on the ground goes off under the first enemy to cross it */
function spring(S, u, path, ev) { for (const [x, y] of path.slice(1)) { const f = sealAt(S, x, y); if (!f || f.p === u.p) continue; S.seals.splice(S.seals.indexOf(f), 1); const n = sturdy(u) ? SEAL_DMG / 2 : SEAL_DMG; u.hp -= n; ev.push({ e: 'seal', x, y, on: false }, { e: 'hurt', u: u.id, dmg: n }); if (u.hp <= 0) { kill(S, u, f.p, ev); return true; } } return false; }
/** one against one in the Weaver's pocket world. Time stands still for her first two blows; no ground, no walls and no friends count in there */
function fight(S, u, d, ev) {
  const blow = (a, b, k) => { const A = base(S, a), B = base(S, b), x = A.atk * a.hp / a.max, y = B.def * b.hp / b.max; return Math.max(1, Math.round(x / (x + y) * A.atk * 4.5 * k * (sturdy(b) ? .5 : 1))); };
  if (d.fake) { kill(S, d, u.p, ev); return; }
  const hits = [], hp = [u.hp, d.hp]; for (const w of ['u', 'u', 'd', 'u']) { const [a, b] = w === 'u' ? [u, d] : [d, u], n = blow(a, b, w === 'u' ? DUEL : .8); hits.push([w, n]); b.hp -= n; if (b.hp <= 0) break; }
  ev.push({ e: 'duel', u: u.id, d: d.id, hits, hp }); if (d.hp <= 0) { u.kills++; kill(S, d, u.p, ev); } else if (u.hp <= 0) { d.kills++; kill(S, u, d.p, ev); } else if (!sturdy(d)) { d.haunt = true; ev.push({ e: 'haunt', u: u.id, d: d.id }); }
}
/** bells: everyone inside is hurt, the closer the worse */
function toll(S, z, ev) { ev.push({ e: 'toll', x: z.x, y: z.y, r: z.r }); for (const e of S.units.filter(q => q.p !== z.p && cheb(q, z) <= z.r)) { let n = cheb(e, z) <= 1 ? 4 : 2; if (sturdy(e)) n /= 2; e.hp -= n; ev.push({ e: 'hurt', u: e.id, dmg: n }); if (e.hp <= 0) { const o = S.units.find(q => q.id === z.u); if (o) o.kills++; kill(S, e, z.p, ev); } } }
/** a domain falls when its master moves, dies or has lost half the health it was opened with */
function settleZones(S, ev) { if (!S.zones?.length) return; S.zones = S.zones.filter(z => { const o = S.units.find(q => q.id === z.u), ok = z.t > 0 && o && o.p === z.p && o.x === z.x && o.y === z.y && o.hp * 2 >= z.hp; if (!ok) ev.push({ e: 'zone', on: false, x: z.x, y: z.y, r: z.r, kind: z.kind, broke: z.t > 0 }); return ok; }); }
function summonSpot(S, u) {
  const foe = S.units.filter(e => e.p !== u.p);
  return [...around(S, u.x, u.y)].filter(t => !isWater(t) && vacant(S, t.x, t.y) && !cityAt(S, t.x, t.y))
    .sort((a, b) => Math.min(...foe.map(e => cheb(e, a)), 99) - Math.min(...foe.map(e => cheb(e, b)), 99))[0];
}

// ------------------------------------------------------------ apply(action) -> events
/** the bite: hurt enemies rot until they rest */
function infect(S, by, d, ev, venom = false) { if ((undead(S, by) || venom) && !undead(S, d.p) && d.sick !== by + 1) { d.sick = by + 1; ev.push({ e: 'sick', u: d.id, venom }); } }
/** an enemy that was already sick when it fell gets up again on the other side */
function turned(S, d, p, ev, force = false) {
  if (d.fake || !undead(S, p) || !force && d.sick !== p + 1 || isWater(at(S, d.x, d.y)) || cityAt(S, d.x, d.y) || unitAt(S, d.x, d.y)) return false;
  const g = spawn(S, 'spirit', p, d.x, d.y, -1, false); ev.push({ e: 'spawn', u: g.id, rise: true }); moved(S, g, ev); return true;
}
/** dragon breath keeps burning on the target tile and the four beside it */
function ignite(S, p, x, y, ev) {
  const L = [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]].map(([a, b]) => at(S, x + a, y + b)).filter(t => t && !isWater(t)); S.fires ||= [];
  for (const t of L) { const f = fireAt(S, t.x, t.y); if (f) Object.assign(f, { p, t: FIRE_TURNS }); else S.fires.push({ x: t.x, y: t.y, p, t: FIRE_TURNS }); }
  ev.push({ e: 'fire', x, y });
}
/** at the start of a turn: my own fires burn down, other people's fires burn me */
function burnTick(S, p, ev) {
  if (!S.fires?.length) return; for (const f of S.fires) if (f.p === p) f.t--;
  S.fires = S.fires.filter(f => f.t > 0);
  for (const u of unitsOf(S, p)) { const f = fireAt(S, u.x, u.y); if (!f || f.p === p) continue; u.hp -= FIRE_DMG; ev.push({ e: 'hurt', u: u.id, dmg: FIRE_DMG }); if (u.hp <= 0) { kill(S, u, f.p, ev); turned(S, u, f.p, ev, true); } else infect(S, f.p, u, ev); }
}
/** every ghost climbs out of its grave once, unless an enemy is standing on it */
function rise(S, p, ev) {
  for (const g of (S.graves || []).filter(q => q.p === p)) {
    const sit = unitAt(S, g.x, g.y), c = cityAt(S, g.x, g.y); if (sit && sit.p === p || !sit && !vacant(S, g.x, g.y)) continue;
    S.graves.splice(S.graves.indexOf(g), 1);
    if (sit || c && c.p !== p) { ev.push({ e: 'crush', x: g.x, y: g.y, p }); continue; }
    const h = cityOf(S, g.home), u = spawn(S, g.type, p, g.x, g.y, h && h.p === p && supported(S, h) < capacity(h) ? h.id : -1, false);
    if (g.vet) { u.vet = true; u.max += 5; } u.kills = g.kills; u.hp = Math.ceil(u.max / 2); u.risen = true; ev.push({ e: 'spawn', u: u.id, rise: true }); moved(S, u, ev);
  }
}
function kill(S, d, byP, ev) {
  S.units.splice(S.units.indexOf(d), 1);
  if (d.fake) { ev.push({ e: 'die', u: d.id, x: d.x, y: d.y, poof: true }); return; }      // only a shadow
  ev.push({ e: 'die', u: d.id, x: d.x, y: d.y, gone: d.gone }); for (const f of S.units.filter(q => q.fake === d.id)) { S.units.splice(S.units.indexOf(f), 1); ev.push({ e: 'die', u: f.id, x: f.x, y: f.y, poof: true }); }
  S.players[d.p].lost++;
  if (byP >= 0) S.players[byP].kills++;
  for (const P of S.players) if (P.alive && P.tribe === 'takhon' && P.souls < SOUL_MAX && S.units.some(u => u.p === P.id && cheb(u, d) <= 2)) {
    P.souls++; ev.push({ e: 'soul', p: P.id, x: d.x, y: d.y });
  }
  if (undead(S, d.p) && !['spirit', 'giant', 'bgiant', 'giant2', 'head', 'husk'].includes(d.type) && !d.risen && !d.gone && !isWater(at(S, d.x, d.y)) && !graveAt(S, d.x, d.y)) {
    (S.graves ||= []).push({ p: d.p, x: d.x, y: d.y, type: d.type, home: d.home, vet: d.vet, kills: d.kills }); ev.push({ e: 'grave', x: d.x, y: d.y });
  }
}
/** a giant's ship crushes whatever is next to it each time it moves */
function smash(S, u, ev) {
  for (const e of S.units.filter(q => q.p !== u.p && cheb(q, u) <= 1)) {
    const n = Math.max(1, Math.floor(preview(S, u, e).dmg / 2)); e.hp -= n; ev.push({ e: 'hurt', u: e.id, dmg: n }); if (e.hp <= 0) { u.kills++; kill(S, e, u.p, ev); } else infect(S, u.p, e, ev);
  }
}
function moved(S, u, ev, r = sight(S, u)) {
  const tiles = reveal(S, u.p, u.x, u.y, r);
  if (tiles.length) ev.push({ e: 'reveal', p: u.p, tiles });
}
function eliminate(S, p, ev) {
  const P = S.players[p]; if (!P.alive || citiesOf(S, p).length) return;
  P.alive = false; P.pending = []; if (S.fires) S.fires = S.fires.filter(f => f.p !== p); if (S.seals) S.seals = S.seals.filter(f => f.p !== p); if (S.graves) S.graves = S.graves.filter(g => g.p !== p); if (S.rocks) S.rocks = S.rocks.filter(r => r.p !== p); for (const b of S.belly || []) b.units = b.units.filter(q => q.p !== p);
  for (const u of unitsOf(S, p)) { S.units.splice(S.units.indexOf(u), 1); ev.push({ e: 'die', u: u.id, x: u.x, y: u.y }); }
  ev.push({ e: 'out', p });
  const alive = S.players.filter(q => q.alive);
  if (alive.length === 1) finish(S, alive[0].id, ev);
  else if (P.human && !alive.some(q => q.human)) finish(S, alive.map(q => q.id).sort((a, b) => score(S, b) - score(S, a))[0], ev);
}
function finish(S, winner, ev) { S.over = { winner, turn: S.turn }; ev.push({ e: 'over', winner }); }

function giantAt(S, c, ev, type = 'giant') {
  const sit = unitAt(S, c.x, c.y);
  let x = c.x, y = c.y;
  if (sit) {
    const free = [...around(S, c.x, c.y, 1), ...around(S, c.x, c.y, 2)].find(t => !isWater(t) && t.t !== 'mountain' && vacant(S, t.x, t.y) && !cityAt(S, t.x, t.y));
    if (!free) { S.players[c.p].stars += 10; ev.push({ e: 'text', x, y, text: '+10 ดาว' }); return; }
    if (sit.p === c.p) { const from = [sit.x, sit.y]; sit.x = free.x; sit.y = free.y; ev.push({ e: 'move', u: sit.id, path: [from, [free.x, free.y]] }); moved(S, sit, ev); }
    else { x = free.x; y = free.y; }
  }
  const u = spawn(S, type, c.p, x, y, c.id, false);
  ev.push({ e: 'spawn', u: u.id, big: true }); moved(S, u, ev);
}

function explore(S, p, x, y, ev) {
  const all = []; let c = { x, y };
  for (let i = 0; i < 14; i++) {
    let best = null, bs = -1;
    for (const t of around(S, c.x, c.y)) {
      let s = rand(S) * .9; for (const q of around(S, t.x, t.y)) if (!explored(S, p, q.x, q.y)) s++;
      if (s > bs) { bs = s; best = t; }
    }
    c = best; all.push(...reveal(S, p, c.x, c.y, 1));
  }
  if (all.length) ev.push({ e: 'reveal', p, tiles: all });
}

export function apply(S, a) { const ev = act(S, a); settleZones(S, ev); settleBelly(S, ev); return ev; }
function act(S, a) {
  const ev = [], p = S.cur, P = S.players[p];
  if (S.over) return ev;
  const u = a.u ? S.units.find(q => q.id === a.u) : null;
  if (a.u && (!u || u.p !== p)) return ev;
  switch (a.k) {
    case 'move': {
      const path = moves(S, u).get(a.y * S.size + a.x); if (!path) return ev;
      const again = !u.fresh && !u.at, jug = boatOf(S, u) === 'jug' || !isWater(at(S, u.x, u.y)) && base(S, u).skills.has('stampede');       // again: the escape move after an attack
      u.x = a.x; u.y = a.y; u.mv = false; u.fresh = false;
      if (!isWater(at(S, u.x, u.y))) delete u.boat; else u.boat ||= boatOf(S, u);
      if (again || !def(S, u).skills.has('dash')) u.at = false;
      ev.push({ e: 'move', u: u.id, path });
      const seen = []; for (const [x, y] of path) seen.push(...reveal(S, p, x, y, 1)); seen.push(...reveal(S, p, u.x, u.y, sight(S, u)));
      if (seen.length) ev.push({ e: 'reveal', p, tiles: seen });
      if (S.seals?.length && spring(S, u, path, ev)) break;
      if (jug) smash(S, u, ev);
      break;
    }
    case 'attack': {
      const d = S.units.find(q => q.id === a.d) || wildOf(S, a.d); if (!d || !targets(S, u).includes(d)) return ev;
      if (d.p < 0) { hunt(S, u, d, ev); break; }
      if (d.fake) { const A = def(S, u); u.at = false; u.fresh = false; u.mv = A.skills.has('escape'); ev.push({ e: 'attack', u: u.id, d: d.id, dmg: 0, far: cheb(u, d) > 1 || A.range > 1, miss: true }); kill(S, d, p, ev); break; }
      const r = preview(S, u, d), A = def(S, u), far = cheb(u, d) > 1 || A.range > 1;
      u.last = d.id; d.hp -= r.dmg; u.at = false; u.fresh = false; u.mv = A.skills.has('escape');
      ev.push({ e: 'attack', u: u.id, d: d.id, dmg: r.dmg, far });
      if (r.kill) {
        u.kills++; kill(S, d, p, ev); if (GROW[u.type]) grown(S, u, ev);
        if (A.skills.has('possess')) { if (!cityAt(S, d.x, d.y) && !isWater(at(S, d.x, d.y))) { const g = spawn(S, 'spirit', p, d.x, d.y, -1, false); ev.push({ e: 'spawn', u: g.id }); } }
        else if (!turned(S, d, p, ev, A.skills.has('raise')) && !far) {
          const t = at(S, d.x, d.y);
          if (isWater(t) === isWater(at(S, u.x, u.y)) && (t.t !== 'ocean' || has(S, p, 'rafting')) && (t.t !== 'mountain' || has(S, p, 'climbing') || flies(S, u))) {
            ev.push({ e: 'move', u: u.id, path: [[u.x, u.y], [d.x, d.y]] }); u.x = d.x; u.y = d.y; moved(S, u, ev);
          }
        }
        if (A.skills.has('persist')) u.at = true;
      } else {
        infect(S, p, d, ev, A.skills.has('venom'));
        if (r.back) {
          u.hp -= r.back; ev.push({ e: 'attack', u: d.id, d: u.id, dmg: r.back, far, back: true });
          if (u.hp <= 0) { d.kills++; kill(S, u, d.p, ev); turned(S, u, d.p, ev); } else infect(S, d.p, u, ev);
        }
      }
      if (A.skills.has('splash')) for (const e of S.units.filter(q => q.p !== p && q !== d && cheb(q, d) <= 1)) {
        const n = Math.floor(r.dmg / 2); if (n < 1) break; e.hp -= n; ev.push({ e: 'hurt', u: e.id, dmg: n });
        if (e.hp <= 0) { u.kills++; kill(S, e, p, ev); turned(S, e, p, ev, A.skills.has('raise')); } else infect(S, p, e, ev);
      }
      if (A.skills.has('push') && d.hp > 0 && u.hp > 0 && !isGiant(d.type) && !cityAt(S, d.x, d.y) && !isWater(at(S, d.x, d.y))) { const t = at(S, d.x + Math.sign(d.x - u.x), d.y + Math.sign(d.y - u.y)); if (footing(S, d, t)) { const from = [d.x, d.y]; shove(S, d, t, ev, 'push'); if (S.seals?.length) spring(S, d, [from, [d.x, d.y]], ev); } }
      if (A.skills.has('soulfire')) ignite(S, p, d.x, d.y, ev);
      if (A.skills.has('crack')) { u.hp -= 2; ev.push({ e: 'hurt', u: u.id, dmg: 2, crack: true }); if (u.hp <= 0) kill(S, u, -1, ev); }
      if (A.skills.has('drain') && u.hp > 0 && u.hp < u.max) { const n = Math.min(u.max - u.hp, Math.ceil(r.dmg / 3)); u.hp += n; ev.push({ e: 'heal', u: u.id, n, drain: true }); }
      break;
    }
    case 'capture': {
      if (!unitActions(S, u).includes('capture')) return ev;
      const t = at(S, u.x, u.y); let c = cityAt(S, u.x, u.y);
      if (t.village) { c = found(S, p, u.x, u.y); ev.push({ e: 'capture', city: c.id, village: true }); }
      else {
        const old = c.p; c.p = p; c.conn = false;
        for (const q of S.units) if (q.home === c.id) q.home = -1;
        S.players[old].pending = S.players[old].pending.filter(q => q.city !== c.id);
        ev.push({ e: 'capture', city: c.id, from: old });
        eliminate(S, old, ev);
      }
      if (!def(S, u).skills.has('static')) u.home = c.id;
      u.mv = u.at = u.fresh = false;
      const tiles = reveal(S, p, u.x, u.y, 2); if (tiles.length) ev.push({ e: 'reveal', p, tiles });
      connect(S, p, ev);
      break;
    }
    case 'ruin': {
      const t = at(S, u.x, u.y); if (!u.fresh || !t.ruin) return ev;
      t.ruin = false; u.mv = u.at = u.fresh = false;
      const opts = ['stars', 'explorer']; const cap = S.cities.find(c => c.p === p && c.capOf === p);
      const open = Object.keys(TECHS).filter(id => techOpen(S, p, id));
      if (open.length) opts.push('tech'); if (cap) opts.push('pop'); opts.push('friend');
      const o = pick(S, opts); let text;
      if (o === 'stars') { P.stars += 10; text = 'พบสมบัติ +10 ดาว'; }
      if (o === 'explorer') { explore(S, p, u.x, u.y, ev); text = 'พบแผนที่โบราณ'; }
      if (o === 'tech') { const id = pick(S, open); P.techs.push(id); text = 'พบคัมภีร์: ' + TECHS[id].name; ev.push({ e: 'tech', p, id }); }
      if (o === 'pop') { addPop(S, cap, 3, ev); text = 'ผู้อพยพ +3 ประชากรสู่เมืองหลวง'; }
      if (o === 'friend') {
        const f = [...around(S, u.x, u.y)].find(q => !isWater(q) && q.t !== 'mountain' && vacant(S, q.x, q.y) && !cityAt(S, q.x, q.y) && !q.village);
        if (f) { const v = spawn(S, 'swordsman', p, f.x, f.y, -1, false); v.vet = true; v.max += 5; v.hp = v.max; ev.push({ e: 'spawn', u: v.id }); text = 'พบมิตรเก่า: จอมดาบทหารผ่านศึก'; }
        else { P.stars += 10; text = 'พบสมบัติ +10 ดาว'; }
      }
      ev.push({ e: 'ruin', x: u.x, y: u.y, text, p });
      break;
    }
    case 'heal': {
      if (!unitActions(S, u).includes('heal')) return ev;
      const n = Math.min(u.max - u.hp, healing(S, u));
      u.hp += n; u.sick = 0; u.mv = u.at = u.fresh = false; ev.push({ e: 'heal', u: u.id, n });
      break;
    }
    case 'catch': {
      if (!unitActions(S, u).includes('catch')) return ev; const C = catchable(S, u), w = C.find(q => q.id === a.d) || C.sort((x, y) => base(S, y).cost - base(S, x).cost || x.id - y.id)[0];
      S.wild.splice(S.wild.indexOf(w), 1); u.mv = u.at = u.fresh = false; const n = spawn(S, w.type, p, w.x, w.y, -1, false); n.hp = Math.max(w.hp, Math.ceil(n.max / 2)); ev.push({ e: 'catch', u: u.id, w: w.id, n: n.id }); moved(S, n, ev);
      break;
    }
    case 'promote': if (!unitActions(S, u).includes('promote')) return ev; u.vet = true; u.max += 5; u.hp = u.max; ev.push({ e: 'promote', u: u.id }); break;
    case 'disband': if (!unitActions(S, u).includes('disband')) return ev; P.stars += Math.floor(def(S, u).cost / 2); S.units.splice(S.units.indexOf(u), 1); ev.push({ e: 'die', u: u.id, x: u.x, y: u.y }); break;
    case 'summon': {
      if (!unitActions(S, u).includes('summon')) return ev;
      const t = summonSpot(S, u); P.souls -= SUMMON_COST; u.mv = u.at = u.fresh = false;
      const g = spawn(S, 'spirit', p, t.x, t.y, -1, false); ev.push({ e: 'spawn', u: g.id }); moved(S, g, ev);
      break;
    }
    case 'split': {
      if (!unitActions(S, u).includes('split')) return ev;
      const t = summonSpot(S, u), k = u.hp / u.max, h = spawn(S, 'head', p, t.x, t.y, -1, true);
      Object.assign(h, { half: u.id, vet: u.vet, kills: u.kills, fresh: false }); if (u.risen) h.risen = true; reshape(S, h, 'head', k);
      Object.assign(u, { vet: false, kills: 0, mv: false, at: false, fresh: false }); reshape(S, u, 'husk', k); ev.push({ e: 'split', u: u.id, h: h.id }); moved(S, h, ev);
      break;
    }
    case 'join': {
      if (!unitActions(S, u).includes('join')) return ev;
      const q = otherHalf(S, u), h = u.type === 'head' ? u : q, b = h === u ? q : u, k = (h.hp / h.max + b.hp / b.max) / 2;
      S.units.splice(S.units.indexOf(h), 1); Object.assign(b, { vet: h.vet || b.vet, kills: h.kills + b.kills, sick: 0, mv: false, at: false, fresh: false }); reshape(S, b, SPLIT, k); ev.push({ e: 'join', u: b.id, h: h.id });
      break;
    }
    case 'shift': {
      if (!unitActions(S, u).includes('shift')) return ev;
      reshape(S, u, TWIN[u.type], u.hp / u.max); u.hp = Math.min(u.max, u.hp + 1); u.shift = true; ev.push({ e: 'shift', u: u.id }); moved(S, u, ev);
      break;
    }
    case 'power': {
      if (!unitActions(S, u).includes('power')) return ev; let L = powerOn(S, u); if (POWERS[powerId(u.type, P.tribe)].pick || u.type === 'catapult' && P.tribe === 'phran') L = [L.find(e => e.id === a.d) || L[0]]; const hurt = (e, n) => { e.hp -= n; ev.push({ e: 'hurt', u: e.id, dmg: n }); if (e.hp <= 0) { u.kills++; kill(S, e, p, ev); return true; } };
      const id = powerId(u.type, P.tribe), W = POWERS[id]; ev.push({ e: 'power', u: u.id, id, on: L.map(e => [e.x, e.y]), d: L[0].id }); u.cool = W.cool || 4; u.fresh = false; if (!W.free) u.at = u.mv = false;
      if (P.tribe === 'phran') { beastPower(S, u, L[0], L, ev, hurt); break; }
      if (P.tribe === 'yantra') {
        if (W.duel) { fight(S, u, L[0], ev); break; }
        if (!W.zone) { (S.seals ||= []).push({ x: L[0].x, y: L[0].y, p }); ev.push({ e: 'seal', x: L[0].x, y: L[0].y, on: true }); break; }
        const z = { u: u.id, p, x: u.x, y: u.y, r: W.zone, kind: 'bell', t: ZONE_TURNS, hp: u.hp }; S.zones ||= [];
        for (const q of S.zones.filter(q => q.p !== p && cheb(q, z) <= q.r + z.r)) { const o = S.units.find(w => w.id === q.u); if (o && o.hp > u.hp) z.t = 0; else q.t = 0; }      // two domains meet: the healthier master keeps hers
        S.zones.push(z); ev.push({ e: 'zone', on: true, x: z.x, y: z.y, r: z.r, kind: z.kind, u: u.id, who: L.map(e => e.id) }); if (!z.t) { ev.push({ e: 'text', x: z.x, y: z.y, text: 'อนาเขตแพ้!' }); break; }
        toll(S, z, ev);
        break;
      }
      for (const e of L) {
        if (u.type === 'bwarrior') u.mv = true;
        if (u.type === 'barcher') { const n = Math.min(4, e.max - e.hp); e.hp += n; e.sick = 0; ev.push({ e: 'heal', u: e.id, n }); }
        if (u.type === 'brider') { e.mv = true; ev.push({ e: 'ready', u: e.id }); }
        if (u.type === 'bdefender') { e.guard = true; ev.push({ e: 'guard', u: e.id }); }
        if (u.type === 'bswordsman' && !hurt(e, 6)) { e.haunt = true; ev.push({ e: 'haunt', u: u.id, d: e.id }); }
        if (u.type === 'bcatapult' && !hurt(e, 1)) infect(S, p, e, ev, true);
        if (u.type === 'bknight') { e.haunt = true; ev.push({ e: 'haunt', u: u.id, d: e.id }); }
        if (u.type === 'bgiant') hurt(e, 4);
      }
      break;
    }
    case 'haunt': {
      const d = S.units.find(q => q.id === a.d);
      if (!unitActions(S, u).includes('haunt') || !hauntTargets(S, u).includes(d)) return ev;
      P.souls -= HAUNT_COST; d.haunt = true; u.at = false; u.mv = false; u.fresh = false; ev.push({ e: 'haunt', u: u.id, d: d.id });
      break;
    }
    case 'ship': {
      const o = shipOptions(S, u).find(q => q.id === a.id); if (!o || !o.ok) return ev;
      P.stars -= o.cost; u.boat = a.id; u.mv = u.at = u.fresh = false; ev.push({ e: 'ship', u: u.id, id: a.id }); moved(S, u, ev);
      break;
    }
    case 'train': {
      const c = cityOf(S, a.city); if (!c || c.p !== p) return ev;
      const o = trainables(S, c).find(q => q.type === a.type); if (!o || !o.ok) return ev;
      P.stars -= o.cost; const n = spawn(S, a.type, p, c.x, c.y, c.id, false); ev.push({ e: 'spawn', u: n.id });
      break;
    }
    case 'tile': {
      const o = tileActions(S, p, a.x, a.y).find(q => q.id === a.id); if (!o || !o.ok) return ev;
      const t = at(S, a.x, a.y), A = ACTIONS[a.id], c = t.owner >= 0 ? cityOf(S, t.owner) : null;
      P.stars -= o.cost;
      if (a.id === 'road') t.road = true;
      else if (a.id === 'clear') { t.t = 'field'; t.res = null; P.stars++; }
      else if (a.id === 'burn') { t.t = 'field'; t.res = 'crop'; }
      else if (a.id === 'grow') t.t = 'forest';
      else if (A.build) { t.b = A.build; t.built = S.turn; if (A.res) t.res = null; else if (t.res !== 'metal') t.res = null; }
      else t.res = null;
      ev.push({ e: 'build', x: a.x, y: a.y, id: a.id, pop: o.pop });
      if (o.pop) addPop(S, c, o.pop, ev);
      // new huts, farms and mines feed the mills already standing next to them
      for (const q of around(S, a.x, a.y)) { const L = LEVELLED[q.b]; if (L && A.build === L[0] && mine(S, p, q)) addPop(S, cityOf(S, q.owner), L[1], ev); }
      if (a.id === 'road') connect(S, p, ev);
      break;
    }
    case 'tech': {
      if (!techOpen(S, p, a.id)) return ev; const c = techCost(S, p, a.id); if (P.stars < c) return ev;
      P.stars -= c; P.techs.push(a.id); ev.push({ e: 'tech', p, id: a.id });
      break;
    }
    case 'reward': {
      const q = P.pending[0]; if (!q || !rewardsFor(q.level, P.tribe).some(r => r[0] === a.id)) return ev;
      P.pending.shift(); const c = cityOf(S, q.city);
      if (a.id === 'workshop') c.workshop = true;
      if (a.id === 'explorer') explore(S, p, c.x, c.y, ev);
      if (a.id === 'wall') c.wall = true;
      if (a.id === 'stars') P.stars += 5;
      if (a.id === 'growth') addPop(S, c, 3, ev);
      if (a.id === 'border') { c.border = 2; claim(S, c); const tiles = reveal(S, p, c.x, c.y, 3); if (tiles.length) ev.push({ e: 'reveal', p, tiles }); }
      if (a.id === 'park') c.parks++;
      if (a.id === 'giant' || a.id === 'giant2') giantAt(S, c, ev, a.id);
      ev.push({ e: 'reward', city: c.id, id: a.id });
      break;
    }
    case 'end': {
      if (P.pending.length) return ev;
      // idle wounded units rest
      for (const q of unitsOf(S, p)) if (q.fresh && q.hp < q.max) {
        const n = Math.min(q.max - q.hp, healing(S, q)); q.hp += n; q.sick = 0; ev.push({ e: 'heal', u: q.id, n });
      }
      do {
        S.cur++;
        if (S.cur >= S.players.length) {
          if (S.mode === 'score' && S.turn >= S.limit) {
            S.cur = p;
            finish(S, S.players.filter(q => q.alive).map(q => q.id).sort((x, y) => score(S, y) - score(S, x))[0], ev);
            return ev;
          }
          S.cur = 0; S.turn++; prowl(S, ev);
        }
      } while (!S.players[S.cur].alive);
      startTurn(S, ev);
      break;
    }
  }
  return ev;
}

function startTurn(S, ev, first = false) {
  const p = S.cur, P = S.players[p];
  if (S.turn > 1) P.stars += income(S, p);
  ev.push({ e: 'turn', p });
  for (const u of unitsOf(S, p)) {
    const free = !u.haunt; u.haunt = false; delete u.shift; delete u.guard; if (u.cool && !--u.cool) delete u.cool; u.mv = u.at = u.fresh = free; if (u.fake) u.at = u.fresh = false; if (GROW[u.type] && (u.age = (u.age || 0) + 1) >= GROW_TURNS) grown(S, u, ev);
    if (u.life !== undefined && --u.life < 0) { S.units.splice(S.units.indexOf(u), 1); ev.push({ e: 'die', u: u.id, x: u.x, y: u.y, fade: true }); }
    else if (u.type === 'head' && !otherHalf(S, u)) { u.hp -= 2; if (u.hp > 0) ev.push({ e: 'rot', u: u.id, n: 2 }); else kill(S, u, -1, ev); }
    else if (u.sick && u.hp > 1) { u.hp--; ev.push({ e: 'rot', u: u.id }); }
  }
  if (S.rocks?.length) { for (const r of S.rocks) if (r.p === p) r.t--; S.rocks = S.rocks.filter(r => r.t > 0); }
  for (const B of [...(S.belly || [])]) if (B.p === p) { B.t--; digest(S, B, S.units.find(q => q.id === B.u), ev); if (B.t <= 0) spit(S, B, ev); }
  for (const z of S.zones || []) if (z.p === p) z.t--; settleZones(S, ev); for (const z of [...(S.zones || [])]) if (z.p === p && z.kind === 'bell') toll(S, z, ev);
  burnTick(S, p, ev); rise(S, p, ev);
  for (const g of unitsOf(S, p)) if (def(S, g).skills.has('aura')) for (const d of S.units.filter(q => q.p !== p && cheb(q, g) <= 1)) {
    d.hp -= 2; ev.push({ e: 'hurt', u: d.id, dmg: 2 }); if (d.hp <= 0) kill(S, d, p, ev);
  }
  if (first) return;
}
