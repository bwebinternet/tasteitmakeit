// Klartext-Fassungen der Inhalte für KI-Assistenten und Suchmaschinen mit KI-Antworten (llms.txt-Konvention)
import { SITE, topics, recipes, recipeUrl } from './data';
import { bay, bayFaq } from './bayern';

const url = t => `${SITE.url}/de/${t.city}/${t.slug}/`;
const fmt = s => (s || '').split('-').reverse().join('.');

export function llmsIndex() {
  const cities = [...new Set(topics.map(t => t.cityName))].join(', ');
  return `# ${SITE.name}

> Gerichte, die gerade auf Restaurant-Speisekarten stehen – mit eigenem Rezept zum Nachkochen und den Restaurants, die das Gericht servieren. Derzeit: ${cities}. Speisekarten werden direkt von den Websites der Restaurants gelesen und mit Datum versehen; Rezepte entstehen mit KI-Unterstützung und sind keine Rezepte der genannten Restaurants.

Betreiber: b.web.de Internet Solutions UG (haftungsbeschränkt), München. Sprache: Deutsch.
Restaurantdaten: OpenStreetMap (ODbL); Bewertungen und Öffnungszeiten auf der Website live von Google.
Gerichte-Suche über alle erfassten Speisekarten: ${SITE.url}/de/suche/?q=GERICHT

## Themen
${topics.map(t => `- [${t.base.title}](${url(t)}): ${t.metaDescription}`).join('\n')}

## Einzelne Rezepte
${recipes.map(g => `- [${g.h1}](${SITE.url}${recipeUrl(g)}): ${g.metaDescription}`).join('\n')}

## Übersichten
- [Alle Gerichte aus München](${SITE.url}/de/muenchen/)
- [Bayerische Gerichte: Was auf Münchens Wirtshauskarten steht](${SITE.url}/de/${bay.city}/bayerische-gerichte/): Wie oft die bayerischen Klassiker auf ${bay.wirtshaeuser} Münchner Wirtshauskarten stehen
- [Über uns und wie die Inhalte entstehen](${SITE.url}/de/ueber-uns/)

## Optional
- [Volltext aller Themen mit Rezepten und Restaurants](${SITE.url}/llms-full.txt)
`;
}

export function llmsFull() {
  const parts = topics.map(t => {
    const b = t.base;
    const rest = t.dishes.map(d => `### ${d.title}\n` + d.restaurants.map(r =>
      `- ${r.name}${r.address ? `, ${r.address}` : ''}: „${r.menuName}“${r.price ? ` (${r.price} €)` : ''}, gesehen am ${fmt(r.seenAt)}${r.weekly ? ' (Wochen-/Tageskarte)' : ''}${r.website ? ` – ${r.website}` : ''}`).join('\n')).join('\n\n');
    const faq = (t.faq || []).map(([q, a]) => `**${q}**\n${a}`).join('\n\n');
    return `# ${t.title}
Quelle: ${url(t)} · Stand: ${fmt(t.checkedAt)}

${t.standfirst}

## Grundrezept: ${b.title}
${b.intro}
Menge: ${b.yield} · Vorbereitung: ${b.prep} Min. · Kochen: ${b.cook} Min. · Schwierigkeit: ${b.difficulty}

Zutaten:
${b.ingredients.map(i => `- ${i}`).join('\n')}

Zubereitung:
${b.steps.map(([h, x], i) => `${i + 1}. ${h}: ${x}`).join('\n')}

## Wo es das in ${t.cityName} gibt
${rest}

## Häufige Fragen
${faq}`;
  });
  const bayTxt = `# Bayerische Gerichte: Was auf Münchens Wirtshauskarten steht
Quelle: ${SITE.url}/de/${bay.city}/bayerische-gerichte/ · Stand: ${bay.updated.split('-').reverse().join('.')}

Ausgezählt: ${bay.wirtshaeuser} Münchner Wirtshäuser mit bayerischer, regionaler oder deutscher Küche. Noch nicht alle Wirtshäuser der Stadt; die Rangliste wird jede Nacht mit neu erfassten Karten aktualisiert.

${bay.mains.map((m, i) => `${i + 1}. ${m.name}: auf ${m.n} von ${bay.wirtshaeuser} Karten (${m.pct} %). ${m.desc}${m.examples.length ? ' Zum Beispiel: ' + m.examples.map(e => e.name).join(', ') + '.' : ''}`).join('\n')}

Beilagen: ${bay.sides.map(s => `${s.name} ${s.pct} %`).join(', ')}

## Häufige Fragen
${bayFaq().map(([q, a]) => `**${q}**\n${a}`).join('\n\n')}`;
  parts.unshift(bayTxt);
  return `# ${SITE.name} – Volltext\n\nRezepte zum Nachkochen und Restaurants, die die Gerichte servieren. Angaben zu Speisekarten ohne Gewähr; Karten ändern sich.\n\n` + parts.join('\n\n---\n\n') + '\n';
}
