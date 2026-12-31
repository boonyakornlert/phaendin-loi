// The wire between browsers: WebRTC through PeerJS and its free public broker. Only small orders pass, never personal data.
import { Peer } from 'peerjs';
const ID = c => 'phaendin-loi-' + c.toLowerCase();

/** opens a room under its code; keeps trying while the broker still remembers our previous visit */
export function hostLink(code, h) {
  let peer, dead = false, tries = 0; const conns = new Map();
  const go = () => {
    peer = new Peer(ID(code)); let up = false;
    peer.on('open', () => { up = true; tries = 0; h.ready(); });
    peer.on('connection', c => { c.on('open', () => { conns.set(c.connectionId, c); h.open(c.connectionId); }); c.on('data', m => h.got(c.connectionId, m)); c.on('close', () => { if (conns.delete(c.connectionId)) h.gone(c.connectionId); }); c.on('error', () => {}); });
    peer.on('disconnected', () => { if (!dead && !peer.destroyed) setTimeout(() => { try { peer.reconnect(); } catch {} }, 2000); });
    peer.on('error', e => { if (dead) return; if (e.type === 'unavailable-id') { if (++tries > 15) return h.fail('รหัสห้องนี้ถูกใช้อยู่ ลองสร้างห้องใหม่'); peer.destroy(); setTimeout(go, 4000); } else if (!up && ['network', 'server-error', 'socket-error', 'socket-closed', 'browser-incompatible'].includes(e.type)) { if (++tries > 4 || e.type === 'browser-incompatible') return h.fail('ต่ออินเทอร์เน็ตไม่ได้ ลองใหม่อีกครั้ง'); peer.destroy(); setTimeout(go, 2500); } });
  }; go();
  return { send(id, m) { const c = conns.get(id); if (c?.open) try { c.send(m); } catch {} }, drop(id) { const c = conns.get(id); conns.delete(id); try { c?.close(); } catch {} }, close() { dead = true; peer.destroy(); } };
}

/** joins a room and comes back by itself when the line drops */
export function guestLink(code, h) {
  let peer, conn, dead = false, once = false, tries = 0, timer;
  const retry = why => { if (dead) return; clearTimeout(timer); if (once) h.gone(); if (!once && ++tries > 3) return h.fail(why); timer = setTimeout(go, once ? 3000 : 1500); };
  const go = () => {
    if (dead) return; try { peer?.destroy(); } catch {} const p = peer = new Peer(); let ok = false; const over = why => { if (p === peer && !dead) { peer = null; try { p.destroy(); } catch {} retry(why); } }, slow = setTimeout(() => { if (!ok) over('ต่อกับห้องไม่สำเร็จ เน็ตของคุณหรือเพื่อนอาจบล็อกการต่อตรง'); }, 15000);
    p.on('open', () => { const c = conn = p.connect(ID(code), { reliable: true }); c.on('open', () => { ok = once = true; tries = 0; clearTimeout(slow); h.open(); }); c.on('data', m => { if (c === conn) h.got(m); }); c.on('close', () => { clearTimeout(slow); if (c === conn) over('ห้องปิดแล้ว'); }); c.on('error', () => {}); });
    p.on('error', e => { clearTimeout(slow); if (e.type === 'peer-unavailable') over('ไม่พบห้องนี้ ตรวจรหัสอีกครั้ง หรือเจ้าของห้องยังไม่ได้เปิดเกมอยู่'); else if (!ok) over('ต่ออินเทอร์เน็ตไม่ได้ ลองใหม่อีกครั้ง'); });
  }; go();
  return { send(m) { if (conn?.open) try { conn.send(m); } catch {} }, again() { const c = conn; conn = null; try { c?.close(); } catch {} retry(''); }, close() { dead = true; clearTimeout(timer); try { peer?.destroy(); } catch {} } };
}
