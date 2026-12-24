// The male voice is in the page; the female one swaps /media/m/ for /media/f/.
const KEY = 'minute-english-voice';
let now = 'm';
try { if (localStorage.getItem(KEY) === 'f') now = 'f'; } catch { /* private mode */ }
export const voice = () => now;
export const withVoice = (src) => src.replace(/\/media\/[mf]\//, `/media/${now}/`);
export function choose(v) { now = v === 'f' ? 'f' : 'm'; try { localStorage.setItem(KEY, now); } catch { /* private mode */ } apply(); }
export function apply() {
  for (const v of document.querySelectorAll('.phone video')) {
    const src = withVoice(v.src);
    if (src === v.src) continue;
    const track = v.querySelector('track');
    v.pause(); v.poster = withVoice(v.poster); track.src = withVoice(track.src); v.src = src; v.controls = false;
    const b = v.parentElement.querySelector('.play'); b.textContent = 'Play the minute'; b.hidden = false;
  }
}
