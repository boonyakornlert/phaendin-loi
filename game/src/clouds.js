// Unexplored land: one continuous faceted cloud bank that breathes, ripples when tapped, and pops off tile by tile.
import * as THREE from 'three';

const T = 2.2, K = 3, LOW = -.45;
const fr = v => v - Math.floor(v), h = (x, y, s = 0) => fr(Math.sin(x * 127.1 + y * 311.7 + s * 74.7) * 43758.5453);
const C = s => new THREE.Color(s), TOP = ['#ffffff', '#ffffff', '#f1f6ff', '#d5e4ff', '#bcd0ff'].map(C), LEFT = ['#a9b8f7', '#98a6ee', '#b9c8ff'].map(C), RIGHT = ['#dbe8ff', '#f4f8ff', '#c3d5ff'].map(C);

export class Clouds {
  constructor(scene) {
    this.scene = scene; this.tap = new THREE.Vector4(0, 0, -99, 0); this.time = { value: 0 };
    this.mat = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.DoubleSide, toneMapped: false });
    this.mat.onBeforeCompile = s => {
      s.uniforms.t = this.time; s.uniforms.tap = { value: this.tap };
      s.vertexShader = 'uniform float t; uniform vec4 tap;\n' + s.vertexShader.replace('#include <begin_vertex>', `vec3 transformed = vec3(position); vec3 wp = (modelMatrix * vec4(position, 1.)).xyz; float up = smoothstep(-.2, .5, position.y);
        transformed.y += up * (sin(wp.x * .7 + t * 1.1) * .055 + sin(wp.z * .9 - t * .8 + wp.x * .3) * .05);
        float d = distance(wp.xz, tap.xy), a = t - tap.z; transformed.y += up * (exp(-a * 3.2) * exp(-d * d * .35) * sin(a * 15.) * -.5 + exp(-a * 1.8) * exp(-abs(d - a * 7.) * 1.5) * .16) * step(0., a);`);
    };
    this.puffs = [];
  }
  vert(i, j, open) {        // shared grid corner -> bumpy top point
    const x = (i / K - .5) * T, z = (j / K - .5) * T, r = .2; return [x + (h(i, j, 1) - .5) * r * (open ? .5 : 1.4), .42 + h(i, j, 2) ** 1.6 * .62 + (i % K === 1 && j % K === 1 ? .16 : 0), z + (h(i, j, 3) - .5) * r * (open ? .5 : 1.4)];
  }
  /** triangles for one tile; hid(x,y) says whether a neighbour is still covered */
  tile(x, y, hid, out) {
    const rd = (a, b, c, s) => h(a[0] * 3 + b[2], c[0] * 5 - a[2], s), push = (a, b, c, pal, s) => out.push([a, b, c, pal[Math.floor(rd(a, b, c, s) * pal.length)]]);
    const top = (a, b, c, s) => { const ux = b[0] - a[0], uy = b[1] - a[1], uz = b[2] - a[2], vx = c[0] - a[0], vy = c[1] - a[1], vz = c[2] - a[2]; let nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx; const l = Math.hypot(nx, ny, nz) * Math.sign(ny || 1), k = nx / l * .75 - nz / l * .55 + (a[1] + b[1] + c[1] - 2.1) * .35 + (rd(a, b, c, s) - .5) * .34; out.push([a, b, c, TOP[k > .02 ? 0 : k > -.14 ? 2 : k > -.34 ? 3 : 4]]); };
    for (let j = 0; j < K; j++) for (let i = 0; i < K; i++) {
      const I = x * K + i, J = y * K + j, a = this.vert(I, J), b = this.vert(I + 1, J), c = this.vert(I + 1, J + 1), d = this.vert(I, J + 1);
      if (h(I, J, 5) > .5) { top(a, d, b, 6); top(b, d, c, 7); } else { top(a, d, c, 6); top(a, c, b, 7); }
    }
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (!hid(x + dx, y + dy)) {
      const pal = dx ? RIGHT : LEFT, P = k => (dx ? [x * K + (dx > 0 ? K : 0), y * K + k] : [x * K + k, y * K + (dy > 0 ? K : 0)]);
      for (let k = 0; k < K; k++) {
        const [i0, j0] = P(k), [i1, j1] = P(k + 1), a = this.vert(i0, j0), b = this.vert(i1, j1), m = (v, i, j) => [v[0] + dx * (.1 + h(i, j, 8) * .16), .02 + h(i, j, 9) * .2, v[2] + dy * (.1 + h(i, j, 8) * .16)], z = (v, i, j) => [v[0] + dx * h(i, j, 10) * .08, LOW - h(i, j, 11) * .12, v[2] + dy * h(i, j, 10) * .08];
        const A = m(a, i0, j0), B = m(b, i1, j1), Y = z(a, i0, j0), Z = z(b, i1, j1); push(a, A, b, pal, 12); push(b, A, B, pal, 13); push(A, Y, B, pal, 14); push(B, Y, Z, pal, 15);
      }
    }
  }
  geo(tris, ox = 0, oz = 0) {
    const p = new Float32Array(tris.length * 9), c = new Float32Array(tris.length * 9); tris.forEach((t, i) => { for (let k = 0; k < 3; k++) { p[i * 9 + k * 3] = t[k][0] - ox; p[i * 9 + k * 3 + 1] = t[k][1]; p[i * 9 + k * 3 + 2] = t[k][2] - oz; t[3].toArray(c, i * 9 + k * 3); } });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(p, 3)); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return g;
  }
  update(n, sees) {
    const hid = (x, y) => x >= 0 && y >= 0 && x < n && y < n && !sees(x, y), key = n + Array.from({ length: n * n }, (_, i) => (hid(i % n, Math.floor(i / n)) ? 1 : 0)).join(''); if (key === this.key) return; this.key = key;
    const t = []; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (hid(x, y)) this.tile(x, y, hid, t);
    if (this.mesh) { this.scene.remove(this.mesh); this.mesh.geometry.dispose(); } this.mesh = new THREE.Mesh(this.geo(t), this.mat); this.mesh.frustumCulled = false; this.scene.add(this.mesh);
  }
  /** loose copy of one tile for the pop-off animation */
  chunk(x, y) { const t = []; this.tile(x, y, () => false, t); const m = new THREE.Mesh(this.geo(t, x * T, y * T), this.mat); m.position.set(x * T, 0, y * T); return m; }
  poke(x, y) { this.tap.set(x * T, y * T, this.time.value, 0); }
  tick(t) { this.time.value = t; }
}

/** round, clean cumulus for the sky around the island */
export function puffGeo() {
  const pos = [], col = [], v = new THREE.Vector3(), a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3();
  for (const [x, y, z, r] of [[0, .1, 0, .85], [.85, -.08, .1, .6], [-.85, -.05, -.1, .66], [.3, -.02, .62, .55], [-.35, 0, -.62, .55], [1.4, -.2, 0, .36], [-1.42, -.2, .05, .4], [-.3, .02, .6, .5]]) {
    const g = new THREE.IcosahedronGeometry(r, 1).attributes.position;
    for (let i = 0; i < g.count; i += 3) {
      [a, b, c].forEach((p, k) => { p.fromBufferAttribute(g, i + k); if (p.y < -.12) p.y = -.12 - (p.y + .12) * -.25; p.add(v.set(x, y, z)); });
      const n = b.clone().sub(a).cross(c.clone().sub(a)).normalize(), k = n.y * .8 + n.x * .45 - n.z * .35, pal = k > .72 ? TOP[0] : k > .4 ? TOP[2] : k > .05 ? TOP[3] : k > -.3 ? TOP[4] : LEFT[2]; for (const p of [a, b, c]) { pos.push(p.x, p.y, p.z); pal.toArray(col, col.length); }
    }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); return g;
}
