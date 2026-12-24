// Renders the caption cards for each lesson: studio/stills/<n>/<state>.png (1080x1920).
// Usage: node scripts/stills.mjs [days...]
import fs from 'node:fs';
import path from 'node:path';
import puppeteer from 'puppeteer-core';
const root = path.resolve(import.meta.dirname, '..');
const lessons = JSON.parse(fs.readFileSync(`${root}/src/data/lessons.json`, 'utf8'));
const want = process.argv.slice(2).map(Number);
const chrome = process.env.CHROME ?? '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const fdir = `${root}/node_modules/@fontsource-variable/rethink-sans/files`;
const font = fs.readFileSync(`${fdir}/rethink-sans-latin-wght-normal.woff2`).toString('base64');
const esc = (s) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');

const themes = {
  white: { bg: '#FFFFFF', fg: '#1B1436', hot: '#D42E12', dim: '#5A5470' },
  yellow: { bg: '#FFC21A', fg: '#1B1436', hot: '#1B1436', dim: '#1B1436' },
  navy: { bg: '#1B1436', fg: '#FFFFFF', hot: '#FFC21A', dim: '#D8D3E8' },
};
const states = {
  hear: ['white', 'Hear it'], shape: ['yellow', 'Shape it'],
  word_listen: ['navy', 'Listen'], word_turn: ['navy', 'Your turn'],
  line_listen: ['navy', 'Listen'], line_turn: ['navy', 'Your turn'], end: ['yellow', ''],
};
const word = (l, size) => `<div class="dim plain">${esc(l.word)}</div><div class="parts" data-fit="${size}">${l.parts
  .map((p) => `<span style="font-size:${p.big ? 1 : 0.44}em;margin-right:${p.gap ? (p.big ? 0.2 : 0.45) : p.big ? 0.02 : 0.07}em;letter-spacing:${p.big ? -0.03 : -0.01}em">${esc(p.t)}</span>`).join('')}</div>`;

function html(l, state) {
  const [th, label] = states[state]; const t = themes[th];
  const next = lessons[l.n];
  const body = {
    hear: word(l, 290),
    shape: `${word(l, 170)}<p class="tip">${esc(l.tip)}</p>`,
    word_listen: word(l, 290), word_turn: word(l, 290),
    line_listen: `<p class="line">“${esc(l.line)}”</p>`, line_turn: `<p class="line">“${esc(l.line)}”</p>`,
    end: `<p class="line">Day ${l.n} done.</p><p class="tip">${next ? `Tomorrow: ${esc(next.name[0].toLowerCase() === 'z' || /^(V|ER)/.test(next.name) ? next.name : next.name[0].toLowerCase() + next.name.slice(1))}.` : 'That’s all thirty. Go back to day 1 and hear the difference.'}</p><div class="brand">Minute English</div>`,
  }[state];
  return `<style>
@font-face{font-family:R;src:url(data:font/woff2;base64,${font});font-weight:400 800}
*{box-sizing:border-box;margin:0}body{width:1080px;height:1920px;background:${t.bg};color:${t.fg};font-family:R;position:relative}
.top{position:absolute;left:80px;right:80px;top:250px;font-size:50px;font-weight:700}
.mid{position:absolute;left:80px;width:880px;top:360px;height:900px;display:flex;flex-direction:column;justify-content:center}
.dim{color:${t.dim}}.plain{font-size:64px;font-weight:600}
.parts{color:${t.hot};font-weight:800;line-height:1.02;letter-spacing:-.03em;display:flex;flex-wrap:wrap;align-items:baseline}
.tip{font-size:62px;line-height:1.28;font-weight:600;margin-top:56px}.line{font-size:104px;line-height:1.12;font-weight:800;letter-spacing:-.02em}
.label{position:absolute;left:80px;top:1290px;font-size:56px;font-weight:800;color:${state.endsWith('turn') ? t.hot : t.fg}}
.brand{margin-top:120px;font-size:56px;font-weight:800}
</style><div class="top">${state === 'end' ? '' : `Day ${l.n}: ${esc(l.name[0].toLowerCase() + l.name.slice(1)).replace(/^v and W/, 'V and W').replace(/^z,/, 'Z,')}`}</div><div class="mid">${body}</div><div class="label">${label}</div>
<script>
{const fits=()=>{const m=document.querySelector('.mid');return m.scrollHeight<=m.clientHeight&&m.scrollWidth<=m.clientWidth};
window.ready=document.fonts.load('800 50px R').then(()=>{const p=document.querySelector('.parts');
 if(p){let s=+p.dataset.fit;const wide=()=>[...p.children].some(c=>c.offsetWidth>880)||p.offsetHeight>s*2.2;
  do{p.style.fontSize=s+'px';s-=6}while(s>70&&(wide()||!fits()))}
 document.body.dataset.ok=fits()?'yes':'no'})}
</script>`;
}

const browser = await puppeteer.launch({ executablePath: chrome, headless: true });
const todo = lessons.filter((l) => !want.length || want.includes(l.n)).flatMap((l) => Object.keys(states).map((s) => [l, s]));
await Promise.all(Array.from({ length: 4 }, async () => {
  const page = await browser.newPage();
  await page.setViewport({ width: 1080, height: 1920 });
  for (let j; (j = todo.shift()); ) {
    const [l, s] = j;
    await page.setContent(html(l, s));
    await page.evaluate(() => window.ready);
    if ((await page.$eval('body', (b) => b.dataset.ok)) !== 'yes') console.log('OVERFLOW', l.n, s);
    fs.mkdirSync(`${root}/studio/stills/${l.n}`, { recursive: true });
    await page.screenshot({ path: `${root}/studio/stills/${l.n}/${s}.png` });
  }
}));
await browser.close();
console.log('stills done');
