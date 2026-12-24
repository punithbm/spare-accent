// Makes public/og.png and the PNG icons.
import fs from 'node:fs';
import path from 'node:path';
import puppeteer from 'puppeteer-core';
const root = path.resolve(import.meta.dirname, '..');
const font = fs.readFileSync(`${root}/node_modules/@fontsource-variable/rethink-sans/files/rethink-sans-latin-wght-normal.woff2`).toString('base64');
const icon = fs.readFileSync(`${root}/public/icon.svg`, 'utf8');
const b = await puppeteer.launch({ executablePath: process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' });
const p = await b.newPage();
await p.setViewport({ width: 1200, height: 630 });
await p.setContent(`<style>@font-face{font-family:R;src:url(data:font/woff2;base64,${font});font-weight:400 800}body{margin:0;width:1200px;height:630px;box-sizing:border-box;padding:72px;background:#FFC21A;color:#1B1436;font-family:R;font-weight:800;display:flex;flex-direction:column;justify-content:space-between}</style><div style="font-size:36px">Minute English</div><div style="font-size:112px;line-height:1;letter-spacing:-.02em">American English, one minute a day</div><div style="color:#D42E12;line-height:1"><span style="font-size:130px;letter-spacing:-.04em">WAH</span><span style="font-size:58px">der</span></div>`);
await p.evaluate(() => document.fonts.ready);
await p.screenshot({ path: `${root}/public/og.png` });
for (const s of [180, 192, 512]) {
  await p.setViewport({ width: s, height: s });
  await p.setContent(`<style>body{margin:0;background:#1B1436}svg{display:block;width:100vw}</style>${icon}`);
  await p.screenshot({ path: `${root}/public/icon-${s}.png` });
}
await b.close();
