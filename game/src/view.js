// Three.js presentation of the game state.
import * as THREE from 'three';
import { HEAD, COUNTS, DATA, LAYOUT } from './assets.gen.js';
import { TRIBES, SHIPS, unitDef, isGiant, POWERS, ACTIONS, GROW, LEGEND } from './rules.js';
import { at, isWater, boatOf, explored, cityAt, graveAt, fireAt, around, tileOwner, cityIncome, supported, capacity, cityOf, defBonus, besieged, tileActions, holeAt, ray } from './engine.js';
import { sfx, say, setPlace } from './audio.js';
import { Ground, borders, seams } from './map.js';
import { Clouds, puffGeo } from './clouds.js';
import { duel, toll, bite } from './realm.js';

export const T = 2.2;
const V3 = THREE.Vector3, lin = Float32Array.from({ length: 256 }, (_, i) => (i / 255 <= .04045 ? i / 255 / 12.92 : ((i / 255 + .055) / 1.055) ** 2.4));

// ------------------------------------------------------------ assets
const raw = Uint8Array.from(atob(DATA), c => c.charCodeAt(0)).buffer;
const POS = new Int16Array(raw, 0, COUNTS[0]), IDX = new Uint16Array(raw, COUNTS[0] * 2, COUNTS[1]), COL = new Uint8Array(raw, COUNTS[0] * 2 + COUNTS[1] * 2, COUNTS[2]);
const mat = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true });
const dim = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, color: 0xb9bdd2 });
const lit = new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false });      // parts called fx... shine by themselves
const ghostly = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, transparent: true, opacity: .55 });

/** soft light lying on the ground */
const glowMat = ok => memo('gm' + ok, () => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'), g = x.createRadialGradient(64, 64, 6, 64, 64, 62); g.addColorStop(0, ok ? 'rgba(255,240,130,.8)' : 'rgba(255,255,255,.3)'); g.addColorStop(.75, ok ? 'rgba(255,190,30,.42)' : 'rgba(255,255,255,.12)'); g.addColorStop(1, 'rgba(255,190,30,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128);
  for (const [w, s] of ok ? [[15, 'rgba(190,90,0,.55)'], [9, '#ffc21f'], [4, '#fffbe0']] : [[5, 'rgba(255,255,255,.5)']]) { x.lineWidth = w; x.strokeStyle = s; x.beginPath(); x.roundRect(17, 17, 94, 94, 16); x.stroke(); } const m = new THREE.CanvasTexture(c); m.colorSpace = THREE.SRGBColorSpace; return new THREE.MeshBasicMaterial({ map: m, transparent: true, depthWrite: false, toneMapped: false }); });
/** the floor of a domain: the ground is gone and the night shows through, with the rings of the bells laid over it */
const zoneMat = () => memo('zm', () => {
  const c = document.createElement('canvas'), n = 1024; c.width = c.height = n; const x = c.getContext('2d'), h = n / 2; x.translate(h, h); x.beginPath(); x.roundRect(-h + 10, -h + 10, n - 20, n - 20, 60); x.clip();
  const g = x.createRadialGradient(0, 0, 30, 0, 0, h * 1.2); g.addColorStop(0, '#1b2047'); g.addColorStop(.5, '#0a0c1e'); g.addColorStop(1, '#020308'); x.fillStyle = g; x.fillRect(-h, -h, n, n);
  x.lineCap = 'round'; for (let i = 0; i < 260; i++) { const k = hash(i, 3), q = hash(i, 7) + hash(i, 8) - 1, a = k * 6.283, d = h * (.6 + q * .34); x.strokeStyle = i % 3 ? '#dfe4ff' : '#ffdf9a'; x.globalAlpha = .1 * (1 - Math.abs(q)); x.lineWidth = 3 + hash(i, 9) * 16; x.beginPath(); x.ellipse(0, 0, d, d * .72, .7, a, a + .3); x.stroke(); }
  x.globalAlpha = 1; for (let i = 0; i < 420; i++) { const a = hash(i, 1) * n - h, b = hash(i, 2) * n - h, s = 1 + hash(i, 4) ** 5 * 7; x.fillStyle = i % 5 ? '#ffffff' : '#ffe2a0'; x.beginPath(); x.moveTo(a, b - s * 1.6); x.lineTo(a + s * .5, b); x.lineTo(a, b + s * 1.6); x.lineTo(a - s * .5, b); x.fill(); x.beginPath(); x.moveTo(a - s * 1.6, b); x.lineTo(a, b + s * .5); x.lineTo(a + s * 1.6, b); x.lineTo(a, b - s * .5); x.fill(); }
  const line = (w, s) => { x.lineWidth = w; x.strokeStyle = s; x.stroke(); }; for (const r of [.2, .55, .93]) { x.beginPath(); x.arc(0, 0, h * r, 0, 7); line(18, 'rgba(255,190,70,.3)'); line(5, '#ffe3a1'); } for (let i = 0; i < 24; i++) { const a = i / 24 * 6.283; x.beginPath(); x.moveTo(Math.cos(a) * h * .88, Math.sin(a) * h * .88); x.lineTo(Math.cos(a) * h * (i % 2 ? .84 : .78), Math.sin(a) * h * (i % 2 ? .84 : .78)); line(5, '#ffe3a1'); }
  x.beginPath(); x.roundRect(-h + 18, -h + 18, n - 36, n - 36, 52); line(14, '#d9a441'); line(5, '#fff3cf');
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, toneMapped: false });
});
const glowing = (c, o = 1) => memo('gw' + c + o, () => new THREE.MeshBasicMaterial({ color: c, transparent: o < 1, opacity: o, depthWrite: o === 1, toneMapped: false }));
/** floor, and the thing that hangs above it: a dome of threads, or rings of floating bells */
function zoneGroup(z) {
  const g = new THREE.Group(), w = (z.r * 2 + 1) * T, f = new THREE.Mesh(memo('zp', () => new THREE.PlaneGeometry(1, 1).rotateX(-Math.PI / 2)), zoneMat()), air = new THREE.Group(); f.scale.set(w, 1, w); f.position.y = .09; f.renderOrder = 2; g.add(f, air); g.userData.air = air;
  {
    const bell = memo('zb', () => new THREE.LatheGeometry([[0, .5], [.1, .48], [.17, .36], [.2, .16], [.28, 0], [.24, 0]].map(([a, b]) => new THREE.Vector2(a, b)), 8)), m = memo('zbm', () => new THREE.MeshLambertMaterial({ color: 0xe0a83e, emissive: 0x4a3008, flatShading: true, side: THREE.DoubleSide })), n = 9;
    for (const [r, y, k, s] of [[w * .47, 1.7, n, 1.25], [w * .28, 2.7, 6, .95]]) for (let i = 0; i < k; i++) { const a = i / k * 6.283, b = new THREE.Mesh(bell, m); b.position.set(Math.cos(a) * r, y, Math.sin(a) * r); b.scale.setScalar(s); b.userData.a = a; air.add(b); }
  }
  return g;
}
/** list of [part, matrix] -> one geometry */
function merge(list) {
  let nv = 0, ni = 0; for (const [p] of list) { nv += p[3]; ni += p[5]; }
  const pos = new Float32Array(nv * 3), col = new Float32Array(nv * 3), idx = new Uint32Array(ni), v = new V3();
  let a = 0, b = 0;
  for (const [p, m] of list) {
    for (let i = 0; i < p[3]; i++) {
      const s = (p[2] + i) * 3; v.set(POS[s] / 4000, POS[s + 1] / 4000, POS[s + 2] / 4000); if (m) v.applyMatrix4(m);
      const o = (a + i) * 3; pos[o] = v.x; pos[o + 1] = v.y; pos[o + 2] = v.z;
      for (let c = 0; c < 3; c++) col[o + c] = lin[COL[s + c]];
    }
    for (let i = 0; i < p[5]; i++) idx[b + i] = IDX[p[4] + i] + a;
    a += p[3]; b += p[5];
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.BufferAttribute(col, 3)); g.setIndex(new THREE.BufferAttribute(idx, 1));
  g.computeVertexNormals(); g.computeBoundingSphere();
  return g;
}
const cache = new Map(), memo = (k, f) => { if (!cache.has(k)) cache.set(k, f()); return cache.get(k); };
const whole = (pack, name, m) => HEAD[pack][name].map(p => { const q = new THREE.Matrix4().makeTranslation(...p[1]); if (m) q.premultiply(m); return [p, q]; });
const envGeo = n => memo('e' + n, () => merge(whole('env', n)));

/** a model whose magenta parts take the tribe's colour */
const tinted = (n, tribe) => memo('t' + n + tribe, () => {
  const g = envGeo(n).clone(), c = g.attributes.color, a = new THREE.Color(TRIBES[tribe].color); if (a.getHSL({}).l < .34) a.offsetHSL(0, 0, .07);
  for (let i = 0; i < c.count; i++) if (c.getY(i) < .002 && c.getX(i) > .4 && Math.abs(c.getX(i) - c.getZ(i)) < .01) { const k = c.getX(i) > .9 ? 1 : .62; c.setXYZ(i, a.r * k, a.g * k, a.b * k); }
  return g;
});
/** a harbour turns its back to the land */
const quay = (S, t) => { const l = [[0, -1], [-1, 0], [1, 0], [0, 1]].find(([a, b]) => { const q = at(S, t.x + a, t.y + b); return q && !isWater(q); }) || [0, -1]; return Math.atan2(-l[0], -l[1]); };
const boatGeo = (k, tribe) => (k === 'raft' ? envGeo('raft') : tinted('ship_' + k, tribe));
// where the crew stands: height, distance towards the bow, scale
const SEAT = { raft: [0, 0, 1], scout: [-.02, -.5, .64], rammer: [.03, -.24, .7], bomber: [.55, -.8, .56], jug: [.02, -.08, .84] }, FLOAT = { raft: -.12 }, afloat = k => FLOAT[k] ?? -.15;

export function cityGeo(tribe, level, capital, wall) {
  level = Math.min(5, level);
  return memo(['c', tribe, level, capital, wall].join(), () => {
    const list = whole(tribe, 'city_garden');
    for (let [k, x, y, s] of LAYOUT[level]) {
      if (k === 'a' && capital) k = 'castle'; if (k === 'main') k = capital ? 'castle' : 'hall'; if (k === 'castle') s *= .86;
      list.push(...whole(tribe, 'city_' + k, new THREE.Matrix4().makeTranslation(x, 0, -y).scale(new V3(s, s, s))));
    }
    if (wall) list.push(...whole(tribe, 'city_wall'));
    return merge(list);
  });
}

/** animated unit: each part keeps its own pivot */
function unitGroup(tribe, type) {
  const g = new THREE.Group(); g.userData.parts = {};
  for (const p of HEAD[tribe][type]) {
    const m = new THREE.Mesh(memo('u' + tribe + type + p[0], () => merge([[p]])), p[0].startsWith('fx') ? lit : mat);
    m.userData.glow = p[0].startsWith('fx'); m.position.set(...p[1]); m.userData.home = m.position.clone(); m.castShadow = true; g.add(m); g.userData.parts[p[0]] = m;
  }
  return g;
}

/** low-poly flame: a red cone, an orange one and a yellow heart */
function flame(s = 1, soul = false) {
  const g = new THREE.Group(), geo = memo('fl', () => new THREE.ConeGeometry(.24, .8, 5).translate(0, .4, 0));
  for (const [c, k, z] of soul ? [['#1f9a6a', 1, 0], ['#55dd98', .8, .1], ['#e2ffee', .5, .2]] : [['#e8391d', 1, 0], ['#ff8a1f', .82, .1], ['#ffe05a', .56, .2]]) { const m = new THREE.Mesh(geo, memo('fm' + c, () => new THREE.MeshBasicMaterial({ color: c, toneMapped: false }))); m.scale.setScalar(k); m.position.set(z, 0, z); g.add(m); }
  g.scale.setScalar(s); return g;
}

const WILD = '#7d6a55', clan = (S, p) => (p < 0 ? 'phran' : S.players[p].tribe);
/** how large each body stands on its tile */
const bodyScale = (type, tribe) => (tribe === 'phran' && (type === LEGEND ? .56 : type === 'giant' ? .64 : 'kg'.includes(type[0]) && type !== 'knight' ? { gcrag: .62, gwhale: .62, gcat: .6, gforge: .55, ggrove: .52 }[type] || 1.02 : 0)) || (isGiant(type) ? { phidip: .88, rachan: .8, jamlaeng: .72, yantra: .76 }[tribe] || .78 : .86);
/** where the sun eater has bitten: the sky under the island shows through */
const pitMat = () => memo('pit', () => {
  const c = document.createElement('canvas'), n = 1024; c.width = c.height = n; const x = c.getContext('2d'), g = x.createLinearGradient(0, 0, n, n); g.addColorStop(0, '#1a1036'); g.addColorStop(.5, '#0b0a20'); g.addColorStop(1, '#2c1530'); x.fillStyle = g; x.fillRect(0, 0, n, n);
  for (let i = 0; i < 40; i++) { const a = hash(i, 21) * n, b = hash(i, 22) * n, r = 60 + hash(i, 23) * 170, q = x.createRadialGradient(a, b, 0, a, b, r); q.addColorStop(0, ['rgba(120,70,190,.16)', 'rgba(220,120,40,.12)', 'rgba(50,80,190,.16)'][i % 3]); q.addColorStop(1, 'rgba(0,0,0,0)'); x.fillStyle = q; x.fillRect(a - r, b - r, r * 2, r * 2); }
  for (let i = 0; i < 380; i++) { const s = 1 + hash(i, 24) ** 4 * 5; x.fillStyle = i % 4 ? '#ffffff' : '#ffd98a'; x.beginPath(); x.arc(hash(i, 25) * n, hash(i, 26) * n, s, 0, 7); x.fill(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; return new THREE.MeshBasicMaterial({ map: t, toneMapped: false });
});
function pit(tiles) {
  const g = new THREE.Group(), has = (x, y) => tiles.some(([a, b]) => a === x && b === y), flat = (w, d, x, z, h, m) => { const q = new THREE.Mesh(new THREE.PlaneGeometry(w, d).rotateX(-Math.PI / 2), m); q.position.set(x, h, z); g.add(q); return q; };
  for (const [x, y] of tiles) {
    const q = flat(T + .01, T + .01, x * T, y * T, .26, pitMat()), uv = q.geometry.attributes.uv; for (let i = 0; i < uv.count; i++) uv.setXY(i, (x + uv.getX(i)) / 5, (y + 1 - uv.getY(i)) / 5);
    if (!has(x, y - 1)) { flat(T, .5, x * T, y * T - T / 2 + .25, .27, glowing('#6e4a31')); flat(T, .16, x * T, y * T - T / 2 + .58, .272, glowing('#3c2634')); } if (!has(x - 1, y)) { flat(.5, T, x * T - T / 2 + .25, y * T, .275, glowing('#845a3b')); flat(.16, T, x * T - T / 2 + .58, y * T, .277, glowing('#4a2f36')); }
  }
  return g;
}

/** small ground block for icons: a road or deep water */
function tileModel(k) {
  const g = new THREE.Group(), box = (w, h, d, c, x, y, z) => { const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), new THREE.MeshLambertMaterial({ color: c })); b.position.set(x, y, z); g.add(b); };
  if (k === 'ocean') { box(2, .7, 2, 0x1f62b8, 0, 0, 0); box(2, .1, 2, 0x3f9be6, 0, .4, 0); for (const [x, z, w] of [[-.35, -.4, .7], [.35, .1, .8], [-.25, .6, .6]]) box(w, .05, .1, 0xd8f2ff, x, .47, z); }
  else { box(2, .35, 2, 0x9a6a3c, 0, 0, 0); box(2, .22, 2, 0x7cc142, 0, .28, 0); box(.72, .08, 2.02, 0xe3bd7c, 0, .42, 0); for (const z of [-.72, -.24, .24, .72]) box(.5, .06, .3, 0xf8e4b8, z > 0 ? .05 : -.05, .48, z); }
  return g;
}

// ------------------------------------------------------------ icons rendered from the real models
let iconR; const icons = new Map();
export function icon(kind, a, b, size = 144) {
  const key = [kind, a, b].join('|'); if (icons.has(key)) return icons.get(key);
  iconR ||= Object.assign(new THREE.WebGLRenderer({ alpha: true, antialias: true, preserveDrawingBuffer: true }), {});
  iconR.setSize(size, size, false); iconR.setClearColor(0, 0);
  const s = new THREE.Scene(); s.add(new THREE.HemisphereLight(0xffffff, 0x9fa8d8, 2.1)); const d = new THREE.DirectionalLight(0xffffff, 2.4); d.position.set(-1, 3, 3); s.add(d);
  let o;
  if (kind === 'unit') o = unitGroup(a, b);
  else if (kind === 'head') { const u = unitGroup(a, b || 'swordsman'); o = new THREE.Group(); const h = u.userData.parts.Head || u.userData.parts.MountHead; h.position.set(0, 0, 0); o.add(h); }
  else if (kind === 'env') o = new THREE.Mesh(envGeo(a), mat);
  else if (kind === 'port') o = new THREE.Mesh(tinted('port', a), mat);
  else if (kind === 'ship') { const [k, t] = b.split('@'), q = SEAT[k]; o = new THREE.Group(); const m = new THREE.Mesh(boatGeo(k, a), mat); m.position.y = afloat(k); o.add(m); if (t) { const u = unitGroup(a, t); u.position.set(0, q[0], q[1]); u.scale.setScalar(q[2]); o.add(u); } }
  else if (kind === 'tile') o = tileModel(a);
  else if (kind === 'burn') { o = new THREE.Group(); o.add(new THREE.Mesh(envGeo('forest_' + a), mat)); const b = new THREE.Box3().setFromObject(o), w = (b.max.x - b.min.x) * .5; for (const [x, z, s] of [[-.7, .75, 1], [.1, 1, 1.35], [.8, .6, .95]]) { const f = flame(s * 1.25); f.position.set(x * w, 0, z * w); o.add(f); } }
  else if (kind === 'city') o = new THREE.Mesh(cityGeo(a, b, true, false), mat);
  else o = new THREE.Mesh(merge(whole(a, 'city_' + b)), mat);
  s.add(o); o.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(o), c = box.getCenter(new V3()), r = box.getSize(new V3()).length() / 2 * (kind === 'head' ? .82 : .86);
  const cam = new THREE.OrthographicCamera(-r, r, r, -r, .1, 60), az = kind === 'head' ? .5 : .62, el = kind === 'head' ? .2 : .46;
  cam.position.set(c.x + Math.sin(az) * Math.cos(el) * 20, c.y + Math.sin(el) * 20, c.z + Math.cos(az) * Math.cos(el) * 20); cam.lookAt(c);
  iconR.render(s, cam); const url = iconR.domElement.toDataURL(); icons.set(key, url); return url;
}

// ------------------------------------------------------------ the board
const tmp = new THREE.Object3D(), color = new THREE.Color(), hash = (x, y) => { const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s); };
const PACE = 1.15;         // below 1 slows every animation; .78 felt slow to the owner once turns grew long
const a1 = b => b.userData[3] * 9;
const out3 = k => 1 - (1 - k) ** 3;
const ease = t => (t < .5 ? 2 * t * t : 1 - (-2 * t + 2) ** 2 / 2);

const KIT = { unit: (a, b) => unitGroup(a, b), mat };

export class View {
  constructor(canvas, labels) {
    this.canvas = canvas; this.labels = labels; this.speed = 1; this.time = 0; this.tweens = new Set(); this.units = new Map(); this.cities = new Map(); this.viewer = 0;
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true });
    r.setPixelRatio(Math.min(devicePixelRatio, 2)); r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.shadowMap.autoUpdate = true;
    const s = this.scene = new THREE.Scene();
    r.toneMapping = THREE.NeutralToneMapping; r.toneMappingExposure = 1.08;
    s.add(new THREE.HemisphereLight(0xcfe0ff, 0x8f7a96, 1.35));
    const sun = this.sun = new THREE.DirectionalLight(0xffe4b8, 3.3); sun.castShadow = true; sun.shadow.mapSize.set(2048, 2048); sun.shadow.bias = -.0006; sun.shadow.normalBias = .03; s.add(sun, sun.target);
    this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 400);
    this.center = new V3(); this.zoom = 9; this.goal = null;
    this.board = new THREE.Group(); this.live = new THREE.Group(); this.marks = new THREE.Group(); this.fx = new THREE.Group(); s.add(this.board, this.live, this.marks, this.fx);
    this.ground = new Ground(s, puffGeo()); this.clouds = new Clouds(s); this.shake = 0; this.ray = new THREE.Raycaster(); this.plane = new THREE.Plane(new V3(0, 1, 0), 0);
    addEventListener('resize', () => this.resize()); this.resize();
    this.input();
    let last = performance.now();
    const loop = now => { requestAnimationFrame(loop); const dt = Math.min(.05, (now - last) / 1000); last = now; this.frame(dt); };
    requestAnimationFrame(loop);
  }

  resize() { const w = innerWidth, h = innerHeight; this.r.setSize(w, h, false); this.w = w; this.h = h; this.place(); }
  place() {
    const a = this.w / this.h, z = this.zoom; Object.assign(this.cam, { left: -z * a, right: z * a, top: z, bottom: -z });
    const d = 90, el = .64, az = Math.PI / 4;
    this.cam.position.set(this.center.x + Math.sin(az) * Math.cos(el) * d, Math.sin(el) * d, this.center.z + Math.cos(az) * Math.cos(el) * d);
    this.cam.lookAt(this.center); if (this.shake) { this.cam.position.x += Math.sin(this.time * 71) * this.shake; this.cam.position.y += Math.sin(this.time * 93) * this.shake; } this.cam.updateProjectionMatrix(); this.cam.updateMatrixWorld();
  }
  focus(x, y, zoom) { this.goal = { p: new V3(x * T, 0, y * T), z: zoom || this.zoom }; }

  input() {
    const c = this.canvas, pts = new Map(); let moved = 0, pinch = 0;
    c.addEventListener('pointerdown', e => { try { c.setPointerCapture(e.pointerId); } catch {} pts.set(e.pointerId, [e.clientX, e.clientY]); if (pts.size === 1) moved = 0; pinch = 0; });
    c.addEventListener('pointermove', e => {
      const p = pts.get(e.pointerId);
      if (!p) { this.onhover?.(this.pick(e.clientX, e.clientY)); return; }
      if (pts.size === 1) { const dx = e.clientX - p[0], dy = e.clientY - p[1]; moved += Math.abs(dx) + Math.abs(dy); if (moved > 7) this.pan(dx, dy); }
      p[0] = e.clientX; p[1] = e.clientY;
      if (pts.size === 2) { moved = 99; const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) this.setZoom(this.zoom * pinch / d); pinch = d; }
    });
    const up = e => { if (pts.delete(e.pointerId) && e.type === 'pointerup' && moved <= 7 && !pts.size) { const t = this.pick(e.clientX, e.clientY); this.ontap?.(t); } };
    c.addEventListener('pointerup', up); c.addEventListener('pointercancel', up);
    c.addEventListener('wheel', e => { e.preventDefault(); this.setZoom(this.zoom * (1 + Math.sign(e.deltaY) * .1)); }, { passive: false });
  }
  setZoom(z) { this.zoom = Math.max(3.6, Math.min((this.S?.size || 14) * 1.45, z)); this.goal = null; this.place(); }
  pan(dx, dy) {
    const k = this.zoom * 2 / this.h, sx = -dx * k, sy = -dy * k / Math.sin(.64), q = Math.SQRT1_2, lim = (this.S?.size || 14) * T;
    this.center.x = Math.max(-T, Math.min(lim, this.center.x + (sx + sy) * q)); this.center.z = Math.max(-T, Math.min(lim, this.center.z + (-sx + sy) * q)); this.goal = null; this.place();
  }
  pick(px, py) {
    if (!this.S) return null;
    this.ray.setFromCamera(new THREE.Vector2(px / this.w * 2 - 1, 1 - py / this.h * 2), this.cam);
    const hit = this.ray.intersectObjects([...this.units.values()].filter(u => u.g.visible).map(u => u.g), true)[0];
    if (hit) { let o = hit.object; while (o && !o.userData.unit) o = o.parent; const u = this.who(o?.userData.unit); if (u) return { x: u.x, y: u.y, unit: true }; }
    this.plane.constant = -.6; const f = this.ray.ray.intersectPlane(this.plane, new V3()); this.plane.constant = 0;
    if (f) { const x = Math.round(f.x / T), y = Math.round(f.z / T); if (x >= 0 && y >= 0 && x < this.S.size && y < this.S.size && !this.sees(x, y)) return { x, y, fog: true }; }
    const p = this.ray.ray.intersectPlane(this.plane, new V3()); if (!p) return null;
    const x = Math.round(p.x / T), y = Math.round(p.z / T); return x < 0 || y < 0 || x >= this.S.size || y >= this.S.size ? null : { x, y };
  }
  screen(x, h, z) { const v = new V3(x, h, z).project(this.cam); return [(v.x + 1) / 2 * this.w, (1 - v.y) / 2 * this.h]; }

  // ---------------------------------------------------------- state -> scene
  open(S, viewer) {
    this.S = S; this.viewer = viewer; for (const u of this.units.values()) this.drop(u); for (const c of this.cities.values()) this.dropCity(c);
    this.units.clear(); this.cities.clear(); this.fx.clear(); this.marks.clear(); this.tweens.clear(); this.labels.querySelectorAll('.fl').forEach(e => e.remove()); this.at0 = null; this.shake = 0;
    const m = (S.size - 1) * T / 2, R = S.size * T * .75; this.sun.position.set(m - 13, 27, m + 19); this.sun.target.position.set(m, 0, m);
    Object.assign(this.sun.shadow.camera, { left: -R, right: R, top: R, bottom: -R, near: 1, far: 90 }); this.sun.shadow.camera.updateProjectionMatrix();
    this.sync(true);
  }
  who(id) { return this.S.units.find(q => q.id === id) || (this.S.wild || []).find(q => q.id === id); }
  sees(x, y) { return this.viewer < 0 || explored(this.S, this.viewer, x, y); }
  inst(geo, material, list, shadow = true, group = this.board) {
    if (!list.length) return; const m = new THREE.InstancedMesh(geo, material, list.length);
    list.forEach((o, i) => { tmp.position.set(o.x, o.y || 0, o.z); tmp.rotation.set(0, o.r || 0, 0); tmp.scale.set(o.sx || o.s || 1, o.sy || o.s || 1, o.sz || o.s || 1); tmp.updateMatrix(); m.setMatrixAt(i, tmp.matrix); if (o.c) m.setColorAt(i, color.set(o.c)); });
    m.castShadow = shadow; m.receiveShadow = true; m.frustumCulled = false; group.add(m); return m;
  }
  terrain() {
    const S = this.S, n = S.size, B = {}, put = (k, o) => (B[k] ||= []).push(o), roads = [];
    this.board.traverse(o => o.isInstancedMesh && o.dispose()); this.board.clear();
    const me = this.viewer >= 0 ? S.players[this.viewer] : null, knows = t => !me || me.techs.includes(t);
    for (const t of S.tiles) {
      const x = t.x * T, z = t.y * T, h = hash(t.x, t.y), vis = this.sees(t.x, t.y), w = isWater(t);
      if (!vis || holeAt(S, t.x, t.y)) continue;
      const unit = S.units.some(u => u.x === t.x && u.y === t.y) || !!S.wild?.some(u => u.x === t.x && u.y === t.y);
      if (cityAt(S, t.x, t.y)) { /* city meshes are separate */ }
      else if (t.village) put('village', { x, z, s: unit ? .9 : 1.05 });
      else if (t.ruin) put('ruin', { x, z, s: 1 });
      else {
        if (t.t === 'forest') put('forest_' + t.biome, { x: x - (unit ? .12 : 0), z: z - (unit ? .12 : 0), r: Math.floor(h * 4) * Math.PI / 2, s: t.b === 'lumber' ? .8 : 1.04, sy: t.b === 'temple' ? .6 : t.res ? .85 : 1.05 });
        if (t.t === 'mountain') put('mountain_' + t.biome, { x, z, s: 1.06 });
        if (t.res === 'fruit') put('fruit_' + t.biome, { x, z, s: 1.5 });
        if (t.res === 'animal') put('animal_' + t.biome, { x: x + .5, z: z + .5, s: 1.05 });
        if (t.res === 'fish') put('fish', { x, z, y: -.36, s: 1.35 });
        if (t.res === 'crop' && (knows('organization') || knows('farming'))) put('crop', { x, z, s: 1.05, sy: 1.5 });
        if (t.res === 'metal' && (knows('climbing') || knows('mining'))) put('metal', { x, z, s: 1.15 });
        if (graveAt(S, t.x, t.y)) put('grave', { x: x + (t.t === 'field' ? 0 : .35), z: z + (t.t === 'field' ? 0 : .35), y: t.t === 'mountain' ? .9 : 0, s: .95 });
        if (t.b === 'port') { const o = tileOwner(S, t); put('port_' + (o >= 0 ? S.players[o].tribe : t.biome), { x, z, y: -.38, s: 1.04, r: quay(S, t) }); }
        else if (t.b) put(t.b, { x, z, s: t.b === 'farm' ? 1.05 : t.t === 'mountain' && t.b === 'temple' ? .7 : 1, y: t.t === 'mountain' && t.b === 'temple' ? .95 : 0 });
      }
      if (t.road || cityAt(S, t.x, t.y)) for (const q of around(S, t.x, t.y)) if ((q.road || cityAt(S, q.x, q.y)) && (t.road || q.road)) {
        const dx = q.x - t.x, dz = q.y - t.y; roads.push({ x: x + dx * T / 4, z: z + dz * T / 4, y: .02, r: Math.atan2(dx, dz), sx: .34, sy: .05, sz: T / 2 * Math.hypot(dx, dz) + .1, c: '#d9c08a' });
      }
      if (t.road) roads.push({ x, z, y: .022, sx: .5, sy: .05, sz: .5, r: .6, c: '#d9c08a' });
    }
    this.ground.update(S, (x, y) => this.sees(x, y)); const [band, line] = borders(S, (x, y) => this.sees(x, y));
    const box = memo('box', () => new THREE.BoxGeometry(1, 1, 1)), flat = memo('m0', () => new THREE.MeshLambertMaterial({ color: 0xffffff }));
    this.inst(box, flat, roads, false); this.inst(box, memo('m1', () => new THREE.MeshLambertMaterial({ color: 0xffffff, emissive: 0x333333 })), line, false); const bm = this.inst(box, memo('m2', () => new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: .3, depthWrite: false })), band, false); if (bm) bm.renderOrder = 3;
    this.inst(box, memo('m3', () => new THREE.MeshBasicMaterial({ color: 0x14301c, transparent: true, opacity: .13, depthWrite: false })), seams(S, (x, y) => this.sees(x, y)), false);
    for (const r of S.rocks || []) if (this.sees(r.x, r.y)) put('rockwall', { x: r.x * T, z: r.y * T, r: hash(r.x, r.y) * 6, s: r.t > 1 ? 1 : .8 });
    for (const b of S.belly || []) { const L = b.tiles.filter(([x, y]) => this.sees(x, y)); if (L.length) this.board.add(pit(L)); }
    for (const k in B) this.inst(k.startsWith('port_') ? tinted('port', k.slice(5)) : envGeo(k), mat, B[k]);
    this.fires = []; for (const f of S.fires || []) if (this.sees(f.x, f.y)) for (let i = 0; i < 4; i++) { if (f.lava && !i) { const q = new THREE.Mesh(memo('lv', () => new THREE.CircleGeometry(.98, 9).rotateX(-Math.PI / 2)), glowing('#ff6a1f')), w = new THREE.Mesh(memo('lv2', () => new THREE.CircleGeometry(.62, 7).rotateX(-Math.PI / 2)), glowing('#ffc04a')); q.position.set(f.x * T, .1, f.y * T); w.position.set(.1, .01, -.06); q.rotation.y = hash(f.x, f.y) * 6; q.add(w); this.board.add(q); } const m = flame(f.lava ? .8 : 1, !f.lava), a = i * 1.7 + hash(f.x, f.y) * 6, r = .5 + (i % 2) * .22; m.position.set(f.x * T + Math.cos(a) * r, at(S, f.x, f.y).t === 'mountain' ? .5 : 0, f.y * T + Math.sin(a) * r); m.userData.k = (.7 + (i * 7 % 4) * .13) * (f.t > 1 ? 1 : .68); this.board.add(m); this.fires.push(m); }
    this.paper = []; for (const f of S.seals || []) if (this.sees(f.x, f.y)) { const m = new THREE.Mesh(memo('sl', () => new THREE.BoxGeometry(.3, .74, .03)), glowing('#f7f1e1')), k = new THREE.Mesh(memo('sl2', () => new THREE.OctahedronGeometry(.13, 0).scale(1, 1.5, .5)), glowing(TRIBES[S.players[f.p].tribe].color)), r = new THREE.Mesh(memo('sl3', () => new THREE.RingGeometry(.5, .62, 9).rotateX(-Math.PI / 2)), glowing('#22c7c0', .85)); m.add(k); m.position.set(f.x * T, .85, f.y * T); r.position.set(f.x * T, .1, f.y * T); this.board.add(m, r); this.paper.push(m); }
    this.zones = []; for (const z of S.zones || []) if (this.sees(z.x, z.y)) { const g = zoneGroup(z); g.position.set(z.x * T, 0, z.y * T); g.userData.k = z.kind; this.board.add(g); this.zones.push(g); }
    // resources we know how to use shine: gold when there are stars for it, faint when not yet
    this.shine = []; if (me && this.viewer >= 0 && !S.over) for (const t of S.tiles) if (t.res && !t.b && tileOwner(S, t) === this.viewer) { const a = tileActions(S, this.viewer, t.x, t.y).find(q => ACTIONS[q.id].res === t.res); if (!a) continue; const m = new THREE.Mesh(memo('gl', () => new THREE.PlaneGeometry(2.5, 2.5).rotateX(-Math.PI / 2)), glowMat(a.ok)); m.position.set(t.x * T, isWater(t) ? -.26 : .07, t.y * T); m.renderOrder = 4; this.board.add(m); this.shine.push(m); if (a.ok) { const s = new THREE.Mesh(memo('gs', () => new THREE.OctahedronGeometry(.17, 0).scale(1, 1.5, 1)), memo('gsm', () => new THREE.MeshBasicMaterial({ color: '#ffe45c', toneMapped: false }))); s.add(new THREE.Mesh(memo('gs2', () => new THREE.OctahedronGeometry(.235, 0).scale(1, 1.42, 1)), memo('gsm2', () => new THREE.MeshBasicMaterial({ color: '#7a3a00', side: THREE.BackSide, toneMapped: false })))); s.position.set(t.x * T, 1.3, t.y * T); s.userData.y = t.t === 'mountain' ? 2.7 : t.t === 'forest' ? 1.9 : 1.25; this.board.add(s); this.shine.push(s); } }
    // an enemy stands in this city: it burns until the city falls or he is driven out
    this.siege = S.cities.filter(c => this.sees(c.x, c.y) && besieged(S, c)); for (const c of this.siege) for (const [x, z, k, y] of [[-.62, .1, 1.25, .1], [-.1, -.55, 1.5, .25], [.05, .25, 1.05, .5], [.62, -.45, 1.2, .1], [-.45, .75, 1, .05], [.75, .3, .8, .05]]) { const m = flame(1); m.position.set(c.x * T + x, y, c.y * T + z); m.userData.k = k; this.board.add(m); this.fires.push(m); }
    this.clouds.update(n, (x, y) => this.sees(x, y));
  }
  spot(u) {
    const S = this.S, t = at(S, u.x, u.y), c = cityAt(S, u.x, u.y); let x = u.x * T, z = u.y * T, y = 0, s = bodyScale(u.type, clan(S, u.p));
    if (isWater(t)) { y = -.2; const b = boatOf(S, u); s *= b === 'raft' ? .84 : .98; if (t.b === 'port') { const r = quay(S, t), a = .3, b = .42; x += Math.cos(r) * a + Math.sin(r) * b; z += -Math.sin(r) * a + Math.cos(r) * b; s *= .86; } }
    else if (c) { x += .58; z += .58; s *= .84; } else if (t.village || t.ruin) { x += .5; z += .5; s *= .9; }
    else if (t.t === 'forest') { x += .4; z += .4; s *= .94; } else if (t.t === 'mountain') { y = 1.0; s *= .86; } else if (t.b && t.b !== 'farm') { x += .5; z += .5; s *= .86; }
    else { x += .06; z += .06; }
    return { x, y, z, s };
  }
  addUnit(u) {
    const tribe = clan(this.S, u.p), g = new THREE.Group(), body = unitGroup(tribe, u.type), seat = new THREE.Group(); seat.add(body); g.add(seat); g.userData.unit = u.id;
    const raft = new THREE.Mesh(envGeo('raft'), mat); raft.visible = false; raft.castShadow = true; g.add(raft);
    const el = document.createElement('div'); el.className = 'hp'; el.style.setProperty('--c', u.p < 0 ? WILD : TRIBES[tribe].color); this.labels.append(el);
    const p = this.spot(u); g.position.set(p.x, p.y, p.z); g.scale.setScalar(p.s); body.rotation.y = .62; this.live.add(g);
    const o = { id: u.id, g, body, seat, raft, boat: null, el, seed: hash(u.id, 3) * 6, tall: new THREE.Box3().setFromObject(body).max.y / p.s, type: u.type, tribe, p: u.p }; if (tribe === 'phran' && u.type === 'giant') o.tall *= .86; o.tall0 = o.tall; this.units.set(u.id, o); this.dress(u, o); return o;
  }
  /** put a unit aboard a boat, or back on its feet */
  rig(o, k) {
    if (o.boat === k) return; o.boat = k; o.raft.visible = !!k; const [y, z, s] = SEAT[k] || [0, 0, 1]; o.sit = [y, z]; o.seat.scale.setScalar(s); o.seat.position.set(0, y, 0);
    if (k) o.raft.geometry = boatGeo(k, o.tribe); o.tall = Math.max(o.tall0 * s + y, k === 'scout' ? 1.95 : k === 'bomber' ? 1.5 : 0);
  }
  dress(u, o) {
    const S = this.S, mine = u.p === this.viewer && S.cur === u.p && !S.over, used = mine && !u.mv && !u.at, m = u.type === 'spirit' && o.tribe === 'takhon' || u.fake && u.p === this.viewer ? ghostly : used ? dim : mat;
    o.ready = mine && (u.mv || u.at); o.haunt = u.haunt;
    if (o.m !== m) { o.m = m; o.body.traverse(q => { if (q.isMesh && !q.userData.glow) q.material = m; }); }
    this.rig(o, boatOf(S, u)); o.g.visible = this.sees(u.x, u.y);
    const shield = defBonus({ ...S }, { ...u, haunt: false }), key = [Math.ceil(u.hp), u.vet, u.kills >= 3, u.haunt, u.sick, shield, o.ready].join();
    if (o.key !== key) { o.key = key; o.el.className = 'hp' + (shield > 1 ? ' sh' : '') + (shield > 2 ? ' wall' : '') + (u.haunt ? ' haunt' : u.sick ? ' sick' : '') + (o.ready ? ' ready' : '') + (u.hp <= u.max * .4 ? ' low' : ''); o.el.innerHTML = `<b>${Math.ceil(u.hp)}</b>${u.vet ? '<i></i>' : ''}`; }
  }
  drop(o) { this.live.remove(o.g); o.el.remove(); }
  dropCity(o) { this.live.remove(o.m); o.el.remove(); }
  sync(full = false) {
    const S = this.S; this.terrain();
    const all = S.wild ? [...S.units, ...S.wild] : S.units, ids = new Set(all.map(u => u.id)); for (const [id, o] of this.units) if (!ids.has(id)) { this.drop(o); this.units.delete(id); }
    for (const u of all) {
      let o = this.units.get(u.id); if (o && (o.type !== u.type || o.p !== u.p)) { this.drop(o); this.units.delete(u.id); o = null; } o ||= this.addUnit(u); const p = this.spot(u); o.g.position.set(p.x, p.y, p.z); o.g.scale.setScalar(p.s); this.dress(u, o);
    }
    for (const c of S.cities) {
      const tribe = S.players[c.p].tribe, k = [tribe, c.level, c.capital, c.wall].join(); let o = this.cities.get(c.id);
      if (!o) { const m = new THREE.Mesh(undefined, mat); m.castShadow = m.receiveShadow = true; m.position.set(c.x * T, 0, c.y * T); this.live.add(m); const el = document.createElement('div'); el.className = 'city'; this.labels.append(el); o = { m, el }; this.cities.set(c.id, o); }
      if (o.k !== k) { o.k = k; o.m.geometry = cityGeo(tribe, c.level, c.capital, c.wall); }
      o.m.visible = this.sees(c.x, c.y);
      const n = supported(S, c), cap = capacity(c), bars = Array.from({ length: c.level + 1 }, (_, i) => `<u class="${i < c.pop ? 'on' : ''}">${i < n ? '•' : ''}</u>`).join('');
      o.el.classList.toggle('siege', besieged(S, c)); const html = `<span>${c.capital ? '<i class="g g-crown"></i>' : ''}${c.name}<em><i class="g g-star"></i>${cityIncome(S, c)}</em></span><p>${bars}</p>`;
      o.el.style.setProperty('--c', TRIBES[tribe].color); if (o.html !== html) o.el.innerHTML = o.html = html;
    }
  }

  // ---------------------------------------------------------- markers
  mark({ sel, moves = [], attacks = [], tiles = [] } = {}) {
    this.marks.clear(); this.labels.querySelectorAll('.pv').forEach(e => e.remove());
    const ring = memo('ring', () => new THREE.RingGeometry(.62, .8, 4, 1, Math.PI / 4).rotateX(-Math.PI / 2)), dot = memo('dot', () => new THREE.CylinderGeometry(.3, .38, .1, 6));
    const M = (c, o = 1) => memo('mk' + c + o, () => new THREE.MeshBasicMaterial({ color: c, transparent: true, opacity: o, depthTest: false }));
    const add = (g, m, x, y, s = 1, h = .08) => { const q = new THREE.Mesh(g, m); q.position.set(x * T, h, y * T); q.scale.setScalar(s); q.renderOrder = 5; this.marks.add(q); return q; };
    if (sel) add(ring, M('#ffffff'), sel.x, sel.y, 1.36);
    for (const [x, y] of moves) { const t = at(this.S, x, y); add(dot, M('#ffd84a', .92), x, y, 1, t.t === 'mountain' ? .9 : .1); }
    for (const a of attacks) {
      add(ring, M('#ff3d55'), a.x, a.y, 1.36);
      const e = document.createElement('div'); e.className = 'pv'; e.innerHTML = a.html; e.dataset.x = a.x; e.dataset.y = a.y; this.labels.append(e);
    }
    for (const t of tiles) add(ring, M(t.c || '#7dfff0'), t.x, t.y, 1.2);
  }

  /** tappable icons that hover over units: [{ u, act, html, label }] */
  prompts(list) {
    const key = list.map(q => q.u + q.act).join(); if (key === this.pkey) return; this.pkey = key; this.labels.querySelectorAll('.fa').forEach(e => e.remove());
    this.floats = list.map(q => { const e = document.createElement('div'); e.className = 'fa ' + q.act; e.innerHTML = `<button aria-label="${q.label}"><span>${q.html}</span><b>${q.label}</b></button>`; e.firstChild.addEventListener('click', () => this.onprompt?.(q)); this.labels.append(e); return [q.u, e]; });
  }

  // ---------------------------------------------------------- animation
  tween(ms, fn) { return new Promise(res => { const o = { t: 0, d: ms / 1000 / (this.speed * PACE), fn, res }; this.tweens.add(o); }); }
  float(x, y, text, cls = '') {
    const e = document.createElement('div'); e.className = 'fl ' + cls; e.innerHTML = text; this.labels.append(e);
    this.tween(1100 * this.speed, k => { const [a, b] = this.screen(x * T, 1.7 + k * 1.1, y * T); e.style.transform = `translate(${a}px,${b}px) translate(-50%,-50%) scale(${Math.min(1, k * 7)})`; e.style.opacity = k > .7 ? (1 - k) / .3 : 1; }).then(() => e.remove());
  }
  burst(x, y, c, n = 14, h = .6) {
    const g = memo('bit', () => new THREE.TetrahedronGeometry(.13)), m = memo('b' + c, () => new THREE.MeshBasicMaterial({ color: c }));
    const bits = Array.from({ length: n }, (_, i) => { const b = new THREE.Mesh(g, m), a = i / n * 6.28 + Math.random(); b.userData = [Math.cos(a) * (.6 + Math.random()), 1 + Math.random() * 1.6, Math.sin(a) * (.6 + Math.random())]; this.fx.add(b); return b; });
    this.tween(650, k => bits.forEach(b => { const [p, q, r] = b.userData; b.position.set(x * T + p * k, h + q * k - 2.6 * k * k, y * T + r * k); b.rotation.set(k * 7, k * 5, 0); b.scale.setScalar(1 - k); })).then(() => bits.forEach(b => this.fx.remove(b)));
  }
  face(o, dx, dz) { if (dx || dz) o.body.rotation.y = Math.atan2(dx, dz); }

  // --- body language
  squash(o, v) { const w = 1 / Math.sqrt(v); o.body.scale.set(w, v, w); }
  /** run an animation that a newer one on the same unit may interrupt */
  pose(o, ms, fn) { const k0 = (o.tok = (o.tok || 0) + 1); return this.tween(ms, k => { if (o.tok === k0) fn(k); }); }
  settle(o, from = .74) { this.pose(o, 340, k => { this.squash(o, 1 - (1 - from) * Math.exp(-k * 4.2) * Math.cos(k * 15)); o.air = 0; if (k >= 1) { this.squash(o, 1); o.act = 0; } }); }
  weight(o) { return isGiant(o.type) ? 1 : ['bdefender', 'bswordsman', 'bknight'].includes(o.type) || o.tribe !== 'jamlaeng' && ['rider', 'knight', 'catapult'].includes(o.type) && !(o.tribe === 'phidip' && o.type === 'catapult') ? .5 : .2; }
  touch(o, i, wet) {
    const p = o.g.position, W = this.weight(o); sfx('land', { type: o.type, i, pan: this.pan01(p) }); if (W === 1) this.shake = Math.max(this.shake, .16);
    if (wet) this.smoke(p.x, -.1, p.z, 6, .5, '#d8f6ff'); else this.smoke(p.x, p.y + .06, p.z, W === 1 ? 10 : 5, .3 + W * .35, '#fff6e4');
  }
  pan01(p) { return Math.max(-.8, Math.min(.8, (this.screen(p.x, 0, p.z)[0] / this.w - .5) * 1.4)); }
  smoke(x, y, z, n, r, c = '#ffffff') {
    const g = memo('sm', () => new THREE.IcosahedronGeometry(.16, 0)), m = memo('sm' + c, () => new THREE.MeshBasicMaterial({ color: c, toneMapped: false }));
    const L = Array.from({ length: n }, (_, i) => { const b = new THREE.Mesh(g, m), a = i / n * 6.283 + Math.random() * .5, q = r * (.7 + Math.random() * .6); b.userData = [Math.cos(a) * q, Math.random() * .4 * r + .08, Math.sin(a) * q, .6 + Math.random() * .7]; this.fx.add(b); return b; });
    this.tween(420, k => { const e = 1 - (1 - k) ** 3; L.forEach(b => { const [p, q, s, w] = b.userData; b.position.set(x + p * e, y + q * e, z + s * e); b.scale.setScalar(w * (.35 + r) * (k < .25 ? k * 4 : (1 - k) * 1.33)); b.rotation.set(k * 3, a1(b) + k * 2, 0); }); }).then(() => L.forEach(b => this.fx.remove(b)));
  }
  flash(o) { const w = memo('white', () => new THREE.MeshBasicMaterial({ color: 0xffffff, toneMapped: false })); o.body.traverse(q => { if (q.isMesh && !q.userData.glow) q.material = w; }); this.tween(85, () => {}).then(() => { o.m = null; const u = this.who(o.id); if (u) this.dress(u, o); else o.body.traverse(q => { if (q.isMesh && !q.userData.glow) q.material = mat; }); }); }
  /** the wood catches fire, then `then` swaps the ground underneath the smoke */
  async blaze(x, y, then) {
    const L = Array.from({ length: 9 }, (_, i) => { const f = flame(), a = i * 2.4, r = .2 + (i % 3) * .3; f.position.set(x * T + Math.cos(a) * r, .05, y * T + Math.sin(a) * r); f.scale.setScalar(0); f.userData = [i * .05, .9 + (i * 7 % 5) * .16]; this.fx.add(f); return f; }); let puff = 0;
    sfx('burn', { pan: this.pan01(new V3(x * T, 0, y * T)) });
    await this.tween(820, k => { L.forEach((f, i) => { const q = Math.max(0, Math.min(1, (k - f.userData[0]) * 3.2)), w = Math.sin(k * 46 + i * 2); f.scale.set(q * f.userData[1] * (1 + w * .1), q * f.userData[1] * (1.25 + w * .22), q * f.userData[1] * (1 + w * .1)); f.rotation.y = k * 3 + i; }); if (k * 5 > puff) { puff++; this.smoke(x * T, 1 + puff * .16, y * T, 5, .5, '#5a5560'); } });
    then(); this.smoke(x * T, .4, y * T, 14, 1, '#6d6670'); this.burst(x, y, '#ffb13d', 12, .5);
    await this.tween(300, k => L.forEach(f => f.scale.setScalar(f.userData[1] * (1 - k) + .001))); L.forEach(f => this.fx.remove(f));
  }
  /** crouch, leap, land */
  async hop(o, to, { h = .78, ms = 205, i = 0, s = o.g.scale.x, last = true, wet } = {}) {
    const a = o.g.position.clone(), s0 = o.g.scale.x, H = h * (1 - this.weight(o) * .35); o.act = 1;
    await this.pose(o, i ? 34 : 70, k => this.squash(o, 1 - .25 * Math.sin(k * Math.PI / 2))); sfx('leap', { pan: this.pan01(a) });
    await this.pose(o, ms + this.weight(o) * 70, k => {
      const q = k < .5 ? k * k * 1.2 + k * .4 : 1 - (1 - k) * (1 - k) * 1.2 - (1 - k) * .4; o.g.position.set(a.x + (to.x - a.x) * q, a.y + (to.y - a.y) * k + 4 * H * k * (1 - k), a.z + (to.z - a.z) * q); o.g.scale.setScalar(s0 + (s - s0) * k);
      this.squash(o, 1 + .2 * Math.sin(Math.min(1, k * 1.25) * Math.PI)); o.body.rotation.x = Math.cos(k * Math.PI) * .2; o.air = Math.sin(k * Math.PI);
    });
    o.g.position.set(to.x, to.y, to.z); o.body.rotation.x = 0; o.air = 0; this.touch(o, i, wet); if (last) this.settle(o); else this.squash(o, .78);
  }
  /** ships glide, pitch a little and leave foam behind */
  async sail(o, to, i, last) {
    const a = o.g.position.clone(), s0 = o.g.scale.x; o.act = 1; if (!i) sfx('sail', { pan: this.pan01(a), big: o.boat === 'jug' || o.boat === 'bomber' }); let n = 0;
    await this.pose(o, o.boat === 'raft' ? 300 : 235, k => { const q = i ? (last ? 1 - (1 - k) ** 1.6 : k) : last ? ease(k) : k ** 1.4; o.g.position.set(a.x + (to.x - a.x) * q, a.y + (to.y - a.y) * q, a.z + (to.z - a.z) * q); o.g.scale.setScalar(s0 + (to.s - s0) * k); o.raft.rotation.x = -.07 * Math.sin(k * Math.PI); if (k * 4 > n) { n++; this.smoke(o.g.position.x, -.3, o.g.position.z, 4, .42, '#e6f8ff'); } });
    o.g.position.set(to.x, to.y, to.z); o.raft.rotation.x = 0; if (last) o.act = 0;
  }
  /** some units have something to say */
  talk(o, chance, what) { if (this.chatty) return say(o.tribe + '/' + (what === '!' ? o.type + '!' : what || o.type), { pan: this.pan01(o.g.position), hold: 1.3 }); if (what === '!') what = o.type + '!'; say(o.tribe + '/' + (what || o.type), { chance, pan: this.pan01(o.g.position), gap: what && !what.endsWith('!') || chance === 1 ? 2.5 : 4.5 }); }
  /** little jump on the spot, when picked or happy */
  nudge(id, h = .32, quiet) { const o = this.units.get(id); if (!o || o.act || !o.g.visible) return; if (!quiet) { sfx('select', { type: o.type }); this.talk(o, .7); } this.hop(o, o.g.position.clone(), { h, ms: 150 }); }
  cheer(p, x, y) { let i = 0; for (const u of this.S.units) if (u.p === p && Math.max(Math.abs(u.x - x), Math.abs(u.y - y)) <= 3) this.tween(60 + i++ * 70, () => {}).then(() => this.nudge(u.id, .5, true)); }
  poke(x, y) { this.clouds.poke(x, y); sfx('cloud', { i: x + y * 2 }); }
  /** population flies to its city one by one, each with a rising note */
  async feed(x, y, c, n) {
    const g = memo('orb', () => new THREE.IcosahedronGeometry(.17, 0)), m = memo('orbm', () => new THREE.MeshBasicMaterial({ color: '#ffd84a', toneMapped: false })), a = new V3(x * T, .6, y * T), b = new V3(c.x * T, .7, c.y * T), city = this.cities.get(c.id);
    const L = Array.from({ length: Math.min(8, n) }, (_, i) => { const o = new THREE.Mesh(g, m); o.position.copy(a); o.scale.setScalar(0); this.fx.add(o); return this.tween(i * 95 + 1, () => {}).then(() => this.tween(330, k => { o.position.lerpVectors(a, b, ease(k)); o.position.y += Math.sin(k * Math.PI) * 1.7; o.scale.setScalar(Math.min(1.2, k * 6)); o.rotation.set(k * 6, k * 5, 0); })).then(() => { this.fx.remove(o); sfx('pop1', { i }); this.smoke(b.x, .7, b.z, 4, .3, '#ffe58a'); if (city) this.tween(130, k => city.m.scale.set(1 + .03 * Math.sin(k * Math.PI), 1 + .07 * Math.sin(k * Math.PI), 1 + .03 * Math.sin(k * Math.PI))); }); }); await Promise.all(L);
  }

  async play(ev) {
    const S = this.S;
    for (const e of ev) {
      const u = e.u && this.who(e.u); let o = e.u && this.units.get(e.u);
      switch (e.e) {
        case 'move': {
          if (!o) break; const p = e.path, seen = p.some(([x, y]) => this.sees(x, y)); if (!seen) break; o.g.visible = true;
          for (let i = 1; i < p.length; i++) {
            const a = o.g.position, w = at(S, ...p[i]), was = isWater(at(S, ...p[i - 1])), last = i === p.length - 1, wet = isWater(w), sp = last && u ? this.spot(u) : { x: p[i][0] * T, z: p[i][1] * T, y: w.t === 'mountain' ? 1 : wet ? -.2 : 0, s: o.g.scale.x };
            this.face(o, sp.x - a.x, sp.z - a.z); if (was && wet) await this.sail(o, sp, i - 1, last); else { if (!wet) this.rig(o, null); await this.hop(o, sp, { i: i - 1, s: sp.s, last, wet }); if (wet) { sfx('splash', { pan: this.pan01(a) }); this.rig(o, u ? boatOf(S, u) : 'raft'); this.smoke(sp.x, -.2, sp.z, 12, .8, '#d8f6ff'); } }
            this.at0 = p[i]; if (!this.sees(...p[i])) o.g.visible = false;
          }
          this.turnTo(o, .62); if (u && S.cities.some(c => c.x === u.x && c.y === u.y && c.p !== u.p)) { sfx('burn', { pan: this.pan01(o.g.position) }); this.sync(); this.float(u.x, u.y, 'ไฟไหม้เมือง!', 'dmg'); } break;
        }
        case 'attack': {
          const d = this.units.get(e.d); if (!o || !d || !(o.g.visible || d.g.visible)) break;
          const a = o.g.position.clone(), b = d.g.position.clone(), dir = b.clone().sub(a).setY(0).normalize(), gun = o.boat === 'bomber' || !o.boat && o.tribe === 'rachan' && o.type === 'catapult', _t = !e.back && this.talk(o, isGiant(o.type) ? .6 : .4, '!'), heavy = gun || isGiant(o.type) || !o.boat && o.type === 'catapult' && !['phidip', 'jamlaeng', 'yantra', 'phran'].includes(o.tribe), breath = !o.boat && o.type === 'giant' && o.tribe === 'phidip', y0 = o.body.rotation.y; o.act = d.act = 1; this.face(o, dir.x, dir.z);
          if (e.far) {
            const odd = ['takhon', 'phidip', 'jamlaeng', 'yantra', 'phran'].includes(o.tribe), rock = gun || !o.boat && o.type === 'catapult' && !odd, magic = !o.boat && (breath || isGiant(o.type) || o.type === 'head' || o.type === 'bcatapult' || o.type === 'catapult' && !rock), m = new THREE.Mesh(rock ? memo('rk', () => new THREE.IcosahedronGeometry(.24, 0)) : magic ? memo('mg', () => new THREE.OctahedronGeometry(.22, 0)) : memo('ar', () => new THREE.ConeGeometry(.08, .6, 5).rotateX(Math.PI / 2)), memo('pj' + rock + magic, () => new THREE.MeshBasicMaterial({ color: rock ? '#5f6c7a' : magic ? '#8ff5e0' : '#fff3d0' }))), arm = !gun && o.body.userData.parts.Arm;
            await this.pose(o, 130, k => { this.squash(o, 1 - .16 * k); o.body.rotation.x = -.2 * k; if (arm) arm.rotation.x = -.35 * k; }); if (gun) { const s = o.g.scale.x; this.smoke(a.x + dir.x * .9 * s, .75, a.z + dir.z * .9 * s, 14, .7, '#f3efe6'); this.burst((a.x + dir.x) / T, (a.z + dir.z) / T, '#ffb13d', 8, .8); this.shake = .2; } sfx(gun ? 'cannon' : rock ? 'sling' : breath ? 'roar' : magic ? 'spell' : 'bow', { pan: this.pan01(a) });
            this.pose(o, 260, k => { this.squash(o, 1 + .14 * Math.exp(-k * 5) * Math.cos(k * 11)); o.body.rotation.x = .2 * (1 - k) ** 2; if (arm) arm.rotation.x = (k < .3 ? k / .3 : 1 - (k - .3) / .7) * 1.35; if (k >= 1) o.act = 0; }); this.fx.add(m); let n = 0;
            await this.tween(rock ? 420 : 240, k => { const q = new V3(a.x + (b.x - a.x) * k, 1 + Math.sin(k * Math.PI) * (rock ? 2.8 : .9), a.z + (b.z - a.z) * k); m.lookAt(q); m.position.copy(q); if (k * (breath ? 14 : 7) > n) { n++; this.smoke(q.x, q.y + (breath ? .3 : 0), q.z, breath ? 4 : 1, breath ? .5 : .12, breath ? (n % 2 ? '#63dd9c' : '#d2ffe0') : magic ? '#8ff5e0' : '#ffffff'); } }); this.fx.remove(m);
          } else {
            const back = a.clone().addScaledVector(dir, -.24), hit = a.clone().lerp(b, .6);
            await this.pose(o, 120, k => { o.g.position.lerpVectors(a, back, ease(k)); this.squash(o, 1 - .24 * k); o.body.rotation.x = -.16 * k; }); sfx('swing', { pan: this.pan01(a) });
            await this.pose(o, 115, k => { o.g.position.lerpVectors(back, hit, k * k); o.g.position.y += Math.sin(k * Math.PI) * .55; this.squash(o, 1.16); o.body.rotation.x = -.16 + .62 * k; o.air = 1; });
          }
          if (e.miss) { sfx('haunt'); this.float(b.x / T, b.z / T, 'ตัวปลอม!', 'soul'); this.smoke(b.x, .8, b.z, 14, 1, '#6a4bb0'); if (!e.far) { const f = o.g.position.clone(); await this.pose(o, 260, k => { o.g.position.lerpVectors(f, a, ease(k)); o.g.position.y = a.y + Math.sin(k * Math.PI) * .4; o.body.rotation.x = .4 * (1 - k); }); o.g.position.copy(a); o.body.rotation.x = 0; this.settle(o, .8); } this.turnTo(o, y0); break; }
          sfx('hit', { dmg: e.dmg, type: e.far ? '' : o.type, heavy, pan: this.pan01(b) }); this.flash(d); this.hurt(d, e.dmg); this.smoke(b.x, b.y + .7, b.z, 7, .55, '#ffe9a8'); this.burst(b.x / T, b.z / T, '#ffffff', 5, .8); this.shake = Math.max(this.shake, heavy ? .26 : .05 + e.dmg * .012);
          await this.tween(heavy ? 95 : 65, () => {});                                   // hit-stop
          this.pose(d, 300, k => { const q = Math.sin(Math.min(1, k * 1.15) * Math.PI) * (.2 + e.dmg * .018); d.g.position.set(b.x + dir.x * q, b.y, b.z + dir.z * q); this.squash(d, 1 - .24 * Math.exp(-k * 5) * Math.cos(k * 14)); d.body.rotation.x = -.3 * (1 - k) ** 2; if (k >= 1) { d.act = 0; d.g.position.copy(b); } });
          if (!e.far) { const f = o.g.position.clone(); await this.pose(o, 210, k => { o.g.position.lerpVectors(f, a, ease(k)); o.g.position.y = a.y + Math.sin(k * Math.PI) * .5; o.body.rotation.x = .46 * (1 - k) - .12 * Math.sin(k * Math.PI); this.squash(o, 1 + .1 * Math.sin(k * Math.PI)); o.air = Math.sin(k * Math.PI); }); o.g.position.copy(a); o.body.rotation.x = 0; this.touch(o, 0); this.settle(o, .8); } else await this.tween(170, () => {});
          if (d.boat) { sfx('splash', { pan: this.pan01(b) }); this.smoke(b.x, -.2, b.z, 10, .8, '#d8f6ff'); }
          this.turnTo(o, y0); break;
        }
        case 'ship': {
          if (!u || !o?.g.visible) break; const p = o.g.position; o.act = 1; sfx('hammer', { pan: this.pan01(p) }); this.smoke(p.x, .2, p.z, 14, 1, '#fff6e4');
          await this.pose(o, 330, k => { o.g.scale.y = o.g.scale.x * (1 - .5 * Math.sin(k * Math.PI / 2)); }); this.rig(o, boatOf(S, u)); const q = this.spot(u); sfx('sail', { big: true }); this.burst(p.x / T, p.z / T, TRIBES[o.tribe].color, 14, .8);
          await this.pose(o, 420, k => { const v = 1 - Math.exp(-k * 6) * Math.cos(k * 15) * .5; o.g.scale.set(q.s * (2 - v), q.s * v, q.s * (2 - v)); }); o.g.scale.setScalar(q.s); o.act = 0; this.float(u.x, u.y, SHIPS[e.id].name, 'gold'); await this.tween(220, () => {}); break;
        }
        case 'hurt': if (o?.g.visible) { sfx('hit', { dmg: e.dmg }); this.flash(o); this.hurt(o, e.dmg); await this.tween(260, () => {}); } break;
        case 'die': {
          if (!o) break; this.units.delete(e.u); o.el.remove(); if (!o.g.visible) { this.drop(o); break; } const p = o.g.position.clone(), s = o.g.scale.x, r = o.body.rotation.y; o.act = 1;
          if (e.poof) { sfx('haunt'); this.smoke(p.x, .8, p.z, 16, 1, '#6a4bb0'); await this.pose(o, 180, k => { o.g.scale.set(s * (1 - k), s * (1 + k), s * (1 - k)); }); this.drop(o); break; }
          if (o.boat) {                              // goes down by the stern
            sfx('sink', { pan: this.pan01(p) }); let n = 0; await this.pose(o, 720, k => { o.g.position.y = p.y - k * k * 2.1; o.g.rotation.x = -.7 * ease(k); o.g.rotation.z = .3 * ease(k); if (k * 7 > n) { n++; this.smoke(p.x, -.25, p.z, 5, .6, '#d8f6ff'); } }); this.drop(o); await this.tween(90, () => {}); break;
          }
          await this.pose(o, 190, k => { o.g.position.y = p.y + Math.sin(k * Math.PI / 2) * .85; o.body.rotation.y = r + k * 4; this.squash(o, 1 + .2 * k); });
          sfx('die', { pan: this.pan01(p) }); this.smoke(p.x, p.y + 1.1, p.z, 13, .85); this.burst(e.x, e.y, TRIBES[o.tribe].color, 12, 1.1); await this.tween(90, k => o.g.scale.setScalar(s * (1 - k) + .001)); this.drop(o); await this.tween(90, () => {}); break;
        }
        case 'spawn': {
          if (!u) break; o = this.units.get(u.id) || this.addUnit(u); if (!o.g.visible) break; const p = this.spot(u); o.act = 1;
          this.talk(o, e.big ? 1 : .55, e.rise && u.type !== 'spirit' ? 'rise' : '');
          if (e.rise) {        // claws its way out of the ground
            sfx('rise', { pan: this.pan01(new V3(p.x, 0, p.z)) }); this.terrain(); let puff = 0;
            await this.pose(o, 640, k => { const q = Math.min(1, k * 1.15), step = Math.floor(q * 4) / 4 + Math.min(1, (q * 4 % 1) * 1.8) / 4; o.g.position.y = p.y - 1.7 * (1 - Math.min(1, step)); o.body.rotation.z = Math.sin(k * 26) * .12 * (1 - k); if (k * 5 > puff) { puff++; this.smoke(p.x, p.y + .05, p.z, 6, .6, puff % 2 ? '#6a5a4b' : '#8b7a66'); } });
            o.g.position.y = p.y; this.smoke(p.x, p.y + .5, p.z, 8, .7, '#9ff0c4'); this.settle(o, .7); await this.tween(120, () => {}); break;
          }
          if (u.type === 'spirit') { sfx('haunt'); this.smoke(p.x, .3, p.z, 9, .7, '#c9fff2'); await this.pose(o, 420, k => { o.g.position.y = p.y - 1.1 + 1.1 * (1 - (1 - k) ** 3); o.g.scale.setScalar(p.s * Math.min(1, k * 1.6)); o.body.rotation.y = .62 + (1 - k) * 5; }); this.settle(o, .85); break; }
          const H = e.big ? 6 : 2.6; await this.pose(o, e.big ? 380 : 230, k => { o.g.position.y = p.y + H * (1 - k * k); this.squash(o, 1.22); o.air = 1; }); o.g.position.y = p.y; if (e.big) { this.shake = .4; sfx('hit', { heavy: 1, dmg: 20 }); this.smoke(p.x, p.y, p.z, 18, 1.5, '#fff6e4'); } else sfx('drop', { type: o.type }); this.touch(o, 2); this.settle(o, e.big ? .6 : .68); await this.tween(e.big ? 420 : 160, () => {}); break;
        }
        case 'reveal': {
          if (e.p !== this.viewer || !e.tiles.length) break; const f = this.at0 || e.tiles[0], gone = e.tiles.slice(0, 90).map(([x, y]) => { const m = this.clouds.chunk(x, y); m.userData = [Math.hypot(x - f[0], y - f[1]) * .09, hash(x, y) - .5]; this.fx.add(m); return m; });
          this.sync(); sfx('reveal', { n: gone.length }); const end = Math.max(...gone.map(m => m.userData[0])) + .5;
          this.tween(end * 1000, k => gone.forEach(m => { const q = Math.max(0, Math.min(1, (k * end - m.userData[0]) / .46)), up = q < .35 ? Math.sin(q / .35 * Math.PI / 2) : 1; m.position.y = up * .55 + q * q * .9; m.rotation.y = m.userData[1] * q * 2.4; const s = q < .3 ? 1 + q * .35 : Math.max(0, 1.1 * (1 - ((q - .3) / .7) ** 2)); m.scale.set(s, s * (1 + up * .1), s); })).then(() => gone.forEach(m => { this.fx.remove(m); m.geometry.dispose(); })); await this.tween(130, () => {}); break;
        }
        case 'capture': {
          const c = cityOf(S, e.city); this.sync(); if (!this.sees(c.x, c.y)) break; sfx('capture'); say(S.players[c.p].tribe + '/capture', { gap: 1.5, hold: 1.2 }); this.smoke(c.x * T, .2, c.y * T, 16, 1.5); this.burst(c.x, c.y, TRIBES[S.players[c.p].tribe].color, 26, 1); this.shake = .12; const m = this.cities.get(c.id).m;
          await this.tween(620, k => { const v = 1 - Math.exp(-k * 6) * Math.cos(k * 17); m.scale.set(1 + (1 - v) * .3, Math.max(.02, v), 1 + (1 - v) * .3); }); m.scale.setScalar(1); this.cheer(c.p, c.x, c.y); break;
        }
        case 'level': {
          const c = cityOf(S, e.city); this.sync(); if (!this.sees(c.x, c.y)) break; const m = this.cities.get(c.id).m; sfx('level'); if (c.p === this.viewer) say(S.players[c.p].tribe + '/level', { chance: .8, hold: 2 }); this.float(c.x, c.y, 'เลเวล ' + e.level, 'gold'); this.burst(c.x, c.y, '#ffd84a', 24, 1); this.smoke(c.x * T, .1, c.y * T, 12, 1.4, '#fff1bf');
          await this.tween(560, k => { const v = 1 + .34 * Math.exp(-k * 4) * Math.sin(k * 19); m.scale.set(2 - v > .7 ? 1 / Math.sqrt(v) : 1, v, 1 / Math.sqrt(v)); }); m.scale.setScalar(1); if (c.p === this.viewer) this.cheer(c.p, c.x, c.y); break;
        }
        case 'build': if (e.id === 'burn' && this.sees(e.x, e.y)) { await this.blaze(e.x, e.y, () => this.sync()); break; }
          if (this.sees(e.x, e.y)) {
          const own = at(S, e.x, e.y).owner, c = own >= 0 && cityOf(S, own); this.sync(); sfx(['fruit', 'hunt', 'fish'].includes(e.id) ? 'harvest' : 'hammer'); this.smoke(e.x * T, .2, e.y * T, 9, .8, '#fff6e4');
          if (e.pop && c && c.p === this.viewer) await this.feed(e.x, e.y, c, e.pop); else await this.tween(170, () => {}); } break;
        case 'heal': if (o?.g.visible) { this.float(u.x, u.y, '+' + e.n, 'heal'); sfx('heal'); this.nudge(e.u, .25, true); } break;
        case 'promote': if (o?.g.visible) { this.float(u.x, u.y, 'ทหารผ่านศึก', 'gold'); this.burst(u.x, u.y, '#ffd84a'); sfx('promote'); this.nudge(e.u, 1.1, true); await this.tween(300, () => {}); } break;
        case 'soul': if (e.p === this.viewer || this.viewer < 0) { this.float(e.x, e.y, '+1 วิญญาณ', 'soul'); sfx('spell'); } break;
        case 'haunt': { const d = this.units.get(e.d), q = d?.g.visible && S.units.find(z => z.id === e.d); if (q) { sfx(e.root ? 'rise' : 'haunt'); this.smoke(q.x * T, .6, q.y * T, 12, .9, e.root ? '#c9532f' : '#a8f5e2'); if (e.root) this.roots(q.x, q.y); this.float(q.x, q.y, 'ขยับไม่ได้!', 'soul'); d.act = 1; await this.pose(d, 460, k => { d.body.rotation.y = .62 + Math.sin(k * 32) * .3 * (1 - k); if (k >= 1) d.act = 0; }); } break; }
        case 'split': {        // the head lifts off, turns once in the air, and glides to its own tile
          const h = S.units.find(q => q.id === e.h); if (!u || !h || !o?.g.visible) { this.sync(); break; } const p = o.g.position.clone(); o.act = 1;
          await this.pose(o, 300, k => { o.body.rotation.z = Math.sin(k * 40) * .07 * k; this.squash(o, 1 - .14 * k); }); sfx('split', { pan: this.pan01(p) }); this.talk(o, 1, 'split'); this.drop(o); this.units.delete(u.id); const b = this.addUnit(u), n = this.addUnit(h), to = this.spot(h); n.act = b.act = 1; n.g.visible = true; this.smoke(p.x, p.y + 1, p.z, 10, .6, '#9ff0c4'); this.burst(p.x / T, p.z / T, '#a62f38', 7, 1);
          this.pose(b, 420, k => { this.squash(b, 1 - .3 * Math.exp(-k * 5) * Math.cos(k * 15)); if (k >= 1) b.act = 0; });
          await this.pose(n, 620, k => { const q = ease(Math.max(0, (k - .3) / .7)); n.g.position.set(p.x + (to.x - p.x) * q, p.y + (to.y - p.y) * q + (k < .3 ? Math.sin(k / .3 * Math.PI / 2) * .8 : .8 * Math.cos(q * Math.PI / 2)), p.z + (to.z - p.z) * q); n.body.rotation.y = .62 + ease(Math.min(1, k * 1.4)) * Math.PI * 2; });
          n.g.position.set(to.x, to.y, to.z); n.body.rotation.y = .62; n.act = 0; this.settle(n, .85); await this.tween(120, () => {}); break;
        }
        case 'seal': if (this.sees(e.x, e.y)) { this.sync(); const X = e.x * T, Y = e.y * T; sfx(e.on ? 'tech' : 'hit', e.on ? undefined : { dmg: 9, heavy: 1 }); this.smoke(X, .5, Y, e.on ? 6 : 16, e.on ? .5 : 1.1, e.on ? '#f7f1e1' : '#a8fff3'); if (!e.on) { this.burst(e.x, e.y, '#22c7c0', 16, .7); this.float(e.x, e.y, 'ยันต์ระเบิด!', 'dmg'); this.shake = .2; } await this.tween(200, () => {}); } break;
        case 'duel': {         // both of them leave the board; the fight happens somewhere else entirely
          const d = this.units.get(e.d); if (!o || !d || !(o.g.visible || d.g.visible)) break; const L = [[o, e.u], [d, e.d]].map(([q, id]) => this.cast(q, S.units.find(w => w.id === id)));
          for (const q of [o, d]) { q.act = 1; this.smoke(q.g.position.x, .7, q.g.position.z, 14, 1, '#a8fff3'); } sfx('spell'); await Promise.all([o, d].map(q => { const y = q.g.position.y, r = q.body.rotation.y, s = q.g.scale.x; return this.tween(340, k => { q.g.position.y = y + k * k * 4; q.body.rotation.y = r + k * k * 9; q.g.scale.set(s * (1 - k * .8), s * (1 + k), s * (1 - k * .8)); if (k >= 1) { q.g.position.y = y; q.body.rotation.y = r; q.g.scale.setScalar(s); } }); }));
          o.g.visible = d.g.visible = false; await duel(this, KIT, L[0], L[1], e); for (const q of [o, d]) { const w = S.units.find(z => z.id === q.id), p = q.g.position; q.g.visible = true; q.act = 0; this.smoke(p.x, .7, p.z, 14, 1, '#a8fff3'); if (w) { this.dress(w, q); this.settle(q, .7); } } sfx('drop'); await this.tween(160, () => {}); break;
        }
        case 'zone': {         // the ground turns, then the dome or the bells come down over it
          if (!this.sees(e.x, e.y)) { this.sync(); break; } const X = e.x * T, Y = e.y * T, c = '#f4cf7a';
          if (!e.on) { this.sync(); sfx(e.broke ? 'die' : 'end'); if (e.broke) { this.float(e.x, e.y, 'อนาเขตแตก!', 'dmg'); this.shake = .3; } for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283, r = (e.r + .5) * T; this.smoke(X + Math.cos(a) * r, .6, Y + Math.sin(a) * r, 3, .5, c); } await this.tween(260, () => {}); break; }
          if (e.who && this.units.get(e.u)) await toll(this, KIT, this.cast(this.units.get(e.u), S.units.find(w => w.id === e.u)), e.who.map(id => this.units.get(id)).filter(Boolean).map(q => this.cast(q)));
          const g = zoneGroup(e), air = g.userData.air; g.position.set(X, 0, Y); this.fx.add(g); this.shake = .35; sfx('roar'); sfx('grave'); this.float(e.x, e.y, 'อนาเขต: ลานร้อยระฆัง', 'gold'); let n = 0;
          await this.tween(900, k => { const q = 1 - (1 - Math.min(1, k * 1.6)) ** 3; g.scale.set(q, 1, q); g.rotation.y = (1 - q) * 1.6; const d = Math.max(0, (k - .3) / .7); air.visible = k > .3; air.position.y = (1 - Math.min(1, d * 1.25) ** 2) * 6; if (k * 6 > n) { n++; for (let i = 0; i < 10; i++) { const a = i / 10 * 6.283 + n, r = (e.r + .5) * T * q; this.smoke(X + Math.cos(a) * r, .2, Y + Math.sin(a) * r, 1, .5, i % 2 ? c : '#ffffff'); } } });
          this.fx.remove(g); this.sync(); await this.tween(160, () => {}); break;
        }
        case 'toll': if (this.sees(e.x, e.y)) { sfx('grave'); this.shake = .3; let n = 0; await this.tween(380, k => { if (k * 5 > n) { n++; const r = (e.r + .5) * T * n / 5; for (let i = 0; i < 8 + n * 3; i++) { const a = i / (8 + n * 3) * 6.283; this.smoke(e.x * T + Math.cos(a) * r, .3, e.y * T + Math.sin(a) * r, 1, .4, i % 2 ? '#f4cf7a' : '#ffffff'); } } }); } break;
        case 'power': {        // each beast shows its skill in its own way, then the results follow
          if (!u || !o?.g.visible) break; const p = o.g.position.clone(), K = e.id, c = { yarcher: '#a8fff3', ygiant: '#a8fff3', ygiant2: '#f4cf7a', bwarrior: '#ffffff', barcher: '#ffe07a', brider: '#ffc94a', bdefender: '#4dbe86', bswordsman: '#8a5a3a', bcatapult: '#9fd84a', bknight: '#ffc94a', bgiant: '#6fd6e8', pgcrag: '#ffb13d', pgwhale: '#bfe6ff', pgcat: '#9a6be8', pgforge: '#ff8a1f', pggrove: '#e2603a', peclipse: '#ffc23a', pgiant: '#ffc23a', pcatapult: '#ffe29a' }[K], y0 = o.body.rotation.y; o.act = 1; this.float(u.x, u.y, POWERS[K].name + '!', 'gold'); this.talk(o, .9, '!');
          sfx({ yarcher: 'bow', ygiant: 'spell', ygiant2: 'swing', bwarrior: 'leap', barcher: 'heal', brider: 'promote', bdefender: 'capture', bswordsman: 'swing', bcatapult: 'spell', bknight: 'roar', bgiant: 'wave', pgcrag: 'roar', pgwhale: 'wave', pgcat: 'haunt', pgforge: 'roar', pggrove: 'promote', peclipse: 'roar', pgiant: 'spell', pcatapult: 'heal' }[K], { pan: this.pan01(p) });
          if (K[0] === 'p') { await this.beastSkill(u, o, K, e, c, y0, p); break; }
          if (K[0] === 'y') { const big = K !== 'yarcher'; await this.pose(o, big ? 420 : 200, k => { o.g.position.y = p.y + Math.sin(k * Math.PI) * (big ? .9 : .3); o.body.rotation.y = y0 + (big ? ease(k) * Math.PI * 2 : 0); this.squash(o, 1 + .14 * Math.sin(k * Math.PI)); }); o.g.position.copy(p); o.body.rotation.set(0, y0, 0); this.touch(o, 1); this.settle(o, .7); break; }
          const spin = K === 'bswordsman', wide = ['bcatapult', 'bgiant'].includes(K); let n = 0;
          await this.pose(o, 260, k => { this.squash(o, 1 - .28 * k); if (K === 'bknight') o.body.rotation.x = -.3 * k; }); if (['bknight', 'bgiant'].includes(K)) this.shake = K === 'bgiant' ? .4 : .24;
          await this.pose(o, K === 'bgiant' ? 620 : 420, k => { this.squash(o, 1 + .2 * Math.sin(k * Math.PI)); o.body.rotation.x = K === 'bknight' ? -.3 + .6 * k : 0; if (spin) { o.body.rotation.z = k * 12.566; o.g.position.y = p.y + Math.sin(k * Math.PI) * .5; }
            if (k * 5 > n) { n++; const r = (wide ? 2.4 : 1.35) * T * n / 5; for (let i = 0; i < 7 + n * 2; i++) { const a = i / (7 + n * 2) * 6.283 + n; this.smoke(p.x + Math.cos(a) * r, K === 'bgiant' ? .35 : .25, p.z + Math.sin(a) * r, K === 'bgiant' ? 2 : 1, .4, i % 3 ? c : '#ffffff'); } } });
          for (const [x, y] of e.on) this.burst(x, y, c, 8, .8); o.body.rotation.set(0, y0, 0); o.g.position.copy(p); this.settle(o, .8); await this.tween(120, () => {}); break;
        }
        case 'ready': if (o?.g.visible) { this.dress(u, o); this.float(u.x, u.y, e.both ? 'ลุยอีกรอบ!' : 'เดินได้อีก!', 'gold'); sfx('heal'); this.nudge(e.u, .5, true); await this.tween(120, () => {}); } break;
        case 'guard': if (o?.g.visible) { this.float(u.x, u.y, 'ป้องกัน +50%', 'heal'); this.smoke(o.g.position.x, .5, o.g.position.z, 8, .8, '#4dbe86'); if (u) this.dress(u, o); await this.tween(90, () => {}); } break;
        case 'shift': {        // spins up in a whirl of petals and lands in the other body
          if (!u || !o?.g.visible) { this.sync(); break; } const p = o.g.position.clone(), s = o.g.scale.x; o.act = 1; sfx('shift', { pan: this.pan01(p) }); let n = 0;
          await this.pose(o, 300, k => { o.body.rotation.y = .62 + k * k * 9; o.g.position.y = p.y + k * .5; const w = 1 - .75 * k * k; o.g.scale.set(s * w, s * (1 + .25 * k), s * w); if (k * 4 > n) { n++; this.smoke(p.x, p.y + .3 + n * .25, p.z, 6, .8, n % 2 ? '#f58fb8' : '#ffe07a'); } }); this.drop(o); this.units.delete(u.id);
          const w = this.addUnit(u), q = this.spot(u); w.act = 1; w.g.visible = true; this.burst(p.x / T, p.z / T, '#ee7fae', 16, 1); this.burst(p.x / T, p.z / T, '#4dbe86', 8, .6); this.talk(w, .8);
          await this.pose(w, 340, k => { const v = 1 - Math.exp(-k * 6) * Math.cos(k * 14); w.body.rotation.y = .62 + (1 - k) ** 3 * 7; w.g.position.y = q.y + .5 * (1 - k) ** 2; w.g.scale.setScalar(q.s * Math.max(.1, v)); }); w.g.scale.setScalar(q.s); w.g.position.y = q.y; w.body.rotation.y = .62; this.settle(w, .82); await this.tween(90, () => {}); break;
        }
        case 'catch': {       // the noose flies out, tightens, and the beast changes sides
          const w = this.units.get(e.w), n = S.units.find(q => q.id === e.n); if (!o?.g.visible && !w?.g.visible) { this.sync(); break; } if (!w || !o) { this.sync(); break; } const a = o.g.position.clone(), b = w.g.position.clone(), R = new THREE.Group(), cord = glowing('#ffe29a'); o.act = w.act = 1; this.face(o, b.x - a.x, b.z - a.z); sfx('noose', { pan: this.pan01(a) });
          for (let i = 0; i < 3; i++) { const r = new THREE.Mesh(memo('ns', () => new THREE.TorusGeometry(.8, .055, 5, 22).rotateX(Math.PI / 2)), cord); r.position.y = (i - 1) * .22; r.visible = !i; R.add(r); } const rope = new THREE.Mesh(memo('rp', () => new THREE.BoxGeometry(.06, .06, 1)), cord); this.fx.add(R, rope);
          const tie = () => { const p = new V3(a.x, a.y + 1, a.z); rope.position.lerpVectors(p, R.position, .5); rope.scale.z = Math.max(.01, p.distanceTo(R.position)); rope.lookAt(R.position); };
          await this.pose(o, 330, k => { const q = ease(k); R.position.set(a.x + (b.x - a.x) * q, a.y + 1.5 + Math.sin(k * Math.PI) * 1 - .8 * q, a.z + (b.z - a.z) * q); R.rotation.y = k * 9; this.squash(o, 1 + .15 * Math.sin(k * Math.PI)); tie(); }); R.children.forEach(r => (r.visible = true));
          await this.pose(w, 620, k => { R.scale.set(1.2 - .5 * k, 1, 1.2 - .5 * k); w.body.rotation.z = Math.sin(k * 44) * .16 * (1 - k); w.g.position.y = b.y + Math.abs(Math.sin(k * 16)) * .16 * (1 - k); tie(); }); this.fx.remove(R, rope); this.sync(); this.burst(b.x / T, b.z / T, '#ffe29a', 20, .9); this.smoke(b.x, .5, b.z, 12, .9, '#ffd873'); sfx('promote'); this.settle(o, .8); this.turnTo(o, .62);
          if (n) { this.float(n.x, n.y, 'จับ' + unitDef(n.type, 'phran').name + 'ได้แล้ว!', 'gold'); this.nudge(n.id, .9, true); } say('phran/catch', { chance: n?.type === LEGEND ? 1 : .8, hold: 1.5 }); if (n?.type === LEGEND) this.shake = .4; await this.tween(460, () => {}); break;
        }
        case 'grow': {        // a whirl of leaves, and something much larger stands there
          if (!u || !o?.g.visible) { this.sync(); break; } const p = o.g.position.clone(), s = o.g.scale.x; o.act = 1; sfx('shift', { pan: this.pan01(p) }); let n = 0;
          await this.pose(o, 420, k => { o.body.rotation.y = .62 + k * k * 11; o.g.position.y = p.y + k * .5; o.g.scale.setScalar(s * (1 + .5 * k)); if (k * 5 > n) { n++; this.smoke(p.x, p.y + n * .3, p.z, 8, .9, n % 2 ? '#e2603a' : '#ffc94a'); } }); this.drop(o); this.units.delete(u.id); const w = this.addUnit(u), q = this.spot(u); w.act = 1; w.g.visible = true; sfx('roar', { pan: this.pan01(p) }); this.shake = .25; this.burst(u.x, u.y, '#ffc94a', 22, 1.1);
          await this.pose(w, 420, k => { const v = 1 - Math.exp(-k * 6) * Math.cos(k * 14); w.g.position.set(q.x, q.y + .5 * (1 - k) ** 2, q.z); w.g.scale.setScalar(q.s * Math.max(.1, v)); }); w.g.scale.setScalar(q.s); w.g.position.set(q.x, q.y, q.z); this.settle(w, .8); this.float(u.x, u.y, unitDef(u.type, 'phran').name + 'โตเต็มวัย!', 'gold'); if (u.p === this.viewer) say('phran/grow', { chance: .8, hold: 1.5 }); await this.tween(260, () => {}); break;
        }
        case 'wild': if (u && this.sees(u.x, u.y)) { this.sync(); this.smoke(u.x * T, .4, u.y * T, 10, .8, '#c9a27a'); this.nudge(u.id, .6, true); } break;
        case 'veil': { const L = [e.u, ...e.who].map(id => S.units.find(q => q.id === id)).filter(Boolean); if (!L.some(q => this.sees(q.x, q.y))) { this.sync(); break; } for (const q of L) this.smoke(q.x * T, .7, q.y * T, 18, 1.2, '#4a3580'); await this.tween(170, () => {}); this.sync(); for (const q of L) { this.smoke(q.x * T, .5, q.y * T, 10, .9, '#9a6be8'); this.nudge(q.id, .5, true); } sfx('haunt'); await this.tween(300, () => {}); break; }
        case 'spew': await this.spew(e, o, u); break;
        case 'clap': await this.clap(e, o, u); break;
        case 'bite': {
          const L = e.who.map(id => this.units.get(id)).filter(Boolean); if (!this.sees(e.x, e.y) && !o?.g.visible) { this.sync(); break; } this.shake = .5; sfx('quake'); for (const [x, y] of e.tiles) this.smoke(x * T, .2, y * T, 5, .8, '#8a5a36');
          await this.tween(420, k => L.forEach((q, i) => { q.g.position.y += Math.sin(k * 30 + i) * .02; })); await bite(this, KIT, L.map(q => this.cast(q)), e.dmg); this.sync(); this.shake = .5; sfx('hit', { dmg: 20, heavy: 1 }); for (const [x, y] of e.tiles) this.smoke(x * T, .5, y * T, 5, 1, '#8a5a36'); this.float(e.x, e.y, 'แผ่นดินหายไป!', 'gold'); await this.tween(420, () => {}); break;
        }
        case 'spit': {        // the land drops back into place
          this.sync(); if (!e.tiles.some(([x, y]) => this.sees(x, y))) break; const L = e.who.map(id => [this.units.get(id), S.units.find(q => q.id === id)]).filter(([q, w]) => q && w && q.g.visible), P = L.map(([q]) => q.g.position.clone()), slab = new THREE.Group(); for (const [x, y] of e.tiles) { const m = new THREE.Mesh(memo('sb', () => new THREE.BoxGeometry(T * .98, .6, T * .98)), memo('sbm', () => new THREE.MeshLambertMaterial({ color: '#8fae62' }))), r = new THREE.Mesh(memo('sb2', () => new THREE.ConeGeometry(1.2, 2, 5).rotateX(Math.PI)), memo('sbm2', () => new THREE.MeshLambertMaterial({ color: '#7a4e30', flatShading: true }))); m.position.set(x * T, 0, y * T); r.position.y = -1.2; m.add(r); slab.add(m); } this.fx.add(slab); L.forEach(([q]) => (q.act = 1)); sfx('leap');
          await this.tween(430, k => { const h = 11 * (1 - k * k); slab.position.y = h - .25; L.forEach(([q], i) => (q.g.position.y = P[i].y + h)); }); this.fx.remove(slab); this.shake = .6; sfx('quake'); for (const [x, y] of e.tiles) { this.smoke(x * T, .15, y * T, 8, 1.1, '#c9ae86'); this.burst(x, y, '#8a5a36', 5, .5); }
          await this.tween(360, k => L.forEach(([q], i) => { q.g.position.y = P[i].y + Math.sin(k * Math.PI) * .9; q.body.rotation.z = Math.sin(k * 12 + i) * .3 * (1 - k); })); L.forEach(([q], i) => { q.g.position.copy(P[i]); q.body.rotation.z = 0; this.settle(q, .7); }); await this.tween(200, () => {}); break;
        }
        case 'join': {
          const n = this.units.get(e.h); if (!u || !n || !o?.g.visible) { this.sync(); break; } const a = n.g.position.clone(), p = o.g.position.clone(); n.act = o.act = 1;
          await this.pose(n, 420, k => { const q = ease(k); n.g.position.set(a.x + (p.x - a.x) * q, a.y + (p.y - a.y) * q + Math.sin(k * Math.PI) * .9, a.z + (p.z - a.z) * q); n.body.rotation.y = .62 + q * Math.PI * 2; }); sfx('join', { pan: this.pan01(p) }); this.talk(o, 1, 'join');
          this.units.delete(e.h); this.drop(n); this.drop(o); this.units.delete(u.id); const w = this.addUnit(u); this.smoke(p.x, p.y + .9, p.z, 9, .6, '#9ff0c4'); w.act = 1; this.settle(w, .68); await this.tween(200, () => {}); break;
        }
        case 'fire': if (this.sees(e.x, e.y)) { sfx('burn', { pan: this.pan01(new V3(e.x * T, 0, e.y * T)) }); this.sync(); for (const [a, b] of [[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]]) if (fireAt(S, e.x + a, e.y + b)) this.smoke((e.x + a) * T, .3, (e.y + b) * T, 6, .6, a || b ? '#63dd9c' : '#d2ffe0'); await this.tween(320, () => {}); } break;
        case 'grave': if (this.sees(e.x, e.y)) { this.sync(); sfx('grave'); this.smoke(e.x * T, .15, e.y * T, 9, .7, '#6a5a4b'); await this.tween(140, () => {}); } break;
        case 'crush': if (this.sees(e.x, e.y)) { this.sync(); this.float(e.x, e.y, 'หลุมถูกทับ'); sfx('grave'); } break;
        case 'sick': if (o?.g.visible) { sfx('bite'); this.float(u ? u.x : o.g.position.x / T, u ? u.y : o.g.position.z / T, e.venom ? 'โดนพิษ!' : 'ติดเชื้อ!', 'rot'); this.smoke(o.g.position.x, .8, o.g.position.z, 7, .6, '#9fc46a'); await this.tween(120, () => {}); } break;
        case 'rot': if (o?.g.visible) { this.float(u ? u.x : 0, u ? u.y : 0, '−' + (e.n || 1), 'rot'); this.smoke(o.g.position.x, .7, o.g.position.z, 4, .4, '#9fc46a'); if (u) this.dress(u, o); await this.tween(70, () => {}); } break;
        case 'text': if (this.sees(e.x, e.y)) this.float(e.x, e.y, e.text, 'gold'); break;
        case 'ruin': if (e.p === this.viewer) { this.sync(); this.burst(e.x, e.y, '#ffd84a', 26, .8); this.smoke(e.x * T, .3, e.y * T, 12, 1); sfx('coin'); sfx('level'); this.onruin?.(e.text); } break;
      }
    }
    this.sync();
  }
  /** lean in for a big moment; the returned function lets go again */
  near(x, y, z = 5) { if (this.zoom <= z || this.viewer >= 0 && !this.sees(Math.round(x), Math.round(y))) return () => {}; const p = this.center.clone(), w = this.zoom; this.focus(x, y, z); return () => { this.goal = { p, z: w }; }; }
  /** maple roots burst out round a tile and sink back */
  roots(x, y) {
    const g = new THREE.Group(), geo = memo('rt', () => new THREE.ConeGeometry(.13, 1.5, 5).translate(0, .6, 0)), lf = memo('rtl', () => new THREE.OctahedronGeometry(.2, 0)); for (let i = 0; i < 7; i++) { const a = i / 7 * 6.283, m = new THREE.Mesh(geo, memo('rtm', () => new THREE.MeshLambertMaterial({ color: '#6a4c38', flatShading: true }))), l = new THREE.Mesh(lf, glowing(i % 2 ? '#d8452f' : '#f0803a')); m.position.set(Math.cos(a) * .78, 0, Math.sin(a) * .78); m.rotation.set(-Math.sin(a) * .5, 0, Math.cos(a) * .5); l.position.y = 1.3; m.add(l); g.add(m); }
    g.position.set(x * T, 0, y * T); this.fx.add(g); this.tween(1100, k => { const q = k < .25 ? 1 - (1 - k * 4) ** 3 : k > .75 ? 1 - (k - .75) * 4 : 1; g.scale.set(1, Math.max(.01, q), 1); g.rotation.y = k * .8; }).then(() => this.fx.remove(g));
  }
  /** wind-up and the sweep of a hunter's or a beast's skill; what it does to others follows as its own events */
  async beastSkill(u, o, K, e, c, y0, p) {
    const at0 = e.on[0], d = { x: at0[0], y: at0[1] }, line = K === 'pgcrag' || K === 'pgforge', R = line ? ray(this.S, u, d) : [], go = line || K === 'peclipse' ? this.near(line ? (u.x + d.x) / 2 : u.x, line ? (u.y + d.y) / 2 : u.y, K === 'peclipse' ? 4.2 : 5) : () => {}; if (POWERS[K].pick) this.face(o, d.x - u.x, d.y - u.y);
    await this.pose(o, 300, k => { this.squash(o, 1 - .24 * k); o.body.rotation.x = (line || K === 'peclipse' ? -.34 : -.1) * k; o.g.position.y = p.y + (K === 'pgcrag' ? .5 * Math.sin(k * Math.PI / 2) : 0); });
    if (K === 'pgcrag') {
      await this.pose(o, 90, k => { o.body.rotation.x = -.34 + .6 * k; o.g.position.y = p.y + .5 * (1 - k); }); sfx('quake'); this.shake = .5; this.smoke(p.x, .1, p.z, 14, 1.2, '#c9ae86'); const W = R.map(t => { const m = new THREE.Mesh(envGeo('rockwall'), mat); m.position.set(t.x * T, isWater(t) ? -.4 : 0, t.y * T); m.rotation.y = hash(t.x, t.y) * 6; m.scale.setScalar(.001); this.fx.add(m); return m; }); let n = 0;
      await this.pose(o, 620, k => { W.forEach((m, i) => { const q = Math.max(0, Math.min(1, k * 2.6 - i * .5)); m.scale.set(1, Math.max(.001, q * 1.25 - .25 * q * q * q), 1); if (q > 0 && n === i) { n++; this.smoke(m.position.x, .3, m.position.z, 12, 1.1, '#a89a8c'); this.burst(R[i].x, R[i].y, '#ffb13d', 10, .8); this.shake = .4; } }); o.body.rotation.x = .26 * (1 - k); }); this.tween(900, () => {}).then(() => W.forEach(m => this.fx.remove(m)));
    } else if (K === 'pgforge') {
      sfx('burn', { pan: this.pan01(p) }); this.shake = .3; const end = R.at(-1), dx = end.x * T - p.x, dz = end.y * T - p.z, L = Array.from({ length: 30 }, (_, i) => { const m = new THREE.Mesh(memo('fb', () => new THREE.IcosahedronGeometry(.34, 0)), glowing(['#ff5a1f', '#ffa02e', '#ffe27a'][i % 3])); m.scale.setScalar(0); this.fx.add(m); return m; });
      await this.pose(o, 820, k => { o.body.rotation.x = .16 + Math.sin(k * 60) * .03; L.forEach((m, i) => { const q = (k * 2.2 + i / 30) % 1, w = k < .1 ? k * 10 : k > .8 ? (1 - k) * 5 : 1; m.position.set(p.x + dx * (.16 + .9 * q) + (hash(i, 1) - .5) * q * 1.3, .8 - q * .3 + hash(i, 2) * q * .8, p.z + dz * (.16 + .9 * q) + (hash(i, 3) - .5) * q * 1.3); m.scale.setScalar(w * (.35 + q * 1.3) * (q > .85 ? (1 - q) * 6.6 : 1)); m.rotation.set(k * 9 + i, i, 0); }); }); L.forEach(m => this.fx.remove(m)); for (const t of R) this.smoke(t.x * T, .3, t.y * T, 7, .9, '#ff8a1f');
    } else {
      const wide = K === 'pggrove' || K === 'pcatapult', r = K === 'pggrove' ? 2.4 : 1.3; let n = 0; if (K === 'peclipse') { this.shake = .35; sfx('quake'); }
      await this.pose(o, K === 'peclipse' ? 760 : 460, k => { this.squash(o, 1 + .18 * Math.sin(k * Math.PI)); o.body.rotation.x = (K === 'peclipse' ? -.34 + .5 * k : -.1 * (1 - k)); if (k * 5 > n) { n++; const q = r * T * n / 5; for (let i = 0; i < 8 + n * 2; i++) { const a = i / (8 + n * 2) * 6.283 + n; this.smoke(p.x + Math.cos(a) * q, wide ? .4 : .7, p.z + Math.sin(a) * q, 1, .45, i % 3 ? c : '#ffffff'); } } });
    }
    o.body.rotation.set(0, line || POWERS[K].pick ? o.body.rotation.y : y0, 0); o.g.position.copy(p); this.settle(o, .8); this.turnTo(o, y0); await this.tween(90, () => {}); go();
  }
  /** the sky whale gulps somebody down and spits them at somebody else */
  async spew(e, o, u) {
    const d = this.units.get(e.d), q = this.S.units.find(z => z.id === e.d); if (!o || !d || !(o.g.visible || d.g.visible)) { this.sync(); return; } const a = o.g.position.clone(), b = d.g.position.clone(), s = d.g.scale.x, near = a.clone().lerp(b, .72), y0 = o.body.rotation.y, go = this.near(b.x / T, b.z / T, 5); o.act = d.act = 1; this.face(o, b.x - a.x, b.z - a.z); sfx('wave', { pan: this.pan01(a) });
    await this.pose(o, 420, k => { const w = ease(k); o.g.position.lerpVectors(a, near, w); o.g.position.y = a.y + Math.sin(k * Math.PI) * 1.2; o.body.rotation.x = .5 * Math.sin(k * Math.PI); const z = Math.max(0, k * 2 - 1); d.g.position.set(b.x + (near.x - b.x) * z, b.y + z * 1.1, b.z + (near.z - b.z) * z); d.g.scale.setScalar(s * (1 - .92 * z)); d.body.rotation.y += .2; }); d.g.visible = false; sfx('bite'); this.smoke(near.x, 1, near.z, 12, .9, '#e4ecfa');
    await this.pose(o, 420, k => { this.squash(o, 1 - .12 * Math.sin(k * 12)); o.g.position.y = near.y + .5 * k; }); const to = new V3(e.to[0] * T, 0, e.to[1] * T), h = o.g.position.clone(); this.face(o, to.x - h.x, to.z - h.z); d.g.visible = true; sfx('cannon', { pan: this.pan01(h) }); this.smoke(h.x, 1.3, h.z, 12, .8, '#bfe6ff');
    await this.tween(300, k => { d.g.position.set(h.x + (to.x - h.x) * k, 1.4 * (1 - k) + Math.sin(k * Math.PI) * 1.1, h.z + (to.z - h.z) * k); d.g.scale.setScalar(s * Math.min(1, .2 + k * 1.4)); d.body.rotation.x = k * 12.566; }); d.body.rotation.x = 0; this.shake = .3; this.burst(e.to[0], e.to[1], '#7fc8f5', 18, .8); this.smoke(to.x, .4, to.z, 14, 1.1, '#e4ecfa'); if (q) { const z = this.spot(q); d.g.position.set(z.x, z.y, z.z); d.g.scale.setScalar(z.s); } this.settle(d, .6);
    await this.pose(o, 300, k => { o.g.position.lerpVectors(h, a, ease(k)); }); o.g.position.copy(a); this.settle(o, .85); this.turnTo(o, y0); go();
  }
  /** Hands of Night: two claws tear through the sky, take two enemies and clap them together */
  async clap(e, o, u) {
    const d = this.units.get(e.d), w = e.o && this.units.get(e.o); if (!d || !(o?.g.visible || d.g.visible)) { this.sync(); return; }
    const L = [[d, e.from, -1], ...(w ? [[w, e.at, 1]] : [])].map(([q, [x, y], s]) => ({ q, s, x: x * T, z: y * T, y: q.g.position.y, k: q.g.scale.x, r: q.body.rotation.y })), mid = w ? new V3((L[0].x + L[1].x) / 2, 0, (L[0].z + L[1].z) / 2) : new V3(L[0].x, 0, L[0].z), go = this.near(mid.x / T, mid.z / T, 5), ax = w ? new V3(L[1].x - L[0].x, 0, L[1].z - L[0].z).normalize() : new V3(1, 0, 0);
    for (const t of L) { t.g = unitGroup('phran', 'claw'); t.g.traverse(m => (m.castShadow = true)); t.g.scale.setScalar(1.9); t.g.rotation.y = Math.atan2(ax.x * t.s, ax.z * t.s) * .4 + .7 + t.s * .5; t.rift = new THREE.Mesh(memo('rf', () => new THREE.SphereGeometry(1, 14, 8).scale(1.5, .16, .6)), glowing('#0c0a18')); const rim = new THREE.Mesh(memo('rf2', () => new THREE.TorusGeometry(1, .07, 5, 24).rotateX(Math.PI / 2).scale(1.55, 1, .64)), glowing('#ffe29a')); t.rift.add(rim); t.rift.rotation.y = .78; t.rift.position.set(t.x, 6.2, t.z); t.g.position.set(t.x, 7, t.z); t.g.visible = false; t.q.act = 1; this.fx.add(t.g, t.rift); }
    sfx('shift'); await this.tween(240, k => L.forEach(t => t.rift.scale.setScalar(out3(k)))); sfx('roar'); L.forEach(t => (t.g.visible = true));
    await this.tween(260, k => L.forEach(t => { t.g.position.y = 7 - 5.3 * k * k; })); this.shake = .35; sfx('hit', { dmg: 12, heavy: 1 }); L.forEach(t => this.smoke(t.x, .2, t.z, 10, 1, '#c9ae86'));
    await this.tween(360, k => L.forEach(t => { const h = 2.3 * ease(k); t.g.position.y = 1.7 + h; t.q.g.position.y = t.y + h; t.g.position.x = t.x + ax.x * t.s * .7 * k; t.g.position.z = t.z + ax.z * t.s * .7 * k; t.q.g.position.x = t.g.position.x; t.q.g.position.z = t.g.position.z; t.q.body.rotation.z = Math.sin(k * 30) * .12; t.rift.scale.setScalar(1 - k); }));
    const P = L.map(t => t.g.position.clone()); await this.tween(130, k => L.forEach((t, i) => { const tx = mid.x + ax.x * t.s * (w ? .55 : 0), tz = mid.z + ax.z * t.s * (w ? .55 : 0), q = k * k; t.g.position.set(P[i].x + (tx - P[i].x) * q, P[i].y - (w ? 0 : 2.3 * q), P[i].z + (tz - P[i].z) * q); t.q.g.position.set(t.g.position.x, t.g.position.y - 1.7 + t.y, t.g.position.z); }));
    this.shake = .7; sfx('quake'); sfx('hit', { dmg: 22, heavy: 1 }); this.burst(mid.x / T, mid.z / T, '#ffc23a', 26, w ? 3.2 : .8); this.burst(mid.x / T, mid.z / T, '#b9aeff', 16, w ? 3.2 : .8); this.smoke(mid.x, w ? 3 : .5, mid.z, 20, 1.8, '#ffe29a'); await this.tween(110, () => {});
    const to = L.map(t => { const z = this.S.units.find(q => q.id === t.q.id); return z ? this.spot(z) : { x: t.x, y: t.y, z: t.z, s: t.k }; }), F = L.map(t => t.q.g.position.clone()), G = L.map(t => t.g.position.clone());
    await this.tween(330, k => L.forEach((t, i) => { t.q.g.position.set(F[i].x + (to[i].x - F[i].x) * k, F[i].y + (to[i].y - F[i].y) * k * k, F[i].z + (to[i].z - F[i].z) * k); t.q.body.rotation.z = (1 - k) * 1.4 * t.s; t.g.position.y = G[i].y + 6 * k * k; t.g.scale.setScalar(1.9 * (1 - k * .6)); })); L.forEach((t, i) => { this.fx.remove(t.g, t.rift); t.q.body.rotation.z = 0; t.q.g.position.set(to[i].x, to[i].y, to[i].z); this.settle(t.q, .6); }); await this.tween(90, () => {}); go();
  }
  /** what the pocket worlds need to know about a unit */
  cast(o, u) { const d = unitDef(o.type, o.tribe); return { tribe: o.tribe, type: o.type, name: d.name, max: u?.max || d.hp, big: isGiant(o.type) }; }
  turnTo(o, r) { const a = o.body.rotation.y, d = Math.atan2(Math.sin(r - a), Math.cos(r - a)); this.tween(150, k => { o.body.rotation.y = a + d * ease(k); }); }
  hurt(o, n) { const p = o.g.position; this.float(p.x / T, p.z / T, '−' + n, 'dmg'); const u = this.who(o.id); if (u) this.dress(u, o); }

  frame(dt) {
    this.time += dt; const t = this.time; this.ground.tick(dt); this.clouds.tick(t);
    if (this.shake) { this.shake *= Math.exp(-dt * 11); if (this.shake < .004) this.shake = 0; this.place(); }
    if (this.S && (this.ear = (this.ear || 0) - dt) < 0) { this.ear = .6; const c = at(this.S, Math.round(this.center.x / T), Math.round(this.center.z / T)); if (c && this.sees(c.x, c.y)) setPlace(c.biome); }
    const rate = this.realm?.rate || 1; for (const w of [...this.tweens]) { w.t += dt * rate; const k = Math.min(1, w.t / w.d); w.fn(k); if (k >= 1) { this.tweens.delete(w); w.res(); } }
    if (this.goal) { const f = 1 - Math.exp(-dt * 7); this.center.lerp(this.goal.p, f); this.zoom += (this.goal.z - this.zoom) * f; if (this.center.distanceTo(this.goal.p) < .02 && Math.abs(this.zoom - this.goal.z) < .02) this.goal = null; this.place(); }
    if (this.drift) { this.center.x += Math.sin(t * .1) * dt * .5; this.center.z += Math.cos(t * .13) * dt * .5; this.place(); }
    for (const o of this.units.values()) {
      const P = o.body.userData.parts, A = o.air || 0, s = t * 2.3 + o.seed, H = (n, y = 0, x = 0) => { const q = P[n]; if (q) { q.position.y = q.userData.home.y + y; q.rotation.x = x; } };
      if (!o.act) {                      // idle: breathe, glance around, and hop now and then while waiting for orders
        const ph = (t * .34 + o.seed) % 1, j = o.ready && ph < .13 ? Math.sin(ph / .13 * Math.PI) : 0, pick = o.id === this.selId && o.ready ? Math.abs(Math.sin(t * 5)) : 0;
        o.body.position.y = Math.max(j * .17, pick * .2); this.squash(o, 1 + Math.sin(s) * .014 + Math.max(j, pick) * .07 - (pick && pick < .3 ? (.3 - pick) * .3 : 0));
      } else o.body.position.y = 0;
      if (P.fxCore) { if (P.Tail) P.Tail.rotation.y = Math.sin(t * 1.6 + o.seed) * .12; if (P.Cloud) o.body.position.y += Math.sin(s * .8) * .06 + .04; const w = Math.sin(s * .9) * .07; H('ClawL', w); H('ClawR', w); H('fxClaw', w); }      // glowing eyes sit in their own part, so these heads stay still
      else H('Head', Math.sin(s) * .014 + A * .05); if (P.Head && !P.fxCore) P.Head.rotation.y = Math.sin(t * .8 + o.seed * 3) * Math.max(0, Math.sin(t * .37 + o.seed * 2) - .4) * .75;
      H('HandL', Math.sin(s + 1) * .022 + A * .2, -A * .5); H('HandR', Math.sin(s + 2) * .022 + A * .2, -A * .5); H('FootL', A * .06, A * .55); H('FootR', A * .06, -A * .4);
      H('LegFL', 0, -A * .55); H('LegFR', 0, -A * .4); H('LegBL', 0, A * .5); H('LegBR', 0, A * .62);
      if (P.Trunk) P.Trunk.rotation.x = Math.sin(t * 1.4 + o.seed) * .09 - A * .5; if (P.Orbit) P.Orbit.rotation.y = t * 1.5; if (P.WingL) { const w = Math.sin(s * .9) * .07 + A * Math.sin(t * 17) * .5; P.WingL.rotation.z = w; P.WingR.rotation.z = -w; } if (P.Orbit && !P.FootL) o.body.position.y += Math.sin(s) * .07 + .05; o.body.rotation.z = o.haunt ? Math.sin(t * 9 + o.seed) * .05 : 0;
      if (o.boat) { const b = Math.sin(t * 1.5 + o.seed) * .035, r = o.body.rotation.y; o.raft.rotation.y = r; o.raft.rotation.z = Math.sin(t * 1.1 + o.seed) * .035; o.raft.position.y = afloat(o.boat) + b; o.seat.position.set(Math.sin(r) * o.sit[1], o.sit[0] + b, Math.cos(r) * o.sit[1]); }
      if (o.g.visible) { const p = o.g.position, [x, y] = this.screen(p.x, p.y + o.tall * o.g.scale.x + .12, p.z); o.el.style.transform = `translate(${x}px,${y}px) translate(-50%,-100%)`; o.el.style.display = ''; } else o.el.style.display = 'none';
    }
    (this.fires || []).forEach((m, i) => { const w = Math.sin(t * 9 + i * 2.1), k = m.userData.k; m.scale.set(k * (1 + w * .08), k * (1.15 + w * .22), k * (1 + w * .08)); m.rotation.y = t * .8 + i; });
    for (const m of this.paper || []) { m.position.y = .85 + Math.sin(t * 2.4 + m.position.x) * .1; m.rotation.y = t * 1.3; } for (const g of this.zones || []) { const a = g.userData.air; { a.rotation.y = -t * .3; for (const b of a.children) b.rotation.z = Math.sin(t * 3.2 + b.userData.a * 3) * .28; } }
    glowMat(true).opacity = .72 + Math.sin(t * 2.6) * .28; for (const m of this.shine || []) if (m.userData.y) { m.position.y = m.userData.y + Math.sin(t * 2.6 + m.position.x) * .1; m.rotation.y = t * 1.8; }
    if (this.siege?.length && (this.puff = (this.puff || 0) - dt) < 0) { this.puff = .45; for (const c of this.siege) this.smoke(c.x * T + Math.sin(t * 3) * .4, 1.3, c.y * T + Math.cos(t * 2) * .4, 3, .45, '#54505a'); }
    for (const [id, o] of this.cities) { if (!o.m.visible) { o.el.style.display = 'none'; continue; } const [x, y] = this.screen(o.m.position.x + T * .5, 0, o.m.position.z + T * .5); o.el.style.display = ''; o.el.style.transform = `translate(${x}px,${y}px) translate(-50%,-30%)`; }
    for (const e of this.labels.querySelectorAll('.pv')) { const [x, y] = this.screen(e.dataset.x * T, 2.5, e.dataset.y * T); e.style.transform = `translate(${x}px,${y}px) translate(-50%,-100%)`; }
    for (const [id, e] of this.floats || []) { const o = this.units.get(id); if (!o) { e.style.display = 'none'; continue; } const p = o.g.position, [x, y] = this.screen(p.x, p.y + o.tall * o.g.scale.x + .12, p.z); e.style.transform = `translate(${x}px,${y - 26 - Math.abs(Math.sin(t * 3.2)) * 9}px) translate(-50%,-100%)`; }
    this.labels.classList.toggle('far', this.zoom > 15);
    this.marks.children.forEach((m, i) => { const k = 1 + Math.sin(t * 5 + i) * .05; m.scale.x = m.scale.z = (m.userData.s ||= m.scale.x) * k; });
    if (this.realm) { this.realm.tick(t, dt); this.r.render(this.realm.s, this.realm.cam); } else this.r.render(this.scene, this.cam);
  }
}
