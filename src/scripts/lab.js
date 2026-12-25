import { play, stop } from './clips.js';
// Record a sentence and play it after the model. Needs [data-rec], [data-both], [data-mine] and [data-note] inside root.
// line() gives the clip to compare with. reset() throws the recording away, for when the sentence changes.
const LIMIT = 10;
export function lab(root, line, got) {
  const $ = (s) => root.querySelector(s);
  const rec = $('[data-rec]'), both = $('[data-both]'), mine = $('[data-mine]'), note = $('[data-note]'), hint = note.textContent;
  let mr = null, url = null, busy = false, timer, turn = 0, asked = 0;
  // Also drops a microphone request that is still waiting for permission.
  const finish = () => { asked++; if (mr?.state === 'recording') mr.stop(); };
  rec.addEventListener('click', async () => {
    if (mr?.state === 'recording') return finish();
    if (busy) return;
    if (!navigator.mediaDevices?.getUserMedia || !window.MediaRecorder) { note.textContent = 'This browser can’t record. Open the page in Chrome or Safari.'; return; }
    busy = true; stop(); document.querySelectorAll('video').forEach((v) => v.pause());
    const now = turn, ask = ++asked; let stream;
    try { stream = await navigator.mediaDevices.getUserMedia({ audio: true }); }
    catch (e) {
      note.textContent = e.name === 'NotFoundError' ? 'No microphone was found on this device.' : 'The microphone is blocked. Allow it for this site in your browser settings, then press Record again.';
      busy = false; return;
    }
    const off = () => stream.getTracks().forEach((t) => t.stop());
    if (ask !== asked) { off(); busy = false; return; }
    try {
      const parts = [], m = mr = new MediaRecorder(stream);
      m.ondataavailable = (e) => e.data.size && parts.push(e.data);
      m.onstop = () => {
        off(); if (now !== turn) return;
        clearTimeout(timer); rec.textContent = 'Record again'; both.disabled = mine.disabled = !url;
        if (!parts.length) { note.textContent = 'Nothing was recorded. Try once more.'; return; }
        if (url) URL.revokeObjectURL(url);
        url = URL.createObjectURL(new Blob(parts, { type: m.mimeType }));
        both.disabled = mine.disabled = false; note.textContent = got;
      };
      m.start(); both.disabled = mine.disabled = true; rec.textContent = 'Stop'; note.textContent = `Recording. Say the sentence, then press Stop. It stops by itself after ${LIMIT} seconds.`;
      timer = setTimeout(finish, LIMIT * 1000);
    } catch { off(); note.textContent = 'Recording didn’t start. Try once more.'; }
    busy = false;
  });
  for (const b of document.querySelectorAll('[data-play], [data-both], [data-mine], .play')) b.addEventListener('click', finish);
  mine.addEventListener('click', () => play(url));
  both.addEventListener('click', async () => { if (await play(line())) play(url); });
  return { reset() {
    turn++; clearTimeout(timer); finish(); stop();
    if (url) URL.revokeObjectURL(url);
    url = null; both.disabled = mine.disabled = true; rec.textContent = 'Record'; note.textContent = hint;
  } };
}
