// Bots play each other headlessly while invariants are checked after every action.
// node test/sim.js [games] [seedBase]
import assert from 'node:assert/strict';
import { newGame, apply, at, def, boatOf, shipOptions, tileActions, targets, isWater, explored, supported, capacity, preview, score, moves, unitsOf, citiesOf, cheb } from '../src/engine.js';
import { aiStep } from '../src/ai.js';
import { TRIBE_IDS } from '../src/rules.js';

// --- fixed rule checks
{
  const S = newGame({ size: 11, tribes: ['kacha', 'hemman'], seed: 7 });
  const [a, b] = S.units; b.x = a.x + 1; b.y = a.y; S.cities = S.cities.filter(c => c.p === 0); S.tiles.forEach(t => { t.owner = -1; t.t = 'field'; });
  S.players.forEach(p => p.seen.fill(1));
  assert.deepEqual(preview(S, a, b), { dmg: 5, back: 4, kill: false, dies: false });           // warrior v warrior, known value; striking back is 80% of the original's 5
  b.haunt = true; assert.ok(preview(S, a, b).dmg > 5); b.haunt = false;
  b.hp = 3; assert.equal(preview(S, a, b).kill, true); assert.equal(preview(S, a, b).back, 0);
  assert.equal([...moves(S, a).keys()].some(k => k === b.y * S.size + b.x), false);              // cannot walk into an enemy
  const S2 = JSON.parse(JSON.stringify(S)); apply(S2, { k: 'attack', u: a.id, d: b.id });
  assert.equal(S2.units.length, 1); assert.equal(S2.units[0].x, b.x);                            // melee kill advances
}

// --- clearing gives a star and bare ground; burning costs 5 and leaves a crop that can be farmed
{
  const mk = () => { const S = newGame({ size: 11, tribes: ['kacha', 'hemman'], seed: 7 }), c = S.cities.find(q => q.p === 0), t = at(S, c.x + 1, c.y); Object.assign(t, { t: 'forest', res: null, b: null, owner: c.id }); S.players[0].seen.fill(1); S.players[0].techs = ['organization', 'farming', 'hunting', 'forestry']; S.players[0].stars = 20; return [S, t, S.players[0]]; };
  const go = (S, t, id) => apply(S, { k: 'tile', x: t.x, y: t.y, id }).length;
  { const [S, t, P] = mk(); assert.equal(go(S, t, 'burn'), 0); assert.ok(go(S, t, 'clear')); assert.equal(P.stars, 21); assert.equal(go(S, t, 'farm'), 0); }
  { const [S, t, P] = mk(); P.techs.push('construction'); assert.ok(go(S, t, 'burn')); assert.equal(P.stars, 15); assert.equal(t.t, 'field'); assert.equal(t.res, 'crop'); assert.ok(go(S, t, 'farm')); assert.equal(t.b, 'farm'); assert.equal(go(S, t, 'burn'), 0); }
  { const [S, t, P] = mk(); P.techs.push('construction'); t.b = 'lumber'; assert.equal(go(S, t, 'burn'), 0); t.b = null; P.stars = 4; assert.equal(go(S, t, 'burn'), 0); }
}

// --- the villagers of Bang Rachan and the shapeshifters
{
  const { spirit, powerOn, unitActions: UA, defBonus: DB, preview: PV, apply: AP, newGame: NG, cheb: CH, moves: MV } = await import('../src/engine.js'), { TWIN, POWERS, unitDef: UD } = await import('../src/rules.js');
  const mk = (tribe, a = {}, b = {}) => { const S = NG({ size: 11, tribes: [tribe, 'hemman'], seed: 7 }); S.tiles.forEach(t => { t.t = 'field'; t.res = null; t.village = t.ruin = false; }); S.players.forEach(p => p.seen.fill(1)); S.units.length = 0; const f = S.tiles.find(t => t.x > 2 && t.x < 8 && t.y > 2 && t.y < 8 && S.cities.every(c => CH(c, t) > 2)); const put = (p, type, dx, dy, o = {}) => { const d = UD(type, S.players[p].tribe), u = { id: S.nextId++, type, p, x: f.x + dx, y: f.y + dy, hp: d.hp, max: d.hp, kills: 0, vet: false, mv: true, at: true, fresh: true, home: -1, haunt: false, sick: 0, ...o }; S.units.push(u); return u; }; return [S, put]; };
  { const [S, put] = mk('rachan'), u = put(0, 'warrior', 0, 0), v = put(1, 'warrior', 1, 0); assert.equal(spirit(S, u), 1); const d0 = PV(S, u, v).dmg; put(0, 'warrior', 0, 1); assert.ok(Math.abs(spirit(S, u) - 1.1) < 1e-9); u.hp = 5; assert.ok(Math.abs(spirit(S, u) - 1.65) < 1e-9); u.hp = 10; assert.ok(PV(S, u, v).dmg >= d0); assert.ok(S.cities.find(c => c.p === 0).wall); assert.ok(!S.cities.find(c => c.p === 1).wall); }
  { const [S, put] = mk('rachan'), u = put(0, 'catapult', 0, 0), v = put(1, 'defender', 2, 0); AP(S, { k: 'attack', u: u.id, d: v.id }); assert.equal(u.hp, 8); u.hp = 2; u.at = true; AP(S, { k: 'attack', u: u.id, d: v.id }); assert.ok(!S.units.includes(u)); }                 // the barrel cracks
  { const [S, put] = mk('rachan'), u = put(0, 'giant', 0, 0), v = put(1, 'warrior', 2, 0); AP(S, { k: 'move', u: u.id, x: u.x + 1, y: u.y }); assert.ok(v.hp < 10); }
  for (const k in TWIN) assert.equal(UD(k, 'jamlaeng').hp, UD(TWIN[k], 'jamlaeng').hp);
  { const [S, put] = mk('jamlaeng'), u = put(0, 'archer', 0, 0, { hp: 6 }); assert.ok(UA(S, u).includes('shift')); AP(S, { k: 'shift', u: u.id }); assert.equal(u.type, 'barcher'); assert.equal(u.hp, 7); assert.ok(u.mv && u.at); assert.ok(!UA(S, u).includes('shift')); assert.equal(AP(S, { k: 'shift', u: u.id }).length, 0); put(1, 'warrior', 4, 4); AP(S, { k: 'end' }); AP(S, { k: 'end' }); assert.ok(UA(S, u).includes('shift')); }
  { const [S, put] = mk('hemman'), u = put(0, 'archer', 0, 0); assert.ok(!UA(S, u).includes('shift')); }
  const use = (type, others) => { const [S, put] = mk('jamlaeng'), u = put(0, type, 0, 0), L = others.map(o => put(...o)); const ev = AP(S, { k: 'power', u: u.id }); return [S, u, L, ev]; };
  { const [S, u, [v], ev] = use('bswordsman', [[1, 'defender', 1, 0]]); assert.equal(v.hp, 9); assert.ok(v.haunt && !u.at && !u.mv && u.cool === 4 && ev.length); }
  { const [S, u, [v, w]] = use('bgiant', [[1, 'warrior', 2, 0], [1, 'warrior', 0, 1, { hp: 4 }]]); assert.equal(v.hp, 6); assert.ok(!S.units.includes(w)); assert.equal(u.kills, 1); }
  { const [S, u, [v, w]] = use('bcatapult', [[1, 'warrior', 2, 0], [1, 'warrior', 3, 0]]); assert.equal(v.hp, 9); assert.equal(v.sick, 1); assert.equal(w.sick, 0); }
  { const [S, u, [v]] = use('bknight', [[1, 'warrior', 1, 1]]); assert.ok(v.haunt); AP(S, { k: 'end' }); assert.ok(!v.mv); }
  { const [S, u, [v]] = use('barcher', [[0, 'warrior', 1, 0, { hp: 3, sick: 2 }]]); assert.equal(v.hp, 7); assert.equal(v.sick, 0); }
  { const [S, u, [v]] = use('brider', [[0, 'warrior', 1, 0, { mv: false }]]); assert.ok(v.mv); }
  { const [S, u, [v, e]] = use('bdefender', [[0, 'warrior', 1, 0], [1, 'warrior', 3, 0]]); assert.ok(v.guard && u.guard); assert.equal(DB(S, v), 1.5); AP(S, { k: 'end' }); assert.ok(v.guard); AP(S, { k: 'end' }); assert.ok(!v.guard); assert.equal(u.cool, 3); }
  // the Nine Seals school: domains, seals, oaths
  const Y = (type, others, o = {}) => { const [S, put] = mk('yantra'), u = put(0, type, 0, 0, o), L = others.map(q => put(...q)); return [S, u, L, put]; };
  { const [S, u, [a, b]] = Y('giant', [[1, 'warrior', 3, 0], [1, 'giant', 0, 2]]); const at = [a.x, a.y], ev = AP(S, { k: 'power', u: u.id, d: b.id }), D = ev.find(e => e.e === 'duel'); assert.equal(D.hits.map(h => h[0]).join(''), 'uudu'); assert.equal(b.hp, 40 - D.hits[0][1] - D.hits[1][1] - D.hits[3][1]); assert.equal(u.hp, 35 - D.hits[2][1]); assert.ok(b.haunt && !a.haunt && !u.at && u.cool); assert.deepEqual([a.x, a.y], at); AP(S, { k: 'end' }); assert.ok(!b.mv && a.mv); }
  { const [S, u, [a]] = Y('giant', [[1, 'warrior', 3, 0]]); AP(S, { k: 'power', u: u.id, d: a.id }); assert.ok(!S.units.includes(a)); assert.equal(u.kills, 1); }
  { const [S, u, [a, b, c]] = Y('giant2', [[1, 'swordsman', 1, 0], [1, 'swordsman', 2, 0], [1, 'defender', 0, 1]]); AP(S, { k: 'power', u: u.id }); assert.deepEqual([a.hp, b.hp, c.hp], [11, 13, 13]); AP(S, { k: 'end' }); u.hp = 10; AP(S, { k: 'end' }); assert.equal(S.zones.length, 0); }      // beaten below half: the domain breaks
  { const [S, u] = Y('giant2', [[1, 'swordsman', 2, 0]]); AP(S, { k: 'power', u: u.id }); u.mv = true; AP(S, { k: 'move', u: u.id, x: u.x, y: u.y + 1 }); assert.equal(S.zones.length, 0); }
  { const [S, u, [v]] = Y('archer', [[1, 'warrior', 3, 0]]); AP(S, { k: 'power', u: u.id }); assert.equal(S.seals.length, 1); const f = S.seals[0]; AP(S, { k: 'end' }); v.x = f.x + 1; v.y = f.y; v.mv = true; AP(S, { k: 'move', u: v.id, x: f.x, y: f.y }); assert.equal(v.hp, 6); assert.equal(S.seals.length, 0); }
  { const [S, u, [v]] = Y('warrior', [[1, 'defender', 1, 0]]); const d = PV(S, u, v).dmg; u.last = v.id; assert.ok(PV(S, u, v).dmg > d); }
  { const [S, u, [v]] = Y('swordsman', [[1, 'defender', 1, 0]]); const d = PV(S, u, v).dmg; u.mv = false; assert.ok(PV(S, u, v).dmg < d); }
  { const [S, u, [v]] = Y('catapult', [[1, 'defender', 2, 0]]); const x = v.x; AP(S, { k: 'attack', u: u.id, d: v.id }); assert.equal(v.x, x + 1); }
  { const [S, u, [v], put] = Y('warrior', [[1, 'swordsman', 1, 0]]); const d = PV(S, v, u).dmg; put(0, 'defender', 0, 1); assert.ok(PV(S, v, u).dmg < d); }
  // the beast hunters: catching, growing, and one check for every skill
  const H = (type, others, o = {}) => { const [S, put] = mk('phran'), u = put(0, type, 0, 0, o), L = others.map(q => put(...q)); S.wild = []; return [S, u, L, put]; }, pw = (S, u, d) => AP(S, { k: 'power', u: u.id, d: d?.id }), pass = S => { AP(S, { k: 'end' }); S.players.forEach(p => (p.pending = [])); };
  { const S = NG({ size: 14, tribes: ['phran', 'hemman'], seed: 3 }), c = S.cities.find(q => q.p === 0); assert.equal(S.wild.filter(w => w.type === 'eclipse').length, 1); assert.ok(S.wild.filter(w => CH(w, c) <= 4).length >= 2); assert.ok(!NG({ size: 14, tribes: ['kacha', 'hemman'], seed: 3 }).wild); }
  { const [S, u, , put] = H('warrior', []); const w = { id: S.nextId++, type: 'kcrag', p: -1, x: u.x + 1, y: u.y, hp: 10, max: 10, kills: 0 }; S.wild.push(w); assert.ok(!UA(S, u).includes('catch')); assert.ok(![...MV(S, u).keys()].includes(w.y * S.size + w.x)); const r = PV(S, u, w); AP(S, { k: 'attack', u: u.id, d: w.id }); assert.equal(w.hp, 10 - r.dmg); assert.ok(w.hp <= 5 && u.hp < 10);
    const v = put(0, 'warrior', 1, 1); assert.ok(UA(S, v).includes('catch')); AP(S, { k: 'catch', u: v.id }); const b = S.units.find(q => q.type === 'kcrag'); assert.ok(b && b.p === 0 && !S.wild.length && !v.at); for (let i = 0; i < 3; i++) { assert.equal(b.type, 'kcrag'); pass(S); pass(S); } assert.equal(b.type, 'gcrag'); assert.equal(b.max, 20); }
  { const [S, u, [v]] = H('kcat', [[1, 'warrior', 1, 0, { hp: 1 }]]); AP(S, { k: 'attack', u: u.id, d: v.id }); assert.equal(u.type, 'gcat'); }
  { const [S, put] = mk('hemman'), u = put(0, 'giant', 0, 0), w = { id: 900, type: 'kcat', p: -1, x: u.x + 1, y: u.y, hp: 3, max: 10, kills: 0 }; S.wild = [w]; const n = S.players[0].stars; assert.ok(!UA(S, u).includes('catch')); AP(S, { k: 'attack', u: u.id, d: w.id }); assert.equal(S.players[0].stars, n + 3); assert.equal(S.wild.length, 0); }
  { const [S, u, [a, b]] = H('gcrag', [[1, 'swordsman', 1, 0], [1, 'swordsman', 3, 0]]); const y = a.y; pw(S, u, a); assert.deepEqual([a.hp, b.hp], [10, 10]); assert.notEqual(a.y, y); assert.equal(S.rocks.length, 3); u.mv = true; assert.ok(![...MV(S, u).keys()].includes(u.y * S.size + u.x + 1)); for (let i = 0; i < 4; i++) pass(S); assert.equal(S.rocks.length, 0); }
  { const [S, u, [a, b]] = H('gwhale', [[1, 'swordsman', 2, 0], [1, 'swordsman', 2, 3]]); pw(S, u, a); assert.deepEqual([a.hp, b.hp], [10, 11]); assert.equal(CH(a, b), 1); }
  { const [S, u, [a]] = H('gcat', [[1, 'warrior', 3, 0]]); pw(S, u); const F = S.units.filter(q => q.fake); assert.equal(F.length, 2); assert.ok(u.at); S.cur = 1; a.x = F[0].x; a.y = F[0].y + (S.units.some(q => q !== a && q.x === F[0].x && q.y === F[0].y + 1) ? -1 : 1); if (!S.units.some(q => q !== a && q.x === a.x && q.y === a.y)) { a.at = true; AP(S, { k: 'attack', u: a.id, d: F[0].id }); assert.ok(!S.units.includes(F[0]) && a.hp === 10 && !a.at); } S.cur = 0; AP(S, { k: 'end' }); S.cur = 1; u.hp = 1; }
  { const [S, u, [a, b]] = H('gforge', [[1, 'swordsman', 0, 1], [1, 'swordsman', 0, 3]]); pw(S, u, b); assert.deepEqual([a.hp, b.hp], [10, 10]); assert.equal(S.fires.filter(f => f.lava).length, 3); pass(S); assert.equal(a.hp, 8); }
  { const [S, u, [a, b]] = H('ggrove', [[1, 'warrior', 2, 2], [0, 'warrior', 1, 0, { hp: 3 }]]); pw(S, u); assert.ok(a.haunt); assert.equal(b.hp, 7); pass(S); assert.ok(!a.mv); }
  { const [S, u, [a, b, c, d]] = H('eclipse', [[1, 'giant', 2, 0], [1, 'warrior', 3, 0], [1, 'swordsman', 1, 1], [0, 'warrior', 2, 1]]); const at0 = [a.x, a.y], n = S.units.length; pw(S, u, a); assert.equal(S.units.length, n - 3); assert.equal(S.belly[0].units.length, 3); assert.ok(S.units.includes(d)); assert.equal(a.hp, 36); d.mv = true; assert.ok(![...MV(S, d).keys()].includes(at0[1] * S.size + at0[0])); pass(S); pass(S); assert.equal(a.hp, 32); pass(S); pass(S); assert.equal(a.hp, 28); assert.ok(S.units.includes(a) && S.units.includes(c) && !S.units.includes(b) && !S.belly.length); assert.deepEqual([a.x, a.y], at0); assert.equal(c.hp, 3); }
  { const [S, u, [a, k]] = H('eclipse', [[1, 'giant', 2, 0], [1, 'giant', 0, 1]], { hp: 1 }); pw(S, u, a); assert.ok(!S.units.includes(a)); AP(S, { k: 'end' }); AP(S, { k: 'attack', u: k.id, d: u.id }); assert.ok(!S.units.includes(u) && S.units.includes(a) && !S.belly.length); }      // kill it and everyone walks free
  { const [S, u, [a, b]] = H('giant', [[1, 'swordsman', 3, 0], [1, 'swordsman', 0, 3]]); pw(S, u, a); assert.deepEqual([a.hp, b.hp], [9, 9]); assert.equal(CH(a, b), 1); }
  { const [S, u, [a]] = H('catapult', [[0, 'gcat', 1, 0, { mv: false, at: false }]]); pw(S, u); assert.ok(a.mv && a.at && !u.at); }
  { const [S, put] = mk('jamlaeng'), u = put(0, 'bwarrior', 0, 0); assert.ok(!UA(S, u).includes('power')); AP(S, { k: 'move', u: u.id, x: u.x + 1, y: u.y }); assert.ok(UA(S, u).includes('power')); AP(S, { k: 'power', u: u.id }); assert.ok(u.mv && u.at); assert.ok(!UA(S, u).includes('power')); }
}

// --- the undead: graves, infection, ghouls, drain, dragon breath, slow healing
{
  const mk = (a, b, tribes = ['phidip', 'hemman']) => { const S = newGame({ size: 11, tribes, seed: 7 }); S.tiles.forEach(t => { t.t = 'field'; t.res = null; t.village = t.ruin = false; }); S.players.forEach(p => p.seen.fill(1)); const [u, v] = S.units; const free = S.tiles.find(t => t.x > 1 && t.x < 8 && t.y > 1 && t.y < 8 && S.cities.every(c => cheb(c, t) > 2 && cheb(c, { x: t.x + 1, y: t.y }) > 2)); Object.assign(u, { x: free.x, y: free.y, ...a }); Object.assign(v, { x: free.x + 1, y: free.y, ...b }); return [S, u, v]; };
  const next = S => { apply(S, { k: 'end' }); };
  { const [S, u, v] = mk({ hp: 10 }, { hp: 10 }); apply(S, { k: 'attack', u: u.id, d: v.id }); assert.equal(v.sick, 1); const h = v.hp; next(S); assert.equal(v.hp, h - 1); apply(S, { k: 'heal', u: v.id }); assert.equal(v.sick, 0); }                      // bite, rot, cure
  { const [S, u, v] = mk({ hp: 10 }, { hp: 2, sick: 1 }); apply(S, { k: 'attack', u: u.id, d: v.id }); const g = S.units.find(q => q.type === 'spirit'); assert.ok(g && g.p === 0 && g.x === v.x); assert.notEqual(u.x, v.x); }                                         // sick victim gets up for us
  { const [S, u, v] = mk({ hp: 10 }, { hp: 2 }); apply(S, { k: 'attack', u: u.id, d: v.id }); assert.equal(S.units.length, 1); assert.equal(u.x, v.x); }                                                                                                    // healthy one does not
  { const [S, u] = mk({ hp: 1 }, {}); const v = S.units[1]; S.cur = 1; Object.assign(v, { x: u.x + 2, type: 'archer', at: true, mv: true }); apply(S, { k: 'attack', u: v.id, d: u.id }); assert.equal(S.graves.length, 1); next(S); const r = S.units.find(q => q.p === 0); assert.ok(r.risen && r.hp === 5 && !r.mv); assert.equal(S.graves.length, 0);
    S.cur = 1; r.hp = 1; v.at = true; apply(S, { k: 'attack', u: v.id, d: r.id }); assert.equal(S.graves.length, 0); }                                                                                                                                          // rises once only
  { const [S, u, v] = mk({ hp: 1 }, {}); S.cur = 1; v.at = v.mv = true; apply(S, { k: 'attack', u: v.id, d: u.id }); assert.equal(v.x, u.x); next(S); assert.equal(S.units.filter(q => q.p === 0).length, 0); assert.equal(S.graves.length, 0); }           // trampled
  { const [S, u, v] = mk({ type: 'swordsman', hp: 11, max: 15 }, { hp: 10 }); const r = preview(S, u, v); apply(S, { k: 'attack', u: u.id, d: v.id }); assert.equal(u.hp, 11 - r.back + Math.ceil(r.dmg / 3)); }
  { const [S, u, v] = mk({ type: 'giant', hp: 35, max: 35 }, { hp: 30, max: 30 }); S.units.push({ ...v, id: 999, y: v.y + 1 }); const r = preview(S, u, v); apply(S, { k: 'attack', u: u.id, d: v.id }); assert.equal(S.units.find(q => q.id === 999).hp, 30 - Math.floor(r.dmg / 2)); assert.equal(u.x, v.x - 1);
    assert.equal(S.fires.length, 5); const h = v.hp, mine = u.hp; next(S); assert.equal(v.hp, h - 1 - 2); assert.equal(v.sick, 1); next(S); assert.equal(S.fires[0].t, 1); next(S); next(S); assert.equal(S.fires.length, 0); assert.ok(u.hp >= mine); }                                                          // soulfire burns foes for two rounds, never its owner
  { const [S, u, v] = mk({ type: 'giant', hp: 40, max: 40 }, { hp: 2 }); apply(S, { k: 'attack', u: u.id, d: v.id }); assert.ok(S.units.some(q => q.type === 'spirit' && q.p === 0 && q.x === v.x)); }                                                                                    // its victims rise without having been bitten first
  { const [S, u] = mk({ type: 'catapult', hp: 6, max: 12 }, {}); assert.ok(apply(S, { k: 'split', u: u.id }).length); const h = S.units.find(q => q.type === 'head');                                                                                             // she comes apart, and back together, without gaining health
    assert.deepEqual([u.type, u.hp, u.max, u.at, h.hp, h.max, h.half, h.mv, h.at], ['husk', 4, 8, false, 4, 8, u.id, true, true]); assert.equal(cheb(u, h), 1); assert.equal(apply(S, { k: 'split', u: h.id }).length, 0); assert.ok(apply(S, { k: 'join', u: h.id }).length); assert.deepEqual([u.type, u.hp, u.max, S.units.length], ['catapult', 6, 12, 2]); assert.equal(apply(S, { k: 'split', u: u.id }).length, 0); }
  { const [S, u] = mk({ type: 'catapult', hp: 12, max: 12 }, {}); apply(S, { k: 'split', u: u.id }); const h = S.units.find(q => q.type === 'head'); S.units.splice(S.units.indexOf(u), 1); for (const [hp, n] of [[6, 1], [4, 1], [2, 1], [0, 0]]) { S.cur = 1; next(S); assert.equal(S.units.filter(q => q.type === 'head').length, n); if (n) assert.equal(h.hp, hp); } }           // no body, no future
  { const [S, u] = mk({ hp: 3 }, {}); apply(S, { k: 'heal', u: u.id }); assert.equal(u.hp, 4); }
  { const [S, u] = mk({}, {}); delete S.graves; u.hp = 0; assert.ok(apply(S, { k: 'end' }).length); }                                                                                                                                                         // saves from before graves existed
}

// --- the navy: ports, rafts, three warships, the giant's ship
{
  const mk = () => { const S = newGame({ size: 14, tribes: ['kacha', 'hemman'], seed: 7 }), c = S.cities.find(q => q.p === 0), dir = c.x < 7 ? 1 : -1; S.tiles.forEach(t => { if (!S.cities.some(q => cheb(q, t) <= 1)) { t.t = 'field'; } t.res = null; t.b = null; t.village = t.ruin = false; }); S.players.forEach(p => { p.seen.fill(1); p.stars = 40; });
    const W = []; for (let i = 1; i <= 6; i++) for (let j = -1; j <= 1; j++) { const t = at(S, c.x + dir * i, c.y + j); if (t && !S.cities.some(q => q.p === 1 && cheb(q, t) <= 1)) { t.t = i > 4 ? 'ocean' : 'water'; W.push(t); } } const [u, v] = S.units; Object.assign(u, { type: 'warrior', x: c.x, y: c.y, hp: 10, max: 10 }); Object.assign(v, { type: 'warrior', x: W[7].x, y: W[7].y, hp: 10, max: 10 }); const w = i => at(S, c.x + dir * i, c.y); return [S, u, v, w, S.players[0]]; };
  const key = (S, t) => t.y * S.size + t.x;
  { const [S, u, v, w, P] = mk(), t = w(1); v.x = 0; v.y = c0(S); P.techs = []; assert.ok(!moves(S, u).has(key(S, t))); assert.ok(!tileActions(S, 0, t.x, t.y).some(q => q.id === 'port'));
    P.techs = ['fishing']; assert.ok(!moves(S, u).has(key(S, t)), 'no port, no sea'); const pop = S.cities[0].pop; assert.ok(apply(S, { k: 'tile', x: t.x, y: t.y, id: 'port' }).length); assert.equal(P.stars, 33); assert.equal(S.cities[0].pop, pop + 1);
    assert.ok(moves(S, u).has(key(S, t))); assert.ok(apply(S, { k: 'move', u: u.id, x: t.x, y: t.y }).length); assert.equal(boatOf(S, u), 'raft'); assert.equal(u.at, false); assert.equal(targets(S, { ...u, at: true }).length, 0); assert.equal(shipOptions(S, u).length, 0);
    P.techs.push('rafting', 'ramming', 'navigation'); assert.deepEqual(shipOptions(S, u).map(q => q.id), ['scout', 'rammer', 'bomber']); assert.ok(apply(S, { k: 'ship', u: u.id, id: 'rammer' }).length); assert.equal(P.stars, 28); assert.equal(def(S, u).def, 3); assert.equal(u.max, 10); assert.equal(shipOptions(S, u).length, 0);
    u.mv = u.at = u.fresh = true; const land = [...moves(S, u).keys()].find(k => !isWater(S.tiles[k])); assert.ok(land !== undefined); apply(S, { k: 'move', u: u.id, x: land % S.size, y: Math.floor(land / S.size) }); assert.equal(u.boat, undefined); assert.equal(def(S, u).def, 2); }          // going ashore leaves the ship behind
  const sea = (a, b, d = 1, techs = ['fishing', 'rafting', 'ramming', 'navigation']) => { const [S, u, v, w, P] = mk(); P.techs = techs; Object.assign(u, { x: w(2).x, y: w(2).y, boat: a, at: true, mv: true, fresh: true }); Object.assign(v, { x: w(2 + d).x, y: w(2 + d).y, boat: b }); return [S, u, v, w]; };
  { const hit = (a, b, d) => { const [S, u, v] = sea(a, b, d); return preview(S, u, v); }; assert.equal(hit('scout', 'bomber', 1).back, 0); assert.equal(hit('rammer', 'raft', 1).back, 0); assert.ok(hit('rammer', 'scout', 1).kill && !hit('scout', 'rammer', 2).kill && !hit('scout', 'bomber', 2).kill); assert.equal(hit('scout', 'rammer', 2).back, 0); }
  { const [S, u, v] = sea('bomber', 'scout', 3 - 1); S.units.push({ ...v, id: 999, y: v.y + 1 }); const r = preview(S, u, v); assert.ok(apply(S, { k: 'attack', u: u.id, d: v.id }).length); assert.ok(S.units.find(q => q.id === 999).hp <= 10 - Math.floor(r.dmg / 2)); }
  { const [S, u] = sea('bomber', 'raft', 2); u.fresh = true; const k = [...moves(S, u).keys()].find(i => isWater(S.tiles[i])); apply(S, { k: 'move', u: u.id, x: k % S.size, y: Math.floor(k / S.size) }); assert.equal(u.at, false); assert.equal(u.boat, 'bomber'); }          // has to stand still to fire
  { const [S, u] = sea('scout', 'raft', 4, ['fishing']); assert.ok(![...moves(S, u).keys()].some(k => S.tiles[k].t === 'ocean')); S.players[0].techs.push('rafting'); assert.ok([...moves(S, u).keys()].some(k => S.tiles[k].t === 'ocean')); }
  { const [S, u, v, w] = sea('jug', 'raft', 2); Object.assign(u, { type: 'giant', hp: 40, max: 40, boat: undefined }); assert.equal(boatOf(S, u), 'jug'); const h = v.hp; apply(S, { k: 'move', u: u.id, x: w(3).x, y: w(3).y }); assert.ok(v.hp < h); }          // smash
  { const [S, u, v] = sea('rammer', 'raft', 1); v.hp = 1; apply(S, { k: 'attack', u: u.id, d: v.id }); assert.equal(u.x, v.x); const t = at(S, u.x, u.y); assert.ok(isWater(t)); }
}
function c0(S) { return S.tiles.find(t => t.x === 0 && !S.units.some(u => u.x === 0 && u.y === t.y) && !isWater(t)).y; }
let caught = 0; const used = {}; let burns = 0, ships = {}, ports = 0, seafights = 0;

function check(S, a) {
  if (a.k === 'tile' && a.id === 'burn') burns++; if (a.k === 'tile' && a.id === 'port') ports++; if (a.k === 'ship') ships[a.id] = (ships[a.id] || 0) + 1;
  const pos = new Set();
  for (const u of S.units) {
    const k = u.y * S.size + u.x, t = at(S, u.x, u.y), P = S.players[u.p];
    assert.ok(t && !pos.has(k), 'two units on a tile after ' + JSON.stringify(a)); pos.add(k);
    assert.ok(u.hp > 0 && u.hp <= u.max, 'bad hp'); assert.ok(P.alive, 'unit of dead player');
    assert.ok(!isWater(t) || P.techs.includes('fishing'), 'unit on water without ports'); assert.ok(t.t !== 'ocean' || P.techs.includes('rafting'), 'deep sea without sails'); assert.ok(isWater(t) || !u.boat, 'ship on land');
    assert.ok(explored(S, u.p, u.x, u.y), 'unit in own fog');
  }
  for (const w of S.wild || []) { const k = w.y * S.size + w.x; assert.ok(!pos.has(k), 'beast and unit on a tile after ' + JSON.stringify(a)); pos.add(k); assert.ok(w.hp > 0 && w.p === -1); } for (const b of S.belly || []) for (const [x, y] of b.tiles) assert.ok(!pos.has(y * S.size + x), 'someone stands in the hole after ' + JSON.stringify(a)); for (const r of S.rocks || []) assert.ok(!pos.has(r.y * S.size + r.x), 'someone inside a rock after ' + JSON.stringify(a)); if (a.k === 'catch') caught++; if (a.k === 'power' && a.u) { const u = S.units.find(q => q.id === a.u); if (u && S.players[u.p].tribe === 'phran') used[u.type] = (used[u.type] || 0) + 1; }
  for (const p of S.players) { assert.ok(Number.isInteger(p.stars) && p.stars >= 0, 'stars ' + p.stars); assert.ok(p.souls >= 0 && p.souls <= 12); assert.equal(p.alive, citiesOf(S, p.id).length > 0); }
  for (const c of S.cities) { assert.ok(c.pop <= c.level, 'unspent population'); assert.ok(supported(S, c) <= capacity(c) + 2, 'over capacity'); }
}

const N = +process.argv[2] || 12, base = +process.argv[3] || 1, wins = {}, played = {}, turns = [], cities = [];
let splits = 0, joins = 0, acts = 0, conquest = 0, stale = 0, t0 = Date.now();
for (let g = 0; g < N; g++) {
  const n = 2 + (g % 4), off = (g * 7 + base) % TRIBE_IDS.length, tribes = Array.from({ length: n }, (_, i) => TRIBE_IDS[(off + i * (1 + g % 2 * 1)) % TRIBE_IDS.length]).filter((t, i, a) => a.indexOf(t) === i);
  const mode = g % 3 === 2 ? 'score' : 'conquest';
  const S = newGame({ size: [11, 14, 16, 18][n - 2], tribes, human: -1, mode, diff: 'normal', seed: base * 1000 + g });
  assert.equal(new Set(S.cities.map(c => c.p)).size, tribes.length);
  tribes.forEach(t => (played[t] = (played[t] || 0) + 1));
  let ctx = {};
  while (!S.over && S.turn <= 80) {
    const a = aiStep(S, ctx), _ = (a.k === 'split' && splits++, a.k === 'join' && joins++), before = S.cur * 1000 + S.turn, __ = a.k === 'attack' && isWater(at(S, S.units.find(q => q.id === a.u).x, S.units.find(q => q.id === a.u).y)) && seafights++, ev = apply(S, a);
    assert.ok(ev.length, 'bot made an illegal move: ' + JSON.stringify(a)); acts++;
    if (S.cur * 1000 + S.turn !== before || a.k === 'end') ctx = {};
    check(S, a);
  }
  if (S.over) { const w = S.players[S.over.winner].tribe; wins[w] = (wins[w] || 0) + 1; turns.push(S.over.turn); if (mode === 'conquest') conquest++; } else stale++;
  assert.deepEqual(JSON.parse(JSON.stringify(S)), S);                                             // save game round trip
}
console.log(JSON.stringify({ games: N, ports, ships, seafights, burns, splits, joins, caught, used, acts, ms: Date.now() - t0, conquest, stale, avgTurns: Math.round(turns.reduce((a, b) => a + b, 0) / turns.length), wins, played }));
