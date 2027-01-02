// The masters' pocket worlds: the board is left behind and a whole other place takes the screen.
// loom: black and white space sewn together with thread: constellations stitched star to star, and a planet wound from yarn.
//       A duel of one against one happens here while time stands still.
// moon: the same night with a golden crescent and great bells hanging among the stars.
import * as THREE from 'three';
import { sfx } from './audio.js';

const V3 = THREE.Vector3, rnd = s => () => ((s = (s * 48271) % 2147483647) / 2147483647), worlds = {};
const basic = (color, o = 1) => new THREE.MeshBasicMaterial({ color, transparent: o < 1, opacity: o, depthWrite: o === 1, toneMapped: false }), solid = (color, glow = 0) => new THREE.MeshLambertMaterial({ color, emissive: glow, flatShading: true });
const mix = (a, b, k) => a + (b - a) * k, ease = k => (k < .5 ? 2 * k * k : 1 - (-2 * k + 2) ** 2 / 2), out = k => 1 - (1 - k) ** 3;

function sky(top, mid, low) {
  const g = new THREE.SphereGeometry(90, 24, 16), p = g.attributes.position, c = new Float32Array(p.count * 3), A = new THREE.Color(top), B = new THREE.Color(mid), C = new THREE.Color(low), q = new THREE.Color();
  for (let i = 0; i < p.count; i++) { const h = p.getY(i) / 90; q.copy(B).lerp(h > 0 ? A : C, Math.min(1, Math.abs(h) * 1.5)); c.set([q.r, q.g, q.b], i * 3); }
  g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return new THREE.Mesh(g, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide, toneMapped: false, depthWrite: false }));
}
function many(s, geo, m, n, put) { const I = new THREE.InstancedMesh(geo, m, n), o = new THREE.Object3D(); for (let i = 0; i < n; i++) { o.position.set(0, 0, 0); o.rotation.set(0, 0, 0); o.scale.set(1, 1, 1); put(o, i); o.updateMatrix(); I.setMatrixAt(i, o.matrix); } I.frustumCulled = false; s.add(I); return I; }

/** far stars in three sizes, all round */
function stars(s, n, seed, tint = ['#ffffff', '#c9d2e4', '#8f98ac']) { const R = rnd(seed); return tint.map((c, k) => many(s, new THREE.OctahedronGeometry(.13 + k * .03, 0), basic(c), n, o => { const a = R() * 6.283, h = Math.asin(R() * 2 - 1); o.position.set(Math.cos(a) * Math.cos(h) * 80, Math.sin(h) * 80, Math.sin(a) * Math.cos(h) * 80); o.scale.setScalar(.5 + R() ** 3 * 3); })); }
/** soft brushed light, drawn here: dry ink strokes swept in an arc */
function brush(seed, color, turn) {
  const c = document.createElement('canvas'), R = rnd(seed); c.width = 1024; c.height = 512; const x = c.getContext('2d'); x.lineCap = 'round';
  for (let i = 0; i < 420; i++) { const k = R(), a = Math.PI * (1.08 + k * .84), q = (R() + R() + R()) / 1.5 - 1, d = 330 + q * 120, l = .03 + R() * .12; x.strokeStyle = color; x.globalAlpha = .03 + R() * .16 * (1 - Math.abs(q)) * Math.sin(k * 3.14); x.lineWidth = 1 + R() * 10; x.beginPath(); x.ellipse(512, 470, d * 1.4, d, 0, a, a + l); x.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; const m = new THREE.Mesh(new THREE.PlaneGeometry(130, 65), new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, toneMapped: false })); m.rotation.z = turn; return m;
}
function loom() {
  const s = new THREE.Scene(), R = rnd(71), dust = new THREE.Group(), ball = new THREE.Group(), line = (p, c, o) => new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(p), new THREE.LineBasicMaterial({ color: c, transparent: true, opacity: o, toneMapped: false }));
  s.add(sky('#000000', '#0a0b10', '#000000')); stars(s, 260, 13); s.add(new THREE.HemisphereLight(0xffffff, 0x30343e, 1.9)); const d = new THREE.DirectionalLight(0xffffff, 3); d.position.set(-5, 8, 8); s.add(d);
  const b = brush(5, '#ffffff', .2); b.position.set(6, 10, -62); s.add(b);
  // constellations, stitched with thread from star to star
  const P = [], big = []; for (let k = 0; k < 9; k++) { let p = new V3(-46 + k * 11.5, 6 + R() * 26, -44 - R() * 10); for (let i = 0; i < 5; i++) { const q = p.clone().add(new V3((R() - .4) * 9, (R() - .5) * 10, 0)); P.push(p, q); big.push(p); p = q; } big.push(p); } s.add(line(P, '#ffffff', .5)); many(s, new THREE.OctahedronGeometry(.42, 0), basic('#ffffff'), big.length, (o, i) => { o.position.copy(big[i]); o.scale.set(.5, 1 + R(), .5); });
  // the yarn planet: a dark core wound with thread in every direction, and a ring of cloth
  ball.position.set(-15, 11, -36); ball.add(new THREE.Mesh(new THREE.SphereGeometry(8.6, 28, 20), new THREE.MeshLambertMaterial({ color: 0x1b1d24 })));
  for (let k = 0; k < 7; k++) { const w = new THREE.Group(), L = []; for (let i = 0; i < 15; i++) { const h = (i - 7) * .34, q = Math.sqrt(8.75 ** 2 - h * h); for (let j = 0; j < 48; j++) for (const e of [j, j + 1]) L.push(new V3(Math.cos(e / 48 * 6.283) * q, h, Math.sin(e / 48 * 6.283) * q)); } w.add(line(L, k % 3 ? '#e9ecf4' : '#9aa1b2', .8)); w.rotation.set(k * .9, k * 1.7, k * .5); ball.add(w); }
  const ring = new THREE.Mesh(new THREE.RingGeometry(11.5, 14.6, 70, 3), new THREE.MeshBasicMaterial({ color: '#f4f5f9', transparent: true, opacity: .55, side: THREE.DoubleSide, depthWrite: false, toneMapped: false })), hem = new THREE.Mesh(new THREE.RingGeometry(14.9, 15.15, 70), basic('#ffffff')); hem.material.side = THREE.DoubleSide; const H = new THREE.Group(); H.add(ring, hem); H.rotation.set(1.28, .24, 0); ball.add(H); s.add(ball);
  const tail = []; for (let i = 0; i < 70; i++) for (const e of [i, i + 1]) { const k = e / 70; tail.push(new V3(-7 + k * 46, 7 + Math.sin(k * 7) * 4 * (1 - k * .4) + k * 9, -34 + k * 6)); } s.add(line(tail, '#ffffff', .9));        // the loose end, drifting away
  // what they stand on: black glass with one white rim, and a few broken pieces around it
  const glass = new THREE.Mesh(new THREE.CylinderGeometry(6.4, 5.2, .5, 48), new THREE.MeshLambertMaterial({ color: 0x0d0e13 })); glass.position.y = -.27; s.add(glass); for (const [q, w, o] of [[6.3, .08, 1], [4.4, .025, .6], [2.3, .025, .6]]) { const m = new THREE.Mesh(new THREE.RingGeometry(q - w, q + w, 80).rotateX(-Math.PI / 2), basic('#ffffff', o)); m.position.y = .02; s.add(m); }
  const F = []; for (let i = 0; i < 24; i++) { const a = i / 24 * 6.283; F.push(new V3(Math.cos(a) * 4.4, .03, Math.sin(a) * 4.4), new V3(Math.cos(a + 2.1) * 4.4, .03, Math.sin(a + 2.1) * 4.4)); } s.add(line(F, '#ffffff', .22));
  many(s, new THREE.DodecahedronGeometry(1, 0), solid(0x23252d), 34, o => { const a = R() * 6.283, q = 9 + R() * 22; o.position.set(Math.cos(a) * q, -5 + R() * 9, Math.sin(a) * q - 5); o.rotation.set(R() * 6, R() * 6, 0); o.scale.set(.2 + R() * .9, .15 + R() * .5, .2 + R() * .9); });
  many(dust, new THREE.OctahedronGeometry(.06, 0), basic('#ffffff'), 120, o => { const a = R() * 6.283, q = 2 + R() * 11; o.position.set(Math.cos(a) * q, R() * 7, Math.sin(a) * q); o.scale.setScalar(.5 + R()); }); s.add(dust);
  return { s, tick: (t, dt) => { dust.rotation.y += dt * .2; ball.rotation.y += dt * .12; H.rotation.z += dt * .05; } };
}

function moon() {
  const s = new THREE.Scene(), R = rnd(29), swing = []; s.add(sky('#000004', '#0e1126', '#000004')); stars(s, 200, 17, ['#ffffff', '#ffe9ae', '#8f98c4']); { const b = brush(9, '#ffdf9a', -.15); b.position.set(-4, 12, -58); s.add(b); } s.add(new THREE.HemisphereLight(0xc9d6ff, 0x3a2c52, 1.9)); const d = new THREE.DirectionalLight(0xffe2a6, 2.9); d.position.set(3, 9, 7); s.add(d);
  const sh = new THREE.Shape(); sh.absarc(0, 0, 15, -1.1, 4.24, false); sh.absarc(4.2, 3.2, 12.3, 3.86, -.72, true); const c = new THREE.Mesh(new THREE.ExtrudeGeometry(sh, { depth: 1.4, bevelEnabled: false, curveSegments: 20 }), basic('#ffd777')); c.position.set(-3, 15, -46); c.rotation.z = .35; s.add(c);
  const glass = new THREE.Mesh(new THREE.CylinderGeometry(9.5, 8, .7, 12), solid(0x12152a, 0x03040c)); glass.position.y = -.37; s.add(glass); for (const [r, w] of [[2, .09], [4.2, .07], [6.5, .09], [9, .14]]) { const g = new THREE.Mesh(new THREE.RingGeometry(r - w, r + w, 60).rotateX(-Math.PI / 2), basic('#ffd777')); g.position.y = .02; s.add(g); }
  many(s, new THREE.DodecahedronGeometry(1, 0), solid(0x2a2d46), 40, o => { const a = R() * 6.283, r = 12 + R() * 30; o.position.set(Math.cos(a) * r, -7 + R() * 7, Math.sin(a) * r); o.rotation.set(R() * 6, R() * 6, 0); o.scale.set(.3 + R() * 1.3, .2 + R() * .6, .3 + R() * 1.3); });
  const bell = new THREE.LatheGeometry([[0, 1], [.2, .96], [.5, .72], [1.3, .6], [1.65, .4], [1.8, 0]].map(([y, r]) => new THREE.Vector2(r, y)), 12), gold = new THREE.MeshLambertMaterial({ color: 0xe0a83e, emissive: 0x3e2806, side: THREE.DoubleSide, flatShading: true }), rope = new THREE.CylinderGeometry(.05, .05, 40, 5);
  for (let i = 0; i < 11; i++) { const a = -2.95 + i * .55, r = 11 + (i % 3) * 5, g = new THREE.Group(), b = new THREE.Mesh(bell, gold), q = new THREE.Mesh(rope, basic('#8a6a34')); b.position.y = -1.8; q.position.y = 20; g.add(b, q); g.position.set(Math.cos(a) * r, 7.4 + (i % 4) * 1.5, Math.sin(a) * r - 2); g.scale.setScalar(1.3 + (i % 3) * .55); s.add(g); swing.push(g); }
  const w = { s, ring: .05, tick: t => swing.forEach((g, i) => { g.rotation.z = Math.sin(t * (1.1 + w.ring * 7) + i) * (.04 + w.ring * .5); }) }; return w;
}

/** view: the board's View. kit: { unit, city, mat, zoneMat }. hero, foes: { tribe, type, name } */
async function enter(view, kit, kind, hero, foes, script) {
  const W = (worlds[kind] ||= kind === 'loom' ? loom() : kind === 'maw' ? maw() : moon()), cam = new THREE.PerspectiveCamera(40, view.w / view.h, .1, 220), cast = new THREE.Group(), fx = new THREE.Group(), ui = document.createElement('div'), eye = new V3(0, 3, 12), look = new V3(0, 1.2, 0); W.s.add(cast, fx);
  ui.className = 'realm ' + kind; ui.innerHTML = '<i class="warp"></i><h1></h1><small>แตะเพื่อเร่ง</small>'; document.body.append(ui); const veil = ui.querySelector('.warp'), title = ui.querySelector('h1');
  const wide = Math.max(1, 1.15 / (view.w / view.h)), real = { s: W.s, cam, rate: 1, still: false, tick: (t, dt) => { if (!real.still) W.tick(t, dt); cam.aspect = view.w / view.h; cam.position.copy(look).add(eye.clone().sub(look).multiplyScalar(wide)); if (view.shake) cam.position.x += Math.sin(view.time * 80) * view.shake * .6; cam.lookAt(look); cam.updateProjectionMatrix(); cam.updateMatrixWorld(); } };
  const actor = (u, x, z, r, s = 1.15) => { const g = kit.unit(u.tribe, u.type), o = new THREE.Group(); o.add(g); o.position.set(x, 0, z); o.rotation.y = r; o.scale.setScalar(s); cast.add(o); return o; };
  const tw = (ms, f) => view.tween(ms, f), say = (x, text, cls) => { const e = document.createElement('b'); e.className = cls; e.textContent = text; ui.append(e); const v = x.clone().project(cam); e.style.left = (v.x + 1) * 50 + '%'; tw(900, k => { e.style.top = (1 - v.y) * 50 - 12 * out(k) + '%'; e.style.opacity = k > .7 ? (1 - k) / .3 : 1; }).then(() => e.remove()); };
  const spark = (p, c, n = 16, r = 1.6) => { const m = basic(c), L = Array.from({ length: n }, (_, i) => { const b = new THREE.Mesh(SPARK, m), a = i / n * 6.283; b.userData = [Math.cos(a) * r * (.6 + Math.random() * .7), (Math.random() - .3) * r, Math.sin(a) * r * (.6 + Math.random() * .7)]; fx.add(b); return b; }); tw(420, k => L.forEach(b => { b.position.set(p.x + b.userData[0] * out(k), p.y + b.userData[1] * out(k), p.z + b.userData[2] * out(k)); b.scale.setScalar(1.3 * (1 - k)); })).then(() => { L.forEach(b => fx.remove(b)); m.dispose(); }); };
  const wash = a => { veil.style.opacity = a * .92; veil.style.transform = `translate(-50%,-50%) scale(${.1 + a * 1.5})`; }, hurry = () => { real.rate = 5; }; ui.addEventListener('pointerdown', hurry);
  try {
    sfx('roar'); sfx('shift'); await tw(420, k => wash(ease(k))); view.realm = real; document.body.classList.add('away'); title.textContent = kind === 'loom' ? 'ห้วงทอชะตา' : 'ลานจันทร์กลางฟ้า';
    await script({ W, real, eye, look, actor, tw, say, spark, wash, title, cast, fx }); await tw(300, k => wash(ease(k)));
  } finally { view.canvas.style.filter = ''; view.realm = null; document.body.classList.remove('away'); W.s.remove(cast, fx); tw(320, k => wash(1 - ease(k))).then(() => ui.remove()); }
}
const SPARK = new THREE.OctahedronGeometry(.13, 0);

/** one against one. e.hits: [who struck: 'u' or 'd', damage], e.hp: health of both on the way in */
export const duel = (view, kit, a, b, e) => enter(view, kit, 'loom', a, [b], async ({ real, eye, look, actor, tw, say, spark, wash, title, cast }) => {
  const A = actor(a, -2.5, 0, .85), B = actor(b, 2.5, 0, -.85, b.big ? 1.1 : 1.45), hp = [...e.hp], bars = document.createElement('div'), last = e.hits.length - 1; bars.className = 'vs'; bars.innerHTML = [a, b].map(q => `<p><b></b><u><s></s></u></p>`).join('<i>1 ต่อ 1</i>'); title.after(bars); const P = [...bars.querySelectorAll('p')], show = () => P.forEach((p, i) => { p.querySelector('b').textContent = `${[a, b][i].name}  ${Math.max(0, hp[i])}`; p.querySelector('s').style.width = Math.max(0, hp[i]) / [a, b][i].max * 100 + '%'; }); show();
  eye.set(-7, 1.6, 9); look.set(0, 1.5, 0); tw(700, k => wash(1 - ease(k))); await tw(1000, k => { const q = ease(k); eye.set(mix(-7, 0, q), mix(1.4, 3, q), mix(8, 11, q)); for (const [o, s] of [[A, -1], [B, 1]]) o.position.y = (1 - out(k)) * 5; });
  const stop = () => { real.still = true; view.canvas.style.filter = 'grayscale(.85) contrast(1.2) brightness(1.08)'; sfx('end'); say(new V3(0, 3.1, 0), 'เวลาหยุด!', 'stop'); }; stop(); await tw(620, k => { look.y = 1.5 - Math.sin(k * 3.14) * .2; eye.z = 11 - out(k) * 1.6; });
  for (let i = 0; i <= last; i++) {
    const [who, n] = e.hits[i], X = who === 'u' ? A : B, Y = who === 'u' ? B : A, s = who === 'u' ? 1 : -1, x0 = -2.5 * s, y = who === 'u' ? 1 : 0;
    if (i === 2) { real.still = false; view.canvas.style.filter = ''; sfx('turn'); say(new V3(0, 3.1, 0), 'เวลาเดินต่อ', 'stop'); await tw(420, () => {}); }
    sfx('swing'); await tw(170, k => { X.position.x = x0 - s * .5 * Math.sin(k * 1.57); X.rotation.z = s * .12 * k; }); await tw(130, k => { X.position.x = mix(x0 - s * .5, 1.25 * s, k * k); X.position.y = Math.sin(k * 3.14) * .5; });
    hp[y] -= n; show(); sfx('hit', { dmg: n + 4, heavy: 1 }); view.shake = .35; spark(new V3(2.5 * s, 1.3, 0), who === 'u' ? '#a8fff3' : '#ffb26a', 20, 2); say(new V3(2.5 * s, 2.6, 0), '−' + n, 'hit'); const dead = hp[y] <= 0;
    await tw(340, k => { Y.position.x = 2.5 * s + s * Math.sin(k * 3.14) * .7; Y.rotation.z = -s * Math.sin(k * 3.14) * .35; X.position.x = mix(1.25 * s, x0, ease(k)); X.rotation.z = 0; X.position.y = Math.sin(k * 3.14) * .3; });
    if (dead) { sfx('die'); spark(new V3(Y.position.x, 1.2, 0), '#ffffff', 30, 3); await tw(460, k => { Y.position.y = k * 3; Y.rotation.y += .3; Y.scale.setScalar(1.15 * (1 - k) + .001); }); break; }
  }
  real.still = false; view.canvas.style.filter = ''; await tw(450, k => { eye.z = mix(9.4, 7, ease(k)); });
});

/** everyone caught in the domain, the master in the middle: first his close-up, then the bells */
export const toll = (view, kit, a, foes) => enter(view, kit, 'moon', a, foes, async ({ W, eye, look, actor, tw, say, spark, wash, fx }) => {
  const A = actor(a, 0, -.6, 0, 1.25), L = foes.slice(0, 7).map((f, i, q) => { const k = q.length > 1 ? i / (q.length - 1) - .5 : 0, t = k * 2.1; return actor(f, Math.sin(t) * 4.6, -.6 + Math.cos(t) * 4.4, Math.PI + t, f.big ? .9 : .95); }); W.ring = .05;
  eye.set(1.5, 2.5, 4); look.set(0, 2.35, -.6); tw(600, k => wash(1 - ease(k))); await tw(1150, k => { const q = out(k); A.position.y = (1 - q) * .5 + .25; eye.set(mix(2.1, .7, q), mix(1.9, 2.75, q), mix(4.6, 3.1, q)); look.y = mix(2.1, 2.6, q); });
  await tw(560, k => { const q = ease(k); eye.set(mix(.7, 0, q), mix(2.75, 6.4, q), mix(3.1, 13.5, q)); look.set(0, mix(2.6, 1.7, q), mix(-.6, .6, q)); A.position.y = .25 + q * .7; });
  W.ring = 1; sfx('grave'); sfx('wave'); view.shake = .5; const rings = [0, 1, 2].map(() => { const m = new THREE.Mesh(new THREE.TorusGeometry(1, .06, 5, 40).rotateX(Math.PI / 2), basic('#ffe9ae', .95)); fx.add(m); return m; }); let n = 0;
  await tw(900, k => { rings.forEach((m, i) => { const q = Math.max(0, k * 1.4 - i * .18); m.position.set(0, .4 + i * .5, -.6); m.scale.setScalar(.1 + q * 9); m.visible = q > 0 && q < 1.1; }); if (k > .3 && !n) { n = 1; for (const o of L) spark(new V3(o.position.x, 1, o.position.z), '#ffd777', 12, 1.3); sfx('hit', { dmg: 16, heavy: 1 }); } const h = Math.max(0, (k - .3) / .7); L.forEach((o, i) => { o.position.y = Math.sin(h * 3.14) * .9; o.rotation.z = Math.sin(h * 9 + i) * .3 * (1 - h); }); });
  W.ring = .05;
});

/** under the island: the sun eater's own size. W.isle is the bitten piece, W.ribs and W.sun its stomach */
function maw() {
  const s = new THREE.Scene(), R = rnd(37), isle = new THREE.Group(), gut = new THREE.Group(), fire = new THREE.Group(); s.add(sky('#05040f', '#2a1230', '#07061a')); stars(s, 260, 23, ['#ffffff', '#ffdf9a', '#a9a0ff']); { const b = brush(14, '#8a5ad0', .5), c = brush(3, '#ff9a3c', -.4); b.position.set(-16, 16, -64); c.position.set(20, -12, -62); s.add(b, c); }
  s.add(new THREE.HemisphereLight(0xd6ccff, 0x6a3a20, 1.5)); const d = new THREE.DirectionalLight(0xffdca8, 3); d.position.set(-8, 14, 12); s.add(d); const back = new THREE.DirectionalLight(0xff9a3c, 2.2); back.position.set(10, 4, -14); s.add(back);
  const L = (c, o = {}) => new THREE.MeshLambertMaterial({ color: c, flatShading: true, ...o }), T = 2.2; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) { const t = new THREE.Mesh(new THREE.BoxGeometry(T, .5, T), L((i + j) % 2 ? '#93b25e' : '#86a454')), e = new THREE.Mesh(new THREE.BoxGeometry(T * .99, .7, T * .99), L('#7a4e30')), r = new THREE.Mesh(new THREE.ConeGeometry(1.5, 2.2 + R() * 1.6, 5).rotateX(Math.PI), L('#5e3d28')); t.position.set(i * T, -.25, j * T); e.position.y = -.5; r.position.y = -1.9; t.add(e, r); isle.add(t); }
  const bone = L('#efe3cb', { emissive: 0x2a1c10 }); for (let k = 0; k < 4; k++) for (const q of [-1, 1]) { const c = new THREE.CatmullRomCurve3([[.8, -5.6], [5.2, -4.8], [7.4, -.6], [6.8, 3.4], [4, 6], [1.3, 6.6]].map(([x, y]) => new V3(x * q * (1 + k * .06), y * (1 + k * .05), -3.5 - k * 5))), m = new THREE.Mesh(new THREE.TubeGeometry(c, 14, .5, 6), bone); gut.add(m); }
  const S = new THREE.Group(), disc = new THREE.Mesh(new THREE.CircleGeometry(4.6, 48), basic('#050308')), rim = new THREE.Mesh(new THREE.RingGeometry(4.55, 5.05, 48), basic('#fff0b0')); disc.position.z = .1; S.add(disc, rim); for (let i = 0; i < 30; i++) { const a = i / 30 * 6.283, l = 1.3 + (i % 3) * .8, sh = new THREE.Shape([[-.34, 0], [.34, 0], [.05, l]].map(([x, y]) => new THREE.Vector2(x, y))), m = new THREE.Mesh(new THREE.ShapeGeometry(sh), basic(i % 2 ? '#ffb52e' : '#ff6a1f')); m.position.set(Math.sin(a) * 4.9, Math.cos(a) * 4.9, 0); m.rotation.z = -a; S.add(m); } S.position.set(0, 3, -27); gut.add(S);
  for (let c = 0; c < 3; c++) many(fire, new THREE.OctahedronGeometry(.1, 0), basic(['#ffe9ae', '#ffb52e', '#ff6a1f'][c]), 90, o => { const a = R() * 6.283, q = 4 + R() * 16; o.position.set(Math.cos(a) * q, -5 - R() * 3, Math.sin(a) * q - 4); o.scale.setScalar(.5 + R() * 1.4); }); gut.add(fire); s.add(isle, gut);
  return { s, isle, gut, sun: S, tick: (t, dt) => { fire.rotation.y += dt * .7; S.rotation.z += dt * .25; S.scale.setScalar(1 + Math.sin(t * 5) * .03); } };
}
/** the head rises from below, the island loses a piece, and whoever stood there wakes up in its stomach */
export const bite = (view, kit, foes, dmg) => enter(view, kit, 'maw', null, foes, async ({ W, eye, look, actor, tw, say, spark, wash, title, cast, fx }) => {
  const n = Math.min(9, foes.length), L = foes.slice(0, n).map((f, i) => { const a = i / Math.max(1, n) * 6.283 + .6, r = n > 1 ? 1.9 : 0; return actor(f, Math.cos(a) * r, Math.sin(a) * r * .9 + .2, .3 + Math.sin(i) * .6, f.big ? .8 : 1); }), M = new THREE.Group(), g = kit.unit('phran', 'maw'), P = g.userData.parts, gape = a => { for (const k of ['Upper', 'fxEye']) P[k].rotation.x = -a * .5; P.Lower.rotation.x = a * .62; };
  g.rotation.set(-Math.PI / 2, -1.28, 0, 'YXZ'); g.scale.setScalar(9); M.add(g); fx.add(M); W.isle.visible = true; W.isle.position.set(0, 0, 0); W.gut.visible = false; M.position.set(.6, -24, 0); gape(.05);
  const crumbs = many(fx, new THREE.DodecahedronGeometry(.3, 0), new THREE.MeshLambertMaterial({ color: '#7a4e30', flatShading: true }), 26, o => { const a = Math.random() * 6.283, r = 2 + Math.random() * 3.6; o.position.set(Math.cos(a) * r, Math.random() * 1.6, Math.sin(a) * r); o.scale.setScalar(.4 + Math.random() * 1.2); }); crumbs.visible = false;
  title.textContent = 'กลืนแผ่นดิน'; eye.set(-7, -2, 36); look.set(1, -3.4, 0); tw(600, k => wash(1 - ease(k))); sfx('quake');
  await tw(950, k => { M.position.y = -24 + 13.4 * out(k); gape(.05 + .98 * ease(Math.max(0, k * 1.7 - .7))); eye.x = mix(-7, -3, k); L.forEach((o, i) => { o.position.y = Math.abs(Math.sin(k * 14 + i)) * .3; o.rotation.y += .03; }); }); crumbs.visible = true; sfx('roar'); view.shake = .4;
  await tw(380, k => { M.position.y = -10.6 + .6 * k; crumbs.position.y = k * 2.4; gape(1.03 + Math.sin(k * 30) * .02); });
  await tw(110, k => gape(1.03 * (1 - k * k))); view.shake = .8; sfx('hit', { dmg: 24, heavy: 1 }); sfx('bite'); spark(new V3(0, 1, 4), '#ffe9ae', 34, 7); W.isle.visible = false; L.forEach(o => (o.visible = false));
  await tw(260, k => { M.position.y = -10 - 1.5 * k; crumbs.position.y = 2.4 - 9 * k * k; }); await tw(260, k => { M.position.y = -11.5 - 16 * k * k; wash(ease(k)); });
  M.visible = crumbs.visible = false; W.gut.visible = W.isle.visible = true; L.forEach(o => (o.visible = true)); title.textContent = 'ในท้องผู้กลืนตะวัน'; eye.set(-4.5, 4.6, 20); look.set(0, 1, 0); tw(420, k => wash(1 - ease(k)));
  await tw(620, k => { eye.x = mix(-4.5, -2.6, ease(k)); L.forEach((o, i) => { o.position.y = Math.sin(k * 5 + i) * .05 + .05; }); });
  const rings = [0, 1, 2].map(i => { const m = new THREE.Mesh(new THREE.TorusGeometry(1, .07, 5, 48).rotateX(Math.PI / 2), basic(['#ffe9ae', '#ffb52e', '#ff6a1f'][i])); m.visible = false; fx.add(m); return m; }), beams = L.map(o => { const m = new THREE.Mesh(new THREE.CylinderGeometry(.34, .2, 16, 7, 1, true), basic('#fff0b0', .8)); m.position.set(o.position.x, 8, o.position.z); m.visible = false; fx.add(m); return m; });
  for (let h = 0; h < 2; h++) {
    sfx(h ? 'cannon' : 'grave'); sfx('burn'); view.shake = .5; beams.forEach(m => (m.visible = true)); for (const o of L) spark(new V3(o.position.x, .9, o.position.z), '#ffc23a', 10, 1.3); if (h) L.forEach(o => say(new V3(o.position.x, 2.6, o.position.z), '−' + dmg, 'hit'));
    await tw(h ? 620 : 440, k => { rings.forEach((m, i) => { const q = k * 1.2 - i * .1; m.visible = q > 0 && q < 1; m.scale.setScalar(.2 + Math.max(0, q) * 8); m.position.y = .25 + i * .16; }); beams.forEach(m => { m.scale.set(1 - k, 1, 1 - k); }); L.forEach((o, i) => { o.position.y = Math.sin(k * 3.14) * .7; o.rotation.z = Math.sin(k * 9 + i) * .35 * (1 - k); }); eye.x = mix(-2.6 + h * 1.6, -1 + h * 1.6, k); eye.z = mix(20 - h * 1.5, 18.5 - h * 1.5, k); }); beams.forEach(m => (m.visible = false));
  }
  W.isle.visible = true;
});
