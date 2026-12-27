// The phone's own share sheet where there is one, WhatsApp where there isn't.
for (const s of document.querySelectorAll('[data-share]')) s.addEventListener('click', async () => {
  const text = s.dataset.share, link = location.origin + location.pathname;
  if (navigator.share) { try { await navigator.share({ title: document.title, text, url: link }); } catch { /* closed */ } }
  else window.open(`https://wa.me/?text=${encodeURIComponent(`${text} ${link}`)}`, '_blank', 'noopener');
});
