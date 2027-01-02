// The living ground: faceted terrain with beaches, animated water, a floating rock underside, waterfalls, grass and drifting clouds.
import * as THREE from 'three';
import { TRIBES } from './rules.js';
import { at, isWater, cityAt, tileOwner } from './engine.js';

const T = 2.2, R = 5, SEA = -.4;
const fr = v => v - Math.floor(v), h2 = (x, y, s = 0) => fr(Math.sin(x * 127.1 + y * 311.7 + s * 74.7) * 43758.5453);
const smooth = (x, y, s) => { const i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, u = a * a * (3 - 2 * a), v = b * b * (3 - 2 * b); return (h2(i, j, s) * (1 - u) + h2(i + 1, j, s) * u) * (1 - v) + (h2(i, j + 1, s) * (1 - u) + h2(i + 1, j + 1, s) * u) * v; };
const C = h => new THREE.Color(h);
const LOOK = {
  kacha: { g: ['#6db54a', '#8ac75a', '#56a043'], sand: '#ecd79a', tuft: '#4a9138', bloom: ['#ff7aa8', '#ffd94a', '#ffffff'] },
  hemman: { g: ['#e8f0f7', '#f7fbff', '#d3e1ee'], sand: '#c6d6e4', tuft: '#b4cadd', bloom: ['#9ccdf0', '#ffffff', '#c8def0'] },
  phidip: { g: ['#8d9678', '#a0a88a', '#7b8468'], sand: '#c4bfa4', tuft: '#5f6b4c', bloom: ['#cf3a40', '#ded8c0', '#a62f38'] },
  rachan: { g: ['#c3b25c', '#d3c36c', '#afa04c'], sand: '#d9c08a', tuft: '#8f9a3c', bloom: ['#f0e2a0', '#e0a030', '#c9d070'] },
  jamlaeng: { g: ['#86c69c', '#9bd6ad', '#72b38a'], sand: '#f0d9cc', tuft: '#3f9a78', bloom: ['#f58fb8', '#ffd2e2', '#ffe07a'] },
  yantra: { g: ['#a6c3b2', '#b9d2c3', '#90b0a0'], sand: '#d8d6c4', tuft: '#5f9a8c', bloom: ['#f7f1e1', '#7fe0d4', '#e8c468'] },
  phran: { g: ['#8ba562', '#a0b674', '#748f4e'], sand: '#dcc28e', tuft: '#a8702e', bloom: ['#d8452f', '#f0903a', '#ffd873'] },
  saharin: { g: ['#ecca7c', '#f5da95', '#dfb665'], sand: '#f3dfa6', tuft: '#b9a04a', bloom: ['#e07a4a', '#c98f4e', '#fff0c0'] },
  hedprai: { g: ['#8aab44', '#a3bd55', '#72953a'], sand: '#dccb8c', tuft: '#628a2c', bloom: ['#e0492f', '#f0dcb0', '#e0492f'] },
  takhon: { g: ['#9d8fc6', '#b0a3d6', '#897bb5'], sand: '#cdbfd8', tuft: '#74649f', bloom: ['#e9d9ff', '#ffd978', '#c49af0'] },
};

const waterMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, uniforms: { t: { value: 0 }, map: { value: null }, n: { value: 14 }, a: { value: C('#7fe6e0') }, b: { value: C('#2fa9dc') }, c: { value: C('#1766b4') } },
  vertexShader: 'varying vec2 p; void main(){ vec4 w = modelMatrix * vec4(position,1.); p = w.xz; gl_Position = projectionMatrix * viewMatrix * w; }',
  fragmentShader: `uniform float t, n; uniform sampler2D map; uniform vec3 a, b, c; varying vec2 p;
    float h(vec2 q){ return fract(sin(dot(q, vec2(127.1, 311.7))) * 43758.5453); }
    float facet(vec2 q, float s){ q = mat2(.86,.5,-.5,.86) * q; vec2 i = floor(q), f = fract(q); float k = step(f.x, f.y); return .5 + .5 * sin(t * s + 6.283 * h(i + k * 17.)); }
    void main(){
      vec2 uv = (p / ${T.toFixed(1)} + .5) / n; float wob = (sin(p.x * 2.3 + t * .9) + sin(p.y * 2.9 - t * .7)) * .018, d = texture2D(map, uv).r * 2. + wob;
      vec3 col = mix(mix(a, b, smoothstep(.05, .7, d)), c, smoothstep(.55, 1.5, d));
      float f = facet(p * .95, .9), g = facet(p * 1.7 + 9., 1.3);
      col += (f - .5) * .032 + pow(g, 18.) * .13;
      float edge = 1. - smoothstep(.055, .085, d), ring = smoothstep(.78, .95, sin(d * 26. - t * 1.5)) * smoothstep(.62, .12, d) * step(.09, d) * .55;
      float foam = max(edge, ring); col = mix(col, vec3(1.), foam);
      gl_FragColor = vec4(col, mix(mix(.62, .9, smoothstep(.05, .9, d)), .96, foam));
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
});
const fallMat = new THREE.ShaderMaterial({
  transparent: true, depthWrite: false, side: THREE.DoubleSide, uniforms: { t: waterMat.uniforms.t },
  vertexShader: 'varying vec2 u; void main(){ u = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.); }',
  fragmentShader: `uniform float t; varying vec2 u; float h(float x){ return fract(sin(x * 91.7) * 4373.5); }
    void main(){ float k = floor(u.x * 11.), s = fract(u.y * (1.2 + h(k)) + t * (.55 + h(k + 3.) * .5) + h(k)); vec3 c = mix(vec3(.18,.62,.86), vec3(.93,.99,1.), smoothstep(.45,.95,s) * .8 + smoothstep(.93,1.,u.y));
      gl_FragColor = vec4(c, .92 * smoothstep(0., .62, u.y) * smoothstep(0., .06, u.x) * smoothstep(1., .94, u.x));
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
});
const land = new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, side: THREE.DoubleSide, shadowSide: THREE.BackSide });
const plain = new THREE.MeshLambertMaterial({ color: 0xffffff, flatShading: true });

function soup(tris) {          // [ax,ay,az,bx,by,bz,cx,cy,cz,color]
  const p = new Float32Array(tris.length * 9), c = new Float32Array(tris.length * 9);
  tris.forEach((t, i) => { for (let k = 0; k < 9; k++) p[i * 9 + k] = t[k]; for (let k = 0; k < 3; k++) t[9].toArray(c, i * 9 + k * 3); });
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); g.computeVertexNormals(); return g;
}

export class Ground {
  constructor(scene, cloudGeo) {
    this.g = new THREE.Group(); scene.add(this.g); this.time = 0; this.parts = {};
    const cones = [[0, 0, .2], [.07, .03, .15], [-.05, .05, .16]].map(([x, z, h], i) => { const c = new THREE.ConeGeometry(.035, h, 4); c.rotateZ((i - 1) * -.25); c.translate(x, h / 2 - .01, z); return c.toNonIndexed(); });
    const pos = cones.flatMap(c => [...c.attributes.position.array]); this.tuft = new THREE.BufferGeometry(); this.tuft.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); this.tuft.computeVertexNormals();
    this.bloom = new THREE.OctahedronGeometry(.055, 0).translate(0, .1, 0); this.stone = new THREE.DodecahedronGeometry(.11, 0).scale(1, .6, .85);
    // clouds far below and around
    const N = 46, m = this.sky = new THREE.InstancedMesh(cloudGeo, new THREE.MeshBasicMaterial({ vertexColors: true, toneMapped: false }), N); m.frustumCulled = false; scene.add(m);
    this.puffs = Array.from({ length: N }, (_, i) => ({ a: h2(i, 1) * 6.283, r: .62 + h2(i, 2) * 1.15, y: -9 - h2(i, 3) * 13, s: 2.2 + h2(i, 4) * 3.6, v: .004 + h2(i, 5) * .006, q: h2(i, 6) * 6 }));
  }
  put(k, mesh) { const o = this.parts[k]; if (o) { this.g.remove(o); if (o.isInstancedMesh) o.dispose(); else o.geometry?.dispose(); } if (mesh) this.g.add(mesh); this.parts[k] = mesh; }
  inst(k, geo, list, shadow) {
    if (!list.length) return this.put(k, null); const m = new THREE.InstancedMesh(geo, plain, list.length), o = new THREE.Object3D(), c = new THREE.Color();
    list.forEach((q, i) => { o.position.set(q.x, q.y || 0, q.z); o.rotation.set(0, q.r || 0, 0); o.scale.set(q.sx || q.s || 1, q.sy || q.s || 1, q.sz || q.s || 1); o.updateMatrix(); m.setMatrixAt(i, o.matrix); m.setColorAt(i, c.set(q.c)); });
    m.castShadow = !!shadow; m.receiveShadow = true; m.frustumCulled = false; this.put(k, m);
  }

  update(S, sees) {
    const n = S.size, vis = S.tiles.map(t => sees(t.x, t.y)), key = n + S.seed + S.tiles.map((t, i) => (vis[i] ? t.t[0] + t.t[1] + (t.b ? 'b' : '') + (t.res ? 'r' : '') + (t.road ? 'o' : '') + (t.village || t.ruin ? 'v' : '') : '-')).join('') + S.cities.length;
    if (key === this.key) return; const fresh = this.n !== n || this.seed !== S.seed; this.key = key; this.n = n; this.seed = S.seed;
    const tile = (x, y) => (x < 0 || y < 0 || x >= n || y >= n ? null : S.tiles[y * n + x]), seen = t => t && vis[t.y * n + t.x];
    // ---- vertices
    const W = n * R + 1, V = new Array(W * W), st = T / R;
    for (let j = 0; j < W; j++) for (let i = 0; i < W; i++) {
      const tx = i / R, ty = j / R, xs = i % R ? [Math.floor(tx)] : [tx - 1, tx], ys = j % R ? [Math.floor(ty)] : [ty - 1, ty]; let L = 0, A = 0, M = 0;
      for (const b of ys) for (const a of xs) { const t = tile(a, b); if (!seen(t)) continue; if (isWater(t)) A++; else { L++; if (t.t === 'mountain') M++; } }
      const rim = !i || !j || i === W - 1 || j === W - 1; let x = (tx - .5) * T, z = (ty - .5) * T, y = 0, k = 0;
      if (L && A) { y = -.02 + h2(i, j, 5) * .03; k = 1; } else if (A) { y = -.74 - h2(i, j, 4) * .12; k = 2; } else y = (h2(i, j, 5) - .5) * .06 + (M ? .05 : 0);
      const jit = k === 1 ? .34 : .22; if (!rim) { x += (h2(i, j, 1) - .5) * st * jit * 2; z += (h2(i, j, 2) - .5) * st * jit * 2; }
      V[j * W + i] = [x, y, z, k];
    }
    // ---- triangles with blended biome colours
    const tris = [], pal = {}; for (const b in LOOK) pal[b] = { g: LOOK[b].g.map(C), sand: C(LOOK[b].sand) }; const mist = C('#dfe7fb'), bed = C('#e6d69c'), deep = C('#2f7fa6');
    for (let j = 0; j < W - 1; j++) for (let i = 0; i < W - 1; i++) {
      const t = tile(Math.floor(i / R), Math.floor(j / R)), a = V[j * W + i], b = V[j * W + i + 1], c = V[(j + 1) * W + i + 1], d = V[(j + 1) * W + i];
      const pair = h2(i, j, 9) > .5 ? [[a, d, b], [b, d, c]] : [[a, d, c], [a, c, b]];
      pair.forEach((q, s) => {
        let col; const mx = (q[0][0] + q[1][0] + q[2][0]) / 3, mz = (q[0][2] + q[1][2] + q[2][2]) / 3;
        if (!seen(t)) col = mist.clone();
        else if (isWater(t)) { const sh = q.filter(v => v[3] === 1).length; col = bed.clone().lerp(deep, sh ? .1 : t.t === 'ocean' ? .85 : .45); }
        else {
          const o = tile(Math.round(mx / T + (h2(i, j, 11 + s) - .5) * .9), Math.round(mz / T + (h2(i, j, 13 + s) - .5) * .9)), bi = pal[(o && seen(o) && !isWater(o) ? o : t).biome], f = smooth(mx * .34, mz * .34, 3);
          col = bi.g[0].clone().lerp(f > .5 ? bi.g[1] : bi.g[2], Math.abs(f - .5) * 1.8); if (t.t === 'forest') col.multiplyScalar(.9);
          const sh = q.filter(v => v[3] === 1).length; if (sh > 1) col.lerp(bi.sand, .3);
          col.multiplyScalar(.965 + h2(i, j, 20 + s) * .07);
        }
        const w = isWater(t || {}) && seen(t), P = v => [v[0], w && v[3] === 1 ? -.66 : v[1], v[2]]; tris.push([...P(q[0]), ...P(q[1]), ...P(q[2]), col]);
      });
    }
    // ---- rock faces where land drops into water
    const rk = { hemman: ['#8fa3b8', '#6f8399'], saharin: ['#c98a52', '#a26a3c'], takhon: ['#77698f', '#5a4e74'], phidip: ['#666c6b', '#4b5153'], rachan: ['#9a6b45', '#74502f'], jamlaeng: ['#7f9a96', '#5f7a78'], yantra: ['#7e919c', '#5c6e7a'], phran: ['#8c7468', '#66534d'] };
    const face = (a, b, t) => {
      const [c1, c2] = (rk[t.biome] || ['#8a6f5e', '#66524c']).map(C), lip = pal[t.biome].g[2].clone().multiplyScalar(.86), f = .9 + h2(a[0], a[2], 40) * .22, mid = v => [v[0] + (h2(v[0], v[2], 41) - .5) * .1, -.3 - h2(v[0], v[2], 42) * .1, v[2] + (h2(v[0], v[2], 43) - .5) * .1], lp = v => [v[0], v[1] - .09, v[2]], bt = v => [v[0], -.68, v[2]];
      const strip = (p, q, P, Q, c) => tris.push([...p.slice(0, 3), ...P.slice(0, 3), ...q.slice(0, 3), c], [...q.slice(0, 3), ...P.slice(0, 3), ...Q.slice(0, 3), c]);
      strip(a, b, lp(a), lp(b), lip); strip(lp(a), lp(b), mid(a), mid(b), c1.clone().multiplyScalar(f)); strip(mid(a), mid(b), bt(a), bt(b), c2.clone().multiplyScalar(f));
    };
    for (const t of S.tiles) if (seen(t) && !isWater(t)) for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const q = tile(t.x + dx, t.y + dy); if (!q || !seen(q) || !isWater(q)) continue;
      for (let s = 0; s < R; s++) { const at = u => V[(t.y * R + (dx ? u : dy > 0 ? R : 0)) * W + t.x * R + (dy ? u : dx > 0 ? R : 0)], flip = dx > 0 || dy < 0; face(at(flip ? s + 1 : s), at(flip ? s : s + 1), t); }
    }
    const m = new THREE.Mesh(soup(tris), land); m.castShadow = true; m.receiveShadow = true; this.put('land', m);
    // ---- water surface with a distance-to-shore map
    const Q = 8, D = new Uint8Array(n * Q * n * Q); let any = false;
    for (let y = 0; y < n * Q; y++) for (let x = 0; x < n * Q; x++) {
      const px = (x + .5) / Q, py = (y + .5) / Q, cx = Math.floor(px), cy = Math.floor(py); let best = 2;
      for (let b = cy - 2; b <= cy + 2; b++) for (let a = cx - 2; a <= cx + 2; a++) { const t = tile(a, b); if (!t || !seen(t) || isWater(t)) continue; const dx = Math.max(a - px, 0, px - a - 1), dy = Math.max(b - py, 0, py - b - 1); best = Math.min(best, Math.hypot(dx, dy)); }
      D[y * n * Q + x] = Math.min(255, best / 2 * 255);
    }
    const quad = []; for (const t of S.tiles) if (vis[t.y * n + t.x]) { const near = isWater(t) || [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [-1, -1], [1, -1], [-1, 1]].some(([a, b]) => { const q = tile(t.x + a, t.y + b); return seen(q) && isWater(q); }); if (!near) continue; any = true; const x0 = (t.x - .5) * T, z0 = (t.y - .5) * T; quad.push(x0, SEA, z0, x0, SEA, z0 + T, x0 + T, SEA, z0, x0 + T, SEA, z0, x0, SEA, z0 + T, x0 + T, SEA, z0 + T); }
    waterMat.uniforms.map.value?.dispose(); const tex = new THREE.DataTexture(D, n * Q, n * Q, THREE.RedFormat); tex.magFilter = tex.minFilter = THREE.LinearFilter; tex.needsUpdate = true; waterMat.uniforms.map.value = tex; waterMat.uniforms.n.value = n;
    if (any) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(quad, 3)); const w = new THREE.Mesh(g, waterMat); w.renderOrder = 1; this.put('water', w); } else this.put('water', null);
    // ---- waterfalls over the rim
    const fp = [], fu = []; for (const t of S.tiles) if (vis[t.y * n + t.x] && isWater(t)) for (const [dx, dz] of [[1, 0], [0, 1]]) if (!tile(t.x + dx, t.y + dz)) {
      const cx = t.x * T, cz = t.y * T, w = T / 2, o = T / 2 + .03, P = (s, y, out) => (dx ? [cx + o + out, y, cz - s * w] : [cx + s * w, y, cz + o + out]), L = 5.2 + h2(t.x, t.y, 7) * 2; let prev = [SEA + .01, 0, 1];
      for (const [y, out, v] of [[SEA - .25, .12, .95], [SEA - L * .4, .3, .6], [SEA - L, .42, 0]]) { const a = P(-1, prev[0], prev[1]), b = P(1, prev[0], prev[1]), c = P(-1, y, out), d = P(1, y, out); fp.push(...a, ...c, ...b, ...b, ...c, ...d); fu.push(0, prev[2], 0, v, 1, prev[2], 1, prev[2], 0, v, 1, v); prev = [y, out, v]; }
    }
    if (fp.length) { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(fp, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(fu, 2)); const w = new THREE.Mesh(g, fallMat); w.renderOrder = 2; this.put('falls', w); } else this.put('falls', null);
    this.cliffs(S, n, tile, seen, V, W); this.decor(S, vis);
    if (fresh) this.puffs.forEach(p => { p.R = n * T * .75; });
  }

  cliffs(S, n, tile, seen, V, W) {
    // walk the rim, then sink rings of rock towards a point
    const rim = []; for (let i = 0; i < W - 1; i++) rim.push(V[i]); for (let j = 0; j < W - 1; j++) rim.push(V[j * W + W - 1]); for (let i = W - 1; i > 0; i--) rim.push(V[(W - 1) * W + i]); for (let j = W - 1; j > 0; j--) rim.push(V[j * W]);
    const c = (n - 1) * T / 2, half = n * T / 2, N = rim.length, tris = [], soil = C('#9a6a48'), rock = [C('#8b7466'), C('#786a74'), C('#625a74'), C('#4d4a6b')], mist = C('#dfe7fb');
    const lv = [[-.5, .0], [-1.0, .035], [-2.2, .13], [-3.9, .3], [-6.1, .52], [-8.6, .78]];
    const ring = lv.map(([y, k], r) => rim.map((v, i) => { const s = Math.floor(i / 3), big = smooth(i * .21, r * 1.3, 8) - .5, q = r ? k + big * .16 * Math.min(1, r / 2) : 0; return [v[0] + (c - v[0]) * q + (r ? (h2(s, r, 1) - .5) * .5 : 0), y * (half / 14) ** .5 + (r ? (h2(s, r, 2) - .5) * .7 * Math.min(1.6, r * .5) : 0), v[2] + (c - v[2]) * q + (r ? (h2(s, r, 3) - .5) * .5 : 0)]; }));
    const push = (a, b, d, col) => tris.push([...a.slice(0, 3), ...b.slice(0, 3), ...d.slice(0, 3), col]);
    for (let i = 0; i < N; i++) {
      const j = (i + 1) % N, mx = (rim[i][0] + rim[j][0]) / 2, mz = (rim[i][2] + rim[j][2]) / 2, t = tile(Math.min(n - 1, Math.max(0, Math.round(mx / T * .999))), Math.min(n - 1, Math.max(0, Math.round(mz / T * .999))));
      const top = !seen(t) ? mist : isWater(t) ? C('#b89a6a') : C(LOOK[t.biome].g[2]).multiplyScalar(.82), a = rim[i], b = rim[j], A = ring[0][i], B = ring[0][j]; push(a, b, A, top); push(b, B, A, top);
      for (let r = 0; r < lv.length - 1; r++) { const p = ring[r][i], q = ring[r][j], P = ring[r + 1][i], Q = ring[r + 1][j], base = r === 0 ? soil : rock[Math.min(3, r - 1)], f = .9 + h2(Math.floor(i / 2), r, 6) * .2; push(p, q, P, base.clone().multiplyScalar(f)); push(q, Q, P, base.clone().multiplyScalar(f * .95)); }
      push(ring[5][i], ring[5][j], [c, -11.5, c], rock[3].clone().multiplyScalar(.85));
    }
    this.put('cliff', new THREE.Mesh(soup(tris), new THREE.MeshLambertMaterial({ vertexColors: true, flatShading: true, side: THREE.DoubleSide })));
  }

  decor(S, vis) {
    const tufts = [], blooms = [], stones = [], n = S.size;
    for (const t of S.tiles) {
      if (!vis[t.y * n + t.x] || isWater(t) || t.t === 'mountain' || cityAt(S, t.x, t.y) || t.village || t.ruin || t.b === 'farm') continue;
      const L = LOOK[t.biome], cnt = t.t === 'forest' ? 3 : t.b || t.res ? 5 : 9;
      for (let i = 0; i < cnt; i++) {
        const a = h2(t.x * 9 + i, t.y, 31), b = h2(t.x * 9 + i, t.y, 32), q = h2(t.x * 9 + i, t.y, 33), x = (t.x + (a - .5) * .86) * T, z = (t.y + (b - .5) * .86) * T, r = q * 6, s = .8 + h2(i, t.x + t.y, 34) * .7;
        if (t.road && Math.hypot(a - .5, b - .5) < .25) continue;
        if (q < .62) tufts.push({ x, z, r, s, c: L.tuft }); else if (q < .85) blooms.push({ x, z, r, s, c: L.bloom[i % 3] }); else stones.push({ x, z, r, s, c: t.biome === 'saharin' ? '#c99a62' : '#a9a8b4' });
      }
    }
    this.inst('tuft', this.tuft, tufts); this.inst('bloom', this.bloom, blooms); this.inst('stone', this.stone, stones, true);
  }

  tick(dt) {
    this.time += dt; waterMat.uniforms.t.value = this.time; const o = this.o ||= new THREE.Object3D(), c = ((this.n || 14) - 1) * T / 2;
    this.puffs.forEach((p, i) => { p.a += p.v * dt * 2; const r = p.r * (p.R || 24) * 1.5; o.position.set(c + Math.cos(p.a) * r, p.y + Math.sin(this.time * .3 + p.q) * .4, c + Math.sin(p.a) * r); o.rotation.y = p.q; o.scale.set(p.s * 1.15, p.s * .85, p.s * 1.15); o.updateMatrix(); this.sky.setMatrixAt(i, o.matrix); }); this.sky.instanceMatrix.needsUpdate = true;
  }
}

/** faint seams so every tile can be read at a glance */
export function seams(S, sees) {
  const out = [], n = S.size;
  for (const t of S.tiles) for (const [dx, dz] of [[1, 0], [0, 1]]) {
    const q = at(S, t.x + dx, t.y + dz); if (!q || !sees(t.x, t.y) || !sees(q.x, q.y)) continue; const a = isWater(t), b = isWater(q); if (a !== b) continue;
    out.push({ x: (t.x + dx / 2) * T, z: (t.y + dz / 2) * T, y: a ? SEA + .02 : .045, sx: dx ? .035 : T, sz: dz ? .035 : T, sy: .01, c: '#ffffff' });
  }
  return out;
}

/** soft territory band plus a crisp inner line */
export function borders(S, sees) {
  const band = [], line = [], n = S.size;
  for (const t of S.tiles) {
    const o = tileOwner(S, t); if (o < 0 || !sees(t.x, t.y)) continue; const c = TRIBES[S.players[o].tribe].color, y = isWater(t) ? SEA + .03 : .05;
    for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) {
      const q = at(S, t.x + dx, t.y + dz); if (q && tileOwner(S, q) === o) continue; const put = (l, w, off, yy, h) => l.push({ x: t.x * T + dx * (T / 2 - off), z: t.y * T + dz * (T / 2 - off), y: yy, sx: dx ? w : T - (l === line ? .0 : .0), sz: dz ? w : T, sy: h, c });
      put(band, .3, .2, y - .01, .012); put(line, .075, .07, y + .012, .05);
    }
  }
  return [band, line];
}
