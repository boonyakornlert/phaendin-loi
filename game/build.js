// node build.js  -> ../dist/index.html, one file that runs by double-clicking
import { build } from 'esbuild';
import fs from 'node:fs';
const r = await build({ entryPoints: ['src/main.js'], bundle: true, minify: true, write: false, outdir: 'x', format: 'iife', target: 'es2022', loader: { '.woff2': 'dataurl', '.webp': 'dataurl' }, legalComments: 'none' });
const js = r.outputFiles.find(f => f.path.endsWith('.js')).text.replaceAll('</script', '<\\/script'), css = r.outputFiles.find(f => f.path.endsWith('.css')).text;
const html = `<!DOCTYPE html>
<html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"><meta name="description" content="เกมวางแผนผลัดกันเดิน 10 เผ่าเหนือก้อนเมฆ เล่นคนเดียวหรือชวนเพื่อนด้วยลิงก์"><link rel="manifest" href="manifest.webmanifest"><link rel="icon" type="image/png" href="icon-192.png"><link rel="apple-touch-icon" href="icon-180.png"><meta name="theme-color" content="#1d2b5c"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="แผ่นดินลอย"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta property="og:title" content="แผ่นดินลอย"><meta property="og:description" content="เกมวางแผนผลัดกันเดิน ชวนเพื่อนเล่นได้ด้วยลิงก์"><meta property="og:image" content="cover.jpg"><title>แผ่นดินลอย</title><style>${css}</style></head>
<body class="home"><canvas id="c"></canvas><div id="labels"></div>
<div id="top"><img id="crest" alt=""><div id="stars"></div><div id="souls" hidden></div><div id="turn"></div><div id="score"></div></div>
<div id="who"></div><div id="banner"></div><div id="panel"></div>
<div id="dock"><button id="b-tech"><span><i class="g g-tech"></i></span><em>วิทยาการ</em><i class="n" hidden></i></button><button id="b-stat"><span><i class="g g-stat"></i></span><em>อันดับ</em></button><button id="b-menu"><span><i class="g g-menu"></i></span><em>เมนู</em></button><button id="b-end"><span><i class="g g-next"></i><strong>จบตา</strong></span></button></div>
<div id="home"></div><div id="sheet" class="sheet"></div><div id="toast" role="status"></div><div id="demo"></div><div id="line" role="status"></div>
<script>${js}</script></body></html>`;
fs.mkdirSync('../dist', { recursive: true }); fs.writeFileSync('../dist/index.html', html); fs.mkdirSync('../docs', { recursive: true }); fs.writeFileSync('../docs/index.html', html); fs.writeFileSync('../docs/.nojekyll', '');      // docs/ is what GitHub Pages serves
 console.log('dist/index.html', Math.round(html.length / 1024) + ' KB');
// the home-screen app: icons cut by tools/icon.py live in ../art/icons
const app = { name: 'แผ่นดินลอย', short_name: 'แผ่นดินลอย', description: 'เกมวางแผนผลัดกันเดิน 10 เผ่าเหนือก้อนเมฆ', lang: 'th', start_url: './', scope: './', display: 'fullscreen', display_override: ['fullscreen', 'standalone'], background_color: '#1d2b5c', theme_color: '#1d2b5c', categories: ['games'],
  icons: [['192', 'any'], ['512', 'any'], ['maskable-512', 'maskable']].map(([n, purpose]) => ({ src: `icon-${n}.png`, sizes: n.endsWith('192') ? '192x192' : '512x512', type: 'image/png', purpose })) };
for (const d of ['../dist/', '../docs/']) { fs.writeFileSync(d + 'manifest.webmanifest', JSON.stringify(app, null, 2)); if (fs.existsSync('../art/icons')) for (const i of fs.readdirSync('../art/icons')) fs.copyFileSync('../art/icons/' + i, d + i); }
