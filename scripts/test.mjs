// End to end check against a running site. Usage: node scripts/test.mjs [url] [screenshot folder]
import puppeteer from 'puppeteer-core';
const base = process.argv[2] ?? 'http://localhost:4321', shots = process.argv[3];
const b = await puppeteer.launch({ executablePath: process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
  args: ['--use-fake-ui-for-media-stream', '--use-fake-device-for-media-stream', '--autoplay-policy=no-user-gesture-required', '--mute-audio'] });
let bad = 0; const ok = (n, v) => { console.log(v ? 'ok  ' : 'FAIL', n); if (!v) bad++; };
const p = await b.newPage(); const errors = [];
p.on('pageerror', (e) => errors.push(e.message)); p.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
const text = (s) => p.$eval(s, (e) => e.textContent.trim());
const until = (f, ...a) => p.waitForFunction(f, { timeout: 15000, polling: 100 }, ...a).then(() => true, () => false);
const go = (u) => p.goto(base + u, { waitUntil: 'load' });
await p.setViewport({ width: 1280, height: 900 }); await go('/');
await p.click('[data-day="6"]');
ok('picker switches card', await p.$eval('[data-card="6"]', (e) => !e.hidden) && await p.$eval('[data-card="1"]', (e) => e.hidden));
await p.click('.play'); ok('hero video plays', await until(() => document.querySelector('video').currentTime > 0.3));
await p.click('[data-card="6"] [data-play]'); ok('a clip pauses the video', await until(() => document.querySelector('video').paused));
ok('google reminder repeats daily', (await p.$eval('[data-gcal]', (a) => a.href)).includes('FREQ%3DDAILY'));
await go('/today'); await until(() => location.pathname === '/day/1'); ok('/today opens day 1', new URL(p.url()).pathname === '/day/1');
await p.click('[data-rec]'); ok('recording starts', await until(() => document.querySelector('[data-rec]').textContent === 'Stop'));
await new Promise((r) => setTimeout(r, 1200)); await p.click('[data-rec]');
ok('recording is ready', await until(() => !document.querySelector('[data-both]').disabled));
await p.evaluate(() => { window.srcs = []; const o = HTMLMediaElement.prototype.play; HTMLMediaElement.prototype.play = function () { window.srcs.push(this.src); return o.call(this); }; });
await p.click('[data-both]'); ok('plays the model, then the recording', await until(() => window.srcs.length === 2 && window.srcs[0].endsWith('line.m4a') && window.srcs[1].startsWith('blob:')));
await p.evaluate(() => { window.srcs = []; }); await p.click('[data-both]'); await until(() => window.srcs.length === 1);
await p.evaluate(() => document.querySelector('video').play()); await new Promise((r) => setTimeout(r, 1500));
ok('starting the video cancels the comparison', await p.evaluate(() => !document.querySelector('video').paused && !window.srcs.some((s) => s.startsWith('blob:'))));
await p.click('[data-done]'); ok('day is marked done', (await text('[data-done]')) === 'Day 1 is done');
await go('/lessons'); ok('list shows progress', (await text('[data-count]')) === '1 of 30 done.');
await go('/today'); await until(() => location.pathname === '/day/2'); ok('/today moves to day 2', new URL(p.url()).pathname === '/day/2');
const files = await p.evaluate(async () => { const miss = []; for (let n = 1; n <= 30; n++) for (const f of ['video.mp4', 'poster.jpg', 'captions.vtt', 'word.m4a', 'word_slow.m4a', 'line.m4a', 'line_slow.m4a']) { const r = await fetch(`/media/${n}/${f}`, { method: 'HEAD' }); if (!r.ok || /html/.test(r.headers.get('content-type'))) miss.push(`${n}/${f}`); } return miss; });
ok(`all media served ${files.slice(0, 5)}`, !files.length);
for (const w of [320, 390, 768, 1280]) { await p.setViewport({ width: w, height: 844 });
  for (const u of ['/', '/lessons', '/day/3', '/day/7', '/day/24']) { await go(u);
    const o = await p.evaluate(() => [...document.querySelectorAll('main *, footer *')].filter((e) => e.getBoundingClientRect().right > innerWidth + 1).length); if (o) ok(`no overflow ${u} at ${w}`, false);
    if (shots && (w === 390 || w === 1280) && u !== '/day/3' && u !== '/day/7') await p.screenshot({ path: `${shots}/${w}${u.replace(/\//g, '_')}.png`, fullPage: true }); } }
ok(`no page errors ${errors.slice(0, 3)}`, !errors.length);
await b.close(); process.exit(bad ? 1 : 0);
