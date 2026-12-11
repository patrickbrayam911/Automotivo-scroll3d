// Headless QA for the Go Imports scroll-world, over raw CDP.
// usage: node qa.mjs <mode: desktop|mobile|reduced> <outdir>
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync, existsSync } from 'node:fs';

const MODE = process.argv[2] || 'desktop';
const OUT = process.argv[3] || '.';
mkdirSync(OUT, { recursive: true });
const URL_ = process.argv[4] || 'http://127.0.0.1:8765/';
const PORT = 9300 + Math.floor(Math.random() * 500);
const sleep = ms => new Promise(r => setTimeout(r, ms));

// Chrome: $CHROME, or the first standard install found (Linux, macOS, Windows).
const CHROME = process.env.CHROME || [
  '/usr/bin/google-chrome', '/usr/bin/chromium',
  '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',
].find(p => existsSync(p));
if (!CHROME) { console.error('Chrome não encontrado: defina a variável CHROME.'); process.exit(1); }
const chrome = spawn(CHROME, [
  '--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${OUT}/profile`,
  '--no-first-run', '--no-default-browser-check', '--autoplay-policy=no-user-gesture-required',
  '--hide-scrollbars', 'about:blank'], { stdio: 'ignore' });

let ws, id = 0; const pending = new Map(); const listeners = [];
async function connect() {
  for (let i = 0; i < 50; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json();
      const page = list.find(t => t.type === 'page');
      if (page) { ws = new WebSocket(page.webSocketDebuggerUrl); break; }
    } catch {}
    await sleep(200);
  }
  await new Promise(r => ws.addEventListener('open', r, { once: true }));
  ws.addEventListener('message', e => {
    const m = JSON.parse(e.data);
    if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.rej(new Error(JSON.stringify(m.error))) : p.res(m.result); }
    else if (m.method) listeners.forEach(f => f(m));
  });
}
const send = (method, params = {}) => new Promise((res, rej) => { const i = ++id; pending.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params })); });
const ev = async expr => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails)); return r.result.value; };
const shot = async name => { const r = await send('Page.captureScreenshot', { format: 'png' }); writeFileSync(`${OUT}/${name}.png`, Buffer.from(r.data, 'base64')); };

const report = { mode: MODE, console: [], exceptions: [], failed: [], requests: [] };
await connect();
listeners.push(m => {
  if (m.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(m.params.type))
    report.console.push(m.params.type + ': ' + m.params.args.map(a => a.value ?? a.description).join(' '));
  if (m.method === 'Runtime.exceptionThrown') report.exceptions.push(m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text);
  if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error') report.console.push('log: ' + m.params.entry.text + ' ' + (m.params.entry.url || ''));
  if (m.method === 'Network.requestWillBeSent') report.requests.push(m.params.request.url.replace(URL_, ''));
  if (m.method === 'Network.loadingFailed' && !m.params.canceled) report.failed.push(m.params.errorText);
  if (m.method === 'Network.responseReceived' && m.params.response.status >= 400) report.failed.push(m.params.response.status + ' ' + m.params.response.url);
});
await Promise.all(['Page.enable', 'Runtime.enable', 'Network.enable', 'Log.enable'].map(m => send(m)));
await send('Network.setCacheDisabled', { cacheDisabled: true });

const W = MODE === 'desktop' ? 1440 : 390, H = MODE === 'desktop' ? 900 : 844;
await send('Emulation.setDeviceMetricsOverride', { width: W, height: H, deviceScaleFactor: MODE === 'desktop' ? 1 : 2, mobile: MODE !== 'desktop' });
if (MODE !== 'desktop') {
  await send('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 });
  await send('Emulation.setEmulatedMedia', { features: [{ name: 'pointer', value: 'coarse' }, { name: 'hover', value: 'none' }] });
}
if (MODE === 'reduced') await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }, { name: 'pointer', value: 'coarse' }, { name: 'hover', value: 'none' }] });
if (MODE === 'mobile') await send('Emulation.setCPUThrottlingRate', { rate: 4 });

await send('Page.navigate', { url: URL_ });
await sleep(4000);

// segment widths (vh): dive, conn, dive, ...
const WIDTHS = [1.6, .9, 1.3, .9, 1.3, .9, 1.3, .9, 1.3, .9, 1.6];
const NAMES = ['showroom', 'c1', 'testdrive', 'c2', 'oficina', 'c3', 'consultoria', 'c4', 'entrega', 'c5', 'finale'];
const bounds = []; { let o = 0; for (const w of WIDTHS) { o += w; bounds.push(o); } }

async function settle() {
  // wait until every clip present has metadata and is not seeking, then let the lerp converge
  for (let i = 0; i < 60; i++) {
    const ok = await ev(`[...document.querySelectorAll('video')].every(v => v.readyState >= 2 && !v.seeking)`);
    if (ok) break; await sleep(250);
  }
  await sleep(MODE === 'mobile' ? 2500 : 1500);
  for (let i = 0; i < 20; i++) { if (await ev(`[...document.querySelectorAll('video')].every(v => !v.seeking)`)) break; await sleep(200); }
}
const scrollTo = async y => { await ev(`window.scrollTo(0, ${y}); true`); await settle(); };
const vh = await ev('innerHeight');

report.trackHeight = await ev(`document.querySelector('.sw-track').offsetHeight`);
await shot('00_top');

if (MODE !== 'reduced') {
  // seams: just before and just after each boundary (except the last, which is the end)
  for (let k = 0; k < bounds.length - 1; k++) {
    const B = bounds[k] * vh;
    await scrollTo(Math.round(B - 0.015 * vh)); await shot(`seam${k + 1}_a_${NAMES[k]}`);
    await scrollTo(Math.round(B + 0.015 * vh)); await shot(`seam${k + 1}_b_${NAMES[k + 1]}`);
  }
  await scrollTo(report.trackHeight); await shot('99_end');
  report.videos = await ev(`[...document.querySelectorAll('video')].map(v => ({ w: v.videoWidth, h: v.videoHeight, dur: +v.duration.toFixed(2), seekableEnd: v.seekable.length ? +v.seekable.end(0).toFixed(2) : 0 }))`);
} else {
  for (const y of [0, 2, 4.2, 6.5, 8.7, 11, 12.5]) { await ev(`window.scrollTo(0, ${y * vh}); true`); await sleep(800); await shot(`rm_${y}`); }
  report.videos = await ev(`document.querySelectorAll('video').length`);
}
report.posters = await ev(`[...document.querySelectorAll('.sw-scene__still')].map(i => i.getAttribute('src'))`);

if (MODE === 'mobile') {
  // URL-bar collapse: height-only change must not move scroll / rebuild the track
  await ev(`window.scrollTo(0, ${Math.round(5.3 * vh)}); true`); await sleep(1500);
  const before = await ev(`({ y: scrollY, h: document.querySelector('.sw-track').offsetHeight })`);
  await send('Emulation.setDeviceMetricsOverride', { width: W, height: H + 80, deviceScaleFactor: 2, mobile: true });
  await sleep(1200);
  const after = await ev(`({ y: scrollY, h: document.querySelector('.sw-track').offsetHeight })`);
  report.urlBar = { before, after };
}

report.requests = [...new Set(report.requests.filter(u => !u.startsWith('data:')))];
writeFileSync(`${OUT}/report.json`, JSON.stringify(report, null, 2));
console.log(JSON.stringify(report, null, 2));
ws.close(); chrome.kill();
process.exit(0);
