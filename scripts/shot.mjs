// Headless screenshot + console-error driver (mobile viewport) over CDP
import fs from 'node:fs';
import path from 'node:path';
import { spawn } from 'node:child_process';

const EDGE = 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const URL_ = process.argv[2] || 'http://127.0.0.1:8777/';
const OUT = process.argv[3] || 'E:\\大肥鱼\\CETS\\_shots';
const port = 9500 + Math.floor(Math.random() * 300);
const userDataDir = path.join(process.env.TEMP || '.', 'edge-shot-' + port);
fs.mkdirSync(OUT, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));

const child = spawn(EDGE, [
  '--headless=new', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
  '--hide-scrollbars', '--disable-extensions', '--mute-audio',
  ...(process.env.SHOT_PROXY ? [`--proxy-server=${process.env.SHOT_PROXY}`] : []),
  `--remote-debugging-port=${port}`, `--user-data-dir=${userDataDir}`, 'about:blank'
], { stdio: 'ignore' });

async function version() {
  for (let i = 0; i < 120; i++) {
    try { const r = await fetch(`http://127.0.0.1:${port}/json/version`); if (r.ok) return await r.json(); } catch {}
    await sleep(150);
  }
  throw new Error('edge not up');
}
const v = await version();
const ws = new WebSocket(v.webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let idc = 0; const pending = new Map();
const logs = [];
ws.onmessage = ev => {
  const m = JSON.parse(ev.data);
  if (m.id && pending.has(m.id)) { const p = pending.get(m.id); pending.delete(m.id); m.error ? p.reject(new Error(JSON.stringify(m.error))) : p.resolve(m.result); return; }
  if (m.method === 'Runtime.consoleAPICalled' && ['error', 'warning'].includes(m.params.type))
    logs.push('console.' + m.params.type + ': ' + m.params.args.map(a => a.value ?? a.description ?? a.type).join(' '));
  if (m.method === 'Runtime.exceptionThrown')
    logs.push('EXCEPTION: ' + (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text));
  if (m.method === 'Log.entryAdded' && m.params.entry.level === 'error')
    logs.push('log: ' + m.params.entry.text + ' @' + (m.params.entry.url || ''));
};
const send = (method, params = {}, sessionId) => new Promise((resolve, reject) => {
  const id = ++idc; pending.set(id, { resolve, reject });
  ws.send(JSON.stringify({ id, method, params, sessionId }));
});

const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
await send('Runtime.enable', {}, sessionId);
await send('Log.enable', {}, sessionId);
await send('Page.enable', {}, sessionId);
await send('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 2, mobile: true }, sessionId);
await send('Page.navigate', { url: URL_ }, sessionId);
await sleep(2200);

async function shot(name) {
  const r = await send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: false }, sessionId);
  fs.writeFileSync(path.join(OUT, name + '.png'), Buffer.from(r.data, 'base64'));
}
async function evalJs(expr) {
  const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true }, sessionId);
  if (r.exceptionDetails) logs.push('EVAL ERR: ' + r.exceptionDetails.text + ' :: ' + expr.slice(0, 80));
  return r.result?.value;
}

const steps = [
  ['01-home', 'document.querySelector("[data-tab=home]").click()'],
  ['02-words', 'document.querySelector("[data-tab=words]").click()'],
  ['03-card-flip', 'document.querySelector("#fc").click()'],
  ['04-quiz', 'document.querySelector("[data-tab=quiz]").click()'],
  ['05-quiz-run', 'document.querySelector("[data-act=start-quiz]").click()'],
  ['06-quiz-answer', 'document.querySelector("[data-opt=\\"0\\"]").click()'],
  ['07-learn', 'document.querySelector("[data-tab=learn]").click()'],
  ['08-learn-acc', 'document.querySelector("[data-acc-toggle=read]").click()'],
  ['09-me', 'document.querySelector("[data-tab=me]").click()'],
  ['09b-me-bottom', 'window.scrollTo(0, document.body.scrollHeight)'],
  ['10-wordlist', 'document.querySelector("[data-tab=words]").click();document.querySelector("[data-wmode=list]").click()'],
  ['11-sheet', 'document.querySelector("[data-word]").click()'],
  ['12-plan-sheet', 'document.querySelector("[data-tab=me]").click();window.scrollTo(0,600);document.querySelector("[data-plansheet]").click()'],
];

for (const [name, js] of steps) {
  if (js) await evalJs(js);
  await sleep(450);
  await shot(name);
}

const info = await evalJs(`JSON.stringify({
  words: window.CET4_CONTENT?.words?.length,
  title: document.title,
  tab: document.querySelector('.tab.active')?.dataset.tab,
  viewChars: document.querySelector('#view')?.innerText.length
})`);
console.log(info);
console.log('--- console/log issues ---');
console.log(logs.length ? logs.slice(0, 25).join('\n') : '(none)');
ws.close(); child.kill(); process.exit(0);