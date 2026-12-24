import { withVoice } from './voice.js';
// One shared player, so a new clip always stops the last one.
// play() resolves to true only if the clip was heard to the end.
const a = new Audio();
export function stop() { a.pause(); a.dispatchEvent(new Event('stopped')); }
export function play(src) {
  stop();
  document.querySelectorAll('video').forEach((v) => v.pause());
  a.src = withVoice(src);
  return new Promise((ok) => {
    const end = (e) => { for (const t of ['ended', 'error', 'stopped']) a.removeEventListener(t, end); ok(e?.type === 'ended'); };
    for (const e of ['ended', 'error', 'stopped']) a.addEventListener(e, end);
    a.play().catch(end);
  });
}
for (const b of document.querySelectorAll('[data-play]')) b.addEventListener('click', () => play(b.dataset.play));
document.querySelectorAll('video').forEach((v) => v.addEventListener('play', stop));
