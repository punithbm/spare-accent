// Makes the share pictures (public/og.png and public/og/*.png) and the PNG icons.
import fs from 'node:fs';
import path from 'node:path';
import puppeteer from 'puppeteer-core';
const root = path.resolve(import.meta.dirname, '..');
const lessons = JSON.parse(fs.readFileSync(`${root}/src/data/lessons.json`, 'utf8'));
const font = fs.readFileSync(`${root}/node_modules/@fontsource-variable/rethink-sans/files/rethink-sans-latin-wght-normal.woff2`).toString('base64');
const icon = fs.readFileSync(`${root}/public/icon.svg`, 'utf8');
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const big = (parts) => parts.map((p) => `<span style="font-size:${p.big ? 1 : 0.45}em;letter-spacing:${p.big ? -0.03 : 0}em;margin-right:${p.gap ? (p.big ? 0.2 : 0.5) : 0.04}em">${esc(p.t)}</span>`).join('');
// file, headline, what stands under it in red
const cards = [
  ['og', 'American English, one minute a day', big(lessons[0].parts)],
  ['og/speaking', 'Did you <s style="color:#5A5470">went</s> there?', 'Say it better'],
  ['og/conversations', 'Practise a real conversation', 'Your turn'],
  ['og/casual', 'Talk first, think later', 'Casual English'],
  ['og/kannada', '<span style="line-height:1.35;letter-spacing:0">ಇಂಗ್ಲಿಷ್ ಮಾತನಾಡಲು ಶುರು ಮಾಡಿ</span>', '<span style="font-size:.7em">ಕನ್ನಡ → English</span>'],
  ...lessons.map((l) => [`og/day-${l.n}`, `Day ${l.n}: ${esc(l.name)}`, big(l.parts)]),
];
const b = await puppeteer.launch({ executablePath: process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' });
fs.mkdirSync(`${root}/public/og`, { recursive: true });
await Promise.all(Array.from({ length: 4 }, async () => {
  const p = await b.newPage(); await p.setViewport({ width: 1200, height: 630 });
  for (let c; (c = cards.shift()); ) {
    await p.setContent(`<style>@font-face{font-family:R;src:url(data:font/woff2;base64,${font});font-weight:400 800}body{margin:0;width:1200px;height:630px;box-sizing:border-box;padding:64px 72px;background:#FFC21A;color:#1B1436;font-family:R,'Kannada Sangam MN',sans-serif;font-weight:800;display:flex;flex-direction:column;justify-content:space-between}#h{font-size:112px;line-height:1;letter-spacing:-.02em}#r{color:#D42E12;line-height:1.1;font-size:130px;letter-spacing:-.03em}</style><div style="font-size:36px">Spare Accent</div><div id="h">${c[1]}</div><div id="r">${c[2]}</div>`);
    const ok = await p.evaluate(async () => {
      await document.fonts.load('800 50px R');
      const r = document.getElementById('r'), h = document.getElementById('h');
      const fits = () => document.body.scrollHeight <= 630 && document.body.scrollWidth <= 1200 && r.offsetHeight + h.offsetHeight <= 420;
      for (let s = 130; s > 60 && !fits(); s -= 6) { r.style.fontSize = `${s}px`; h.style.fontSize = `${Math.min(112, s)}px`; }
      return fits();
    });
    if (!ok) console.log('OVERFLOW', c[0]);
    await p.screenshot({ path: `${root}/public/${c[0]}.png` });
  }
}));
const p = await b.newPage();
for (const s of [180, 192, 512]) {
  await p.setViewport({ width: s, height: s });
  await p.setContent(`<style>body{margin:0;background:#1B1436}svg{display:block;width:100vw}</style>${icon}`);
  await p.screenshot({ path: `${root}/public/icon-${s}.png` });
}
await b.close();
