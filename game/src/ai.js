// Bot: returns one action at a time so the view can animate between them.
import { TECHS, TECH_IDS, rewardsFor, powerId, isGiant, HAUNT_COST, SUMMON_COST, TWIN, unitDef, DIFF, isBeast, LEGEND } from './rules.js';
import { at, around, cheb, cityAt, unitAt, citiesOf, unitsOf, def, defBonus, fireAt, explored, has, isWater, moves, targets, preview, tileActions, trainables, unitActions, shipOptions, boatOf, base, powerOn, sealAt, zoneOf, ray, biteOf, pack, packMax, catchable,
  hauntTargets, techCost, techOpen, tileOwner, supported, capacity, income, rand, score } from './engine.js';

const foes = (S, p) => S.units.filter(u => u.p !== p && explored(S, p, u.x, u.y));

/** steps from every tile to the nearest goal, for this player's movement rules */
function field(S, p, goals) {
  const n = S.size, d = new Float32Array(n * n).fill(999), q = [];
  for (const g of goals) { const k = g.y * n + g.x; if ((g.w || 0) < d[k]) { d[k] = g.w || 0; q.push(k); } }
  const climb = has(S, p, 'climbing') || S.players[p].tribe === 'takhon', deep = has(S, p, 'rafting'), dock = has(S, p, 'fishing');
  for (let guard = 0; q.length && guard < 6000; guard++) {
    const k = q.shift(), c = S.tiles[k];
    for (const t of around(S, c.x, c.y)) {
      if (t.t === 'mountain' && !climb || t.t === 'ocean' && !deep) continue;
      if (isWater(c) && !isWater(t) && !(dock && c.b === 'port' && tileOwner(S, c) === p)) continue;     // from land, the sea starts at a port
      const i = t.y * n + t.x, nd = d[k] + (t.t === 'forest' || t.t === 'mountain' ? 1.4 : isWater(t) ? 1.6 : 1);
      if (nd < d[i] - .01) { d[i] = nd; q.push(i); }
    }
  }
  return d;
}

function threat(S, p, x, y, enemies) {
  let s = 0;
  for (const e of enemies) { const E = def(S, e); if (cheb(e, { x, y }) <= E.range + (E.skills.has('dash') ? E.mv : 0)) s += E.atk * e.hp / e.max; }
  return s;
}

function unitStep(S, u, ctx) {
  const p = u.p, n = S.size, D = def(S, u), acts = unitActions(S, u), P = S.players[p];
  if (acts.includes('promote') && (u.hp < u.max - 2 || !ctx.enemies.length)) return { k: 'promote', u: u.id };
  if (acts.includes('capture')) return { k: 'capture', u: u.id };
  if (acts.includes('catch')) return { k: 'catch', u: u.id, d: catchable(S, u).sort((a, b) => base(S, b).cost - base(S, a).cost || a.id - b.id)[0].id };
  if (acts.includes('ruin')) return { k: 'ruin', u: u.id };
  if (acts.includes('shift')) {      // attack and travel in the body that is better at it, wait for the enemy in the sturdier one
    const O = unitDef(TWIN[u.type], P.tribe), near = ctx.enemies.map(e => cheb(e, u)), min = Math.min(99, ...near), reach = q => q.range + (q.skills.has('dash') && u.mv ? q.mv : 0), worth = q => (min <= reach(q) ? q.atk * 1.4 + (q.range > 1 ? 1 : 0) + q.def * .35 : q.mv * (min > 6 ? 1.3 : .9) + q.def * .2);
    if (u.at || u.mv) { if (worth(O) > worth(D) + .35) return { k: 'shift', u: u.id }; } else if (min <= 4 && O.def > D.def) return { k: 'shift', u: u.id };
  }
  const home = cityAt(S, u.x, u.y), guard = home && home.p === p && ctx.enemies.some(e => cheb(e, u) <= 2);

  // best attack, from here or after a move
  const mv = u.mv ? moves(S, u) : new Map();
  const ships = shipOptions(S, u).filter(q => q.ok);
  if (ships.length) {                                          // in home waters: turn the raft into a warship when there is something to fight
    const near = ctx.enemies.filter(e => cheb(e, u) <= 7), sea = near.map(e => boatOf(S, e)).filter(Boolean), want = sea.includes('scout') ? ['rammer', 'scout'] : sea.includes('bomber') ? ['scout', 'rammer'] : sea.length ? ['bomber', 'rammer', 'scout'] : near.length ? ['bomber', 'rammer', 'scout'] : ['scout', 'rammer'];
    const id = want.find(k => ships.some(q => q.id === k && P.stars >= q.cost + (near.length ? 0 : 6))); if (id && (near.length || S.turn > 10)) return { k: 'ship', u: u.id, id };
  }
  if (P.tribe === 'phran' && u.type === 'warrior' && u.at && mv.size && ctx.room) for (const w of (S.wild || []).filter(q => q.hp * 2 <= q.max && explored(S, p, q.x, q.y))) for (const k of mv.keys()) if (cheb({ x: k % n, y: Math.floor(k / n) }, w) <= 1) return { k: 'move', u: u.id, x: k % n, y: Math.floor(k / n) };      // step up and throw the noose
  const held = zoneOf(S, u) && ctx.enemies.some(e => cheb(e, u) <= 3);      // a master stays put while the domain is useful
  let best = null, bs = .6;
  const tryFrom = (x, y, stay) => {
    for (const e of targets(S, u, x, y)) {
      const r = preview(S, u, e, x, y), E = def(S, e);
      let v = r.dmg / e.max * (E.cost + 2) + (r.kill ? 3 + E.cost : 0) - (r.dies ? D.cost + 6 : r.back / u.max * (D.cost + 1));
      if (e.p < 0) {                              // wild: the hunters wear it down and never kill it, the others take the stars
        if (r.dies) continue; const left = e.hp - r.dmg, half = e.max / 2; if (P.tribe === 'phran' && ctx.room) { if (left <= 0 || e.hp <= half) continue; v = (left <= half ? 4.2 : 2.2) + (e.type === LEGEND ? 1 : 0) - r.back / u.max * (D.cost + 1) * 1.1; } else v = v * .5 - (r.kill ? 0 : 1.2); if (guard && !stay) v -= 4; if (v > bs) { bs = v; best = stay ? { k: 'attack', u: u.id, d: e.id } : { k: 'move', u: u.id, x, y }; } continue;
      }
      if (P.tribe === 'phidip') { if (r.dies && !u.risen && u.type !== 'spirit') v += (D.cost + 6) * .5; if (!r.kill && !e.sick) v += .8; if (r.kill && e.sick) v += 1.5; }
      if (D.skills.has('splash')) v += S.units.filter(q => q.p !== p && q !== e && cheb(q, e) <= 1).length * 1.6;
      const c = cityAt(S, e.x, e.y); if (c) v += c.p === p ? 5 : 2.5;
      if (!r.kill || D.range > 1) v -= threat(S, p, x, y, ctx.enemies) * (D.def < 2 ? .22 : .1);
      if (guard && !stay) v -= 4;
      if (v > bs) { bs = v; best = stay ? { k: 'attack', u: u.id, d: e.id } : { k: 'move', u: u.id, x, y }; }
    }
  };
  if (u.at) {
    tryFrom(u.x, u.y, true);
    if (!held && D.skills.has('dash') && ctx.enemies.some(e => cheb(e, u) <= D.mv * 2 + D.range)) for (const k of mv.keys()) tryFrom(k % n, Math.floor(k / n), false);
  }
  if (acts.includes('power') && powerId(u.type, P.tribe) === 'ygiant') {      // take the dearest enemy she can finish
    const val = e => (base(S, e).cost + 3) * Math.min(1, 15 / e.hp) + (e.hp <= 12 ? 2 : 0), e = powerOn(S, u).sort((a, b) => val(b) - val(a) || a.id - b.id)[0]; if (u.hp > 10 && val(e) > Math.max(4.5, bs)) return { k: 'power', u: u.id, d: e.id };
  } else if (acts.includes('power') && P.tribe === 'phran') {
    const val = (e, d) => (base(S, e).cost + 2.5) * Math.min(1, d / e.hp) + (e.hp <= d ? 2 : 0), foe = e => e && e.p !== p, on = L => L.map(t => unitAt(S, t.x, t.y)).filter(foe), W = { gcrag: e => on(ray(S, u, e)).reduce((a, q) => a + val(q, 5), 0), gforge: e => on(ray(S, u, e)).reduce((a, q) => a + val(q, 6), 0), gwhale: e => val(e, 5) + (ctx.enemies.some(q => q !== e && cheb(q, e) <= 3) ? 2.5 : 0), giant: e => val(e, 6) + (ctx.enemies.some(q => q !== e && cheb(q, u) <= 3) ? 3.5 : 0), eclipse: e => on(biteOf(S, u, e)).reduce((a, q) => a + val(q, 12) + .8, 0) }[u.type], L = powerOn(S, u);
    if (W) { const e = L.map(q => [W(q), q]).sort((a, b) => b[0] - a[0] || a[1].id - b[1].id)[0]; if (e[0] > Math.max(u.type === LEGEND ? 5.5 : 2.6, bs)) return { k: 'power', u: u.id, d: e[1].id }; }
    else if (u.type === 'gcat' ? ctx.enemies.some(e => cheb(e, u) <= 3) : u.type === 'catapult' ? ctx.enemies.some(e => cheb(e, L[0]) <= 4) : L.reduce((a, e) => a + (e.p === p ? Math.min(4, e.max - e.hp) * .45 : 1.5 + base(S, e).cost * .2), 0) > Math.max(2.2, bs)) return { k: 'power', u: u.id };
  } else if (acts.includes('power')) {
    const L = powerOn(S, u), worth = { bwarrior: () => 0, barcher: e => Math.min(4, e.max - e.hp) * .55 + (e.sick ? .8 : 0), brider: e => (ctx.enemies.some(q => cheb(q, e) <= 4) ? 1.6 : .7), bdefender: e => (ctx.enemies.some(q => cheb(q, e) <= 2) ? 1.5 : .4), bswordsman: e => (e.hp <= 6 ? 4 + def(S, e).cost : 3.4 + def(S, e).cost * .5), bcatapult: e => (e.hp <= 1 ? 3 : e.sick ? .4 : 1.9), bknight: e => 1.5 + def(S, e).cost * .22, bgiant: e => (e.hp <= 4 ? 3 + def(S, e).cost : 2.6),
      yarcher: () => (ctx.enemies.some(e => cheb(e, u) <= 3) ? 1.9 : 1), ygiant2: e => (cheb(e, u) <= 1 ? 4 : 2) * .7 + (e.hp <= 2 ? 3 : 0) }[powerId(u.type, P.tribe)];
    if (L.reduce((a, e) => a + worth(e), 0) > Math.max(P.tribe === 'yantra' && isGiant(u.type) ? 2.6 : 1.8, bs)) return { k: 'power', u: u.id };
  }
  if (P.tribe === 'takhon' && u.at) {
    if (acts.includes('haunt')) {
      const e = hauntTargets(S, u).sort((a, b) => def(S, b).cost * b.hp - def(S, a).cost * a.hp)[0];
      if (def(S, e).cost >= 5 && e.hp > 7 || P.souls >= HAUNT_COST + SUMMON_COST + 2) return { k: 'haunt', u: u.id, d: e.id };
    }
    if (!best && acts.includes('summon') && (ctx.enemies.some(e => cheb(e, u) <= 4) || P.souls >= 6)) return { k: 'summon', u: u.id };
  }
  if (acts.includes('split') && u.hp > u.max * .4 && ctx.enemies.some(e => { const q = cheb(e, u); return q <= 5 && (q > 1 || !best || best.k === 'attack'); })) return { k: 'split', u: u.id };
  if (acts.includes('join') && !best && (u.hp < u.max * .5 || !ctx.enemies.some(e => cheb(e, u) <= 6))) return { k: 'join', u: u.id };
  if (best && !(S.players.some(q => q.human) && !P.human && DIFF[S.diff].slip && rand(S) < DIFF[S.diff].slip)) return best; if (best) return null;
  if (guard) return acts.includes('heal') ? { k: 'heal', u: u.id } : null;
  if (acts.includes('heal') && u.hp < u.max * .5) return { k: 'heal', u: u.id };
  if (!mv.size || held) return null;

  // walk downhill on the goal field
  const f = base(S, u).skills.has('nocap') ? ctx.war : ctx.goals, here = f[u.y * n + u.x];
  let to = null, tv = here + (home && home.p !== p ? -50 : 0) - .2;
  for (const k of mv.keys()) {
    const x = k % n, y = Math.floor(k / n), t = S.tiles[k];
    let v = f[k] + (rand(S) * .3);
    const th = threat(S, p, x, y, ctx.enemies);
    v += th * (D.def >= 3 ? .06 : .2) * (u.hp < u.max * .5 ? 2 : 1);
    if (t.t === 'forest' && (has(S, p, 'archery') || P.tribe === 'jamlaeng')) v -= .2;
    if (ctx.taken.has(k)) v += 1.5;
    const seal = sealAt(S, x, y); if (seal && seal.p !== p) v += u.hp <= 4 ? 6 : 1.6; for (const z of S.zones || []) if (z.p !== p && z.kind === 'bell' && cheb(z, { x, y }) <= z.r) v += u.hp <= 4 ? 5 : 1.2; const fire = fireAt(S, x, y); if (fire && fire.p !== p) v += u.hp <= 2 ? 6 : 1.3;
    if (v < tv) { tv = v; to = k; }
  }
  if (to === null) return null;
  ctx.taken.add(to);
  return { k: 'move', u: u.id, x: to % n, y: Math.floor(to / n) };
}

function goals(S, p) {
  const g = [], w = [], taken = unitsOf(S, p);
  const strong = S.turn > 6;
  for (const t of S.tiles) {
    if (!explored(S, p, t.x, t.y)) {
      if ([...around(S, t.x, t.y)].some(q => explored(S, p, q.x, q.y))) g.push({ x: t.x, y: t.y, w: 5 + (S.turn > 12 ? 4 : 0) });
      continue;
    }
    const me = taken.find(u => u.x === t.x && u.y === t.y);
    if (t.village && !me) g.push({ x: t.x, y: t.y, w: 0 });
    if (t.ruin && !me) g.push({ x: t.x, y: t.y, w: 2 });
  }
  for (const c of S.cities) {
    if (!explored(S, p, c.x, c.y)) continue;
    if (c.p !== p) { const q = { x: c.x, y: c.y, w: strong ? 1.5 : 4 }; g.push(q); w.push(q); }
    else if (S.units.some(e => e.p !== p && cheb(e, c) <= 2) && !unitAt(S, c.x, c.y)) g.push({ x: c.x, y: c.y, w: -1 });
  }
  if (S.players[p].tribe === 'phran' && pack(S, p) < packMax(S, p)) for (const q of S.wild || []) if (explored(S, p, q.x, q.y) && (q.type !== LEGEND || S.turn > 9)) g.push({ x: q.x, y: q.y, w: 3.4 });      // the hunt, after the nearest villages
  for (const q of S.graves || []) if (q.p !== p && explored(S, p, q.x, q.y) && !unitAt(S, q.x, q.y)) g.push({ x: q.x, y: q.y, w: 1.5 });   // stand on it and nothing climbs out
  for (const e of foes(S, p)) { w.push({ x: e.x, y: e.y, w: 0 }); if (tileOwner(S, at(S, e.x, e.y)) === p) g.push({ x: e.x, y: e.y, w: 1 }); }
  return [g, w.length ? w : g];
}

function economy(S, p, ctx) {
  const P = S.players[p], cs = citiesOf(S, p), units = unitsOf(S, p), inc = income(S, p);
  const train = (c, hurry) => {
    const o = trainables(S, c).filter(q => q.ok); if (!o.length) return null;
    const val = { warrior: 2.2, archer: 2.7, rider: units.length < 5 ? 3 : 2.6, defender: hurry ? 4 : 1.6, swordsman: 5, catapult: 4.4, knight: 5.6 };
    if (P.tribe === 'phran') { val.warrior = pack(S, p) < packMax(S, p) ? 3.1 : 2.2; val.catapult = units.some(u => isBeast(u.type) && u.type[0] !== 'k') ? 3.2 : 1.5; }
    const cnt = t => units.filter(u => u.type === t || u.type === 'b' + t).length;
    o.sort((a, b) => (val[b.type] - cnt(b.type) * .45) - (val[a.type] - cnt(a.type) * .45));
    return { k: 'train', city: c.id, type: o[0].type };
  };
  // 1. empty city about to fall
  for (const c of cs) if (!unitAt(S, c.x, c.y) && ctx.enemies.some(e => cheb(e, c) <= 3)) { const t = train(c, true); if (t) return t; }
  // 2. early expansion needs boots on the ground
  const villages = S.tiles.filter(t => t.village && explored(S, p, t.x, t.y)).length;
  if (units.length < Math.min(cs.length + 1 + villages, 5) && S.turn < 12) for (const c of cs) { const t = train(c); if (t) return t; }

  // 3. growth, best population per star, with a push for finishing a level
  let best = null, bv = 0;
  for (const t of S.tiles) {
    if (tileOwner(S, t) !== p) continue;
    const c = S.cities.find(q => q.id === t.owner);
    for (const a of tileActions(S, p, t.x, t.y)) {
      let v = 0;
      if (a.id === 'market') v = a.stars / 5 * 2.2;
      else if (a.id === 'clear') v = 0;
      else if (a.id === 'port') v = S.tiles.some(q => q.owner === t.owner && q.b === 'port') ? 0 : .12 + (ctx.stuck ? 1 : 0) + (ctx.sea ? .16 : 0) + (c.pop + 1 >= c.level + 1 ? .15 : 0);
      else if (a.id === 'burn') {   // pays off only together with the farm that follows it
        const near = [...around(S, t.x, t.y)]; if (t.res || P.stars < 10 || near.some(q => q.b === 'sawmill' && tileOwner(S, q) === p)) v = 0;
        else { const pop = 2 + near.filter(q => q.b === 'windmill' && tileOwner(S, q) === p).length; v = pop / 10 + (c.pop + pop >= c.level + 1 ? .12 : 0); }
      }
      else if (a.id === 'road' || a.id === 'grow') v = 0;
      else if (a.id.endsWith('temple')) v = P.stars > 32 ? .12 : 0;
      else { v = a.pop / a.cost; if (c.pop + a.pop >= c.level + 1) v += .25; v += .1 / c.level; if (S.mode === 'score') v *= 1.2; }
      if (v > bv && (a.ok || a.cost <= P.stars + inc)) { bv = v; best = { a, t }; }
    }
  }
  // 4. technology
  let tech = null, tv = 0;
  const own = S.tiles.filter(t => tileOwner(S, t) === p), cnt = f => own.filter(f).length;
  for (const id of TECH_IDS) {
    if (!techOpen(S, p, id)) continue;
    const T = TECHS[id], cost = techCost(S, p, id);
    const base = {
      organization: 1.5 + cnt(t => t.res === 'fruit') * 1.1, farming: .5 + cnt(t => t.res === 'crop') * 1.5, construction: cnt(t => t.b === 'farm') * 1.2,
      hunting: 1.2 + cnt(t => t.res === 'animal') * 1.1, forestry: .8 + cnt(t => t.t === 'forest' && !t.b) * .55, mathematics: 2.5 + cnt(t => t.b === 'lumber') * .9,
      climbing: 1 + cnt(t => t.t === 'mountain') * .5, mining: cnt(t => t.res === 'metal') * 1.7, smithery: 4 + cnt(t => t.b === 'mine') * 1.6,
      fishing: cnt(t => t.res === 'fish') * 1.05 + (ctx.stuck ? 8 : ctx.sea ? 1 : 0), rafting: ctx.stuck ? 5 : .5 + cnt(t => t.b === 'port') * (ctx.sea ? 1.3 : .5), ramming: .3 + cnt(t => t.b === 'port') * (ctx.sea ? 1.4 : .5), navigation: .5 + (ctx.sea ? cnt(t => t.b === 'port') * 1.4 : 0), riding: 2.6, roads: .7 + cs.length * .3, faith: 1, chivalry: 4.5,
      trade: cnt(t => ['sawmill', 'windmill', 'forge'].includes(t.b)) * 2.5, archery: 3, strategy: 1.6, medicine: 1.3, meditation: 1, philosophy: 2.4 + cs.length * .3, spiritualism: .5,
    }[id];
    const v = base / cost;
    if (v > tv) { tv = v; tech = { id, cost }; }
  }
  const army = units.length < cs.reduce((a, c) => a + c.level * .55 + .8, 0) + S.turn * .06;
  if (tech && tech.cost <= P.stars && tv > .28 && (tv > bv || !best) && !(army && ctx.enemies.length && P.techs.length > 5)) return { k: 'tech', id: tech.id };
  if (best && best.a.ok && bv > .1) return { k: 'tile', x: best.t.x, y: best.t.y, id: best.a.id };
  if (army || P.stars > 14) {
    for (const c of [...cs].sort((a, b) => Math.min(...ctx.enemies.map(e => cheb(e, a)), 99) - Math.min(...ctx.enemies.map(e => cheb(e, b)), 99))) {
      if (supported(S, c) < capacity(c)) { const t = train(c); if (t) return t; }
    }
  }
  if (tech && tech.cost <= P.stars && P.stars > 9) return { k: 'tech', id: tech.id };
  return null;
}

/** Mutates ctx between calls; create a fresh {} each turn. */
export function aiStep(S, ctx) {
  const p = S.cur, P = S.players[p];
  if (P.pending.length) {
    const lv = Math.min(5, P.pending[0].level), c = S.cities.find(q => q.id === P.pending[0].city);
    const danger = foes(S, p).some(e => cheb(e, c) <= 4);
    const id = lv === 2 ? 'workshop' : lv === 3 ? (danger ? 'wall' : 'stars') : lv === 4 ? 'growth' : (S.mode === 'score' && S.turn > 22 ? 'park' : 'giant');
    const R = rewardsFor(P.pending[0].level, P.tribe), two = id === 'giant' && P.tribe === 'yantra' && unitsOf(S, p).filter(u => u.type === 'giant').length > unitsOf(S, p).filter(u => u.type === 'giant2').length ? 'giant2' : id;
    return { k: 'reward', id: R.some(r => r[0] === two) ? two : R[0][0] };
  }
  ctx.n = (ctx.n || 0) + 1; if (ctx.n > 160) return { k: 'end' };
  ctx.done ||= new Set(); ctx.taken ||= new Set();
  ctx.enemies = foes(S, p); ctx.room = P.tribe === 'phran' && pack(S, p) < packMax(S, p);
  if (!ctx.goals || ctx.dirty) {
    const [g, w] = goals(S, p);
    ctx.goals = field(S, p, g); ctx.war = field(S, p, w); ctx.dirty = false;
    ctx.sea = ctx.enemies.some(e => boatOf(S, e));
    ctx.stuck = S.turn > 5 && unitsOf(S, p).length > 1 && unitsOf(S, p).every(u => ctx.goals[u.y * S.size + u.x] > 900);
  }
  const order = unitsOf(S, p); if (P.tribe === 'phran') order.sort((a, b) => (a.type === 'catapult') - (b.type === 'catapult'));      // pipers play last
  for (const u of order) {
    if (ctx.done.has(u.id) || !(u.mv || u.at) && !(P.tribe === 'jamlaeng' && !u.shift)) continue;
    const a = unitStep(S, u, ctx);
    if (a) { if (a.k === 'capture' || a.k === 'ruin') ctx.dirty = true; return a; }
    ctx.done.add(u.id);
  }
  return economy(S, p, ctx) || { k: 'end' };
}
