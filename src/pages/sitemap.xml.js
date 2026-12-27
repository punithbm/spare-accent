import lessons from '../data/lessons.json';
export const GET = ({ site }) => new Response(
  `<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">${['/', '/lessons', '/speaking', '/conversations', '/casual', '/kannada', ...lessons.map((l) => `/day/${l.n}`)]
    .map((p) => `<url><loc>${new URL(p, site)}</loc></url>`).join('')}</urlset>\n`, { headers: { 'Content-Type': 'application/xml' } });
