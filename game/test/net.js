// Friends' games without browsers: slow, uneven lines that drop. node test/net.js [games] [seed]
import { Host, Guest, print, SIZES, roomy, order } from '../src/net.js'; import { newGame, apply } from '../src/engine.js'; import { aiStep } from '../src/ai.js'; import { MAP_SIZE } from '../src/rules.js';
const [G = 4, seed = 1] = process.argv.slice(2).map(Number); let r = seed * 7919 % 2147483647; const rnd = () => (r = r * 48271 % 2147483647) / 2147483647, sleep = ms => new Promise(f => setTimeout(f, ms)), wire = o => JSON.parse(JSON.stringify(o)); let bad = 0; const no = m => { bad++; console.log('  FAIL', m); };

// every map size with every number of tribes
for (const size of SIZES) for (let n = 2; n <= 5; n++) if (size >= roomy(n)) for (let s = 1; s < 25; s++) { const S = newGame({ size, tribes: ['kacha', 'hemman', 'saharin', 'hedprai', 'phidip'].slice(0, n), human: [0, 1], seed: s * 31 }), C = S.cities, near = Math.min(...C.flatMap((a, i) => C.slice(i + 1).map(b => Math.max(Math.abs(a.x - b.x), Math.abs(a.y - b.y))))); if (C.length !== n || near < 3) no(`map ${size} with ${n}: capitals ${near} apart`); }
// junk from the other side
for (const a of [null, {}, { k: 'x' }, { k: 'tech', id: 'constructor' }, { k: 'tech', id: '__proto__' }, { k: 'move', u: '1', x: 0, y: 0 }, { k: 'tile', x: 1, y: 1, id: '<b>' }]) if (order(a)) no('accepted ' + JSON.stringify(a));

/** a screen: replays orders like main.js does, and lets a bot press the buttons when it is this player's turn */
function screen(name) {
  const c = { name, S: null, me: -1, run: 0, moves: 0, syncs: 0, over: false };
  c.on = { lobby: (L, i) => { c.L = L; c.me = i; }, sync: (S, me) => { c.S = S; c.me = me; c.syncs++; c.play(); }, fail: m => { c.fail = m; }, say() {}, wait() {}, keep: v => { c.kept = v && wire(v); }, key: k => { c.key = k; }, link() {} };
  c.play = async () => { const my = ++c.run; let ctx = {}; while (my === c.run && !c.S.over) {
    if (c.S.cur !== c.me) { ctx = {}; const m = await c.net.next(); if (my !== c.run || !m) return; c.S.rng = m.r; if (!apply(c.S, m.a).length) no(name + ' cannot replay ' + JSON.stringify(m.a)); if (m.h !== undefined && m.h !== print(c.S)) { no(name + ' out of step at ' + m.n); return c.net.resync?.(); } if (rnd() < .1) await sleep(0); }
    else { const g = c.S.rng, a = aiStep(c.S, ctx); c.S.rng = g; const now = c.S.cur; if (apply(c.S, a).length) { c.moves++; c.net.mine(a, c.S); } else if (++c.stuck > 30) return no(name + ' stuck'); if (c.S.cur !== now) ctx = {}; if (rnd() < .06) await sleep(1); if (my !== c.run) return; } } if (my === c.run && c.S.over) c.over = true; };
  c.stuck = 0; return c;
}
for (let g = 0; g < G; g++) {
  const H = screen('host'), guests = [screen('A'), screen('B')].slice(0, 1 + g % 2), lines = new Map(); let ids = 0;
  // one ordered line per direction, with delay; cutting it loses whatever is on the way
  const pipe = f => { const L = { up: true, q: Promise.resolve() }; L.send = m => { const d = wire(m); if (L.up) L.q = L.q.then(() => sleep(rnd() < .15 ? 1 : 0)).then(() => L.up && f(d)); }; return L; };
  const hlink = { send: (id, m) => lines.get(id)?.down.send(m), drop() {}, close() {} }; let h = H.net = new Host(H.on, hlink, { code: 'TEST1', name: 'เจ้าของ<b>', key: 'h', tribe: 'kacha' }); clearInterval(h.beat);
  const connect = c => { const id = 'c' + ++ids; c.id = id; lines.set(id, { up: pipe(m => H.net.got(id, m)), down: pipe(m => c.net.got(m)) }); H.net.open(id); c.net.open(); }, cut = c => { const l = lines.get(c.id); if (!l) return; l.up.up = l.down.up = false; lines.delete(c.id); c.net.gone(); H.net.gone(c.id); };
  for (const c of guests) { c.net = new Guest(c.on, { send: m => lines.get(c.id)?.up.send(m), close() {} }, { code: 'TEST1', name: c.name, key: 'key-' + c.name, tribe: 'kacha' }); clearInterval(c.net.beat); connect(c); await sleep(15); }
  if (H.L.seats.length !== 1 + guests.length || new Set(H.L.seats.map(s => s.tribe)).size !== H.L.seats.length || /[<>]/.test(H.L.seats[0].name)) no('lobby ' + JSON.stringify(H.L.seats));
  h.set('bots', g % 3); h.set('size', ['auto', 11, 14][g % 3]); h.start(seed * 1000 + g); let cuts = 0, reopened = 0; const t0 = Date.now(), all = () => [H, ...guests].every(c => c.over);
  while (!all() && Date.now() - t0 < 50000 && !bad) {
    await sleep(25); if (rnd() < .12 && cuts < 8 && !H.over) { const c = guests[Math.floor(rnd() * guests.length)]; if (!lines.has(c.id)) continue; cuts++; cut(c); await sleep(rnd() * 25); if (rnd() < .35) { H.net.take(H.net.seats.findIndex(s => s.key === c.net.key)); await sleep(20); } connect(c); }
    if (g % 2 && !reopened && H.kept?.truth?.turn > 6) { reopened = 1; guests.forEach(cut); H.run++; H.net.dead = true; const k = H.kept; h = H.net = new Host(H.on, hlink, { code: 'TEST1', key: 'h', saved: k }); clearInterval(h.beat); h.resume(); guests.forEach(connect); }      // the host refreshes the page
  }
  // bots may hold each other off for ever; that is no fault of the line
  if (!all() && H.S.turn < 150) no(`game ${g} not finished: ` + [H, ...guests].map(c => `${c.name} turn ${c.S?.turn} cur ${c.S?.cur} n ${c.net.n} me ${c.me} over ${c.over}`).join(' | ')); const p = [H, ...guests].map(c => print(c.S)); if (all() && new Set([...p, print(H.net.truth)]).size !== 1) no('end states differ');
  console.log(`game ${g}: ${1 + guests.length} people, ${H.S.players.length - 1 - guests.length} bots, map ${H.S.size}, turn ${H.S.turn}, orders ${H.net.n}, cuts ${cuts}, reopened ${reopened}, reloads ${guests.map(c => c.syncs)}, winner ${H.S.over?.winner}, ${Date.now() - t0} ms`); [H, ...guests].forEach(c => c.run++);
}
console.log(bad ? bad + ' FAILED' : 'all good'); process.exit(bad ? 1 : 0);
