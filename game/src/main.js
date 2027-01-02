import './style.css';
import { TRIBES, TRIBE_IDS, SHIPS, TECHS, REWARDS, DIFF, MAP_SIZE, ACTIONS, unitDef, SUMMON_COST, HAUNT_COST, SPIRIT_LIFE, TWIN, POWERS, powerId, rewardsFor, isBeast, GROW, GROW_TURNS, LEGEND } from './rules.js';
import { newGame, apply, at, unitAt, cityAt, cityOf, moves, targets, preview, tileActions, trainables, unitActions, powerOn, hauntTargets, techCost, techOpen, has, def, income, score, explored, tileOwner, cityIncome, capacity, supported, graveAt, fireAt, healing, otherHalf, boatOf, base, shipOptions, isWater, citiesOf, unitsOf, wildAt, wildOf, rockAt, holeAt, catchable, pack, packMax } from './engine.js';
import { aiStep } from './ai.js';
import { tourStep, keyOf, goalsOf } from './tour.js';
import { navyStep, navyKeys, navyGoals, atSea } from './navy.js';
import { deadStep, deadKeys, deadGoals } from './dead.js';
import * as audio from './audio.js';
import { View, icon } from './view.js';
import { openTree, openTech, closeTech } from './tech.js';
import { Host, Guest, newCode, cleanCode, plain, print, MAX, SIZES, roomy } from './net.js';
import { hostLink, guestLink } from './peer.js';
import { sfx, unlock, toggleMute, muted, toggleMusic, musicOn, setTheme, say, say as speakUp, voiceOn, toggleVoice } from './audio.js';

const $ = s => document.querySelector(s), SAVE = 'driftland-save-1';
const svg = n => `<i class="g g-${n}"></i>`;
const view = new View($('#c'), $('#labels'));
let S = null, me = 0, sel = null, busy = false, aim = null, hist = [], run = 0, pace = null, net = null, room = null;      // net: the friends' game being played, room: the open room
const who = id => S.units.find(q => q.id === id) || wildOf(S, id), clan = p => (p < 0 ? 'phran' : S.players[p].tribe);
const P = () => S.players[me], myTurn = () => S && !S.over && S.cur === me && !busy;

// ------------------------------------------------------------ game loop
async function act(a) {
  if (busy) return; const my = run, ev = apply(S, a); if (!ev.length) { sfx('no'); return; } net?.mine(a, S);
  busy = true; aim = null; view.mark(); paint(); await view.play(ev); if (my !== run) return; busy = false;
  for (const e of ev) if (e.e === 'tech' && e.p === me && a.k === 'tech') sfx('tech');
  after(ev);
}
function after(ev) {
  for (const e of ev) if (e.e === 'split' && S.units.some(u => u.id === e.h)) sel = { x: 0, y: 0, u: e.h };       // go on with the head
  if (sel?.u && !S.units.some(u => u.id === sel.u)) sel = null;
  if (sel?.u) { const u = S.units.find(q => q.id === sel.u); sel.x = u.x; sel.y = u.y; if (!u.mv && !u.at && !unitActions(S, u).length && !shipOptions(S, u).length) sel = null; }
  for (const e of ev) if (e.e === 'out') toast(`${nameOf(e.p)}ล่มสลายแล้ว`);
  if (S.over) return gameOver();
  if (S.cur === me) { save(); if (P().pending.length) reward(); } else if (net) follow();
  paint();
}
async function endTurn() {
  if (!myTurn()) return; if (P().pending.length) return reward();
  const my = run; sel = null; aim = null; busy = true; view.mark(); sfx('end');
  const ev = apply(S, { k: 'end' }); if (ev.length) net?.mine({ k: 'end' }, S); paint(); await view.play(ev); if (my === run) await follow();
}
/** watch everyone else until it is our turn again: bots, or friends over the net */
async function follow() {
  const my = run; busy = true; let ev, ctx = {}, who = -1, check;
  while (!S.over && S.cur !== me) {
    if (who !== S.cur) { who = S.cur; ctx = {}; $('#who').innerHTML = `<img src="${icon('head', S.players[who].tribe)}">${nameOf(who)}กำลังเดิน`; $('#who').classList.add('on'); paint(); await sleep((S.units.some(u => u.p === who && explored(S, me, u.x, u.y)) ? 200 : 60) / view.speed); }
    const cur = S.cur; let next; if (net) { const m = await net.next(); if (my !== run || !m) return; S.rng = m.r; next = m.a; if (m.h !== undefined) check = m.h; } else next = aiStep(S, ctx); if (pace) view.speed = pace(next); ev = apply(S, next); if (S.cur !== cur) ctx = {}; if (check !== undefined) { if (check !== print(S)) { console.warn('out of step'); if (net.resync) return net.resync(); } check = undefined; }
    const shown = ev.some(e => ['move', 'attack', 'capture', 'die', 'haunt', 'shift', 'power', 'guard', 'ready', 'spawn', 'level', 'build', 'hurt', 'heal', 'soul', 'out', 'turn', 'text', 'grave', 'crush', 'sick', 'rot', 'split', 'join', 'fire', 'ship', 'catch', 'grow', 'wild', 'veil', 'spew', 'clap', 'bite', 'spit'].includes(e.e));
    if (shown) await view.play(ev); if (my !== run) return;
    if (ev.some(e => e.e === 'move' && e.path.some(([x, y]) => explored(S, me, x, y)) || ['attack', 'capture', 'spawn', 'haunt', 'power', 'catch'].includes(e.e) && watched(e))) { await sleep(90 / view.speed); if (my !== run) return; }
    for (const e of ev) if (e.e === 'out') { toast(e.p === me ? 'อาณาจักรของคุณล่มสลายแล้ว ดูเพื่อนเล่นต่อได้' : `${nameOf(e.p)}ล่มสลายแล้ว`); if (e.p === me) { view.viewer = -1; view.sync(); sfx('lose'); } }
  }
  $('#who').classList.remove('on'); busy = false; if (S.over) return gameOver();
  hist.push(S.players.map(p => (p.alive ? score(S, p.id) : 0))); view.sync(); save(); sfx('turn');
  banner(`ตาที่ ${S.turn}`, `+${income(S, me)} ดาว`); paint(); if (P().pending.length) reward();
}
const nameOf = p => (net && S.players[p].name ? plain(S.players[p].name, 16) + ' ' : '') + TRIBES[S.players[p].tribe].title;
// did this happen where the player can see it?
function watched(e) { const o = e.city ? cityOf(S, e.city) : S.units.find(u => u.id === e.u) || S.units.find(u => u.id === e.d); return !!o && explored(S, me, o.x, o.y); }
const sleep = ms => new Promise(r => setTimeout(r, ms));
const save = () => { if (S.demo || net) return; try { localStorage.setItem(SAVE, JSON.stringify({ S, me, hist })); } catch {} };
const load = () => { try { const d = JSON.parse(localStorage.getItem(SAVE)); return d?.S?.v === 1 && !d.S.over ? d : null; } catch { return null; } };

// ------------------------------------------------------------ selection
view.ontap = t => {
  unlock(); if (!t || !S || $('.sheet.on')) return; if (!myTurn()) return;
  const u = unitAt(S, t.x, t.y) || explored(S, me, t.x, t.y) && wildAt(S, t.x, t.y), cur = sel?.u && S.units.find(q => q.id === sel.u), seen = explored(S, me, t.x, t.y);
  if (aim && cur) { const e = u && (aim === 'duel' ? powerOn(S, cur) : hauntTargets(S, cur)).includes(u) ? u : null, k = aim === 'duel' ? 'power' : 'haunt'; aim = null; if (e) return act({ k, u: cur.id, d: e.id }); return paint(); }
  if (cur && cur.p === me) {
    if (u && u.p !== me && targets(S, cur).includes(u)) return act({ k: 'attack', u: cur.id, d: u.id });
    if (!u && moves(S, cur).has(t.y * S.size + t.x)) return act({ k: 'move', u: cur.id, x: t.x, y: t.y });
  }
  if (!seen) { view.poke(t.x, t.y); sel = null; return paint(); }
  const same = sel && sel.x === t.x && sel.y === t.y;
  if (u && !(same && sel.u)) { sel = { x: t.x, y: t.y, u: u.id }; view.nudge(u.id); }        // first tap: unit, second tap: the tile or city under it
  else { sfx('tap'); sel = same && !sel.u && !u ? null : { x: t.x, y: t.y }; }
  paint();
};
const PROMPT = { capture: 'ยึดเมือง', ruin: 'สำรวจ', catch: 'จับอสูร', promote: 'เลื่อนขั้น', split: 'ถอดหัว', join: 'ต่อหัว', shift: 'แปลงร่าง' };
function paintPrompts() {
  const l = []; if (myTurn() && !aim) for (const u of unitsOf(S, me)) { const a = unitActions(S, u).find(k => PROMPT[k] && (sel?.u === u.id || !['split', 'join', 'shift'].includes(k))); if (!a) continue; const c = cityAt(S, u.x, u.y);
    l.push({ u: u.id, act: a, label: a === 'capture' && !c ? 'ตั้งเมือง' : PROMPT[a], html: a === 'catch' ? `<img src="${icon('unit', 'phran', catchable(S, u).sort((x, y) => base(S, y).cost - base(S, x).cost)[0].type)}" alt="">` : a === 'capture' ? `<img src="${icon('one', P().tribe, c ? 'castle' : 'a')}" alt="">` : a === 'split' || a === 'join' || a === 'shift' ? `<img src="${icon('unit', P().tribe, a === 'shift' ? TWIN[u.type] : a === 'split' ? 'head' : 'catapult')}" alt="">` : svg(a === 'ruin' ? 'book' : 'star') }); }
  view.prompts(l);
}
view.onprompt = q => { unlock(); if (!myTurn() || $('.sheet.on')) return; const u = S.units.find(z => z.id === q.u); if (!u) return; sfx('tap'); sel = { x: u.x, y: u.y, u: u.id }; act({ k: q.act, u: u.id }); };
function paintMarks() {
  view.selId = sel?.u && !busy ? sel.u : 0;
  if (!sel || !S || busy) return view.mark();
  const u = sel.u && who(sel.u), o = { sel };
  if (u && u.p === me) {
    if (aim) o.tiles = (aim === 'duel' ? powerOn(S, u) : hauntTargets(S, u)).map(e => ({ x: e.x, y: e.y }));
    else {
      o.moves = [...moves(S, u).keys()].map(k => [k % S.size, Math.floor(k / S.size)]);
      o.attacks = targets(S, u).map(e => { const r = preview(S, u, e); return { x: e.x, y: e.y, html: `<b>${r.kill ? svg('skull') : '−' + r.dmg}</b>${r.back ? `<s class="${r.dies ? 'bad' : ''}">${r.dies ? svg('skull') : '−' + r.back}</s>` : ''}` }; });
    }
  }
  view.mark(o);
}

// ------------------------------------------------------------ HUD
const btn = (id, img, name, sub, cls = '', attr = '') => `<button class="act ${cls}" data-do="${id}" ${attr}><span><img src="${img}" alt=""></span><b>${name}</b><small>${sub}</small></button>`;
const price = (c, ok) => (c ? `<i class="${ok ? '' : 'no'}">${svg('star')}${c}</i>` : '');
const PIC = { fruit: b => 'fruit_' + b, hunt: b => 'animal_' + b, fish: () => 'fish', port: () => 'port', farm: () => 'farm', mine: () => 'mine', lumber: () => 'lumber', sawmill: () => 'sawmill', windmill: () => 'windmill', forge: () => 'forge', market: () => 'market', temple: () => 'temple', ftemple: () => 'temple', mtemple: () => 'temple', road: () => 'raft', clear: b => 'forest_' + b, grow: b => 'forest_' + b };
const TILE = { field: 'ทุ่งโล่ง', forest: 'ป่า', mountain: 'ภูเขา', water: 'น้ำตื้น', ocean: 'ทะเลลึก' }, RES = { fruit: 'ผลไม้', animal: 'สัตว์ป่า', crop: 'พืชไร่', metal: 'แร่โลหะ', fish: 'ปลา' };
const BUILD = { port: 'ท่าเรือ', farm: 'ไร่', mine: 'เหมือง', lumber: 'กระท่อมตัดไม้', sawmill: 'โรงเลื่อย', windmill: 'กังหันลม', forge: 'โรงตีเหล็ก', market: 'ตลาด', temple: 'วิหาร' };

function paint() {
  document.body.classList.toggle('playing', !!S); if (!S) return;
  const p = P(), t = TRIBES[p.tribe]; document.body.style.setProperty('--team', t.color); document.body.classList.toggle('wait', busy || S.cur !== me);
  $('#crest').src = icon('head', p.tribe); $('#stars').innerHTML = `${svg('star')}<b>${p.stars}</b><small>+${income(S, me)}</small>`;
  $('#turn').innerHTML = `${svg('turn')}<b>${S.turn}${S.mode === 'score' ? '<small>/' + S.limit + '</small>' : ''}</b>`; $('#score').innerHTML = `${svg('stat')}<b>${score(S, me).toLocaleString()}</b>`;
  $('#souls').hidden = p.tribe !== 'takhon'; $('#souls').innerHTML = `${svg('soul')}<b>${p.souls}</b>`;
  const can = Object.keys(TECHS).filter(id => techOpen(S, me, id) && techCost(S, me, id) <= p.stars).length; $('#b-tech .n').textContent = can || ''; $('#b-tech .n').hidden = !can;
  const left = unitsOf(S, me).some(u => u.mv && u.at); $('#b-end').classList.toggle('done', !left && myTurn());
  paintMarks(); paintPrompts(); panel();
}

function panel() {
  const el = $('#panel'); if (!sel || busy) { el.classList.remove('on'); return; }
  const u = sel.u && who(sel.u), t = at(S, sel.x, sel.y), c = cityAt(S, sel.x, sel.y); let head = '', acts = '', note = '';
  if (sel.fog) { head = `<h3>ดินแดนใต้เมฆ</h3><p>ส่งทหารเข้าไปใกล้เพื่อเปิดหมอก</p>`; }
  else if (u) {
    const d = def(S, u), tr = clan(u.p), mine = u.p === me, bt = boatOf(S, u);
    head = `<img class="big" src="${bt ? icon('ship', tr, bt + '@' + u.type) : icon('unit', tr, u.type)}"><div><h3>${d.name}${bt ? ` <em>${base(S, u).name}</em>` : ''}${u.vet ? ' <em>ทหารผ่านศึก</em>' : ''}</h3><p>${d.desc}</p><ul class="st"><li title="เลือด">${svg('heart')}${Math.ceil(u.hp)}/${u.max}</li><li title="โจมตี">${svg('sword')}${d.atk}</li><li title="ป้องกัน">${svg('shield')}${d.def}</li><li title="เดิน">${svg('boot')}${d.mv}</li><li title="ระยะ">${svg('bow')}${d.range}</li></ul></div>`;
    if (mine) {
      for (const q of shipOptions(S, u)) acts += btn('b:' + q.id, icon('ship', tr, q.id + '@' + u.type), 'ต่อ' + q.name, price(q.cost, q.ok), 'hot', q.ok ? '' : 'disabled');
      for (const a of unitActions(S, u)) {
        if (a === 'capture') acts += btn('u:capture', c ? icon('city', S.players[c.p].tribe, 1) : icon('env', 'village'), c ? 'ยึดเมือง' : 'ตั้งเมือง', 'ยึดเป็นของเรา', 'hot');
        if (a === 'catch') for (const w of catchable(S, u)) acts += btn('c:' + w.id, icon('unit', 'phran', w.type), 'จับ' + unitDef(w.type, 'phran').name, `เลี้ยงอยู่ ${pack(S, me)}/${packMax(S, me)}`, 'hot');
        if (a === 'ruin') acts += btn('u:ruin', icon('env', 'ruin'), 'สำรวจซาก', 'ลุ้นรางวัล', 'hot');
        if (a === 'heal') acts += btn('u:heal', icon('env', 'temple'), 'พักฟื้น', '+' + healing(S, u) + ' เลือด' + (u.sick ? ' หายเชื้อ' : ''));
        if (a === 'promote') acts += btn('u:promote', icon('head', tr), 'เลื่อนขั้น', '+5 เลือด เติมเต็ม', 'hot');
        if (a === 'summon') acts += btn('u:summon', icon('unit', 'takhon', 'spirit'), 'เรียกภูต', `${svg('soul')}${SUMMON_COST}`, 'soul');
        if (a === 'haunt') acts += btn('u:haunt', icon('head', 'takhon', 'giant'), 'หลอกหลอน', `${svg('soul')}${HAUNT_COST}`, 'soul' + (aim ? ' sel' : ''));
        if (a === 'split') acts += btn('u:split', icon('unit', tr, 'head'), 'ถอดหัว', 'แยกเป็น 2 ร่าง', 'hot');
        if (a === 'join') acts += btn('u:join', icon('unit', tr, 'catapult'), 'ต่อหัว', 'รวมร่างกลับ', 'hot');
        if (a === 'power') acts += btn('u:power', icon('head', tr, u.type), POWERS[powerId(u.type, tr)].name, POWERS[powerId(u.type, tr)].desc, 'hot wide2');
        if (a === 'shift') acts += btn('u:shift', icon('unit', tr, TWIN[u.type]), 'แปลงร่าง', 'เป็น' + unitDef(TWIN[u.type], tr).name, 'hot');
        if (a === 'disband') acts += btn('u:disband', icon('unit', tr, u.type), 'ปลดประจำการ', `คืน ${svg('star')}${Math.floor(d.cost / 2)}`);
      }
      if (aim) note = aim === 'duel' ? POWERS[powerId(u.type, tr)].pick : 'เลือกศัตรูที่จะหลอกหลอน'; else if (u.haunt) note = 'ถูกหลอกหลอน ขยับไม่ได้ในตานี้'; else if (!u.mv && !u.at) note = 'เดินแล้วในตานี้'; else if ((t.village || c && c.p !== me) && !u.fresh) note = 'อยู่ตรงนี้จนถึงตาหน้าเพื่อยึด';
      const W = POWERS[powerId(u.type, tr)], Z = (S.zones || []).find(z => z.u === u.id); if (aim) ; else if (Z) note = `อนาเขตเปิดอยู่อีก ${Z.t} ตา อย่าเดิน ไม่งั้นอนาเขตแตก`; else if (W && !unitActions(S, u).includes('power')) note = `สกิล “${W.name}”: ${W.desc}${u.cool ? ` (พักอีก ${u.cool - 1 || 1} ตา)` : !u.at ? ' (ใช้ได้ก่อนตี)' : ' (ยังไม่มีเป้าหมายในระยะ)'}`; else if (u.shift && !note) note = 'แปลงร่างแล้วในตานี้'; if (u.guard) note = 'กระดองคุ้มภัย ป้องกัน +50% ถึงตาหน้า'; if (tr === 'rachan' && u.hp <= u.max / 2 && !note) note = 'กำลังฮึดสู้ ตีแรงขึ้น 50%'; if (u.sick) note = (S.players[u.sick - 1]?.tribe === 'phidip' ? 'ติดเชื้อ' : 'โดนพิษงู') + ' เสียเลือด 1 ทุกตา กดพักฟื้นเพื่อรักษา'; else if (graveAt(S, u.x, u.y) && graveAt(S, u.x, u.y).p !== me) note = 'ยืนทับหลุมศพไว้จนถึงตาของเผ่าผีดิบ ผีตัวนี้จะลุกไม่ได้'; else if (u.type === 'head' && !otherHalf(S, u)) note = 'ร่างถูกทำลายแล้ว หัวจะเสียเลือด 2 ทุกตา'; else if (u.type === 'head') note = 'พาหัวกลับไปชิดร่างแล้วกดต่อหัวได้'; else if (u.risen) note = 'ลุกจากหลุมมาแล้ว ตายอีกครั้งจะไม่กลับมา';
      if (GROW[u.type] && !aim) note = `อีก ${Math.max(1, GROW_TURNS - (u.age || 0))} ตาจะโตเป็น${unitDef(GROW[u.type], tr).name} หรือให้ชนะศัตรู 1 ครั้งก็โตทันที`; else if (u.fake) note = 'นี่คือตัวปลอม ศัตรูแยกไม่ออก ใครมาตีก็เสียแรงฟรี'; else if (tr === 'phran' && u.type === 'warrior' && !aim && !note) note = pack(S, me) >= packMax(S, me) ? `เลี้ยงอสูรเต็มแล้ว ${packMax(S, me)} ตัว ยึดเมืองเพิ่มเพื่อเลี้ยงได้อีก` : 'ตีอสูรป่าให้เลือดเหลือครึ่งเดียว แล้วกดจับได้เลย';
      { const b = (S.belly || []).find(q => q.u === u.id); if (b) note = `กลืนศัตรูไว้ในท้อง ${b.units.length} ตัว อีก ${b.t} ตาจะคายออกมา ถ้ามันล้มก่อน ทุกตัวจะหลุดออกมาทันที`; }
      if (bt === 'raft') note = shipOptions(S, u).length ? 'อยู่ในน่านน้ำของเรา ต่อเป็นเรือรบได้ (ใช้ 1 ตา)' : tileOwner(S, t) === me ? 'วิจัย “ใบเรือ” หรือ “เรือเกราะ” เพื่อต่อเป็นเรือรบ' : 'แพสู้ไม่ได้ ถ้าจะต่อเรือรบให้กลับเข้าเขตของเรา';
      else if (bt === 'bomber' && u.at && u.mv) note = 'ยิงได้ตอนนี้ แต่ถ้าแล่นก่อนจะยิงไม่ได้ในตานี้';
      { const f = fireAt(S, u.x, u.y); if (f && f.p !== me) note = (f.lava ? 'ยืนอยู่บนลาวา' : 'ยืนอยู่บนไฟวิญญาณ') + ' จะเสียเลือด 2 ตอนเริ่มตาหน้า รีบเดินออก'; }
      if (u.life !== undefined && !u.fake) note = `จะสลายไปในอีก ${u.life} ตา`;
    } else if (u.p < 0) note = P().tribe !== 'phran' ? `อสูรป่า ไม่เป็นของใคร ล้มได้รับ ${u.type === LEGEND ? 10 : 3} ดาว` : pack(S, me) >= packMax(S, me) ? 'เลี้ยงอสูรเต็มแล้ว ยึดเมืองเพิ่มเพื่อเลี้ยงได้อีก' : u.hp * 2 <= u.max ? 'อ่อนแรงแล้ว ให้พรานบ่วงเดินไปยืนติดกันแล้วกดจับ!' : `ตีให้เลือดเหลือ ${Math.floor(u.max / 2)} หรือน้อยกว่า แล้วให้พรานบ่วงจับ`;
    else note = TRIBES[tr].title + (u.haunt ? ' ถูกหลอกหลอนอยู่' : u.sick ? ' ติดเชื้ออยู่ ถ้าเราฆ่าได้จะลุกมาเป็นผีคลานของเรา'.replace(/ถ้า.*/, S.players[me].tribe === 'phidip' ? '$&' : '') : '');
  } else if (c) {
    const tr = S.players[c.p].tribe, mine = c.p === me;
    head = `<img class="big" src="${icon('city', tr, Math.min(5, c.level))}"><div><h3>${c.name} <em>เลเวล ${c.level}</em></h3><p>${mine ? `อีก ${c.level + 1 - c.pop} ประชากรจะขึ้นเลเวล` : TRIBES[tr].title}</p><ul class="st"><li><small>ดาวต่อตา</small>${cityIncome(S, c)}</li><li><small>ทหาร</small>${supported(S, c)}/${capacity(c)}</li><li><small>ประชากร</small>${c.pop}/${c.level + 1}</li></ul></div>`;
    if (mine) { const o = trainables(S, c); if (o[0].full) note = 'ทหารเต็มเมืองแล้ว อัปเมืองเพื่อเพิ่มที่'; else if (o[0].busy) note = 'มีทหารยืนอยู่ในเมือง ขยับออกก่อนจึงฝึกใหม่ได้'; for (const q of o) if (!q.locked) acts += btn('t:' + q.type, icon('unit', tr, q.type), q.name, price(q.cost, p$(q.cost)), '', q.ok ? '' : 'disabled'); }
  } else {
    const o = tileOwner(S, t), gr = graveAt(S, t.x, t.y), nm = gr ? 'หลุมศพของ' + unitDef(gr.type, S.players[gr.p].tribe).name : t.village ? 'หมู่บ้านไร้เจ้าของ' : t.ruin ? 'ซากโบราณ' : t.b ? BUILD[t.b] : t.res && (t.res !== 'crop' || has(S, me, 'organization') || has(S, me, 'farming')) && (t.res !== 'metal' || has(S, me, 'climbing')) ? RES[t.res] : TILE[t.t];
    const sub = gr ? (gr.p === me ? 'จะลุกขึ้นมาตอนเริ่มตาหน้าของเรา อย่าให้ศัตรูมายืนทับ' : 'ส่งทหารไปยืนทับไว้ มันจะลุกขึ้นมาไม่ได้') : t.village ? 'ให้ทหารยืนอยู่จนถึงตาหน้า แล้วกดตั้งเมือง' : t.ruin ? 'ให้ทหารยืนอยู่จนถึงตาหน้า แล้วสำรวจ' : o === me ? 'อยู่ในเขตเมือง' + cityOf(S, t.owner).name : o >= 0 ? 'เขตของ' + TRIBES[S.players[o].tribe].title : 'ดินแดนที่ยังไม่มีเจ้าของ';
    const rk = rockAt(S, t.x, t.y), ho = holeAt(S, t.x, t.y); head = ho ? `<div><h3>แผ่นดินที่ถูกกลืน</h3><p>อีก ${ho.t} ตาจะกลับมาที่เดิม</p></div>` : rk ? `<div><h3>กำแพงหินของภูผา</h3><p>ขวางทางทุกฝ่าย อีก ${rk.t} ตาจะพังลง</p></div>` : `<div><h3>${nm}</h3><p>${sub}</p></div>`;
    for (const q of tileActions(S, me, t.x, t.y)) acts += btn('g:' + q.id, q.id === 'burn' ? icon('burn', t.biome) : q.id === 'port' ? icon('port', P().tribe) : icon('env', PIC[q.id](t.biome)), q.name, price(q.cost, q.ok) + (q.pop ? ` +${q.pop} ปชก.` : q.stars ? ` +${q.stars}/ตา` : ''), '', q.ok ? '' : 'disabled');
    if (!acts && o === me) { const need = Object.values(ACTIONS).find(a => a.res && a.res === t.res && !has(S, me, a.tech)); if (need) note = `ต้องวิจัย “${TECHS[need.tech].name}” ก่อน`; else if (t.t === 'field' && !t.res && !t.b && has(S, me, 'farming')) note = 'ทำไร่ได้เฉพาะช่องที่มีพืชไร่'; }
    if (t.b === 'port') note = o === me ? (has(S, me, 'fishing') ? 'เดินทหารมาที่นี่เพื่อลงแพ แล้วต่อเป็นเรือรบได้' : 'ต้องวิจัย “ประมง” ก่อนจึงใช้ท่าเรือได้') : 'ใช้ได้เฉพาะเจ้าของ ยึดเมืองนี้แล้วท่าเรือจะเป็นของเรา';
    else if (o === me && t.t === 'water' && !has(S, me, 'fishing')) note = 'วิจัย “ประมง” เพื่อสร้างท่าเรือ ให้ทหารลงน้ำได้';
    if (o === me && t.t === 'forest' && !t.b && has(S, me, 'farming')) note = has(S, me, 'construction') ? 'ถางป่าได้ดาวแต่ทำไร่ไม่ได้ ถ้าจะทำไร่ให้เผาป่า' : 'อยากได้ที่ทำไร่ตรงนี้ ต้องวิจัย “ก่อสร้าง” เพื่อเผาป่า';
  }
  el.innerHTML = `<div class="hd">${head}</div>${note ? `<p class="note">${note}</p>` : ''}${acts ? `<div class="acts">${acts}</div>` : ''}`; el.classList.add('on');
}
const p$ = c => P().stars >= c;
$('#panel').addEventListener('click', e => {
  const b = e.target.closest('[data-do]'); if (!b || b.disabled || !myTurn()) return; const [k, v] = b.dataset.do.split(':'); unlock();
  if (k === 'c') return act({ k: 'catch', u: sel.u, d: +v });
  if (k === 'u') { if (v === 'haunt') { aim = aim ? null : 'haunt'; sfx('tap'); return paint(); } if (v === 'power') { const u = S.units.find(q => q.id === sel.u); if (POWERS[powerId(u.type, P().tribe)].pick) { aim = aim ? null : 'duel'; sfx('tap'); return paint(); } } return act({ k: v, u: sel.u }); }
  if (k === 'b') return act({ k: 'ship', u: sel.u, id: v });
  if (k === 't') return act({ k: 'train', city: cityAt(S, sel.x, sel.y).id, type: v });
  if (k === 'g') return act({ k: 'tile', x: sel.x, y: sel.y, id: v });
});

// ------------------------------------------------------------ sheets
function sheet(html, cls = '', lock = false) { const s = $('#sheet'); s.className = 'sheet on ' + cls; s.dataset.lock = lock ? 1 : ''; s.innerHTML = `<div class="card">${lock ? '' : `<button class="x" data-close aria-label="ปิด">${svg('close')}</button>`}${html}</div>`; }
function close() { $('#sheet').className = 'sheet'; $('#sheet').innerHTML = ''; }
$('#sheet').addEventListener('click', e => {
  if (e.target.classList.contains('tpop')) return handlers.back();
  if (e.target.closest('[data-close]') || (e.target.id === 'sheet' && !e.target.dataset.lock)) { sfx('tap'); return close(); }
  const b = e.target.closest('[data-go]'); if (!b || b.disabled) return; unlock(); const [k, v] = b.dataset.go.split(':'); handlers[k]?.(v, b);
});
const handlers = {
  tech: id => techInfo(id), buy, back: () => { sfx('tap'); closeTech(); },
  reward: async id => { close(); await act({ k: 'reward', id }); },
  menu: () => { leaveRoom(); close(); title(); }, close, help: () => help(), music: (_, b) => { b.querySelector('b').textContent = toggleMusic() ? 'ปิดดนตรี' : 'เปิดดนตรี'; },
  voice: (_, b) => { b.querySelector('b').textContent = toggleVoice() ? 'ปิดเสียงพากย์' : 'เปิดเสียงพากย์'; },
  mute: (_, b) => { b.querySelector('b').textContent = toggleMute() ? 'เปิดเสียง' : 'ปิดเสียง'; },
  fast: (_, b) => { view.speed = view.speed > 1 ? 1 : 2.4; localStorage.setItem('dl-fast', view.speed > 1 ? 1 : 0); b.querySelector('b').textContent = view.speed > 1 ? 'ความเร็ว: เร็ว' : 'ความเร็ว: ปกติ'; },
  again: () => { close(); setup(); }, leave: () => { leaveRoom(); close(); title(); }, rematch: () => { room.truth = null; net = null; run++; room.tell(); },
};

// the technology web itself lives in tech.js
function tech(fresh) { if (!$('.sheet.on')) sfx('open'); openTree($('#sheet'), S, me, fresh); }
function techInfo(id) { sfx('tap'); openTech(id, myTurn()); }
async function buy(id) { const my = run; closeTech(); await act({ k: 'tech', id }); if (my === run && $('.techs.on')) tech(id); }
function reward() {
  const q = P().pending[0]; if (!q) return; const c = cityOf(S, q.city), tr = P().tribe, r = rewardsFor(q.level, tr); view.focus(c.x, c.y);
  const pic = { workshop: icon('env', 'forge'), explorer: icon('head', tr, 'archer'), wall: icon('one', tr, 'wall'), stars: icon('env', 'metal'), growth: icon('one', tr, 'a'), border: icon('env', 'forest_' + tr), park: icon('one', tr, 'garden'), giant: icon('unit', tr, 'giant'), ...(tr === 'yantra' ? { giant2: icon('unit', tr, 'giant2') } : {}) };
  sheet(`<h2>${c.name} ขึ้นเลเวล ${q.level}!</h2><p class="foot">เลือกของขวัญให้เมือง 1 อย่าง</p><div class="two">${r.map(([id, n, d]) => `<button class="gift" data-go="reward:${id}"><img src="${pic[id]}" alt=""><b>${id === 'giant' ? unitDef('giant', tr).name : n}</b><small>${d}</small></button>`).join('')}</div>`, 'small', true);
}
function stats() {
  const rows = [...S.players].sort((a, b) => b.alive - a.alive || score(S, b.id) - score(S, a.id)), met = p => p.id === me || S.cities.some(c => c.p === p.id && explored(S, me, c.x, c.y)) || S.units.some(u => u.p === p.id && explored(S, me, u.x, u.y));
  const mx = Math.max(...rows.map(p => score(S, p.id)), 1);
  sheet(`<h2>สถานการณ์</h2><p class="foot">${S.mode === 'score' ? `ใครแต้มสูงสุดเมื่อจบตาที่ ${S.limit} เป็นผู้ชนะ` : 'ยึดเมืองของทุกเผ่าให้หมดเพื่อชนะ'}</p><div class="rank">${rows.map(p => `<div class="${p.alive ? '' : 'dead'}" style="--c:${TRIBES[p.tribe].color}"><img src="${met(p) ? icon('head', p.tribe) : icon('env', 'cloud')}" alt=""><div><b>${met(p) || net && p.human ? nameOf(p.id) : 'ยังไม่เคยพบ'}${p.id === me ? ' (คุณ)' : ''}</b><span><u style="width:${p.alive ? score(S, p.id) / mx * 100 : 0}%"></u></span><small>${p.alive ? `${score(S, p.id).toLocaleString()} แต้ม · ${met(p) ? citiesOf(S, p.id).length : '?'} เมือง · ปราบศัตรู ${p.kills}` : 'ล่มสลายแล้ว'}</small></div></div>`).join('')}</div>`, 'small');
}
function menu() { sheet(`<h2>เมนู</h2><div class="col"><button class="btn" data-go="close">เล่นต่อ</button><button class="btn ghost" data-go="help">วิธีเล่น</button><button class="btn ghost" data-go="music"><b>${musicOn() ? 'ปิดดนตรี' : 'เปิดดนตรี'}</b></button><button class="btn ghost" data-go="voice"><b>${voiceOn() ? 'ปิดเสียงพากย์' : 'เปิดเสียงพากย์'}</b></button><button class="btn ghost" data-go="mute"><b>${muted() ? 'เปิดเสียง' : 'ปิดเสียง'}</b></button><button class="btn ghost" data-go="fast"><b>ความเร็ว: ${view.speed > 1 ? 'เร็ว' : 'ปกติ'}</b></button><button class="btn ghost" data-go="${net ? 'leave' : 'menu'}">${net ? net.host ? 'ปิดห้องและออก' : 'ออกจากห้อง' : 'กลับหน้าแรก'}</button></div><p class="foot">${net ? `ห้อง ${net.code} · ถ้าหลุด เปิดลิงก์ห้องเดิมเพื่อกลับมาเล่นต่อ` : 'เกมบันทึกให้อัตโนมัติทุกตา'}</p>`, 'small'); }
function help() {
  const tr = S ? P().tribe : 'kacha', H = [['unit', tr, 'warrior', 'เดินและสู้', 'แตะทหาร จุดเหลืองคือที่เดินได้ กรอบแดงคือตีได้ ตัวเลขเหนือศัตรูบอกผลก่อนตีเสมอ'], ['env', 'village', '', 'ตั้งเมือง', 'ให้ทหารยืนบนหมู่บ้านหรือเมืองศัตรู พอถึงตาหน้าจะมีไอคอนเด้งเหนือหัว กดเพื่อยึดได้เลย'], ['env', 'fruit_' + tr, '', 'เลี้ยงเมือง', 'แตะช่องในเขตเมืองเพื่อเก็บทรัพยากรหรือสร้างอาคาร ประชากรครบเมืองจะขึ้นเลเวล'], ['port', tr, '', 'ออกทะเล', 'สร้างท่าเรือบนน้ำตื้นในเขตเมือง เดินทหารไปที่ท่าเพื่อลงแพ แล้วกดต่อเป็นเรือรบ เรือกระแทกชนะเรือสอดแนม เรือสอดแนมชนะเรือปืนใหญ่ เรือปืนใหญ่ชนะเรือกระแทก'], ['env', 'temple', '', 'วิจัย', 'ใช้ดาวเปิดเทคใหม่ ปลดล็อกทหาร อาคาร และการเดินทาง'], ['city', tr, 3, 'แตะซ้ำเพื่อสลับ', 'ถ้าทหารยืนทับเมือง แตะครั้งแรกเลือกทหาร แตะอีกครั้งเลือกเมือง']];
  sheet(`<h2>วิธีเล่น</h2><div class="help">${H.map(([k, a, b, t, d]) => `<div><img src="${icon(k, a, b)}" alt=""><p><b>${t}</b>${d}</p></div>`).join('')}</div><p class="foot">ลากเพื่อเลื่อน หมุนล้อหรือถ่างนิ้วเพื่อซูม กด Space เพื่อจบตา</p>`, 'small');
}
function gameOver() {
  busy = false; view.mark(); sel = null; paint(); if (!S.demo && !net) localStorage.removeItem(SAVE); const win = S.over.winner === me, w = S.players[S.over.winner].tribe; view.viewer = -1; view.sync(); sfx(win ? 'win' : 'lose'); setTimeout(() => say(w + '/win', { gap: 0, hold: 3 }), 900);
  sheet(`<div class="end"><img src="${icon('unit', w, 'giant')}" alt=""><h2>${win ? 'ชัยชนะเป็นของคุณ!' : P().alive ? nameOf(S.over.winner) + 'ชนะ' : net ? nameOf(S.over.winner) + 'ชนะ' : 'อาณาจักรล่มสลาย'}</h2><p>${win ? `${TRIBES[w].title}ครองแผ่นดินลอยในตาที่ ${S.over.turn}` : `คุณยืนหยัดได้ ${S.over.turn} ตา`}</p><ul class="st"><li><small>แต้ม</small>${score(S, me).toLocaleString()}</li><li><small>เมือง</small>${citiesOf(S, me).length}</li><li><small>ปราบ</small>${P().kills}</li><li><small>เสียทหาร</small>${P().lost}</li></ul><div class="row"><button class="btn ghost" data-go="menu">หน้าแรก</button>${net ? net.host ? '<button class="btn" data-go="rematch">เล่นอีกตากับเพื่อน</button>' : '' : '<button class="btn" data-go="again">เล่นอีกครั้ง</button>'}</div></div>`, 'small', true);
}
let tt; const toast = m => { const e = $('#toast'); e.textContent = m; e.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => e.classList.remove('on'), 2600); };
function banner(a, b) { const e = $('#banner'); e.innerHTML = `<b>${a}</b><small>${b}</small>`; e.classList.remove('on'); void e.offsetWidth; e.classList.add('on'); }
view.onruin = toast;

// ------------------------------------------------------------ title and setup
const SIZE_NAMES = ['เล็ก', 'กลาง', 'ใหญ่', 'ใหญ่มาก', 'ยักษ์'], cfg = Object.assign({ tribe: 'kacha', size: 'auto', n: 2, diff: 'normal', mode: 'conquest' }, JSON.parse(localStorage.getItem('dl-cfg') || '{}'));
function title() {
  pace = null; view.speed = localStorage.getItem('dl-fast') === '1' ? 2.4 : 1; run++; busy = false; sel = null; $('#who').classList.remove('on'); $('#demo').classList.remove('on');
  S = null; document.body.className = 'home'; const L = load();
  $('#home').innerHTML = `<h1><span data-t="แผ่นดิน">แผ่นดิน</span><span data-t="ลอย">ลอย</span></h1><p>ศึกสิบเผ่าเหนือก้อนเมฆ</p><nav>${L ? `<button class="btn" data-h="load">เล่นต่อ <small>ตาที่ ${L.S.turn}</small></button>` : ''}<button class="btn ${L ? 'ghost' : ''}" data-h="new">เกมใหม่</button><button class="btn ghost" data-h="friends">เล่นกับเพื่อน</button><button class="btn ghost" data-h="watch">ดูตัวอย่างการเล่น</button><button class="btn ghost" data-h="help">วิธีเล่น</button></nav>`;
}
$('#home').addEventListener('click', e => { const b = e.target.closest('[data-h]'); if (!b) return; unlock(); sfx('tap'); if (b.dataset.h === 'load') { const d = load(); begin(d.S, d.me, d.hist); } if (b.dataset.h === 'new') setup(); if (b.dataset.h === 'friends') friends(); if (b.dataset.h === 'help') help(); if (b.dataset.h === 'watch') watch(); });
const RES_PIC = { fruit: b => icon('env', 'fruit_' + b), animal: b => icon('env', 'animal_' + b), crop: () => icon('env', 'crop'), metal: () => icon('env', 'metal'), forest: b => icon('env', 'forest_' + b), mountain: b => icon('env', 'mountain_' + b) }, RES_NAME = { ...RES, crop: 'พืชไร่', metal: 'แร่', forest: 'ป่า', mountain: 'ภูเขา' };
/** what a tribe starts with, read from the rules so it never goes out of date */
function kit(id) {
  const t = TRIBES[id], u = t.start || t.unit || 'warrior', d = unitDef(u, id), more = Object.entries(t.rate).filter(([, v]) => v >= 1.15), less = Object.entries(t.rate).filter(([, v]) => v <= .85), chip = (img, a, b) => `<li><span>${img}</span><p><small>${a}</small><b>${b}</b></p></li>`;
  return `<div class="kit"><h4>เริ่มต้นด้วย</h4><ul>${chip(svg('star'), 'ดาว', (t.stars ?? 5) + ' ดวง')}${chip(`<img src="${icon('unit', id, u)}" alt="">`, 'ทหารตัวแรก', d.name)}${t.tech ? chip(svg('tech'), 'วิชาที่รู้แล้ว', TECHS[t.tech].name) : id === 'takhon' ? chip(svg('soul'), 'วิญญาณ', '1 ดวง') : chip(svg('tech'), 'วิชาที่รู้แล้ว', 'ยังไม่มี')}${id === 'rachan' ? chip(`<img src="${icon('one', id, 'wall')}" alt="">`, 'เมืองหลวง', 'มีกำแพงค่าย') : ''}${id === 'phran' ? chip(`<img src="${icon('unit', id, 'kcat')}" alt="">`, 'อสูรป่าใกล้เมือง', '2 ตัว สุ่มชนิด') : ''}${chip(`<img src="${RES_PIC.fruit(id)}" alt="">`, 'รอบเมืองหลวง', 'ผลไม้ 3 สัตว์ 3 ขึ้นไป')}</ul>
  <p class="k">${t.tech ? `วิชา${TECHS[t.tech].name}: ${TECHS[t.tech].does}<br>` : ''}${more.length ? `ในแผ่นดินมี<b>${more.map(([k]) => RES_NAME[k]).join(' ')}</b>เยอะ` : 'ของในแผ่นดินเท่าๆ กัน'}${less.length ? ` แต่มี${less.map(([k]) => RES_NAME[k]).join(' ')}น้อย` : ''}</p><p class="k">แนวเล่น: <b>${t.plays}</b> · ความยาก <b class="lv">${'●'.repeat(t.hard)}<i>${'●'.repeat(3 - t.hard)}</i></b> ${['', 'เล่นง่าย', 'ปานกลาง', 'ต้องวางแผน'][t.hard]}</p></div>`;
}
function setup() {
  const t = TRIBES[cfg.tribe], seg = (k, o, no = () => false) => `<div class="seg">${o.map(([v, n]) => `<button data-c="${k}:${v}" class="${String(cfg[k]) === String(v) ? 'on' : ''}" ${no(v) ? 'disabled' : ''}>${n}</button>`).join('')}</div>`;
  sheet(`<h2>เลือกเผ่าของคุณ</h2><div class="pick">${TRIBE_IDS.map(id => `<button data-c="tribe:${id}" class="${id === cfg.tribe ? 'on' : ''} ${TRIBES[id].special ? 'sp' : ''}" style="--c:${TRIBES[id].color}"><span><img src="${icon('head', id)}" alt=""></span><b>${TRIBES[id].name}</b></button>`).join('')}</div>
  <div class="about" style="--c:${t.color}"><div class="cast">${(cfg.tribe === 'jamlaeng' ? ['knight', 'bknight', 'bgiant'] : cfg.tribe === 'yantra' ? ['swordsman', 'giant2', 'giant'] : cfg.tribe === 'phran' ? ['warrior', 'eclipse', 'giant'] : ['warrior', 'knight', 'giant']).map(u => `<img src="${icon('unit', cfg.tribe, u)}" alt="">`).join('')}</div><div><h3>${t.title}${t.special ? ' <em>เผ่าพิเศษ</em>' : ''}</h3><p>${t.desc}</p>${kit(cfg.tribe)}${t.skills ? '<h4>สกิลประจำเผ่า</h4>' : ''}${t.skills ? `<dl>${t.skills.map(([a, b]) => `<dt>${a}</dt><dd>${b}</dd>`).join('')}</dl>` : ''}</div></div>
  <div class="opts"><label>คู่แข่ง</label>${seg('n', [[1, '1'], [2, '2'], [3, '3'], [4, '4']])}<label>ขนาดแมพ</label>${seg('size', [['auto', 'พอดีคน'], ...SIZES.map((v, i) => [v, SIZE_NAMES[i]])], v => v !== 'auto' && v < roomy(cfg.n + 1))}<label>ความยาก</label>${seg('diff', Object.entries(DIFF).map(([k, v]) => [k, v.name]))}<label>โหมด</label>${seg('mode', [['conquest', 'ครองแผ่นดิน'], ['score', 'ทำแต้ม 30 ตา']])}</div><button class="btn wide" data-c="go:1">เริ่มเกม</button>`, 'setup');
}
$('#sheet').addEventListener('click', e => {
  const b = e.target.closest('[data-c]'); if (!b || b.disabled) return; unlock(); sfx('tap'); const [k, v] = b.dataset.c.split(':');
  if (k !== 'go') { cfg[k] = k === 'n' ? +v : v; if (cfg.size !== 'auto' && cfg.size < roomy(cfg.n + 1)) cfg.size = 'auto'; localStorage.setItem('dl-cfg', JSON.stringify(cfg)); if (k === 'tribe') { setTheme(v); say(v + '/giant', { gap: 1.2 }); } const y = $('#sheet .card').scrollTop; setup(); $('#sheet .card').scrollTop = y; return; }
  const foes = TRIBE_IDS.filter(t => t !== cfg.tribe).sort(() => Math.random() - .5).slice(0, cfg.n); close();
  begin(newGame({ size: SIZES.includes(+cfg.size) ? Math.max(+cfg.size, roomy(cfg.n + 1)) : MAP_SIZE[cfg.n], tribes: [cfg.tribe, ...foes], human: 0, mode: cfg.mode, diff: cfg.diff, seed: Math.random() * 1e9 | 0 }), 0, []); if (!localStorage.getItem('dl-seen')) { localStorage.setItem('dl-seen', 1); help(); }
});
// ------------------------------------------------------------ playing with friends
const esc = s => plain(s, 60), web = location.protocol.startsWith('http'), link = c => location.origin + location.pathname + '#' + c, keep = (k, v) => { try { v ? localStorage.setItem(k, JSON.stringify(v)) : localStorage.removeItem(k); } catch {} }, kept = k => { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } };
const myName = () => localStorage.getItem('dl-name') || '', myKey = () => { let k = sessionStorage.getItem('dl-key'); if (!k) sessionStorage.setItem('dl-key', k = Array.from(crypto.getRandomValues(new Uint8Array(12)), v => v.toString(36)).join('')); return k; };
function friends(code = '') {
  const old = kept('dl-room'), was = kept('dl-join');
  sheet(`<h2>เล่นกับเพื่อน</h2><p class="foot">คนหนึ่งสร้างห้อง แล้วส่งลิงก์หรือรหัสให้เพื่อน เล่นได้สูงสุด ${MAX} คน</p><div class="join"><label for="f-name">ชื่อของคุณ</label><input id="f-name" maxlength="16" autocomplete="nickname" placeholder="ให้เพื่อนรู้ว่าเป็นใคร" value="${esc(myName())}"></div>
  ${old?.truth && !code ? `<button class="btn wide" data-go="reopen">เปิดห้อง ${esc(old.code)} เล่นต่อ</button>` : ''}${code ? '' : '<button class="btn wide" data-go="host">สร้างห้องใหม่</button>'}
  <div class="join"><label for="f-code">${code ? 'รหัสห้อง' : 'หรือเข้าห้องเพื่อน'}</label><div><input id="f-code" class="code" maxlength="5" autocapitalize="characters" autocomplete="off" spellcheck="false" placeholder="รหัส 5 ตัว" value="${esc(code || was?.code || '')}"><button class="btn" data-go="join">เข้าห้อง</button></div></div><p class="foot err" id="f-err" role="alert"></p>`, 'small');
}
const typed = () => { const n = plain($('#f-name')?.value, 16).trim(); if (n) localStorage.setItem('dl-name', n); return n || myName(); }, fail = m => { leaveRoom(); if (S?.v && !S.demo) { S = null; run++; title(); } const c = location.hash.slice(1); friends(cleanCode(c)); $('#f-err').textContent = m; };
function waiting(t) { sheet(`<div class="end"><img src="${icon('head', cfg.tribe)}" alt=""><h2>${t}</h2><p>รอสักครู่</p><button class="btn ghost" data-go="leave">ยกเลิก</button></div>`, 'small', true); }
const events = () => ({ lobby: (L, i) => { if (!net) lobby(L, i); }, sync: (G, i) => startNet(G, i), fail, say: toast, keep: v => keep('dl-room', v), key: k => { sessionStorage.setItem('dl-key', k); keep('dl-join', { code: room.code, key: k }); },
  link: on => { if (net) { on ? toast('ต่อกับห้องได้แล้ว') : lineDown(); } }, wait: w => showWait(w) });
function openRoom(saved) {
  leaveRoom(); const code = saved?.code || newCode(), on = events(); waiting('กำลังเปิดห้อง'); let h; const l = hostLink(code, { ready: () => { if (room !== h) return; if (h.up) return; h.up = true; if (web) history.replaceState(null, '', '#' + code); saved?.truth ? h.resume() : h.tell(); }, open: id => h.open(id), got: (id, m) => h.got(id, m), gone: id => h.gone(id), fail });
  room = h = new Host(on, l, { code, name: typed() || 'เจ้าของห้อง', key: myKey(), tribe: cfg.tribe, saved });
}
function joinRoom(code) {
  leaveRoom(); const was = kept('dl-join'), on = events(); if (was?.code === code) sessionStorage.setItem('dl-key', was.key); waiting('กำลังเข้าห้อง ' + code); let g; const l = guestLink(code, { open: () => g.open(), got: m => { if (room === g) g.got(m); }, gone: () => g.gone(), fail });
  room = g = new Guest(on, l, { code, name: typed(), key: myKey(), tribe: cfg.tribe }); if (web) history.replaceState(null, '', '#' + code);
}
function leaveRoom() { if (!room) return; if (room.host) keep('dl-room', null); const r = room; room = net = null; showWait(-1); r.leave(); if (web) history.replaceState(null, '', location.pathname); }
function lobby(L, mine) {
  const seg = (k, o, no = () => false) => `<div class="seg">${o.map(([v, n]) => `<button data-r="${k}:${v}" class="${String(L.cfg[k]) === String(v) ? 'on' : ''}" ${room.host && !no(v) ? '' : 'disabled'}>${n}</button>`).join('')}</div>`, seats = L.seats, taken = id => seats.some((s, i) => i !== mine && s.tribe === id), bots = Math.min(L.cfg.bots, MAX - seats.length), ready = seats.length > 1, scroll = $('#sheet .card')?.scrollTop || 0;
  sheet(`<h2>ห้องเล่นกับเพื่อน</h2><div class="invite"><div><small>รหัสห้อง</small><b>${esc(L.code)}</b></div><button class="btn" data-go="copy">${web ? 'คัดลอกลิงก์ชวนเพื่อน' : 'คัดลอกรหัส'}</button></div>
  <div class="seats">${seats.map((s, i) => `<div style="--c:${TRIBES[s.tribe].color}"><img src="${icon('head', s.tribe)}" alt=""><div><b>${esc(s.name)}${i === mine ? ' (คุณ)' : ''}</b><small>${TRIBES[s.tribe].title}${s.host ? ' · เจ้าของห้อง' : ''}</small></div></div>`).join('')}${Array.from({ length: bots }, () => `<div class="bot"><i></i><div><b>บอท</b><small>สุ่มเผ่าตอนเริ่ม</small></div></div>`).join('')}${ready ? '' : '<div class="bot"><i></i><div><b>รอเพื่อน</b><small>ส่งลิงก์หรือรหัสให้เพื่อน</small></div></div>'}</div>
  <h3 class="mid">เลือกเผ่าของคุณ</h3><div class="pick">${TRIBE_IDS.map(id => `<button data-r="tribe:${id}" class="${id === seats[mine]?.tribe ? 'on' : ''} ${TRIBES[id].special ? 'sp' : ''}" style="--c:${TRIBES[id].color}" ${taken(id) ? 'disabled' : ''}><span><img src="${icon('head', id)}" alt=""></span><b>${TRIBES[id].name}</b></button>`).join('')}</div>
  ${seats[mine] ? `<div class="about lob" style="--c:${TRIBES[seats[mine].tribe].color}"><div><h3>${TRIBES[seats[mine].tribe].title}</h3>${kit(seats[mine].tribe)}</div></div>` : ''}
  <div class="opts"><label>เพิ่มบอท</label>${seg('bots', [[0, 'ไม่มี'], [1, '1'], [2, '2'], [3, '3']])}<label>ขนาดแมพ</label>${seg('size', [['auto', 'พอดีคน'], ...SIZES.map((v, i) => [v, SIZE_NAMES[i]])], v => v !== 'auto' && v < roomy(seats.length + bots))}<label>บอทเก่ง</label>${seg('diff', Object.entries(DIFF).map(([k, v]) => [k, v.name]))}<label>โหมด</label>${seg('mode', [['conquest', 'ครองแผ่นดิน'], ['score', 'ทำแต้ม 30 ตา']])}</div>
  <div class="row"><button class="btn ghost" data-go="leave">${room.host ? 'ปิดห้อง' : 'ออกจากห้อง'}</button>${room.host ? `<button class="btn" data-go="begin" ${ready ? '' : 'disabled'}>${ready ? 'เริ่มเกม' : 'รอเพื่อนเข้าห้อง'}</button>` : '<button class="btn" disabled>รอเจ้าของห้องกดเริ่ม</button>'}</div>`, 'setup lobby', true); $('#sheet .card').scrollTop = scroll;
}
$('#sheet').addEventListener('click', e => { const b = e.target.closest('[data-r]'); if (!b || b.disabled || !room) return; unlock(); sfx('tap'); const [k, v] = b.dataset.r.split(':'); if (k === 'tribe') { setTheme(v); say(v + '/giant', { gap: 1.2 }); room.pick(v); } else if (room.host) room.set(k, v); });
$('#sheet').addEventListener('keydown', e => { if (e.key === 'Enter' && e.target.id === 'f-code') handlers.join(); });
Object.assign(handlers, { host: () => { if (!typed()) return ($('#f-err').textContent = 'ใส่ชื่อของคุณก่อน'); sfx('tap'); openRoom(); }, reopen: () => { sfx('tap'); openRoom(kept('dl-room')); }, begin: () => { sfx('tap'); room.start(); },
  join: () => { const c = cleanCode($('#f-code').value); if (!typed()) return ($('#f-err').textContent = 'ใส่ชื่อของคุณก่อน'); if (c.length < 5) return ($('#f-err').textContent = 'รหัสห้องมี 5 ตัว'); sfx('tap'); joinRoom(c); },
  copy: async () => { const t = web ? link(room.code) : room.code; try { await navigator.clipboard.writeText(t); toast('คัดลอกแล้ว ส่งให้เพื่อนได้เลย'); } catch { toast(t); } }, takeover: () => room?.host && room.take(room.waits) });
function startNet(G, i) { close(); net = room; begin(G, i, []); if (!P().alive) { view.viewer = -1; view.sync(); } if (S.over) return gameOver(); showWait(room.waits ?? -1); if (S.cur !== me) follow(); else banner('เริ่มที่คุณ', 'ตาที่ ' + S.turn); }
/** someone we wait for lost the connection */
function showWait(w) { const e = $('#line'); if (room) room.waits = w; if (w < 0 || !net) { if (e.dataset.k !== 'down') e.classList.remove('on'); return; } e.dataset.k = 'wait'; e.innerHTML = `<b>${esc(nameOf(w))}หลุดออกไป</b><small>รอ 1 นาที แล้วบอทจะเล่นแทนจนกว่าจะกลับมา</small>${room.host ? '<button class="btn">ให้บอทเล่นเลย</button>' : ''}`; e.classList.add('on'); }
function lineDown() { const e = $('#line'); e.dataset.k = 'down'; e.innerHTML = '<b>การเชื่อมต่อหลุด</b><small>กำลังต่อกลับให้อัตโนมัติ</small>'; e.classList.add('on'); }
$('#line').addEventListener('click', e => { if (e.target.closest('button')) handlers.takeover(); });
let bell = 0; setInterval(() => { const mine = net && myTurn(); document.title = mine && document.hidden && (bell ^= 1) ? 'ถึงตาคุณแล้ว!' : 'แผ่นดินลอย'; }, 1000);
addEventListener('beforeunload', e => { if (net?.host && !S?.over && net.seats.some((s, i) => i && s.on)) e.preventDefault(); });

// ------------------------------------------------------------ demo: the bot plays your side through the real interface
const SAY = {
  move: u => (u.type === 'spirit' && P().tribe === 'takhon' ? 'ภูตรับใช้ลอยออกไป' : (boatOf(S, u) ? 'แล่น' : 'เดินทัพ: ') + def(S, u).name), catch: () => 'เหวี่ยงบ่วงจับอสูรป่า!', attack: (u, a) => { const e = who(a.d), r = preview(S, u, e); return def(S, u).name + 'โจมตี' + def(S, e).name + (r.kill ? ' ล้มได้แน่!' : ' ทำดาเมจ ' + r.dmg); },
  capture: u => (cityAt(S, u.x, u.y) ? 'กดไอคอนยึดเมืองศัตรู!' : 'กดไอคอนตั้งเมืองใหม่'), ruin: () => 'สำรวจซากโบราณ ลุ้นรางวัล', heal: () => 'พักฟื้นเลือด', promote: () => 'เลื่อนขั้นเป็นทหารผ่านศึก', summon: () => 'ใช้ 3 วิญญาณ เรียกภูตรับใช้', haunt: () => 'หลอกหลอน! ศัตรูจะขยับไม่ได้ในตาถัดไป', disband: () => 'ปลดประจำการ', ship: (u, a) => 'ต่อ' + SHIPS[a.id].name + '!', split: () => 'กระสือถอดหัว แยกเป็น 2 ร่าง!', join: () => 'หัวกลับมาต่อกับร่าง', power: u => def(S, u).name + 'ใช้สกิล' + POWERS[powerId(u.type, P().tribe)].name + '!', shift: u => 'แปลงร่างเป็น' + unitDef(TWIN[u.type], P().tribe).name + '!',
};
// tour: a whole game that uses every command once; new ones at normal pace, repeats fast
async function watch({ tribe, foes, seed, skip = 0, turns = 99, tour = false, navy = false, dead = false, dub = false } = {}) {
  tour ||= navy || dead; const story = navy || dead;
  const pool = [...TRIBE_IDS].sort(() => Math.random() - .5); tribe ||= pool[0]; foes ||= pool.filter(x => x !== tribe).slice(0, 2);
  const G = newGame({ size: MAP_SIZE[foes.length], tribes: [tribe, ...foes], human: 0, diff: 'normal', seed: seed ?? Math.random() * 1e9 | 0 }); G.demo = true;
  { let c = {}; while (!G.over && (G.turn <= skip || G.cur)) { const k = G.cur; if (!skip) break; apply(G, aiStep(G, c)); if (G.cur !== k) c = {}; } }
  if (tour) { const keep = { ...cfg }; Object.assign(cfg, { tribe, n: foes.length, diff: 'normal', mode: 'conquest' }); const r0 = run; setup(); await sleep(3000); Object.assign(cfg, keep); if (r0 !== run || !$('.setup.on')) return; close(); }
  begin(G, 0, []); const my = run, bar = $('#demo'); bar.innerHTML = '<p></p><button class="btn">หยุดดู</button>'; bar.classList.add('on'); bar.querySelector('button').onclick = () => { sfx('tap'); view.chatty = false; close(); title(); };
  view.chatty = dub; const nar = (k, hold = 1.3) => dub && speakUp('n/' + k, { hold }), tellNew = key => { if (dub && key) nar(key, 2.4); };      // dub: every shot gets a voice, the storyteller fills in where nobody is on screen
  const live = () => run === my && !S?.over, say = s => { const p = bar.querySelector('p'); if (p.textContent !== s) { p.textContent = s; p.classList.remove('in'); void p.offsetWidth; p.classList.add('in'); } }, wait = ms => sleep(ms / view.speed), end = S.turn + turns;
  say(TRIBES[tribe].title + ' พร้อมออกศึก'); nar('start'); await wait(1500); let ctx = {}, lastU = 0;
  // the fleet demo keeps everything at sea at normal pace, enemy ships in sight included
  const lens = () => (story ? (view.speed <= 1 ? 4.7 : view.speed < 3 ? 5.4 : 7) : undefined), look = (a, v) => { const u = v < 3 && S.units.find(q => q.id === (a.d || a.u)); if (u && explored(S, me, u.x, u.y)) view.focus(u.x, u.y, 5); return v; };
  const inView = a => { const u = S.units.find(q => q.id === (a.d || a.u)); return !!u && explored(S, me, u.x, u.y); }; pace = navy ? a => (live() ? look(a, atSea(S, a) && inView(a) ? 1 : 5) : view.speed) : dead ? a => { if (!live()) return view.speed; const [v, neu, key] = a.k === 'end' || a.k === 'attack' ? scene(a) : [5]; if (neu) { tellNew(key); tally(); bar.classList.add('neu'); say('ภารกิจ: ' + neu); } return look(a, a.k === 'attack' && inView(a) ? Math.min(v, 2.2) : v); } : null;
  // the undead demo slows down for ghosts at work: the first few times at normal pace
  const often = {}, scene = a => { const ks = deadKeys(S, a, me), neu = ks.filter(k => !done.has(k)); let v = 5; for (const k of ks) { done.add(k); if (k !== 'sick' && !k.startsWith('t:')) v = Math.min(v, (often[k] = (often[k] || 0) + 1) <= 3 ? 1 : 2.2); } return [neu.length ? 1 : v, neu.length ? all[neu.at(-1)] : '', neu.at(-1)]; };
  const all = navy ? navyGoals() : dead ? deadGoals() : goalsOf(tribe), done = new Set(), cnt = document.createElement('b'), tally = () => (cnt.textContent = `${story ? 'ภารกิจ' : 'ใช้แล้ว'} ${done.size}/${Object.keys(all).length}${story ? '' : ' คำสั่ง'}`); cnt.className = 'cnt'; if (tour) { bar.append(cnt); tally(); }
  const next = () => { if (!tour) return [aiStep(S, ctx)];
    if (dead) { const a = deadStep(S, ctx, done), [v, neu, key] = scene(a); view.speed = a.k === 'capture' ? 1 : v; return [a, neu, key]; }
    if (navy) { const a = navyStep(S, ctx, done), ks = navyKeys(S, a), neu = ks.filter(k => !done.has(k)); ks.forEach(k => done.add(k)); view.speed = neu.length || atSea(S, a) || a.k === 'capture' ? 1 : a.k === 'tech' && ['fishing', 'rafting', 'ramming', 'navigation'].includes(a.id) ? 1.5 : 5; return [a, neu.length ? all[neu.at(-1)] : '']; } const a = tourStep(S, ctx, done), k = keyOf(S, a), fresh = k !== 'end' && !done.has(k), last = a.k === 'capture' && k === 'take' && S.cities.filter(c => c.p !== me).length === 1; if (all[k]) done.add(k); view.speed = fresh ? (a.k === 'tech' && done.size > 24 ? 1.7 : 1) : last ? 1 : 4; return [a, fresh && all[k]]; };
  const peek = async (f, s, ms) => { view.speed = 1; say(s); f(); await wait(ms); if (live()) close(); }, shown = new Set();
  while (live() && S.turn < end) {
    if (busy || S.cur !== me) { await wait(60); continue; }
    if (tour && !P().pending.length) for (const [t, f, s] of [[2, help, 'หน้าวิธีเล่น'], [5, stats, 'หน้าอันดับ'], [8, menu, 'หน้าเมนู']]) if (story) break; else if (S.turn >= t && !shown.has(t)) { shown.add(t); await peek(f, s, 2300); if (!live()) return; }
    const [a, neu, key] = next(); if (neu) tellNew(key); tally(); bar.classList.toggle('neu', !!neu);
    if (P().pending.length) { const q = P().pending[0]; reward(); nar('gift'); say(cityOf(S, q.city).name + 'ขึ้นเลเวล เลือกของขวัญ'); await wait(1300); if (!live()) return; const b = $(`[data-go="reward:${a.id}"]`); b?.classList.add('picked'); await wait(650); if (!live()) return; close(); await act(a); continue; }
    const u = a.u && S.units.find(q => q.id === a.u);
    if (a.k === 'end') { ctx = {}; sel = null; paint(); nar('end'); say('จบตา ถึงคิวเผ่าอื่น'); await wait(450); if (live()) await endTurn(); lastU = 0; continue; }
    if (u) { if (lastU !== u.id || sel?.u !== u.id) { view.focus(u.x, u.y, lens()); sel = { x: u.x, y: u.y, u: u.id }; view.nudge(u.id); paint(); lastU = u.id; await wait(480); if (!live()) return; } if (!neu) nar(a.k === 'capture' ? 'found' : a.k); if (dub && neu) await wait(900); if (!live()) return; say(story && neu ? 'ภารกิจ: ' + neu : (neu && ['move', 'raft', 'sail', 'land'].includes(keyOf(S, a)) ? neu + ': ' : '') + SAY[a.k](u, a)); await wait(a.k === 'attack' ? 620 : a.k === 'capture' ? 700 : neu ? 800 : 260); }
    else if (a.k === 'tech') { nar('tech:' + a.id, 2); say('วิจัย “' + TECHS[a.id].name + '”: ' + TECHS[a.id].does); sel = null; paint(); tech(); await wait(1100); if (!live()) return; techInfo(a.id); await wait(1200); if (!live()) return; await buy(a.id); await wait(1000); if (!live()) return; close(); continue; }
    else if (a.k === 'train') { const c = cityOf(S, a.city); view.focus(c.x, c.y, lens()); sel = { x: c.x, y: c.y }; paint(); if (!neu) nar('train'); say((dead && neu ? 'ภารกิจ: ปลุก' : 'ฝึก') + unitDef(a.type, P().tribe).name + 'ที่' + c.name); await wait(750); }
    else if (a.k === 'tile') { view.focus(a.x, a.y, lens()); sel = { x: a.x, y: a.y }; paint(); const q = tileActions(S, me, a.x, a.y).find(z => z.id === a.id); nar('build'); say(q.name + (q.pop ? ' ได้ประชากร +' + q.pop : '')); await wait(700); }
    if (!live()) return; const hot = a.k === 'train' ? 't:' + a.type : a.k === 'tile' ? 'g:' + a.id : a.k === 'ship' ? 'b:' + a.id : u && 'u:' + a.k; if (hot) $(`#panel [data-do="${hot}"]`)?.classList.add('picked'); if (hot) await wait(160); if (!live()) return; await act(a); await wait(120);
  }
  if (run === my && S?.over) nar('win', 2.4);
}

function begin(state, who, h) {
  $('#demo').classList.remove('on'); pace = null; view.chatty = false;
  run++; S = state; me = who; setTheme(S.players[me].tribe); hist = h || []; sel = null; aim = null; busy = false; document.body.className = 'playing'; view.drift = false; view.open(S, me); const c = S.cities.find(q => q.p === me); view.center.set(c.x * T_, 0, c.y * T_); view.zoom = 12; view.place(); view.focus(c.x, c.y, 7.2); save(); paint(); if (P().pending.length) reward();
}
const T_ = 2.2;

$('#b-end').onclick = () => { unlock(); endTurn(); }; $('#b-tech').onclick = () => { unlock(); if (S) tech(); }; $('#b-stat').onclick = () => { unlock(); sfx('tap'); stats(); }; $('#b-menu').onclick = () => { unlock(); sfx('tap'); menu(); };
addEventListener('keydown', e => {
  if (e.key === 'Escape') { if (closeTech()) return; if ($('#sheet.on') && !$('#sheet').dataset.lock) return close(); sel = null; aim = null; return paint(); }
  if ($('#sheet.on') || !S || e.target.closest('button') && e.key === 'Enter') return;
  if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); endTurn(); } if (e.key === 't') tech();
  if (e.key === 'Tab') { e.preventDefault(); const r = unitsOf(S, me).filter(u => u.mv || u.at); if (r.length && myTurn()) { const i = r.findIndex(u => u.id === sel?.u), u = r[(i + 1) % r.length]; sel = { x: u.x, y: u.y, u: u.id }; view.focus(u.x, u.y); paint(); } }
  const k = { ArrowLeft: [60, 0], ArrowRight: [-60, 0], ArrowUp: [0, 60], ArrowDown: [0, -60] }[e.key]; if (k) view.pan(...k);
});
if (localStorage.getItem('dl-fast') === '1') view.speed = 2.4;
title(); { const c = cleanCode(location.hash.slice(1)); if (c.length === 5) { const old = kept('dl-room'); old?.truth && old.code === c ? friends() : friends(c); } } addEventListener('hashchange', () => { const c = cleanCode(location.hash.slice(1)); if (c.length === 5 && !room) friends(c); });
window.__audio = audio; window.__game = { get room() { return room; }, aiStep, watch, get S() { return S; }, act, endTurn, view, select(s) { sel = s; paint(); }, get busy() { return busy; } };   // handle for automated play tests
