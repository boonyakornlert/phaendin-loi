// The promo trailer: hand-staged scenes in the real game engine, with Canva lettering on top. Built and filmed by promo/record.mjs.
import '../game/src/style.css';
import './promo.css';
import { View } from '../game/src/view.js';
import { TRIBES, unitDef } from '../game/src/rules.js';
import * as audio from '../game/src/audio.js';
import keyart from './img/keyart.jpg'; import logo from './img/logo.png'; import plate from './img/plate.png'; import ribbon from './img/ribbon.png'; import button from './img/button.png';
import h1 from './img/head-build.png'; import h2 from './img/head-train.png'; import h3 from './img/head-sea.png'; import h4 from './img/head-dead.png';
import n1 from './img/name-kacha.png'; import n2 from './img/name-hemman.png'; import n3 from './img/name-saharin.png'; import n4 from './img/name-hedprai.png'; import n5 from './img/name-takhon.png'; import n6 from './img/name-phidip.png';
window.__audio = audio; const NAMES = { kacha: n1, hemman: n2, saharin: n3, hedprai: n4, takhon: n5, phidip: n6 };
audio.FX.boom = S => { S.thump(46, 0, 1.1, .7, { wet: .5 }); S.air(0, .5, 300, .5, { type: 'lowpass', wet: .6 }); }; audio.FX.whoosh = S => { S.air(0, .42, 500, .3, { a: .22, to: 3200, q: .7, wet: .4 }); }; audio.FX.shine = S => { [84, 88, 91, 96].forEach((n, i) => S.bell(n, i * .06, .09, { d: 1.6 })); };

const $ = s => document.querySelector(s), view = new View($('#c'), $('#labels')), T = 2.2, over = $('#over'); view.talk = () => {}; document.body.className = 'playing promo';
const sfx = audio.sfx, vo = (k, i, gain = 1) => window.__vo?.(k, i, gain);

// ---------------------------------------------------------------- staging
let S, takes = 0;
/** rows: . field, f forest, m mountain, ~ shallow, O deep. biome: a tribe, or a function of x,y */
function stage(rows, tribes, biome) {
  const n = rows.length; S = { v: 1, size: n, mode: 'conquest', diff: 'normal', turn: 9, cur: -1, rng: 5, seed: ++takes, nextId: 1, tiles: [], units: [], cities: [], graves: [], fires: [], over: null, limit: 30, players: tribes.map((tribe, id) => ({ id, tribe, human: !id, alive: true, stars: 20, souls: 0, kills: 0, lost: 0, techs: ['climbing', 'organization', 'farming', 'mining'], seen: new Array(n * n).fill(1), pending: [] })) };
  rows.forEach((r, y) => [...r].forEach((c, x) => S.tiles.push({ x, y, t: { f: 'forest', m: 'mountain', '~': 'water', O: 'ocean' }[c] || 'field', biome: typeof biome === 'function' ? biome(x, y) : biome || tribes[0], res: null, b: null, road: false, owner: -1, village: false, ruin: false })));
}
const tile = (x, y) => S.tiles[y * S.size + x];
function city(p, x, y, level, o = {}) { const c = { id: S.nextId++, p, x, y, level, pop: 1, capital: true, capOf: p, wall: false, workshop: false, parks: 0, border: 1, conn: false, name: TRIBES[S.players[p].tribe].cities[0], ...o }; S.cities.push(c); for (let j = -1; j < 2; j++) for (let i = -1; i < 2; i++) { const t = tile(x + i, y + j); if (t && t.owner < 0) t.owner = c.id; } return c; }
function unit(p, type, x, y, o = {}) { const d = unitDef(type, S.players[p].tribe), u = { id: S.nextId++, type, p, x, y, hp: d.hp, max: d.hp, kills: 0, vet: false, mv: false, at: false, fresh: false, home: -1, haunt: false, sick: 0, ...o }; S.units.push(u); return u; }
const open = () => { view.open(S, 0); view.prompts([]); };
const play = (...ev) => view.play(ev), gone = u => { S.units.splice(S.units.indexOf(u), 1); return { e: 'die', u: u.id, x: u.x, y: u.y }; };
const go = (u, ...path) => { const p = [[u.x, u.y], ...path]; [u.x, u.y] = path.at(-1); return play({ e: 'move', u: u.id, path: p }); };
const hit = async (u, d, dmg, far, kill) => { d.hp = Math.max(1, d.hp - dmg); await play({ e: 'attack', u: u.id, d: d.id, dmg, far }); if (kill) await play(gone(d)); };

// ---------------------------------------------------------------- timeline
let now = 0, cues = [], cam = null; const at = (t, f) => cues.push([t, f]), ease = k => k * k * (3 - 2 * k), out = k => 1 - (1 - k) ** 3, cl = v => Math.max(0, Math.min(1, v));
/** camera glide in tiles: [x, y, zoom] to [x, y, zoom] */
const glide = (t, d, a, b, e = ease) => at(t, () => { cam = { t, d, a, b, e }; });
const layers = []; function layer(html, cls, t0, t1, fn) { const e = document.createElement('div'); e.className = cls; e.innerHTML = html; e.style.display = 'none'; over.append(e); layers.push({ e, t0, t1, fn }); return e; }
const slam = (e, k, q) => { const s = k < .16 ? 2.1 - 1.1 * out(k / .16) : 1 + .05 * Math.exp(-(k - .16) * 9) * Math.sin((k - .16) * 40); e.style.transform = `translate(var(--x,0),0) scale(${s + k * .012})`; e.style.opacity = cl(k / .1) * cl(q / .14); };
const rise = (e, k, q) => { e.style.transform = `translate(var(--x,0),${40 * (1 - out(cl(k / .4)))}px)`; e.style.opacity = cl(k / .3) * cl(q / .2); };
const flash = (t, c = '#fff', d = .4) => layer('', 'flash', t, t + d, (e, k) => { e.style.background = c; e.style.opacity = (1 - k / d) ** 2; });
const fade = (t0, t1, a, b) => layer('', 'flash', t0, t1, (e, k) => { e.style.background = '#050a1c'; e.style.opacity = a + (b - a) * cl(k / (t1 - t0)); });
const head = (src, t0, t1, cls = '') => { layer(`<img src="${src}">`, 'head ' + cls, t0, t1, slam); at(t0, () => sfx('boom')); };
const grade = (t, c) => at(t, () => { document.body.dataset.grade = c; }), clean = (t, on) => at(t, () => document.body.classList.toggle('clean', on));
const art = (t0, t1, z0, z1, ox, oy) => layer(`<img src="${keyart}">`, 'art', t0, t1, (e, k) => { const q = k / (t1 - t0); e.firstChild.style.transform = `scale(${z0 + (z1 - z0) * q})`; e.firstChild.style.transformOrigin = `${ox}% ${oy}%`; });

// 1. the world
art(0, 3.4, 1.55, 1.42, 16, 74); art(3.4, 6.2, 1.62, 1.5, 88, 28); art(6.2, 10, 1, 1.07, 50, 55);
fade(0, .9, 1, 0); flash(3.4, '#fff', .22); at(.5, () => vo('p/promo', 0)); at(3.3, () => sfx('whoosh')); at(6.1, () => sfx('boom')); flash(6.2);
layer(`<img src="${logo}">`, 'logo', 6.25, 10, slam); at(6.5, () => sfx('shine')); layer('เกมวางแผนผลัดกันเดิน เหนือก้อนเมฆ', 'tag', 7.1, 10, rise);

// 2. six tribes
const SAYS = { kacha: ['kacha/giant', 1], hemman: ['hemman/giant', 0], saharin: ['saharin/giant', 0], hedprai: ['hedprai/giant', 0], takhon: ['takhon/giant', 0], phidip: ['phidip/giant', 0] }, LEN = 2.55, S0 = 10;
at(9.5, () => vo('p/promo', 1)); let ti = 0;
for (const t of ['kacha', 'hemman', 'saharin', 'hedprai', 'takhon', 'phidip']) {
  const t0 = S0 + ti * LEN + (ti ? .9 : 0), t1 = S0 + (ti + 1) * LEN + .9, side = ti % 2 ? -1 : 1; let g;
  at(t0, () => { stage(['mffmf.fmff', 'fmff.f.ffm', 'ff......ff', 'm........f', 'f........m', '..........', 'f.........', 'f........f', 'mf......ff', 'fm.f...ffm'], [t]); city(0, 4, 4, 5); for (const [x, y, q] of [[2, 5, 'fruit'], [5, 2, 'fruit'], [1, 7, 'crop'], [7, 1, 'crop'], [1, 0, 'animal']]) tile(x, y).res = q; g = unit(0, 'giant', 6, 6); ['warrior', 'archer', 'swordsman', 'defender', 'catapult', 'rider', 'knight'].forEach((k, i) => unit(0, k, ...[[4, 6], [3, 7], [6, 4], [7, 3], [5, 7], [7, 5], [8, 4]][i])); open(); sfx('whoosh'); });
  glide(t0, LEN + 1, side > 0 ? [4.0, 6.0, 5.4] : [6.0, 4.0, 5.4], side > 0 ? [4.4, 5.9, 4.2] : [5.9, 4.4, 4.2], out); clean(t0, true); if (ti) flash(t0, '#fff', .2);
  at(t0 + .35, () => { view.hop(view.units.get(g.id), view.units.get(g.id).g.position.clone(), { h: .9, ms: 260 }); }); at(t0 + .95, () => view.cheer(0, 5, 5)); at(t0 + (ti ? .5 : 2.0), () => vo(...SAYS[t]));
  const e = layer(`<img src="${NAMES[t]}"><div class="plate"><img src="${plate}"><b>${TRIBES[t].title}</b></div>`, 'tribe ' + (side > 0 ? 'l' : 'r'), t0 + .12, t1, slam); at(t0 + .15, () => sfx('hit', { heavy: 1, dmg: 14 })); ti++;
}

// 3. build
const B0 = 26.2; at(B0, () => {
  stage(['f.f..mm.f', '.f....m..', 'f........', '.........', '....f....', '.........', '~........', '~~.......', '~~~~.....'], ['kacha']); const c = city(0, 4, 4, 1); S.units.length = 0; unit(0, 'warrior', 6, 5); for (const [x, y, r] of [[3, 5, 'crop'], [4, 5, 'crop'], [5, 5, 'crop'], [5, 3, 'fruit']]) tile(x, y).res = r; tile(3, 3).t = 'forest'; tile(5, 3).t = 'field'; open();
  const build = (x, y, b, id, pop) => { tile(x, y).b = b; if (b === 'farm') tile(x, y).res = 'crop'; return play({ e: 'build', id, x, y, pop }); }, up = l => { c.level = l; return play({ e: 'level', city: c.id, level: l }); }, born = (k, x, y) => { const u = unit(0, k, x, y); return play({ e: 'spawn', u: u.id }); };
  (async () => { build(4, 5, 'farm', 'farm', 2); await view.tween(260, () => {}); build(3, 5, 'farm', 'farm', 2); await view.tween(260, () => {}); await build(5, 5, 'farm', 'farm', 2); await up(2); build(3, 3, 'lumber', 'lumber', 1); born('archer', 6, 4); await up(3); born('swordsman', 6, 3); born('rider', 7, 4); await up(4); born('catapult', 5, 6); born('knight', 7, 5); await up(5); view.cheer(0, 6, 4); })();
});
glide(B0, 7, [4.3, 4.8, 3.9], [5.1, 4.8, 4.9]); clean(B0, true); flash(B0, '#fff', .25); head(h1, B0 + .25, B0 + 3.3, 'low'); head(h2, B0 + 3.5, B0 + 6.3, 'low'); at(B0 + .5, () => vo('p/promo', 2));

// 4. the sea
const N0 = 32.6; at(N0, () => {
  stage(['mf.~OOO~.f', 'f.~~OOO~~.', '.~~OOOOO~~', '~~OOOOOOO~', '~OOOOOOOOO', '~OOOOOOOOO', '~~OOOOOO~~', '.~~OOOO~~.', 'f.~~OOO~.f', 'mf.~~O~~fm'], ['kacha', 'hemman'], (x, y) => (x + (9 - y) < 9 ? 'kacha' : 'hemman')); city(0, 0, 7, 4); city(1, 9, 1, 4);
  const a = unit(0, 'archer', 2, 7, { boat: 'bomber' }), b = unit(0, 'swordsman', 2, 5, { boat: 'rammer' }), c = unit(0, 'warrior', 4, 7, { boat: 'scout' }), d = unit(0, 'giant', 1, 5), x = unit(1, 'archer', 7, 3, { boat: 'bomber' }), y = unit(1, 'warrior', 5, 2, { boat: 'scout' }), z = unit(1, 'swordsman', 7, 5, { boat: 'rammer' }); open();
  (async () => { go(d, [2, 4], [3, 3]); go(c, [5, 7], [6, 7]); go(a, [3, 6]); go(z, [6, 5]); await go(b, [3, 5], [4, 5], [5, 5]); await hit(a, x, 9, true); hit(b, z, 11, false, true); await view.tween(420, () => {}); await hit(x, c, 6, true); await hit(d, y, 14, false, true); await hit(a, x, 12, true, true); })();
});
glide(N0, 7, [3.2, 5.6, 5.6], [4.7, 4.2, 4.9]); clean(N0, true); flash(N0, '#fff', .25); head(h3, N0 + .3, N0 + 3.4, 'low'); at(N0 + .5, () => vo('p/promo', 3));

// 5. the graveyard wakes
const U0 = 39.6; fade(U0 - .5, U0, 0, 1); fade(U0, U0 + 1.4, 1, 0); let dr, foe = [], kr; at(U0, () => {
  stage(['fm..f..mf', 'f........', 'f........', '.........', 'f........', '.........', '.........', '.........', 'f........'], ['phidip', 'kacha'], 'phidip'); city(0, 2, 2, 5); for (const [x, y] of [[3, 5], [5, 3], [4, 4], [2, 5], [5, 2]]) S.graves.push({ p: 0, x, y, type: 'warrior' }); foe = [unit(1, 'warrior', 7, 6), unit(1, 'defender', 6, 7), unit(1, 'archer', 7, 7), unit(1, 'swordsman', 6, 6), unit(1, 'rider', 7, 5)]; open();
});
grade(U0, 'dead'); glide(U0, 5.4, [2.8, 3.0, 5], [3.9, 3.9, 3.7]); clean(U0, true); at(U0 + .6, () => vo('p/promo', 4));
[['warrior', 4, 4], ['swordsman', 3, 5], ['archer', 5, 3], ['knight', 2, 5], ['defender', 5, 2]].forEach(([k, x, y], i) => at(U0 + 2.1 + i * .33, () => { S.graves = S.graves.filter(g => g.x !== x || g.y !== y); const u = unit(0, k, x, y); play({ e: 'spawn', u: u.id, rise: true }); }));
head(h4, U0 + 2.9, U0 + 5.5, 'low dead');
const K0 = U0 + 5.6; at(K0, () => { kr = unit(0, 'catapult', 3, 4); view.sync(); }); glide(K0, 3, [2.9, 3.9, 3.3], [3.4, 4.3, 3.0]); flash(K0, '#9ff0c4', .25);
at(K0 + .25, () => vo('phidip/split', 0)); at(K0 + 1.15, () => { const h = unit(0, 'head', 4, 5, { half: kr.id }); kr.type = 'husk'; kr.half = h.id; play({ e: 'split', u: kr.id, h: h.id }); });
const D0 = K0 + 3; at(D0, () => { sfx('roar'); dr = unit(0, 'giant', 5, 5); play({ e: 'spawn', u: dr.id, big: true }); }); glide(D0, 1.9, [5, 5, 4.6], [4.8, 4.8, 2.9], out); flash(D0, '#9ff0c4', .3);
at(D0 + .9, () => { sfx('roar'); vo('phidip/giant!', 0); }); glide(D0 + 1.9, 4.2, [5.2, 5.2, 3.5], [5.7, 5.6, 4.2]);
at(D0 + 1.95, async () => { const [a, b, c, d, e] = foe; await hit(dr, c, 18, true); for (const [x, y] of [[7, 7], [6, 7], [7, 6], [8, 7], [7, 8]]) S.fires.push({ x, y, p: 0, t: 2 }); play({ e: 'fire', x: 7, y: 7 }); play(gone(c)); play(gone(a)); await play(gone(b)); const k = S.units.find(u => u.type === 'knight'); hit(dr, d, 21, true, true); });

// 6. the end card
glide(D0 + 3.75, 1.7, [5.7, 5.6, 4.2], [4.55, 4.55, 2.5]); at(D0 + 4.1, () => { sfx("roar"); view.shake = .3; });
const E0 = D0 + 5.5; fade(E0 - .35, E0, 0, 1); art(E0, E0 + 8, 1.0, 1.09, 50, 50); fade(E0, E0 + .5, 1, 0); grade(E0, ''); layer('', 'shade', E0, E0 + 8, () => {});
layer(`<img src="${logo}">`, 'logo end', E0 + .5, E0 + 8, slam); at(E0 + .5, () => sfx('boom')); at(E0 + .8, () => sfx('shine')); at(E0 + 1, () => vo('p/promo', 5));
layer(`<img src="${ribbon}"><b>หกเผ่า หนึ่งผืนฟ้า</b>`, 'rib', E0 + 1.7, E0 + 8, rise); layer(`<img src="${button}"><b>เล่นบนเว็บได้เลย</b>`, 'cta', E0 + 2.5, E0 + 8, (e, k, q) => { rise(e, k, q); if (k > .6) e.style.transform = `translate(var(--x),0) scale(${1 + Math.sin((k - .6) * 4) * .018})`; }); at(E0 + 2.5, () => sfx('tap')); fade(E0 + 7, E0 + 8, 0, 1);
export const LENGTH = E0 + 8;

cues.sort((a, b) => a[0] - b[0]);
window.__promo = { length: LENGTH, scenes: { sea: N0, dead: U0, end: E0 }, music: [[0, 'kacha', {}], [S0, 'kacha', { war: .6 }], [N0, 'saharin', { sea: 1, war: .7 }], [U0, 'phidip', {}], [D0, 'phidip', { war: 1 }], [E0, 'kacha', { war: .6 }]],
  /** move the film on to second t */
  frame(t) {
    now = t; while (cues.length && cues[0][0] <= t) cues.shift()[1](); if (cam && S) { const k = cam.e(cl((t - cam.t) / cam.d)), m = i => cam.a[i] + (cam.b[i] - cam.a[i]) * k; view.goal = null; view.center.set(m(0) * T, 0, m(1) * T); view.zoom = m(2); view.place(); }
    for (const l of layers) { const on = t >= l.t0 && t < l.t1; l.e.style.display = on ? '' : 'none'; if (on) l.fn(l.e, t - l.t0, l.t1 - t); }
  } };
