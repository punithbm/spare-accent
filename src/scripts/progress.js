// Finished days live in this browser only.
const KEY = 'minute-english-done';
export const total = 30;
export function done() {
  try { const a = JSON.parse(localStorage.getItem(KEY)); return Array.isArray(a) ? a.filter((n) => n >= 1 && n <= total) : []; } catch { return []; }
}
export function set(n, on) {
  const s = new Set(done()); if (on) s.add(n); else s.delete(n);
  try { localStorage.setItem(KEY, JSON.stringify([...s])); } catch { /* private mode */ }
}
export function next() {
  const s = new Set(done());
  for (let n = 1; n <= total; n++) if (!s.has(n)) return n;
  return 1;
}
