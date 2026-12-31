// Thai voices from VoxCPM2 (Apache-2.0), an open model that designs a voice from a description, through its free public page.
// node tools/voice.js make [minutes] [speaker,...]  asks for the lines still missing, waiting in the public queue; finished lines stay in tools/voices
// node tools/voice.js pack                          writes src/voice.gen.js from tools/voices
import fs from 'node:fs'; import { fileURLToPath } from 'node:url'; import { spawnSync } from 'node:child_process';
const at = p => fileURLToPath(new URL(p, import.meta.url)), dir = at('voices/'), raw = at('voices/raw/'), O = 'https://openbmb-voxcpm-demo.hf.space', B = O + '/gradio_api', { cast, lines } = JSON.parse(fs.readFileSync(at('voice.json'), 'utf8'));
fs.mkdirSync(raw, { recursive: true }); const [cmd, mins = '50', only] = process.argv.slice(2), end = Date.now() + mins * 60000, sleep = ms => new Promise(r => setTimeout(r, ms));
const file = (k, i) => dir + k.replace(/[/:]/g, '_').replace('!', '-hit') + '_' + i + '.wav', ff = (...a) => spawnSync('ffmpeg', ['-hide_banner', '-nostats', '-y', ...a], { encoding: 'utf8' }).stderr;
const upload = async f => { const d = new FormData(); d.append('files', new Blob([fs.readFileSync(f)]), 'ref.wav'); return { path: (await (await fetch(B + '/upload', { method: 'POST', body: d })).json())[0], meta: { _type: 'gradio.FileData' } }; };
let fn; async function generate(data) {
  fn ??= (await (await fetch(O + '/config')).json()).dependencies.find(d => d.api_name === 'generate').id;
  const sh = Math.random().toString(36).slice(2); let j;
  for (;;) { j = await (await fetch(B + '/queue/join', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ data, fn_index: fn, session_hash: sh }) })).json().catch(() => ({})); if (j.event_id) break; if (Date.now() > end) throw Error('out of time, queue full'); await sleep(10000 + Math.random() * 4000); }
  const r = await fetch(B + '/queue/data?session_hash=' + sh, { signal: AbortSignal.timeout(900000) }), dec = new TextDecoder(); let buf = '';
  for await (const c of r.body) { buf += dec.decode(c, { stream: true }); let k; while ((k = buf.indexOf('\n\n')) >= 0) { const m = JSON.parse(buf.slice(0, k).replace(/^data: /, '')); buf = buf.slice(k + 2); if (m.msg === 'process_completed') { if (!m.success || !m.output?.data?.[0]?.url) throw Error(JSON.stringify(m.output).slice(0, 160)); return Buffer.from(await (await fetch(m.output.data[0].url)).arrayBuffer()); } } }
  throw Error('connection closed');
}
/** cuts at the n-1 longest pauses; refuses when the pauses are not clearly the ones between lines */
function cut(f, L) {
  const dur = +spawnSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], { encoding: 'utf8' }).stdout, e = ff('-i', f, '-af', 'silencedetect=n=-38dB:d=0.1', '-f', 'null', '-'), S = [...e.matchAll(/silence_start: ([-\d.]+)/g)].map(x => +x[1]), E = [...e.matchAll(/silence_end: ([\d.]+)/g)].map(x => +x[1]);
  let a = 0, b = dur; const w = x => (x ? x[1] - x[0] : 0), n = L.length - 1, g = S.map((s, i) => [s, E[i] ?? dur]).filter(([s, z]) => { if (s < .06) { a = z; return false; } if (z > dur - .06) { b = s; return false; } return true; }).sort((x, y) => w(y) - w(x));
  if (g.length < n) return `pauses ${g.length}/${n}`; if (n && w(g[n - 1]) < Math.max(.22, w(g[n]) * 1.25)) return `unclear pauses ${g.map(x => w(x).toFixed(2)).slice(0, n + 2)}`;
  const c = g.slice(0, n).sort((x, y) => x[0] - y[0]), P = L.map((_, i) => [i ? c[i - 1][1] : a, i < n ? c[i][0] : b]), rate = P.map(([s, z], i) => (z - s) / L[i].replace(/[\u0e31\u0e34-\u0e3a\u0e47-\u0e4e ]/g, '').length), mid = [...rate].sort((x, y) => x - y)[rate.length >> 1];
  return mid < .04 || mid > .4 || rate.some(r => r < mid / 2.6 || r > mid * 3) ? `odd lengths ${rate.map(r => r.toFixed(2))}` : P;
}
async function speaker(who, jobs) {
  const ref = raw + who + '-ref.wav'; let size = 6;
  for (let i = 0; i < jobs.length;) {
    let ok = false;
    for (let t = 0; t < 4 && !ok; t++) {
      if (Date.now() > end) return; const J = jobs.slice(i, i + size), L = J.map(j => j[2]), f = raw + who + '-' + J[0][0].replace(/[/:!]/g, '_') + J[0][1] + '-' + t + '.wav', stop = t % 2 ? '。\n\n' : ' ...\n\n';
      try { fs.writeFileSync(f, await generate([L.map(x => x.replace(/ /g, '')).join(stop), cast[who], fs.existsSync(ref) ? await upload(ref) : null, false, '', 2, false, false])); } catch (e) { if (!/busy/.test(e.message)) console.log(who, 'error', e.message.slice(0, 160)); else t--; await sleep(12000); continue; }
      const P = cut(f, L); if (typeof P === 'string') { console.log(who, L.length, 'lines, try', t, P); if (t) size = Math.max(1, size >> 1); continue; }
      P.forEach(([s, z], k) => ff('-ss', Math.max(0, s - .05) + '', '-to', z + .12 + '', '-i', f, '-ac', '1', file(J[k][0], J[k][1]))); if (!fs.existsSync(ref)) fs.copyFileSync(f, ref); i += J.length; ok = true; console.log(who, L.length, 'lines ok', new Date().toTimeString().slice(0, 8));
    }
    if (!ok) { console.log(who, 'SKIPPED from', jobs[i][0]); return; }
  }
}
const rank = w => (w === 'teller' ? 0 : w.startsWith('phidip') ? 1 : w.startsWith('saharin') ? 2 : 3);
if (cmd === 'make') {
  const by = new Map(); for (const [k, [who, L]] of Object.entries(lines)) L.forEach((x, i) => { if (!fs.existsSync(file(k, i)) && (!only || only.split(',').some(o => who.startsWith(o)))) by.set(who, [...(by.get(who) || []), [k, i, x]]); });
  const Q = [...by].sort((a, b) => rank(a[0]) - rank(b[0])); console.log(Q.length, 'speakers,', Q.reduce((a, q) => a + q[1].length, 0), 'lines to go');
  await Promise.all([0, 1, 2].map(async () => { while (Q.length && Date.now() < end) await speaker(...Q.shift()); }));
  console.log('missing', Object.entries(lines).flatMap(([k, [, L]]) => L.map((_, i) => file(k, i))).filter(f => !fs.existsSync(f)).length);
} else if (cmd === 'pack') {
  let out = '// generated by tools/voice.js\nexport const RATE=8000,VOICE={', total = 0; const tmp = raw + 'p.mp3', miss = [];
  for (const [k, [, L]] of Object.entries(lines)) { if (k.startsWith('p/')) continue; /* trailer lines */ const a = []; L.forEach((_, i) => { if (!fs.existsSync(file(k, i))) return miss.push(k + i); ff('-i', file(k, i), '-af', 'loudnorm=I=-17:TP=-2,aresample=44100', '-ac', '1', '-c:a', 'libmp3lame', '-b:a', '64k', tmp); const b = fs.readFileSync(tmp); total += b.length; a.push('"' + b.toString('base64') + '"'); }); if (a.length) out += JSON.stringify(k) + ':[' + a + '],'; }
  fs.rmSync(tmp, { force: true }); fs.writeFileSync(at('../src/voice.gen.js'), out + '};\n'); console.log(Math.round(total / 1024) + ' KB, missing', miss.length, miss.slice(0, 20).join(' '));
}
