// Full-screen technology web: big glowing discs around the tribe's head, drag to move, wheel or pinch to zoom.
import { TECHS, SHIPS, unitDef } from './rules.js';
import { has, techCost, techOpen, income, score } from './engine.js';
import { icon } from './view.js';

const svg = n => `<i class="g g-${n}"></i>`, NODE = 94, R = [122, 228, 326], HALF = R[2] + NODE / 2 + 6;

// each outer disc gets an equal slot on the rim; a branch points at the middle of its slots
const POS = (() => {
  const o = {}, kids = id => Object.keys(TECHS).filter(k => TECHS[k].from === id), put = (id, a, r) => (o[id] = [Math.cos(a) * r, Math.sin(a) * r]);
  const step = Math.PI * 2 / 10; let slot = -Math.PI / 2 - step * .45;
  for (const id of ['riding', 'organization', 'climbing', 'fishing', 'hunting']) {
    const k = kids(id), mid = slot + (k.length - 1) * step / 2; put(id, mid, R[0]);
    k.forEach((q, i) => { const a = slot + i * step; put(q, a + (mid - a) * .16, R[1]); kids(q).forEach(z => put(z, a, R[2])); }); slot += k.length * step;
  }
  return o;
})();

// what a technology gives: [picture, label, badge]
function gives(id, tr) {
  const e = n => icon('env', n), u = t => [icon('unit', tr, t), 'ฝึก' + unitDef(t, tr).name], b = k => [icon('ship', tr, k), 'ต่อ' + SHIPS[k].name];
  return {
    riding: () => [u('rider')], roads: () => [[icon('tile', 'road'), 'สร้างถนน เดินเร็วขึ้น 2 เท่า'], [icon('one', tr, 'a'), 'เชื่อมเมือง ได้ประชากร', 'plus']], trade: () => [[e('market'), 'สร้างตลาด ได้ดาวทุกตา']],
    faith: () => [[e('temple'), 'สร้างวิหาร'], [icon('unit', tr, 'warrior'), 'ปลดทหารคืนดาว', 'star']], chivalry: () => [u('knight')],
    organization: () => [[e('fruit_' + tr), 'เก็บผลไม้'], [e('crop'), 'มองเห็นพืชไร่']], farming: () => [[e('farm'), 'สร้างไร่ ประชากร +2']], construction: () => [[e('windmill'), 'สร้างกังหันลมข้างไร่'], [icon('burn', tr), 'เผาป่าให้เป็นที่ทำไร่']],
    strategy: () => [u('defender')], medicine: () => [[icon('unit', tr, 'warrior'), 'พักฟื้นได้เลือด 2 เท่า', 'heart']],
    climbing: () => [[e('mountain_' + tr), 'ขึ้นภูเขา ได้โบนัสป้องกัน', 'shield'], [e('metal'), 'มองเห็นแร่']], mining: () => [[e('mine'), 'สร้างเหมือง ประชากร +2']], smithery: () => [u('swordsman'), [e('forge'), 'สร้างโรงตีเหล็ก']],
    meditation: () => [[e('mountain_' + tr), 'สร้างบนภูเขาได้'], [e('temple'), 'วิหารเขา']], philosophy: () => [['', 'เทคทุกอย่างถูกลง 33%', 'book']],
    hunting: () => [[e('animal_' + tr), 'ล่าสัตว์ป่า']], archery: () => [u('archer'), [e('forest_' + tr), 'ป่าให้โบนัสป้องกัน', 'shield']], spiritualism: () => [[e('forest_' + tr), 'ปลูกป่าใหม่', 'plus'], [e('temple'), 'วิหารป่า']],
    forestry: () => [[e('lumber'), 'กระท่อมตัดไม้'], [e('forest_' + tr), 'ถางป่าได้ดาว', 'star']], mathematics: () => [u('catapult'), [e('sawmill'), 'สร้างโรงเลื่อย']],
    fishing: () => [[icon('port', tr), 'สร้างท่าเรือ ลงแพข้ามน้ำได้'], [e('fish'), 'จับปลา']], rafting: () => [b('scout'), [icon('tile', 'ocean'), 'ออกทะเลลึก']], navigation: () => [b('bomber'), [e('fish'), 'ประมงน้ำลึก']], ramming: () => [b('rammer')],
  }[id]();
}
const pic = ([src, , badge]) => (src ? `<i class="pi"><img src="${src}" alt="" draggable="false">${badge ? (badge === 'plus' ? '<u>+</u>' : svg(badge)) : ''}</i>` : `<i class="pi solo">${svg(badge)}</i>`);

const stars = (() => {   // night sky, drawn once
  let url; return () => {
    if (url) return url; const c = document.createElement('canvas'), n = c.width = c.height = 900, x = c.getContext('2d'); let s = 7; const r = () => (s = s * 16807 % 2147483647) / 2147483647;
    for (let i = 0; i < 230; i++) { const big = r() > .93; x.globalAlpha = big ? .95 : .2 + r() * .5; x.fillStyle = ['#fff', '#cfe0ff', '#ffe9c4'][r() * 3 | 0]; x.beginPath(); x.arc(r() * n, r() * n, big ? 1.7 : .5 + r() * .6, 0, 7); x.fill(); }
    return (url = c.toDataURL());
  };
})();

const v = { x: 0, y: 0, z: 1, fit: 1, kx: 1, ky: 1 };   // kx, ky: the web spreads out to use a wide or tall screen
 let root, dragged = false, ctx, seen = false;
const place = () => {
  const w = innerWidth, h = innerHeight, mx = Math.max(0, HALF * v.kx * v.z - w / 2 + 24), my = Math.max(0, HALF * v.ky * v.z - h / 2 + 70); v.x = Math.max(-mx, Math.min(mx, v.x)); v.y = Math.max(-my, Math.min(my, v.y));
  const g = root?.querySelector('.web'); if (!g) return; g.style.transform = `translate(${w / 2 + v.x}px,${h / 2 + 12 + v.y}px) scale(${v.z})`; root.querySelector('.sky').style.backgroundPosition = `${w / 2 + v.x * .3}px ${h / 2 + v.y * .3}px`;
};
const fit = () => { const w = innerWidth - 24, h = innerHeight - 122; v.kx = Math.max(1, Math.min(1.42, w / h)); v.ky = Math.max(1, Math.min(1.25, h / w)); v.fit = Math.min(w / (HALF * 2 * v.kx), h / (HALF * 2 * v.ky), 1.7); v.z = Math.max(v.fit, .84); v.x = v.y = 0; };
const zoom = (k, x, y) => { const z = Math.max(Math.min(v.fit, .84), Math.min(2.2, v.z * k)), q = z / v.z, cx = x - innerWidth / 2, cy = y - innerHeight / 2 - 12; v.x = cx - (cx - v.x) * q; v.y = cy - (cy - v.y) * q; v.z = z; place(); };

/** draw the web into the sheet element; `fresh` is a technology that was just researched */
export function openTree(el, S, me, fresh) {
  root = el; ctx = { S, me }; const again = el.classList.contains('techs') && el.classList.contains('on'), p = S.players[me], tr = p.tribe; let l = '', n = '';
  if (!again) fit(); const at = id => [POS[id][0] * v.kx, POS[id][1] * v.ky];
  for (const id in TECHS) {
    const t = TECHS[id], [x, y] = at(id), [a, b] = t.from ? at(t.from) : [0, 0], own = has(S, me, id), open = techOpen(S, me, id), c = techCost(S, me, id), ok = c <= p.stars, st = own ? 'own' : open ? (ok ? 'can' : 'open') : 'lock';
    const line = `<line x1="${a}" y1="${b}" x2="${x}" y2="${y}" class="${st}"/>`; l = own ? l + line : line + l; const g = gives(id, tr);
    n += `<button class="td ${st} ${id === fresh ? 'fresh' : ''}" style="left:${x}px;top:${y}px;--d:${t.tier * 70}ms" data-go="tech:${id}" aria-label="${t.name} ${own ? 'วิจัยแล้ว' : `ราคา ${c} ดาว`}"><span class="${g.length > 1 ? 'duo' : ''}">${g.map(pic).join('')}</span><b>${t.name}</b>${own ? '' : `<small>${svg('star')}${c}</small>`}</button>`;
  }
  el.className = 'sheet on techs' + (again ? '' : ' intro'); el.dataset.lock = '';
  el.innerHTML = `<div class="sky" style="background-image:url(${stars()})"></div><div class="web"><svg viewBox="-500 -500 1000 1000">${l}</svg><img class="hub" src="${icon('head', tr)}" alt="" draggable="false">${n}</div>
  <div class="thud"><div><small>แต้ม</small><b>${score(S, me).toLocaleString()}</b></div><div><small>ดาว (+${income(S, me)})</small><b>${svg('star')}${p.stars}</b></div><div><small>ตาที่</small><b>${S.turn}</b></div></div>
  <button class="x" data-close aria-label="ปิด">${svg('close')}</button><p class="tfoot">ราคาเทคเพิ่มขึ้นตามจำนวนเมืองของคุณ${has(S, me, 'philosophy') ? '<br>ปรัชญาลดราคาทุกเทค 33%' : ''}</p><div class="tpop"></div>`;
  place(); seen ||= listen(el);
}

/** the card for one technology, over the web */
export function openTech(id, mine) {
  const { S, me } = ctx, t = TECHS[id], c = techCost(S, me, id), own = has(S, me, id), open = techOpen(S, me, id), lack = c - S.players[me].stars, box = root.querySelector('.tpop'); if (!box) return;
  const why = own ? '' : !open ? `ต้องวิจัย “${TECHS[t.from].name}” ก่อน` : lack > 0 ? `ยังขาดอีก ${lack} ดาว` : !mine ? 'รอถึงตาของคุณก่อน' : '';
  box.innerHTML = `<div class="tcard"><h2>${t.name}</h2><p>${t.does}</p><ul>${gives(id, S.players[me].tribe).map(g => `<li>${pic(g)}<b>${g[1]}</b></li>`).join('')}</ul>${why ? `<p class="why">${why}</p>` : ''}<div class="row"><button class="btn ghost" data-go="back">${own ? 'ปิด' : 'กลับ'}</button>${own ? '' : `<button class="btn" data-go="buy:${id}" ${why ? 'disabled' : ''}>วิจัย ${svg('star')}${c}</button>`}</div></div>`;
  box.classList.add('on');
}
export const closeTech = () => { const b = root?.querySelector('.tpop.on'); b?.classList.remove('on'); return !!b; };

function listen(el) {
  const pts = new Map(); let gap = 0, far = 0; const on = e => el.classList.contains('techs') && !e.target.closest?.('.tpop, .x');
  el.addEventListener('pointerdown', e => { if (!on(e)) return; if (!pts.size) { far = 0; dragged = false; } pts.set(e.pointerId, [e.clientX, e.clientY]); gap = 0; });
  addEventListener('pointermove', e => {
    const p = pts.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; pts.set(e.pointerId, [e.clientX, e.clientY]);
    if (pts.size === 2) { const [a, b] = [...pts.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]); if (gap) zoom(d / gap, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2); gap = d; dragged = true; return; }
    far += Math.hypot(dx, dy); if (far > 7) { dragged = true; v.x += dx; v.y += dy; place(); }
  });
  for (const k of ['pointerup', 'pointercancel']) addEventListener(k, e => { pts.delete(e.pointerId); gap = 0; });
  el.addEventListener('click', e => { if (dragged && on(e)) { e.stopPropagation(); e.preventDefault(); } dragged = false; }, true);   // a drag that ends on a disc is not a tap
  el.addEventListener('wheel', e => { if (on(e)) { e.preventDefault(); zoom(Math.exp(-e.deltaY * .0008), e.clientX, e.clientY); } }, { passive: false });
  addEventListener('resize', () => { if (el.classList.contains('techs')) { fit(); openTree(el, ctx.S, ctx.me); } }); return true;
}
