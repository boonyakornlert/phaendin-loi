// Every sound is synthesised: mallets, plucked strings, bells, skins and air, sharing one small room.
import { bar, Mood } from './music.js';
import { isGiant } from './rules.js';
import { VOICE, RATE } from './voice.gen.js';
export { bar, Mood };
const PENTA = [0, 2, 4, 7, 9], hz = n => 440 * 2 ** ((n - 69) / 12), R = (a, b) => a + Math.random() * (b - a);

/** Works on a live or an offline context, so the mix can be measured in tests. */
export function synth(ac) {
  const out = ac.createDynamicsCompressor(); out.threshold.value = -14; out.ratio.value = 5; out.attack.value = .002; out.release.value = .14;
  const lim = ac.createGain(); lim.gain.value = .92; out.connect(lim).connect(ac.destination);
  const bus = ac.createGain(), mus = ac.createGain(), amb = ac.createGain(), room = ac.createConvolver(), wet = ac.createGain(); bus.gain.value = 1; mus.gain.value = .5; amb.gain.value = .5; wet.gain.value = .34;
  { const L = ac.sampleRate * 1.5 | 0, b = ac.createBuffer(2, L, ac.sampleRate); for (let c = 0; c < 2; c++) { const d = b.getChannelData(c); let lp = 0; for (let i = 0; i < L; i++) { const k = i / L; lp += (Math.random() * 2 - 1 - lp) * (.65 - k * .5); d[i] = lp * (1 - k) ** 3.2; } } room.buffer = b; }
  room.connect(wet).connect(out); for (const b of [bus, mus, amb]) b.connect(out);
  const nb = ac.createBuffer(1, ac.sampleRate * 2, ac.sampleRate); { const d = nb.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; }
  const S = { ac, bus, mus, amb, out };
  const env = (g, t, a, v, d) => { g.gain.setValueAtTime(.0001, t); g.gain.linearRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(Math.max(.0001, v * .018), t + a + d); g.gain.linearRampToValueAtTime(0, t + a + d + .04); };
  const send = (n, o = {}) => { const p = ac.createStereoPanner(); p.pan.value = o.pan || 0; n.connect(p); p.connect(o.bus || S.dst || bus); if (o.wet !== 0) { const w = ac.createGain(); w.gain.value = (o.wet ?? .25) * (o.bus ? 1 : S.trim || 1); p.connect(w).connect(room); } };
  S.osc = (f, t, d, v, o = {}) => { t += ac.currentTime + (S.at || 0); const q = ac.createOscillator(), g = ac.createGain(); q.type = o.type || 'sine'; q.frequency.setValueAtTime(f, t); if (o.to) q.frequency.exponentialRampToValueAtTime(o.to, t + (o.glide || d)); env(g, t, o.a ?? .003, v, d); let n = q; if (o.lp) { const l = ac.createBiquadFilter(); l.type = 'lowpass'; l.frequency.setValueAtTime(o.lp, t); if (o.lpTo) l.frequency.exponentialRampToValueAtTime(o.lpTo, t + d); q.connect(l); n = l; } if (o.vib) { const l = ac.createOscillator(), k = ac.createGain(); l.frequency.value = 5.2; k.gain.value = f * o.vib; l.connect(k).connect(q.frequency); l.start(t); l.stop(t + d + .1); } n.connect(g); send(g, o); q.start(t); q.stop(t + (o.a || 0) + d + .08); };
  S.air = (t, d, f, v, o = {}) => { t += ac.currentTime + (S.at || 0); const s = ac.createBufferSource(), q = ac.createBiquadFilter(), g = ac.createGain(); s.buffer = nb; s.loop = true; q.type = o.type || 'bandpass'; q.Q.value = o.q ?? .9; q.frequency.setValueAtTime(f, t); if (o.to) q.frequency.exponentialRampToValueAtTime(o.to, t + d); env(g, t, o.a ?? .002, v, d); s.connect(q).connect(g); send(g, o); s.start(t, Math.random()); s.stop(t + (o.a || 0) + d + .08); };
  // struck wood: fundamental, the 4x bar mode, and the tap of the stick
  S.wood = (n, t = 0, v = .3, o = {}) => { const f = hz(n), d = (o.d || .42) * (72 / n) ** .8; S.osc(f, t, d, v, o); S.osc(f * 3.98, t, d * .28, v * .34, o); S.osc(f * 9.2, t, .035, v * .16, { ...o, wet: 0 }); S.air(t, .012, 2600, v * .5, { ...o, wet: 0 }); };
  S.bell = (n, t = 0, v = .16, o = {}) => { const f = hz(n), d = o.d || 1.4; for (const [r, a, k] of [[1, 1, 1], [2.002, .5, .7], [2.76, .34, .5], [5.4, .2, .28], [8.93, .09, .15]]) S.osc(f * r, t, d * k, v * a, { wet: .5, ...o }); };
  S.thump = (f, t = 0, v = .8, d = .16, o = {}) => { S.osc(f * 2.6, t, d, v, { to: f, glide: .045, wet: .1, ...o }); S.air(t, .02, 900, v * .3, { type: 'lowpass', wet: 0, ...o }); };
  const strings = new Map();
  S.pluck = (n, t = 0, v = .4, o = {}) => {                       // Karplus-Strong
    const br = o.bright ?? .5, k = n + '|' + br; if (!strings.has(k)) { const f = hz(n), N = Math.max(2, Math.round(ac.sampleRate / f)), L = ac.sampleRate * 1.6 | 0, b = ac.createBuffer(1, L, ac.sampleRate), d = b.getChannelData(0), r = new Float32Array(N); let p = 0; for (let i = 0; i < N; i++) { p += (Math.random() * 2 - 1 - p) * (.25 + br * .7); r[i] = p; } const loss = .9965 - (n - 50) * .00005; for (let i = 0; i < L; i++) { const j = i % N, x = r[j]; d[i] = x * Math.min(1, (L - i) / 4000); r[j] = (x * (.5 + br * .08) + r[(j + 1) % N] * (.5 - br * .08)) * loss; } let m = 0; for (const x of d) m = Math.max(m, Math.abs(x)); for (let i = 0; i < L; i++) d[i] /= m; strings.set(k, b); }
    const s = ac.createBufferSource(), g = ac.createGain(), at = ac.currentTime + (S.at || 0) + t; s.buffer = strings.get(k); g.gain.setValueAtTime(v, at); g.gain.exponentialRampToValueAtTime(.0001, at + (o.d || 1.2)); s.connect(g); send(g, { wet: .3, ...o }); s.start(at); s.stop(at + (o.d || 1.2) + .05);
  };
  S.flute = (n, t = 0, d = .5, v = .1, o = {}) => { S.osc(hz(n), t, d, v, { a: .07, vib: .008, wet: .5, ...o }); S.osc(hz(n) * 2, t, d * .8, v * .22, { a: .09, wet: .4, ...o }); S.air(t, d * .8, hz(n) * 2, v * .3, { q: 6, a: .05, wet: .4, ...o }); };
  return S;
}

// ------------------------------------------------------------ effects
const METAL = new Set(['swordsman', 'knight', 'defender', 'rider', 'warrior']);
export const FX = {
  tap: S => { S.wood(84, 0, .13, { d: .1, wet: .08 }); S.air(0, .015, 3200, .12, { wet: 0 }); },
  open: S => { S.air(0, .12, 700, .12, { to: 2600, a: .03 }); S.wood(76, .03, .13, { d: .15 }); S.wood(83, .08, .12, { d: .18 }); },
  no: S => { S.wood(50, 0, .26, { d: .12 }); S.wood(49, .09, .24, { d: .14 }); },
  // each unit answers in its own register
  select: (S, o = {}) => { const n = { giant: 48, knight: 57, rider: 60, catapult: 52, defender: 55, swordsman: 62, archer: 69, spirit: 76, bgiant: 45, bknight: 54, brider: 67, barcher: 74, bdefender: 48, bcatapult: 59, bwarrior: 71, bswordsman: 50, giant2: 43, eclipse: 36, gcrag: 43, gforge: 45, gwhale: 57, gcat: 54, ggrove: 62, kcrag: 71, kforge: 69, kwhale: 76, kcat: 78, kgrove: 74 }[o.type] || 64; if (isGiant(o.type)) S.thump(48, 0, .5, .22); S.wood(n, 0, .3); S.wood(n + 7, .075, .26); },
  leap: (S, o = {}) => S.air(0, .13, 500, .1, { to: 1500, a: .035, q: .6, pan: o.pan }),
  land: (S, o = {}) => { const big = isGiant(o.type), mount = o.type === 'rider' || o.type === 'knight' || o.type === 'catapult', n = 62 + [0, 3, 5, 7, 10][(o.i || 0) % 5]; S.thump(big ? 42 : mount ? 62 : 84, 0, big ? .85 : mount ? .5 : .34, big ? .26 : .1, { pan: o.pan }); S.wood(big ? n - 24 : mount ? n - 12 : n, 0, .15, { d: .13, wet: .12, pan: o.pan }); S.air(0, .06, 1500, .08, { pan: o.pan, wet: 0 }); if (big) S.air(.02, .25, 180, .3, { type: 'lowpass' }); },
  swing: S => S.air(0, .13, 900, .26, { to: 3400, a: .04, q: 1.4 }),
  bow: S => { S.pluck(45, 0, .3, { d: .14, bright: .9, wet: .05 }); S.air(.02, .22, 3600, .2, { to: 1500, a: .02, q: 2.2 }); },
  sling: S => { S.air(0, .1, 420, .3, { q: 3 }); S.wood(43, .05, .4, { d: .2 }); S.thump(70, .06, .5, .14); S.air(.08, .32, 700, .2, { to: 260, a: .06 }); },
  spell: S => { [81, 84, 88].forEach((n, i) => S.bell(n, i * .04, .05, { d: .5 })); S.air(0, .3, 1200, .14, { to: 4200, a: .1, q: 3 }); },
  hit: (S, o = {}) => { const k = Math.min(1.25, .75 + (o.dmg || 5) / 22); S.thump(58, 0, .85 * k, .17); S.air(0, .07, 1700, .5 * k, { to: 500, q: .5, wet: .12 }); S.air(0, .012, 5200, .4, { wet: 0 }); if (METAL.has(o.type)) for (const f of [1840, 2790, 4120]) S.osc(f * R(.97, 1.03), 0, .13, .05, { wet: .3 }); if (o.heavy) { S.thump(36, .01, .8, .4); S.air(.02, .34, 260, .4, { type: 'lowpass' }); } },
  die: S => { S.air(0, .32, 900, .32, { to: 240, a: .012, q: .5, wet: .3 }); [71, 67, 62, 55].forEach((n, i) => S.wood(n, i * .055, .2 - i * .02, { d: .22 })); },
  drop: (S, o = {}) => { S.osc(330, 0, .16, .1, { to: 900, wet: .2 }); FX.land(S, o); S.wood(74, .15, .2); S.wood(79, .22, .2); },
  hammer: S => { [0, .13, .26].forEach((t, i) => { S.wood([57, 57, 64][i], t, .34, { d: .14 }); S.air(t, .03, 2100, .3, { wet: .06 }); }); S.wood(76, .4, .2); },
  burn: (S, o = {}) => { const p = { pan: o.pan }; S.air(0, .3, 380, .5, { to: 1500, a: .12, q: .6, ...p }); S.air(.18, .95, 520, .34, { to: 240, a: .12, q: .5, wet: .2, ...p }); for (let i = 0; i < 13; i++) S.air(.12 + i * .07 + R(0, .04), .018, R(1700, 4200), R(.2, .5), { q: 3, wet: .08, ...p }); S.thump(52, .02, .4, .22, p); },
  harvest: S => { S.osc(300, 0, .07, .28, { to: 860, wet: .1 }); S.pluck(76, .06, .3, { d: .6 }); S.pluck(81, .13, .3, { d: .7 }); },
  pop1: (S, o = {}) => { const n = 72 + PENTA[(o.i || 0) % 5] + 12 * Math.floor((o.i || 0) / 5); S.osc(hz(n) * .7, 0, .05, .16, { to: hz(n), wet: 0 }); S.wood(n, .02, .26, { d: .24 }); },
  coin: S => { S.bell(88, 0, .1, { d: .5 }); S.bell(93, .07, .12, { d: .8 }); },
  heal: S => [76, 79, 84].forEach((n, i) => S.pluck(n, i * .07, .22, { d: .9, bright: .2 })),
  promote: S => { [67, 72, 76, 79, 84].forEach((n, i) => S.wood(n, i * .055, .24)); S.bell(91, .28, .13); },
  capture: S => { [0, .09, .17, .24, .3].forEach((t, i) => S.thump(70 + i * 6, t, .35 + i * .09, .12)); S.thump(46, .38, .9, .4); [[60, 67, 72], [64, 71, 76], [67, 74, 79]].forEach((c, i) => c.forEach(n => S.osc(hz(n), .38 + i * .14, i === 2 ? .95 : .3, .075, { type: 'sawtooth', lp: 700, lpTo: 2400, a: .025, wet: .4 }))); S.bell(84, .66, .12); },
  level: S => { [60, 64, 67, 72, 76, 79, 84].forEach((n, i) => { S.pluck(n, i * .048, .28, { d: .9 }); S.wood(n + 12, i * .048, .1); }); S.bell(88, .36, .14); S.bell(91, .42, .1); S.air(.3, .5, 5200, .06, { a: .12, q: 2 }); },
  tech: S => { [[62, 0], [69, .1], [74, .2], [78, .3], [81, .4]].forEach(([n, t]) => S.bell(n, t, .1, { d: 1.3 })); S.air(0, .55, 700, .1, { to: 5200, a: .3, q: 2 }); },
  haunt: S => { S.osc(210, 0, .9, .17, { to: 420, vib: .03, a: .12, wet: .7 }); S.osc(223, .05, .9, .14, { to: 398, vib: .04, a: .12, wet: .7 }); S.air(0, .9, 800, .16, { to: 2200, a: .25, q: 5, wet: .7 }); },
  // the sea
  sail: (S, o = {}) => { const p = { pan: o.pan }; S.air(0, .55, 420, .42, { to: 950, a: .16, q: .7, wet: .15, ...p }); S.air(.1, .4, 1900, .13, { to: 900, a: .1, q: 1.2, ...p }); if (o.big) S.osc(92, .02, .4, .12, { type: 'sawtooth', lp: 320, to: 74, vib: .02, ...p }); },
  splash: (S, o = {}) => { const p = { pan: o.pan }; S.thump(74, 0, .35, .12, p); S.air(0, .3, 1100, .5, { to: 420, a: .012, q: .6, wet: .2, ...p }); for (let i = 0; i < 5; i++) S.osc(R(500, 900), .08 + i * .045, .06, .07, { to: R(1000, 1500), wet: .2, ...p }); },
  cannon: (S, o = {}) => { const p = { pan: o.pan }; S.thump(38, 0, 1, .5, p); S.air(0, .5, 700, .9, { to: 130, a: .004, q: .5, wet: .3, ...p }); S.air(0, .03, 3600, .5, { wet: 0, ...p }); S.air(.1, .4, 900, .14, { to: 2600, a: .1, q: 3, ...p }); },
  sink: (S, o = {}) => { const p = { pan: o.pan }; S.wood(48, 0, .4, { d: .2 }); S.air(0, .9, 600, .5, { to: 180, a: .05, q: .6, wet: .3, ...p }); S.osc(170, .05, .7, .1, { type: 'sawtooth', lp: 500, to: 60, wet: .3, ...p }); for (let i = 0; i < 8; i++) S.osc(R(180, 340), .2 + i * .075, .09, .13, { to: R(420, 700), wet: .2, ...p }); },
  // the undead
  rise: S => { S.air(0, .5, 240, .5, { to: 700, a: .16, type: 'lowpass' }); for (let i = 0; i < 6; i++) S.air(.05 + i * .07, .03, R(700, 1500), .3, { q: 2, wet: .1 }); S.osc(74, .12, .8, .2, { type: 'sawtooth', lp: 420, to: 118, a: .2, vib: .03, wet: .5 }); S.osc(111, .2, .65, .1, { type: 'sawtooth', lp: 600, to: 92, a: .15, wet: .5 }); S.thump(46, 0, .6, .25); },
  split: S => { S.osc(240, 0, .1, .3, { to: 760, wet: .15 }); S.air(0, .09, 900, .5, { to: 2600, q: 1.4 }); S.wood(50, .03, .3, { d: .1 }); S.osc(640, .12, .8, .1, { to: 990, vib: .05, a: .08, wet: .7 }); S.osc(655, .14, .8, .08, { to: 960, vib: .06, a: .08, wet: .7 }); },
  join: S => { S.osc(820, 0, .3, .14, { to: 260, wet: .3 }); S.air(.16, .08, 1800, .4, { q: 1.5 }); S.wood(55, .2, .34, { d: .14 }); S.thump(70, .2, .5, .16); [72, 79].forEach((n, i) => S.pluck(n, .3 + i * .07, .2, { d: .7 })); },
  grave: S => { S.thump(44, 0, .8, .35); S.air(0, .2, 420, .35, { type: 'lowpass' }); S.bell(50, .06, .14, { d: 1.8 }); S.bell(57, .1, .05, { d: 1.4 }); },
  bite: S => { S.air(0, .05, 2300, .4, { q: 2 }); S.wood(58, .02, .24, { d: .06 }); S.wood(53, .07, .26, { d: .08 }); S.osc(190, .08, .3, .1, { type: 'sawtooth', lp: 800, to: 90, wet: .3 }); },
  shift: S => { [69, 74, 76, 81, 86, 88].forEach((n, i) => S.bell(n, i * .045, .07, { d: .9 })); S.air(0, .5, 600, .24, { to: 3600, a: .2, q: 1.6, wet: .5 }); S.osc(220, .02, .45, .12, { to: 660, vib: .03, a: .08, wet: .5 }); S.thump(74, .3, .4, .16); },
  wave: S => { S.air(0, 1.1, 260, .7, { to: 1500, a: .35, q: .5, wet: .4 }); S.thump(44, .3, .9, .5); S.air(.4, .7, 1800, .3, { to: 500, a: .05, q: .8, wet: .3 }); [57, 64, 69].forEach((n, i) => S.osc(hz(n), .1 + i * .06, .8, .08, { a: .1, vib: .01, wet: .6 })); },
  roar: S => { S.osc(120, 0, .95, .3, { type: 'sawtooth', lp: 700, lpTo: 260, to: 58, a: .05, vib: .06, wet: .4 }); S.osc(181, .02, .8, .16, { type: 'sawtooth', lp: 1100, lpTo: 300, to: 84, a: .05, vib: .08, wet: .4 }); S.air(0, .9, 900, .5, { to: 260, a: .06, q: .6, wet: .35 }); S.thump(40, .02, .7, .5); },
  // the hunters
  noose: S => { S.air(0, .5, 700, .3, { to: 2600, a: .1, q: 2.4, wet: .2 }); [0, .14, .26, .36].forEach((t, i) => S.air(t, .05, 1500 + i * 400, .26, { q: 3 })); S.pluck(52, .46, .4, { d: .3, bright: .8 }); S.bell(84, .5, .07, { d: .9 }); },
  quake: S => { S.thump(34, 0, 1, .7); S.air(0, .9, 240, .8, { to: 120, a: .02, type: 'lowpass', wet: .3 }); for (let i = 0; i < 7; i++) { S.thump(R(50, 90), .08 + i * .09, .5, .14); S.air(.08 + i * .09, .06, R(700, 1700), .4, { q: 1.2, wet: .15 }); } },
  cloud: (S, o = {}) => { const n = [67, 70, 73, 74, 77, 79, 82][(o.i || 0) % 7]; S.pluck(n, 0, .34, { d: 1.1, bright: .25, wet: .5 }); S.osc(hz(n), 0, .3, .1, { wet: .5 }); S.air(0, .2, 900, .1, { to: 2400, a: .04, q: .7 }); },
  reveal: (S, o = {}) => { S.air(0, .34, 700, .17, { to: 3000, a: .07, q: .6, wet: .35 }); for (let i = 0; i < Math.min(5, o.n || 3); i++) S.pluck(74 + PENTA[(i * 2) % 5], .03 + i * .05, .13, { d: .6, bright: .2, wet: .5 }); },
  end: S => { S.thump(52, 0, .6, .3); S.bell(55, 0, .13, { d: 1.6 }); S.wood(67, .02, .24); S.wood(62, .12, .22); },
  turn: S => { S.wood(67, 0, .28); S.wood(74, .1, .28); S.bell(79, .2, .12, { d: 1.2 }); },
  win: S => { FX.capture(S); [72, 76, 79, 84, 88, 91].forEach((n, i) => { S.wood(n, .9 + i * .11, .28); S.bell(n, .9 + i * .11, .07); }); S.thump(44, 1.6, .9, .5); [60, 64, 67, 72].forEach(n => S.osc(hz(n), 1.6, 1.4, .07, { type: 'sawtooth', lp: 900, lpTo: 2600, a: .04, wet: .5 })); },
  lose: S => { [67, 65, 62, 57, 50].forEach((n, i) => S.wood(n, i * .2, .3)); S.thump(40, 1, .8, .6); S.flute(50, .9, 1.3, .12); },
};

// loudness balance, measured with test/audio.html.js
export const TRIM = { tap: 4.6, open: 1.9, no: 1.4, select: 1, leap: 5.2, land: 4.2, swing: 5.6, bow: 7, sling: .9, spell: 2.4, hit: 2.6, die: 2.6, drop: 1.5, hammer: 1.3, burn: 1.6, harvest: 2.6, pop1: 2.3, coin: 1.5, heal: 2.3, promote: 1.2, capture: .65, level: 1.8, tech: 1.6, haunt: 1.1, sail: 2.1, splash: 2.4, cannon: 1, sink: 1.2, rise: 1.6, grave: 1.3, split: 1.6, join: .85, bite: 2, roar: 1.1, noose: 1.7, quake: .9, cloud: 3.4, reveal: 3.2, end: 1.2, turn: 1.1, win: .65, lose: .6 };
export const MIX = { kacha: .56, hemman: .44, saharin: .5, hedprai: .8, takhon: .52, phidip: .64, rachan: .55, jamlaeng: .6, yantra: .58, phran: .56 };
export function fire(S, n, o) { const g = S.ac.createGain(); S.trim = g.gain.value = TRIM[n] ?? 1; g.connect(S.bus); S.dst = g; try { FX[n]?.(S, o); } finally { S.dst = null; S.trim = 1; } }

const AMB = {                         // [wind colour, level, small life sounds]
  kacha: [520, .05, (S, p) => { const f = R(2600, 3900); for (let i = 0; i < 3; i++) S.osc(f * R(.95, 1.1), i * .11, .07, .035, { to: f * 1.35, pan: p, wet: .5 }); }],
  hemman: [300, .13, (S, p) => S.osc(420, 0, 1.6, .02, { to: 610, a: .5, vib: .01, pan: p, wet: .8 })],
  saharin: [420, .1, (S, p) => { for (let i = 0; i < 6; i++) S.air(i * .05, .025, 4600, .04, { q: 9, pan: p }); }],
  hedprai: [600, .035, (S, p) => { for (const t of [0, .16]) S.osc(155, t, .1, .06, { type: 'square', lp: 900, to: 205, pan: p, wet: .35 }); }],
  phidip: [270, .11, (S, p) => { for (let i = 0; i < 3; i++) S.osc(R(610, 680), i * .3, .17, .045, { type: 'sawtooth', lp: 1500, to: 430, vib: .05, pan: p, wet: .6 }); }],     // crows
  rachan: [480, .06, (S, p) => { if (Math.random() < .5) S.osc(118, 0, .7, .05, { type: 'sawtooth', lp: 420, to: 92, a: .12, vib: .02, pan: p, wet: .4 }); else for (let i = 0; i < 5; i++) S.air(i * .06, .03, 5200, .03, { q: 9, pan: p }); }],      // a buffalo, or cicadas
  yantra: [420, .06, (S, p) => S.bell([79, 82, 86][Math.floor(Math.random() * 3)], 0, .035, { d: 2.4, pan: p, wet: .6 })],      // wind bells in the mist
  phran: [460, .07, (S, p) => { if (Math.random() < .5) S.osc(196, 0, 1.3, .035, { to: 262, a: .3, vib: .02, pan: p, wet: .8 }); else for (let i = 0; i < 4; i++) S.air(i * .09, .05, R(2600, 3600), .03, { q: 4, pan: p }); }],      // a far howl, or dry leaves
  jamlaeng: [560, .06, (S, p) => { for (let i = 0; i < 3; i++) S.osc(R(700, 1100), i * .16, .06, .04, { to: R(1300, 1700), pan: p, wet: .5 }); }],      // water drops
  takhon: [360, .08, (S, p) => S.osc(R(480, 700), 0, 1.3, .022, { to: R(300, 460), a: .4, vib: .03, pan: p, wet: .9 })],
};

// ------------------------------------------------------------ player
const mood = new Mood(); let S = null, theme = 'kacha', place = 'kacha', step = 0, next = 0, wind = null, life = 6;
const get = (k, d) => localStorage.getItem(k) ?? d, st = { mute: get('dl-mute', '0') === '1', music: get('dl-music', '1') === '1', voice: get('dl-voice', '1') === '1' };
export const muted = () => st.mute, musicOn = () => st.music;
export function unlock() {
  if (!S) { const A = window.AudioContext || window.webkitAudioContext; if (!A) return; const ac = new A(); S = synth(ac); S.out.disconnect(); S.vol = ac.createGain(); S.vol.gain.value = st.mute ? 0 : .92; S.out.connect(S.vol).connect(ac.destination); S.mus.gain.value = st.music ? MIX[theme] : 0;
    const n = ac.createBufferSource(), b = ac.createBuffer(1, ac.sampleRate * 4, ac.sampleRate), d = b.getChannelData(0); let p = 0; for (let i = 0; i < d.length; i++) { p += (Math.random() * 2 - 1 - p) * .2; d[i] = p * Math.min(1, i / 4000, (d.length - i) / 4000); } const q = ac.createBiquadFilter(), g = ac.createGain(), l = ac.createOscillator(), lg = ac.createGain(); n.buffer = b; n.loop = true; q.type = 'lowpass'; g.gain.value = 0; l.frequency.value = .11; lg.gain.value = 110; l.connect(lg).connect(q.frequency); n.connect(q).connect(g).connect(S.amb); n.start(); l.start(); wind = { q, g }; setPlace(place, true);
    setInterval(tick, 90); }
  if (S.ac.state === 'suspended') S.ac.resume();
}
export function toggleMute() { st.mute = !st.mute; localStorage.setItem('dl-mute', st.mute ? '1' : '0'); if (S) S.vol.gain.setTargetAtTime(st.mute ? 0 : .92, S.ac.currentTime, .05); return st.mute; }
export function toggleMusic() { st.music = !st.music; localStorage.setItem('dl-music', st.music ? '1' : '0'); if (S) S.mus.gain.setTargetAtTime(st.music ? MIX[theme] : 0, S.ac.currentTime, .3); return st.music; }
// ------------------------------------------------------------ Thai voices: short lines for the ghosts and the giants
const spoken = new Map(); export const voiceOn = () => st.voice, toggleVoice = () => { st.voice = !st.voice; localStorage.setItem('dl-voice', st.voice ? '1' : '0'); return st.voice; };
export async function loadVoice(ac, k, i) { const id = k + i; if (!spoken.has(id)) spoken.set(id, ac.decodeAudioData(Uint8Array.from(atob(VOICE[k][i]), c => c.charCodeAt(0)).buffer)); return spoken.get(id); }
/** t: seconds from now. The music steps back while someone talks. */
export function speak(S, buf, o = {}, level = null) {
  const t = S.ac.currentTime + (S.at || 0) + (o.t || 0), s = S.ac.createBufferSource(), g = S.ac.createGain(), p = S.ac.createStereoPanner(); s.buffer = buf; g.gain.value = 2.2; p.pan.value = (o.pan || 0) * .6; s.connect(g).connect(p).connect(S.out); s.start(t);
  if (level !== null) { S.bus.gain.setTargetAtTime(.45, t, .05); S.bus.gain.setTargetAtTime(1, t + buf.duration, .2); }      // hits were twice as loud as the words
  if (level) { S.mus.gain.setTargetAtTime(level * .45, t, .06); S.mus.gain.setTargetAtTime(level, t + buf.duration, .3); }
}
let talk = -99, until = -99; const turnOf = {}, lasts = k => i => VOICE[k][i].length * .75 / RATE;
/** chance: how often to answer. Nobody interrupts and nobody repeats the same line twice in a row. */
export function say(k, { chance = 1, pan = 0, gap = 5, hold = 0 } = {}) {      // hold: seconds the line may wait for the one before it
  if (!VOICE[k]) k = k.replace('!', ''); const L = VOICE[k], now = performance.now() / 1000, t = Math.max(0, until + .3 - now); if (!L || !st.voice || st.mute || document.hidden || t > hold || !hold && now - talk < gap || Math.random() > chance) return; talk = now;
  const i = turnOf[k] = ((turnOf[k] ?? Math.floor(Math.random() * L.length) - 1) + 1) % L.length; until = now + t + lasts(k)(i); window.__sfx?.('~say', { k, i, pan, t });
  if (S && S.ac.state === 'running') loadVoice(S.ac, k, i).then(b => speak(S, b, { pan, t }, st.music ? MIX[theme] : 0)).catch(e => console.warn('voice', k, e));
}
export function setTheme(t) { if (t !== theme) { theme = t; step = 0; if (S && st.music) S.mus.gain.setTargetAtTime(MIX[t], S.ac.currentTime, .3); } }
export function setPlace(b, now) { if (b === place && !now) return; place = b; if (!wind) return; const [f, v] = AMB[b]; wind.q.frequency.setTargetAtTime(f, S.ac.currentTime, .8); wind.g.gain.setTargetAtTime(v * 4, S.ac.currentTime, .8); }
function tick() {
  if (document.hidden || st.mute || S.ac.state !== 'running') { next = 0; return; } const now = S.ac.currentTime; if (next < now) next = now + .08;
  while (next < now + .3) { next += st.music ? bar(S, theme, step++, next - now, mood.at(now)) : .2; }
  life -= .09; if (life < 0) { life = R(3.5, 9); AMB[place][2](S, R(-.7, .7)); }
}
let last = {}; export function sfx(n, o) { window.__sfx?.(n, o); if (!S || st.mute || document.hidden || S.ac.state !== 'running') return; const t = S.ac.currentTime; if (t - (last[n] ?? -1) < .028) return; last[n] = t; mood.feel(n, t); try { fire(S, n, o); } catch (e) { console.warn('sfx', n, e); } }
