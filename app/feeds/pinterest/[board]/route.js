// RSS-Feeds für Pinterest („Automatisch aus RSS veröffentlichen“), ein Feed pro Pinterest-Board.
// Jeder Eintrag ist ein Pin: Hochformat-Bild aus public/pins/, Titel, Beschreibung, Link zur Themenseite.
import fs from 'fs';
import path from 'path';
import { topics, SITE } from '../../../../lib/data';

export const dynamic = 'force-static';

export const BOARDS = {
  hauptgerichte: t => /haupt/i.test(t.base?.category || ''),
  suppen: t => /suppe|eintopf/i.test(t.base?.category || ''),
  'beilagen-gemuese': t => /beilage|gemüse|salat/i.test(t.base?.category || ''),
};

export function generateStaticParams() {
  return Object.keys(BOARDS).map(b => ({ board: `${b}.xml` }));
}

const esc = s => String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const exists = p => fs.existsSync(path.join(process.cwd(), 'public', p));

export async function GET(_req, { params }) {
  const { board } = await params;
  const pick = BOARDS[board.replace(/\.xml$/, '')] || (() => false);
  const items = [];
  for (const t of topics.filter(pick)) {
    const page = `${SITE.url}/de/${t.city}/${t.slug}/`;
    const date = new Date(t.checkedAt || Date.now()).toUTCString();
    const entries = [[0, t.base.title, `${t.base.title}: Grundrezept zum Nachkochen und ${t.dishes.length} Varianten von ${t.cityName}s Speisekarten. ${t.standfirst || ''}`],
      ...t.dishes.map((d, i) => [i + 1, d.title, `${d.title} – Rezept zum Nachkochen, gesehen auf einer Speisekarte in ${t.cityName}. Dazu: wo es das Original gibt.`])];
    for (const [i, title, desc] of entries) {
      const pin = `/pins/${t.slug}/p${i}.jpg`;
      if (!exists(pin)) continue;
      const link = `${page}?utm_source=pinterest&utm_medium=social&utm_campaign=${t.slug}`;
      items.push(`<item><title>${esc(title)}</title><link>${esc(link)}</link><guid isPermaLink="false">${esc(SITE.url + pin)}</guid>` +
        `<description>${esc(desc.trim())}</description><pubDate>${date}</pubDate>` +
        `<enclosure url="${esc(SITE.url + pin)}" type="image/jpeg" length="0"/><media:content url="${esc(SITE.url + pin)}" medium="image" type="image/jpeg"/></item>`);
    }
  }
  const xml = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:media="http://search.yahoo.com/mrss/"><channel>
<title>Taste it. Make it. – ${esc(board.replace(/\.xml$/, ''))}</title><link>${SITE.url}/de/</link>
<description>Rezepte von Münchner Speisekarten zum Nachkochen</description><language>de-de</language>
${items.join('\n')}
</channel></rss>`;
  return new Response(xml, { headers: { 'content-type': 'application/rss+xml; charset=utf-8' } });
}
