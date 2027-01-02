// The score. Every tribe has three melodies (a, b, c), two solo instruments and its own drums. They are laid out in a
// 32-bar form; each round changes key, bar order and instrument, and small ornaments never fall in the same place twice.
const _ = null, hz = n => 440 * 2 ** ((n - 69) / 12), h = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
const m = S => ({ bus: S.mus });

// solo instruments: (synth, note, time, volume)
const ranat = (S, n, t, v) => { S.wood(n + 12, t, v * .7, { ...m(S), d: .3 }); S.wood(n, t, v * .5, { ...m(S), d: .34 }); };
const khim = (S, n, t, v) => { S.pluck(n + 12, t, v * .5, { ...m(S), d: 1, bright: .9 }); S.pluck(n + 12.08, t + .012, v * .3, { ...m(S), d: .9, bright: .8 }); };
const khlui = (S, n, t, v) => S.flute(n + 12, t, .5, v * .42, m(S));
const horn = (S, n, t, v) => { S.osc(hz(n), t, .9, v * .3, { type: 'sawtooth', lp: 520, a: .07, ...m(S), wet: .6 }); S.osc(hz(n + 12), t, .7, v * .14, { a: .05, ...m(S), wet: .6 }); };
const ice = (S, n, t, v) => { S.bell(n + 24, t, v * .16, { ...m(S), d: 1.5 }); S.osc(hz(n + 12), t, .5, v * .16, { a: .02, ...m(S), wet: .7 }); };
const oud = (S, n, t, v) => S.pluck(n + 12, t, v * .62, { ...m(S), d: .8, bright: .75 });
const ney = (S, n, t, v) => { S.flute(n + 12, t, .42, v * .4, { ...m(S), vib: .015 }); S.air(t, .2, hz(n + 24), v * .2, { q: 5, a: .03, ...m(S), wet: .4 }); };
const kalimba = (S, n, t, v) => S.pluck(n + 12, t, v * .6, { ...m(S), d: 1.1, bright: .12 });
const ocarina = (S, n, t, v) => { S.osc(hz(n + 12), t, .34, v * .34, { a: .03, vib: .006, ...m(S), wet: .45 }); S.osc(hz(n + 24), t, .2, v * .06, { a: .03, ...m(S), wet: .4 }); };
const pi = (S, n, t, v) => { S.osc(hz(n + 12), t, .36, v * .13, { type: 'square', lp: 2100, a: .025, vib: .012, ...m(S), wet: .4 }); S.osc(hz(n + 12) * 1.004, t, .36, v * .09, { type: 'sawtooth', lp: 1700, a: .03, ...m(S), wet: .4 }); };
const organ = (S, n, t, v) => { S.osc(hz(n), t, .62, v * .22, { type: 'square', lp: 1300, a: .02, ...m(S), wet: .55 }); S.osc(hz(n + 12), t, .5, v * .13, { a: .02, ...m(S), wet: .55 }); S.osc(hz(n - 12), t, .7, v * .2, { a: .03, ...m(S), wet: .5 }); };
const harpsi = (S, n, t, v) => { S.pluck(n + 12, t, v * .5, { ...m(S), d: .7, bright: 1 }); S.pluck(n + 24, t, v * .2, { ...m(S), d: .5, bright: 1 }); };

export const TH = {
  kacha: { bpm: 100, root: 60, scale: [0, 2, 4, 7, 9], keys: [0, 5, -2, 3], solo: [ranat, khim, khlui],
    a: { bass: [0, 0, -5, -3], lead: [[4, _, 5, _, 7, _, 5, 4, 2, _, 4, _, 5, _, _, _], [7, _, 9, _, 7, 5, 4, _, 5, _, 4, 2, 0, _, _, _], [2, _, 4, _, 5, _, 4, 2, 0, _, 2, _, 4, _, 5, _], [4, 5, 7, _, 5, _, 4, _, 2, _, 0, _, 0, _, _, _]] },
    b: { bass: [-3, -5, 0, -5], lead: [[7, _, _, 5, 7, _, 9, _, 10, _, 9, 7, 5, _, _, _], [4, _, _, 2, 4, _, 5, _, 7, _, _, _, _, _, 5, 7], [9, _, 10, 9, 7, _, 5, _, 7, _, 5, 4, 2, _, _, _], [0, _, 2, 4, 5, _, 4, 2, 5, _, _, _, 4, _, _, _]] },
    c: { bass: [-3, -8, -5, 0], lead: [[5, _, _, _, 7, _, _, _, 9, _, _, 7, 5, _, _, _], [4, _, _, _, 5, _, _, 4, 2, _, _, _, _, _, _, _], [0, _, _, 2, 4, _, _, _, 7, _, _, 5, 4, _, _, _], [5, _, 4, _, 2, _, _, _, 0, _, _, _, _, _, _, _]] },
    drum: (S, i, t) => { if (i % 8 === 0) S.bell(100, t, .035, { ...m(S), d: .7 }); if (i % 8 === 4) S.bell(98, t, .03, { ...m(S), d: .07, wet: .05 }); if ([0, 6, 10].includes(i)) S.thump(i ? 92 : 66, t, .3, .16, m(S)); } },
  hemman: { bpm: 80, root: 50, scale: [0, 3, 5, 7, 10], keys: [0, 3, -2, 5], solo: [horn, ice, khlui],
    a: { bass: [0, -2, 3, -5], lead: [[5, _, _, _, 7, _, _, 6, 5, _, _, _, 3, _, _, _], [4, _, _, _, 5, _, 4, _, 2, _, _, _, _, _, _, _], [5, _, _, 7, 8, _, _, _, 7, _, 5, _, 4, _, _, _], [2, _, _, _, 3, _, 2, _, 0, _, _, _, _, _, _, _]] },
    b: { bass: [3, -2, 0, -5], lead: [[7, _, 8, _, 10, _, _, 8, 7, _, 6, _, 7, _, _, _], [5, _, 6, _, 7, _, _, 5, 4, _, _, _, _, _, 4, 5], [6, _, _, 7, 8, _, 7, _, 6, _, 5, _, 4, _, _, _], [5, _, 4, _, 3, _, _, 2, 5, _, _, _, _, _, _, _]] },
    c: { bass: [-4, 3, -2, 0], lead: [[8, _, _, _, _, _, 7, _, 5, _, _, _, _, _, _, _], [7, _, _, _, _, _, 5, _, 4, _, _, _, _, _, _, _], [5, _, _, _, 6, _, _, _, 8, _, _, _, 7, _, _, _], [5, _, _, _, _, _, _, _, _, _, _, _, _, _, _, _]] },
    drum: (S, i, t) => { if (i === 0 || i === 7) S.thump(48, t, .5, .32, { ...m(S), wet: .4 }); if (i === 12) S.bell(86, t, .03, { ...m(S), d: 1.8 }); } },
  saharin: { bpm: 108, root: 50, scale: [0, 1, 4, 5, 7, 8, 10], keys: [0, 5, 2, -3], solo: [oud, ney, harpsi],
    a: { bass: [0, 0, 5, 1], lead: [[7, _, 8, 7, 6, _, 4, _, 5, _, 4, _, _, _, 2, _], [4, _, 5, 4, 2, _, 1, _, 2, _, _, _, _, _, _, _], [7, 8, 9, _, 8, 7, 6, _, 7, _, 5, _, 4, _, _, _], [4, 2, 1, _, 2, 1, 0, _, 0, _, _, _, _, _, _, _]] },
    b: { bass: [5, 1, 0, 1], lead: [[9, _, _, 8, 9, 10, 9, _, 8, _, 7, _, 8, _, _, _], [7, _, _, 6, 7, 8, 7, _, 5, _, 4, _, 5, _, _, _], [4, _, 5, _, 7, _, 8, _, 9, 8, 7, 8, 7, _, _, _], [5, 4, 2, _, 4, 2, 1, _, 0, _, _, 1, 2, _, _, _]] },
    c: { bass: [-2, 0, 1, 0], lead: [[11, _, _, _, 10, _, 9, _, 8, _, _, _, 7, _, _, _], [8, _, _, 7, 6, _, _, _, 7, _, _, _, _, _, _, _], [9, _, _, 8, 7, _, 6, _, 5, _, _, _, 4, _, _, _], [2, _, 1, _, 2, _, 4, _, 0, _, _, _, _, _, _, _]] },
    drum: (S, i, t) => { if ([0, 6, 8].includes(i)) S.thump(74, t, .36, .15, m(S)); if ([3, 10, 12, 14].includes(i)) S.air(t, .035, 2700, .13, { ...m(S), wet: .1 }); } },
  hedprai: { bpm: 96, root: 65, scale: [0, 2, 4, 7, 9], keys: [0, -5, 2, -3], solo: [kalimba, ocarina, ranat],
    a: { bass: [0, 4, -5, 2], lead: [[0, _, 2, _, 4, _, _, 5, _, _, 4, _, 2, _, _, _], [4, _, _, 5, 7, _, 5, _, 4, _, _, _, _, _, _, _], [0, _, 4, _, 2, _, _, 4, _, _, 5, _, 7, _, _, _], [5, _, 4, _, 2, _, 0, _, _, _, _, _, 0, _, 2, _]] },
    b: { bass: [-3, 2, -5, 0], lead: [[5, 7, 5, _, 4, _, 5, _, 7, _, _, 5, 4, _, _, _], [2, 4, 2, _, 0, _, 2, _, 4, _, _, _, 5, _, _, _], [7, _, 5, 7, 9, _, 7, _, 5, _, 4, 5, 7, _, _, _], [4, _, 2, _, 4, 2, 0, _, 2, _, _, _, _, _, _, _]] },
    c: { bass: [2, -3, -5, -5], lead: [[4, _, _, _, _, _, 7, _, _, _, 5, _, _, _, _, _], [2, _, _, _, _, _, 5, _, _, _, 4, _, _, _, _, _], [0, _, _, 2, _, _, 4, _, _, 5, _, _, 7, _, _, _], [9, _, _, 7, _, _, 5, _, 4, _, _, _, _, _, _, _]] },
    drum: (S, i, t) => { if ([0, 7, 10].includes(i)) S.wood(i ? 79 : 67, t, .1, { ...m(S), d: .08 }); if (i === 8) S.thump(84, t, .22, .12, m(S)); } },
  takhon: { bpm: 94, root: 57, scale: [0, 3, 5, 7, 10], keys: [0, 5, -2, 3], solo: [khlui, pi, ranat],
    a: { bass: [0, 0, -2, -4], lead: [[5, _, _, 6, 7, _, _, _, 5, _, 4, _, 2, _, _, _], [4, _, _, _, 2, _, 3, _, 0, _, _, _, _, _, _, _], [7, _, _, 8, 7, _, 5, _, 4, _, _, 5, 4, _, _, _], [2, _, 3, _, 2, _, 0, _, 0, _, _, _, _, _, _, _]] },
    b: { bass: [3, 0, -2, 0], lead: [[5, 5, 7, _, 5, 5, 4, _, 5, 7, 8, _, 7, _, _, _], [8, 8, 7, _, 5, 7, 5, _, 4, 5, 4, _, 2, _, _, _], [2, _, 4, 5, 7, _, 5, 4, 5, _, _, _, 7, _, 8, _], [7, 5, 4, _, 5, 4, 2, _, 0, _, 2, _, 0, _, _, _]] },
    c: { bass: [-4, -2, 3, 0], lead: [[10, _, _, _, 8, _, _, 7, 8, _, _, _, _, _, _, _], [7, _, _, _, 5, _, _, 4, 5, _, _, _, _, _, _, _], [8, _, _, 7, 5, _, _, _, 4, _, _, 5, 7, _, _, _], [5, _, _, _, 4, _, 2, _, 0, _, _, _, _, _, _, _]] },
    drum: (S, i, t) => { if (i === 0) for (const k of [45, 52]) S.osc(hz(k), t, 2.2, .035, { type: 'square', lp: 480, a: .4, ...m(S), wet: .4 }); if ([0, 3, 8, 11].includes(i)) S.thump(i % 8 ? 96 : 60, t, .3, .18, m(S)); if (i === 14) S.bell(95, t, .03, { ...m(S), d: .5 }); } },
  // long drums, small cymbals and a marching tune from the rice fields
  rachan: { bpm: 112, root: 55, scale: [0, 2, 4, 7, 9], keys: [0, 5, 2, -3], solo: [pi, ranat, khim],
    a: { bass: [0, 0, 4, -5], lead: [[5, _, 5, 7, 5, _, 4, _, 2, _, 4, _, 5, _, _, _], [7, _, 7, 9, 7, _, 5, _, 4, _, 5, _, 7, _, _, _], [9, _, 7, _, 5, 7, 5, 4, 5, _, _, 4, 2, _, _, _], [4, _, 2, _, 0, _, 2, 4, 5, _, 5, _, 5, _, _, _]] },
    b: { bass: [-3, 2, -5, 0], lead: [[9, 9, _, 7, 9, _, 10, _, 9, _, 7, _, 5, _, _, _], [7, 7, _, 5, 7, _, 9, _, 7, _, 5, _, 4, _, _, _], [5, 5, _, 4, 5, _, 7, _, 9, _, 10, _, 12, _, _, _], [10, _, 9, _, 7, _, 5, _, 7, _, _, _, 5, _, _, _]] },
    c: { bass: [0, -3, 2, -5], lead: [[2, _, _, _, 4, _, _, 5, 7, _, _, _, 5, _, _, _], [4, _, _, _, 5, _, _, 4, 2, _, _, _, _, _, _, _], [5, _, _, _, 7, _, _, 9, 10, _, _, _, 9, _, _, _], [7, _, _, 5, 4, _, _, _, 5, _, _, _, _, _, _, _]] },
    drum: (S, i, t) => { if ([0, 3, 6, 8, 11].includes(i)) S.thump(i === 0 ? 58 : i === 8 ? 66 : 96, t, i % 8 ? .24 : .38, i % 8 ? .1 : .2, m(S)); if (i % 4 === 2) S.bell(103, t, .028, { ...m(S), d: .12, wet: .05 }); if (i === 14) S.bell(101, t, .03, { ...m(S), d: .6 }); } },
  // a bright raised fourth and water-like ripples
  jamlaeng: { bpm: 92, root: 57, scale: [0, 2, 4, 6, 7, 9, 11], keys: [0, 5, -2, 3], solo: [khlui, ice, khim],
    a: { bass: [0, 2, -3, -5], lead: [[7, _, _, 6, 4, _, 6, _, 7, _, _, _, 9, _, _, _], [8, _, _, 7, 6, _, 4, _, 6, _, _, _, _, _, _, _], [4, _, 6, _, 7, _, _, 9, 11, _, _, _, 9, _, _, _], [7, _, 6, _, 4, _, 2, _, 4, _, _, _, _, _, _, _]] },
    b: { bass: [-3, 2, 0, -5], lead: [[11, _, 10, 11, 9, _, _, _, 7, _, 9, _, 8, _, _, _], [9, _, 8, 9, 7, _, _, _, 6, _, 7, _, 4, _, _, _], [2, _, 4, _, 6, _, 7, _, 9, _, 11, _, 13, _, _, _], [12, _, 11, _, 9, _, 7, _, 7, _, _, _, _, _, _, _]] },
    c: { bass: [2, 0, -3, 0], lead: [[14, _, _, _, _, _, 13, _, 11, _, _, _, _, _, _, _], [9, _, _, _, 11, _, _, _, 10, _, _, _, _, _, _, _], [7, _, _, 9, 8, _, _, _, 6, _, _, 7, 4, _, _, _], [7, _, _, _, _, _, _, _, _, _, _, _, _, _, _, _]] },
    drum: (S, i, t) => { if ([0, 4, 7, 10, 13].includes(i)) S.pluck(81 + [0, 7, 4, 11, 7][[0, 4, 7, 10, 13].indexOf(i)], t, .06, { ...m(S), d: .9, bright: .3 }); if (i === 0) S.thump(62, t, .26, .2, m(S)); if (i === 10) S.wood(76, t, .07, { ...m(S), d: .1 }); } },
  // driving five-note theme: plucked strings over drums, answered by temple bells
  yantra: { bpm: 118, root: 52, scale: [0, 2, 3, 7, 8], keys: [0, 3, -2, 5], solo: [khim, pi, harpsi],
    a: { bass: [0, 0, -2, 3], lead: [[5, _, 5, 6, _, 5, 3, _, 5, _, _, 7, 6, _, 5, _], [3, _, 3, 5, _, 3, 2, _, 0, _, _, 2, 3, _, _, _], [5, _, 5, 6, _, 8, 7, _, 10, _, _, 8, 7, _, 6, _], [7, _, 6, _, 5, _, 3, 2, 5, _, _, _, 5, _, _, _]] },
    b: { bass: [3, -2, 0, -4], lead: [[10, _, _, 8, 10, _, 11, _, 10, _, 8, _, 7, _, _, _], [8, _, _, 7, 8, _, 10, _, 7, _, 5, _, 6, _, _, _], [5, 6, 7, _, 5, 6, 8, _, 7, 8, 10, _, 12, _, _, _], [11, _, 10, _, 8, _, 7, _, 5, _, _, 3, 5, _, _, _]] },
    c: { bass: [0, -4, 3, -2], lead: [[12, _, _, _, _, _, 10, _, 11, _, _, _, _, _, _, _], [8, _, _, _, _, _, 7, _, 10, _, _, _, _, _, _, _], [5, _, _, 7, _, _, 8, _, 10, _, _, 8, _, _, 7, _], [5, _, _, _, _, _, _, _, 5, _, 6, _, 7, _, 8, _]] },
    drum: (S, i, t) => { if ([0, 3, 6, 10, 12].includes(i)) S.thump(i ? 84 : 52, t, i ? .26 : .45, i ? .1 : .24, m(S)); if (i % 4 === 2) S.air(t, .03, 4200, .09, { ...m(S), wet: .1 }); if (i === 8) S.bell(74, t, .035, { ...m(S), d: 1.6 }); } },
  // harmonic minor over a tolling bell
  phidip: { bpm: 88, root: 57, scale: [0, 2, 3, 5, 7, 8, 11], keys: [0, 5, -4, 3], solo: [organ, harpsi, horn],
    a: { bass: [0, -4, 3, -5], lead: [[4, _, _, 5, 4, _, 2, _, 3, _, _, _, 1, _, _, _], [2, _, _, 3, 2, _, 0, _, -1, _, _, _, _, _, _, _], [4, _, _, 7, 6, _, 7, _, 9, _, 8, _, 7, _, _, _], [5, _, 4, _, 3, _, 1, _, 0, _, _, _, _, _, _, _]] },
    b: { bass: [5, 0, -5, 0], lead: [[7, _, 9, _, 8, 7, 6, _, 7, _, 4, _, 5, _, _, _], [4, _, 7, _, 6, 5, 4, _, 5, _, 2, _, 4, _, _, _], [3, 4, 5, _, 4, 3, 2, _, 3, _, 1, _, 2, 3, 4, _], [6, _, 7, _, 8, _, 6, _, 7, _, _, _, _, _, _, _]] },
    c: { bass: [-4, 3, 5, -5], lead: [[9, _, _, _, _, _, 8, _, 7, _, _, _, _, _, _, _], [9, _, _, _, 10, _, 9, _, 7, _, _, _, _, _, _, _], [8, _, _, _, 7, _, 5, _, 3, _, _, _, 5, _, _, _], [6, _, _, _, _, _, 4, _, 6, _, _, _, _, _, _, _]] },
    drum: (S, i, t) => { if (i === 0) { S.bell(45, t, .06, { ...m(S), d: 2.6 }); S.thump(50, t, .4, .3, m(S)); } if (i === 8) S.thump(58, t, .25, .2, m(S)); if (i % 4 === 2) S.wood(86, t, .05, { ...m(S), d: .05 }); } },
};

// [melody, solo instrument, options] for each group of four bars
const FORM = [['a', 0, {}], ['a', 0, { echo: 1 }], ['b', 1, { pad: 1 }], ['a', 1, { third: 1 }], ['c', 2, { pad: 1, thin: 1 }], ['b', 0, { echo: 1 }], ['a', 2, { third: 1, pad: 1 }], ['c', 1, { arp: 1 }]];
const ORDER = [[0, 1, 2, 3], [2, 1, 0, 3], [0, 3, 2, 1], [2, 3, 0, 1]];

/** plays sixteenth-note k; mood is { war, sea } from 0 to 1. Returns its length in seconds. */
export function bar(S, name, k, t0, mood = {}) {
  const M = TH[name], s16 = 60 / M.bpm / 4, i = k % 16, b = Math.floor(k / 16), round = Math.floor(b / 32), at = b % 32, g = Math.floor(at / 4), [part, ins, o] = FORM[g], P = M[part], q = b % 4, war = mood.war || 0, sea = mood.sea || 0;
  const key = M.keys[round % 4], root = M.root + key, len = M.scale.length, nt = d => root + M.scale[((d % len) + len) % len] + 12 * Math.floor(d / len), line = P.lead[(round ? ORDER[(round + g) % 4] : ORDER[0])[q]], play = M.solo[(ins + round) % 3], low = Math.max(31, root - 24 + P.bass[q]), v = .26 + (i % 4 ? 0 : .05);
  // rhythm: thin in the quiet group, a fill at the end of each group, driving when there is fighting
  if (!o.thin || i % 8 === 0 || war > .4) M.drum(S, i, t0);
  if (q === 3 && i > 11 && !o.thin) S.thump(70 + (i - 12) * 9, t0, .2 + (i - 12) * .03, .1, m(S));
  if (war > .3) { if (i % 4 === 0) S.thump(i % 8 ? 78 : 54, t0, .34 * war, .16, m(S)); if (i % 2) S.air(t0, .03, 4200, .09 * war, { q: 1.5, ...m(S), wet: .05 }); if ([3, 6, 11, 14].includes(i)) S.thump(104, t0, .2 * war, .08, m(S)); }
  // bass
  if (i === 0 || i === 10) S.pluck(low + (i ? 7 : 0), t0, i ? .16 : .26, { ...m(S), d: 1.3, bright: .15 }); else if (war > .4 && i % 4 === 0 || q % 2 && i === 6) S.pluck(low + (i === 12 ? 12 : 0), t0, .15, { ...m(S), d: .5, bright: .3 });
  // harmony
  if (o.pad && i === 0) for (const n of [low + 12, low + 19]) S.osc(hz(n), t0, s16 * 13, .034, { type: 'sawtooth', lp: 620, lpTo: 380, a: s16 * 3, ...m(S), wet: .6 });
  if ((o.arp || sea > .4) && i % 2 === 0) { const a = [0, 7, 12, 7, 12, 19, 12, 7][i / 2]; S.pluck(low + 24 + a, t0, (o.arp ? .1 : .05) + .07 * sea * (.6 + .4 * Math.sin(i / 16 * 6.283)), { ...m(S), d: 1.1, bright: .3 }); }
  if (sea > .4 && i === 0) S.air(t0, s16 * 15, 520, .1 * sea, { to: q % 2 ? 380 : 900, a: s16 * 6, q: .6, ...m(S), wet: .3 });
  // melody with an echo, a second voice, and passing ornaments
  const n = line[i]; if (n !== _) {
    play(S, nt(n), t0, v); const r = h(k, round + 3);
    if (o.third) play(S, nt(n - 2), t0, .1);
    if (r < .16 && line[(i + 1) % 16] === _) play(S, nt(n + (r < .08 ? 1 : -1)), t0 + s16 * .5, .11);
    if (r > .9 && i % 4 === 0) play(S, nt(n) + 12, t0 + s16, .09);
  } else if (o.echo && i > 1 && line[i - 2] !== _ && h(k, 7) < .5) M.solo[(ins + round + 1) % 3](S, nt(line[i - 2]) + 12, t0, .09);
  return s16;
}

/** listens to the sound effects and remembers how much fighting or sailing there has been lately */
export class Mood {
  constructor() { this.t = 0; this.w = 0; this.s = 0; }
  cool(t) { const d = Math.max(0, t - this.t); this.w *= Math.exp(-d / 9); this.s *= Math.exp(-d / 14); this.t = t; }
  feel(n, t) { this.cool(t); if (n === 'hit' || n === 'cannon' || n === 'roar') this.w = Math.min(1.6, this.w + .4); if (['sail', 'splash', 'cannon', 'sink'].includes(n)) this.s = Math.min(1.6, this.s + .5); }
  at(t) { this.cool(t); return { war: Math.min(1, this.w), sea: Math.min(1, this.s) }; }
}
