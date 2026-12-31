// Renders sound samples and measures them: node tools/sample.js <out dir> [port] [music|voices]   (needs the game on 127.0.0.1:8123, Edge and ffmpeg)
import { spawn, spawnSync } from 'node:child_process'; import fs from 'node:fs'; import os from 'node:os'; import path from 'node:path';
const [out, port = '9371', only = ''] = process.argv.slice(2), dir = fs.mkdtempSync(path.join(os.tmpdir(), 'smp-')); fs.mkdirSync(out, { recursive: true });
const edge = spawn('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', ['--headless=new', '--remote-debugging-port=' + port, '--user-data-dir=' + path.join(dir, 'p'), '--no-first-run', '--disable-sync', 'about:blank'], { stdio: 'ignore' });
const sleep = ms => new Promise(r => setTimeout(r, ms)); let page; for (let i = 0; i < 60 && !page; i++) { await sleep(200); try { page = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find(p => p.type === 'page'); } catch {} }
const ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise(r => (ws.onopen = r)); let id = 0; const wait = new Map(); ws.onmessage = m => { const d = JSON.parse(m.data); if (d.id) { wait.get(d.id)(d); wait.delete(d.id); } };
const cdp = (method, params = {}) => new Promise(ok => { wait.set(++id, ok); ws.send(JSON.stringify({ id, method, params })); });
const ev = async s => { const r = (await cdp('Runtime.evaluate', { expression: s, awaitPromise: true, returnByValue: true })).result; if (r.exceptionDetails) throw Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
const lib = () => {
  const A = window.__audio, sr = 44100, pack = b => { const l = b.getChannelData(0), r = b.getChannelData(1), a = new Int16Array(l.length * 2); let p = 0, q = 0; for (let i = 0; i < l.length; i++) { p = Math.max(p, Math.abs(l[i])); q += l[i] * l[i]; a[i * 2] = Math.max(-1, Math.min(1, l[i])) * 32767; a[i * 2 + 1] = Math.max(-1, Math.min(1, r[i])) * 32767; } const u = new Uint8Array(a.buffer); let s = ''; for (let i = 0; i < u.length; i += 32766) s += btoa(String.fromCharCode(...u.subarray(i, i + 32766))); return { s, peak: +p.toFixed(2), rms: +Math.sqrt(q / l.length).toFixed(3) }; };
  window.__music = async (name, from, sec, mood) => { const c = new OfflineAudioContext(2, sr * (sec + 2), sr), S = A.synth(c); S.mus.gain.value = A.MIX[name]; for (let x = .05, i = from * 16; x < sec; i++) x += A.bar(S, name, i, x, mood); return pack(await c.startRendering()); };
  window.__voices = async list => { const c0 = new OfflineAudioContext(1, sr, sr), B = []; for (const [k, i] of list) B.push(await A.loadVoice(c0, k, i)); const len = B.reduce((a, b) => a + b.duration + .55, .5), c = new OfflineAudioContext(2, Math.ceil(sr * len), sr), S = A.synth(c); let t = .2; for (const b of B) { A.speak(S, b, { t }); t += b.duration + .55; } return pack(await c.startRendering()); };
};
const save = (n, r) => { const f = path.join(dir, n + '.raw'); fs.writeFileSync(f, Buffer.from(r.s, 'base64')); spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 's16le', '-ar', '44100', '-ac', '2', '-i', f, '-b:a', '160k', path.join(out, n + '.mp3')]); console.log(n.padEnd(20), 'peak', r.peak, 'rms', r.rms); };
try {
  await cdp('Page.navigate', { url: 'http://127.0.0.1:8123/' }); for (let i = 0; i < 80; i++) { await sleep(150); if (await ev('typeof __audio').catch(() => 0) === 'object') break; } await ev(`(${lib})()`);
  const T = ['kacha', 'hemman', 'saharin', 'hedprai', 'takhon', 'phidip'];
  if (only !== 'voices') { for (const t of T) save('music-' + t, await ev(`__music('${t}', 6, 26, {})`));                // from the first tune into the second
  save('music-war', await ev(`__music('phidip', 24, 22, { war: 1 })`)); save('music-sea', await ev(`__music('saharin', 16, 22, { sea: 1 })`)); save('music-round2', await ev(`__music('kacha', 38, 22, {})`)); }
  const V = JSON.parse(fs.readFileSync(new URL('voice.json', import.meta.url))).lines;
  if (only !== 'music') for (const t of T) save('voices-' + t, await ev(`__voices(${JSON.stringify(Object.entries(V).filter(([k]) => k.startsWith(t + '/')).flatMap(([k, v]) => v[1].map((_, i) => [k, i])))})`));
} finally { ws.close(); edge.kill(); await sleep(500); try { fs.rmSync(dir, { recursive: true, force: true }); } catch {} }
