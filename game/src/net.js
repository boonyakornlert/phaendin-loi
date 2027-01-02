// Playing with friends. The game is deterministic, so only orders travel: the host keeps the true state, checks every order,
// runs the bots and passes everything on. Guests replay the same orders. No server of our own: PeerJS introduces the browsers.
import { newGame, apply } from './engine.js';
import { aiStep } from './ai.js';
import { TRIBE_IDS, TECHS, MAP_SIZE, DIFF } from './rules.js';

export const SIZES = [11, 14, 16, 18, 20], roomy = n => ({ 2: 11, 3: 11, 4: 14, 5: 16 }[n] || 11);      // smallest map that holds n tribes
export const MAX = 5, ABC = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789', newCode = () => Array.from(crypto.getRandomValues(new Uint8Array(5)), v => ABC[v % ABC.length]).join('');
export const cleanCode = s => String(s || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 5);
export const plain = (s, n = 200) => String(s ?? '').replace(/[<>"'`&\\]/g, '').slice(0, n);
/** nothing from the other side may carry markup into the page */
export const scrub = o => (typeof o === 'string' ? plain(o) : Array.isArray(o) ? o.map(scrub) : o && typeof o === 'object' ? Object.fromEntries(Object.entries(o).map(([k, v]) => [plain(k, 40), scrub(v)])) : o);
export const print = S => { let h = 7; const s = JSON.stringify([S.turn, S.cur, S.rng, S.units, S.cities, S.graves, S.fires, S.wild, S.rocks, S.belly, S.players.map(p => [p.stars, p.techs, p.souls, p.alive, p.pending]), S.tiles.map(t => [t.t, t.b, t.res, t.owner])]); for (let i = 0; i < s.length; i++) h = (Math.imul(h, 31) + s.charCodeAt(i)) | 0; return h; };
/** every order carries the fingerprint of all orders before it, so two histories of equal length are never taken for the same one */
const chain = (c, a) => { const s = c + JSON.stringify([a.k, a.u, a.d, a.x, a.y, a.city, a.id, a.type]); let h = 5; for (let i = 0; i < s.length; i++) h = (Math.imul(h, 33) + s.charCodeAt(i)) | 0; return h; };
const KINDS = new Set(['move', 'attack', 'capture', 'ruin', 'heal', 'promote', 'disband', 'summon', 'split', 'join', 'shift', 'power', 'haunt', 'ship', 'train', 'tile', 'tech', 'reward', 'end']);
/** an order with only the fields and types the rules expect */
export function order(a) {
  if (!a || !KINDS.has(a.k)) return null; const o = { k: a.k }; for (const f of ['u', 'd', 'x', 'y', 'city']) if (a[f] !== undefined) { if (!Number.isInteger(a[f])) return null; o[f] = a[f]; }
  for (const f of ['id', 'type']) if (a[f] !== undefined) { if (typeof a[f] !== 'string' || !/^[a-z]{1,20}$/.test(a[f])) return null; o[f] = a[f]; } if (o.k === 'tech' && !Object.hasOwn(TECHS, o.id)) return null; return o;
}

class Base {
  constructor(on) { this.on = on; this.q = []; this.want = null; }
  /** next order for the screen to replay; null once the game has been reloaded */
  next() { return this.q.length ? Promise.resolve(this.q.shift()) : new Promise(r => { this.want = r; }); }
  push(m) { if (this.want) { const r = this.want; this.want = null; r(m); } else this.q.push(m); }
  reset() { this.q = []; const r = this.want; this.want = null; r?.(null); }
}

/** link: { send(id, msg), close() }. The host is told open(id), got(id, msg) and gone(id). */
export class Host extends Base {
  constructor(on, link, { code, name, key, tribe, saved } = {}) {
    super(on); this.link = link; this.host = true; this.code = code; this.away = new Map(); this.cfg = saved?.cfg || { bots: 1, diff: 'normal', mode: 'conquest', size: 'auto' };
    this.seats = saved ? saved.seats.map((s, i) => ({ ...s, on: !i, id: null })) : [{ key, name: plain(name, 16) || 'เจ้าของห้อง', tribe, on: true, id: null }]; this.me = 0; this.truth = saved?.truth || null; this.n = saved?.n || 0; this.c = saved?.c || 0; this.ctx = {}; this.seen = new Map();
    this.beat = setInterval(() => this.pulse(), 4000);
  }
  lobby() { return { code: this.code, cfg: this.cfg, seats: this.seats.map((s, i) => ({ name: s.name, tribe: s.tribe, on: s.on, host: !i })) }; }
  tell() { const L = this.lobby(); this.seats.forEach((s, i) => s.id && this.link.send(s.id, { t: 'lobby', L, me: i })); this.on.lobby(L, 0); this.on.keep?.(this.pack()); }
  pack() { return { code: this.code, cfg: this.cfg, seats: this.seats.map(({ key, name, tribe }) => ({ key, name, tribe })), truth: this.truth, n: this.n, c: this.c }; }
  free(t, but) { return TRIBE_IDS.includes(t) && !this.seats.some(s => s !== but && s.tribe === t); }
  pick(t) { if (!this.truth && this.free(t, this.seats[0])) { this.seats[0].tribe = t; this.tell(); } }
  set(k, v) { this.cfg[k] = k === 'bots' ? Math.max(0, Math.min(4, +v)) : v; this.tell(); }
  room() { return Math.min(this.cfg.bots, MAX - this.seats.length); }
  canStart() { return this.seats.filter(s => s.on).length > 1; }
  start(seed = crypto.getRandomValues(new Uint32Array(1))[0] >>> 2) {
    this.seats = this.seats.filter(s => s.on); const left = TRIBE_IDS.filter(t => !this.seats.some(s => s.tribe === t)).sort(() => Math.random() - .5), tribes = [...this.seats.map(s => s.tribe), ...left.slice(0, this.room())];
    this.truth = newGame({ size: SIZES.includes(+this.cfg.size) ? Math.max(+this.cfg.size, roomy(tribes.length)) : MAP_SIZE[tribes.length - 1], tribes, human: this.seats.map((_, i) => i), diff: DIFF[this.cfg.diff] ? this.cfg.diff : 'normal', mode: this.cfg.mode === 'score' ? 'score' : 'conquest', seed }); this.seats.forEach((s, i) => { this.truth.players[i].name = s.name; }); this.n = 0; this.c = 0; this.ctx = {};
    this.seats.forEach((s, i) => this.sync(i)); this.reset(); this.on.sync(this.copy(), 0); this.on.keep?.(this.pack()); this.pump();
  }
  copy() { return JSON.parse(JSON.stringify(this.truth)); }
  /** force: the guest's picture is wrong, not just old */
  sync(i, force = false) { const s = this.seats[i]; if (s?.id && this.truth) this.link.send(s.id, { t: 'sync', S: this.truth, n: this.n, c: this.c, me: i, force }); }
  /** the one place where the true state changes */
  commit(a, from) {
    const S = this.truth, r = S.rng, p = S.cur, ev = apply(S, a); if (!ev.length) { S.rng = r; return false; } this.n++; const m = { t: 'act', n: this.n, c: this.c, a, r }; this.c = chain(this.c, a); if (a.k === 'end' || S.over) m.h = print(S);
    this.seats.forEach((s, i) => { if (i && i !== from && s.id) this.link.send(s.id, m); }); if (from !== 0) this.push(m); if (S.cur !== p) this.ctx = {}; if (a.k === 'end' || S.over || a.k === 'capture') this.on.keep?.(S.over ? null : this.pack()); this.status(); return true;
  }
  mine(a) { this.commit(a, 0); this.pump(); }
  bot() { const S = this.truth, s = this.seats[S.cur]; return !s || s.auto; }
  /** play for the bots, and for friends who left */
  pump() {
    if (this.busy || !this.truth) return; this.busy = true; let bad = 0; const step = () => {
      const S = this.truth; if (this.dead || S.over || !this.bot()) { this.busy = false; return; } const cur = S.cur, r = S.rng, a = aiStep(S, this.ctx), after = S.rng; S.rng = r; const ok = this.commitBot(a, after); if (!ok && ++bad > 12) { this.commit(S.players[cur].pending.length ? { k: 'reward', id: 'stars' } : { k: 'end' }, -1); bad = 0; }
      if (S.cur !== cur && this.seats[cur]?.auto && this.seats[cur].on) this.seats[cur].auto = false; setTimeout(step, 0);
    }; step();
  }
  commitBot(a, rng) { this.truth.rng = rng; return this.commit(a, -1); }
  take(i) { if (this.seats[i] && i) { this.seats[i].auto = true; this.status(); this.pump(); } }
  status() { const S = this.truth, s = S && this.seats[S.cur], w = S && !S.over && s && !s.on && !s.auto ? S.cur : -1; if (w !== this.waits) { this.waits = w; this.since = Date.now(); const m = { t: 'wait', w }; this.seats.forEach(q => q.id && this.link.send(q.id, m)); this.on.wait?.(w); } }
  pulse() {
    const now = Date.now(); for (const s of this.seats) if (s.id) { this.link.send(s.id, { t: 'ping' }); if (now - (this.seen.get(s.id) || now) > 20000) { const id = s.id; this.gone(id); this.link.drop?.(id); } }
    if (this.waits > 0 && now - this.since > 60000) this.take(this.waits);       // one minute of silence and a bot plays that turn
  }
  open(id) { this.seen.set(id, Date.now()); }
  gone(id) { const i = this.seats.findIndex(s => s.id === id); this.seen.delete(id); if (i < 1) return; this.seats[i].id = null; this.seats[i].on = false; if (!this.truth) this.seats.splice(i, 1); this.tell(); this.status(); if (this.truth) this.on.say?.(this.seats[i].name + ' หลุดออกไป'); }
  got(id, m) {
    this.seen.set(id, Date.now()); if (!m || typeof m !== 'object') return; const i = this.seats.findIndex(s => s.id === id), s = this.seats[i];
    if (m.t === 'hi') {
      let k = plain(m.key, 40), j = this.seats.findIndex((q, z) => z && k && q.key === k); if (j < 0 && this.truth) return this.link.send(id, { t: 'no', why: 'ห้องนี้เริ่มเล่นไปแล้ว' });
      const old = this.seats[j]?.id; if (old && old !== id) { this.link.send(old, { t: 'no', why: 'เปิดห้องนี้ในหน้าต่างอื่นแล้ว' }); this.seats[j].id = null; this.seen.delete(old); setTimeout(() => this.link.drop?.(old), 1500); }      // the same friend again, after a refresh
      if (j < 0) { if (this.seats.length >= MAX) return this.link.send(id, { t: 'no', why: 'ห้องเต็มแล้ว' }); if (!k || this.seats.some(q => q.key === k)) k += Math.random().toString(36).slice(2, 8); const free = TRIBE_IDS.filter(t => this.free(t)); this.seats.push({ key: k }); j = this.seats.length - 1; this.seats[j].tribe = free.includes(m.tribe) ? m.tribe : free[0]; }
      Object.assign(this.seats[j], { id, on: true, name: plain(m.name, 16) || 'เพื่อน ' + j }); this.link.send(id, { t: 'you', key: this.seats[j].key }); this.tell(); if (this.truth) { if (this.truth.cur !== j) this.seats[j].auto = false; this.sync(j); this.on.say?.(this.seats[j].name + ' กลับมาแล้ว'); } this.status(); return;
    }
    if (i < 1) return;
    if (m.t === 'pick' && !this.truth && this.free(m.tribe, s)) { s.tribe = m.tribe; this.tell(); }
    if (m.t === 'sync') this.sync(i);
    if (m.t === 'act' && this.truth) {
      const a = order(m.a); if (m.n <= this.n) return; if (m.n > this.n + 1) return this.sync(i);      // sent twice, or something is missing
      if (!a || m.c !== this.c || this.truth.cur !== i || s.auto || !this.commit(a, i) || m.h !== undefined && m.h !== print(this.truth)) this.sync(i, true); this.pump();
    }
  }
  /** the host reopened the page: carry on from the kept state */
  resume() { this.on.sync(this.copy(), 0); this.status(); this.pump(); }
  leave() { this.dead = true; clearInterval(this.beat); this.seats.forEach(s => s.id && this.link.send(s.id, { t: 'bye' })); this.reset(); setTimeout(() => this.link.close(), 400); }
}

/** link: { send(msg), close() }. The guest is told open(), got(msg) and gone(). */
export class Guest extends Base {
  constructor(on, link, { code, name, key, tribe }) { super(on); this.link = link; this.code = code; this.name = name; this.key = key; this.tribe = tribe; this.n = -1; this.c = 0; this.sent = []; this.me = -1; this.heard = Date.now(); this.beat = setInterval(() => { this.link.send({ t: 'ping' }); if (this.up && Date.now() - this.heard > 20000) this.link.again?.(); }, 4000); }
  open() { this.up = true; this.heard = Date.now(); this.link.send({ t: 'hi', name: this.name, key: this.key, tribe: this.tribe }); this.on.link?.(true); }
  gone() { this.up = false; this.on.link?.(false); }
  pick(t) { this.link.send({ t: 'pick', tribe: t }); }
  mine(a, S) { this.n++; const m = { t: 'act', n: this.n, c: this.c, a }; this.c = chain(this.c, a); if (a.k === 'end' || S.over) m.h = print(S); this.sent.push(m); if (this.sent.length > 80) this.sent.shift(); this.link.send(m); }
  got(m) {
    this.heard = Date.now(); if (!m || typeof m !== 'object') return;
    if (m.t === 'you') { this.key = plain(m.key, 60); this.on.key?.(this.key); }
    if (m.t === 'lobby') { this.me = m.me | 0; this.on.lobby(scrub(m.L), this.me); }
    if (m.t === 'no') { this.on.fail(plain(m.why, 80)); }
    if (m.t === 'bye') { this.on.fail('เจ้าของห้องปิดห้องแล้ว'); }
    if (m.t === 'wait') this.on.wait?.(m.w | 0);
    if (m.t === 'sync') {
      const rest = this.sent.filter(q => q.n > m.n); if (!m.force && !this.stale && this.n > m.n && rest.length === this.n - m.n && rest[0].c === m.c) return rest.forEach(q => this.link.send(q));      // orders given while the line was down
      this.stale = false; this.n = m.n; this.c = m.c | 0; this.me = m.me | 0; this.sent = []; this.reset(); this.on.sync(scrub(m.S), this.me);
    }
    if (m.t === 'act') { if (m.n === this.n + 1) { const a = order(m.a); if (!a || m.c !== this.c) return this.resync(); this.n = m.n; this.c = chain(this.c, a); this.push({ a, r: m.r | 0, h: m.h, n: m.n }); } else if (m.n > this.n) this.link.send({ t: 'sync' }); }
  }
  resync() { this.stale = true; this.link.send({ t: 'sync' }); }
  leave() { clearInterval(this.beat); this.reset(); this.link.close(); }
}
