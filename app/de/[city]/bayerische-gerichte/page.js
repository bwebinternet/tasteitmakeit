import bay from '../../../../data/bayern.json';
import { topics, SITE } from '../../../../lib/data';
import { bayFaq, fmt } from '../../../../lib/bayern';

export const dynamicParams = false;
export function generateStaticParams() { return [{ city: bay.city }]; }

const topicUrl = slug => (slug && topics.some(t => t.slug === slug && t.city === bay.city)) ? `/de/${bay.city}/${slug}/` : null;
const searchUrl = q => `/de/suche/?q=${encodeURIComponent(q)}`;
const top = bay.mains.slice(0, 3).map(m => m.name);

export async function generateMetadata() {
  return {
    title: { absolute: `Bayerische Gerichte: Was auf Münchens Wirtshauskarten steht` },
    description: `${top.join(', ')}: Wie oft die Klassiker auf ${bay.wirtshaeuser} Münchner Wirtshauskarten stehen – ausgezählt, mit Restaurants und Rezepten.`,
    alternates: { canonical: `/de/${bay.city}/bayerische-gerichte/` },
  };
}

export default function Bayern() {
  const w = bay.wirtshaeuser;
  const max = bay.mains[0].n;
  const faq = bayFaq();
  const pageUrl = `${SITE.url}/de/${bay.city}/bayerische-gerichte/`;
  const ld = {
    '@context': 'https://schema.org',
    '@graph': [
      { '@type': 'ItemList', name: `Bayerische Gerichte auf Münchner Wirtshauskarten`, url: pageUrl, numberOfItems: bay.mains.length,
        itemListElement: bay.mains.map((m, i) => ({ '@type': 'ListItem', position: i + 1, name: m.name, description: `${m.desc} Auf ${m.n} von ${w} Wirtshauskarten.` })) },
      { '@type': 'FAQPage', mainEntity: faq.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })) },
      { '@type': 'BreadcrumbList', itemListElement: [
        { '@type': 'ListItem', position: 1, name: 'Start', item: `${SITE.url}/de/` },
        { '@type': 'ListItem', position: 2, name: bay.cityName, item: `${SITE.url}/de/${bay.city}/` },
        { '@type': 'ListItem', position: 3, name: 'Bayerische Gerichte', item: pageUrl },
      ] },
    ],
  };
  return (
    <main>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(ld) }} />
      <section className="hd"><div className="w">
        <div className="kick">{bay.cityName} · {w} Wirtshauskarten ausgezählt</div>
        <h1>Bayerische Gerichte: Was auf Münchens Wirtshauskarten steht</h1>
        <p className="stand">Wir haben die Speisekarten von {w} Münchner Wirtshäusern gelesen und gezählt, welche Klassiker wie oft vorkommen. Spitzenreiter: {bay.mains[0].name} auf {bay.mains[0].n} Karten.</p>
        <div className="by">Taste it. Make it. Redaktion · Stand der Karten: {fmt(bay.updated)}</div>
        <p className="note">Gut zu wissen: Das sind noch nicht alle Wirtshäuser und Restaurants in {bay.cityName}, sondern die, deren Speisekarte wir bisher online lesen konnten. Wir erfassen laufend weitere Karten und zählen jede Nacht neu – die Rangliste wird also ständig aktualisiert.</p>
      </div></section>

      <section className="sec" style={{ paddingTop: 0 }}><div className="w">
        <h2>Die Rangliste</h2>
        <p className="intro">Anteil der {w} Wirtshäuser mit bayerischer, regionaler oder deutscher Küche, auf deren Karte das Gericht steht. Ein Klick auf „Wo es das gibt“ zeigt alle Restaurants.</p>
        <ol className="bay">
          {bay.mains.map((m, i) => {
            const t = topicUrl(m.topic);
            return (
              <li key={m.name}>
                <div className="bay-h"><span className="bay-r">{i + 1}</span><h3>{m.name}</h3><span className="bay-n">{m.n} <small>von {w}</small></span></div>
                <div className="bay-bar"><span style={{ width: `${Math.max(2, Math.round(100 * m.n / max))}%` }} /></div>
                <p>{m.desc}{m.examples.length ? <> Zum Beispiel bei {m.examples.map((e, j) => <span key={e.name}>{j ? (j === m.examples.length - 1 ? ' und ' : ', ') : ''}{e.website ? <a href={e.website} rel="nofollow noopener" target="_blank">{e.name}</a> : e.name}</span>)}.</> : null}</p>
                <div className="bay-l"><a href={searchUrl(m.q)}>Wo es das gibt →</a>{t ? <a href={t}>Rezept zum Nachkochen →</a> : null}</div>
              </li>
            );
          })}
        </ol>
      </div></section>

      <section className="sec"><div className="w">
        <h2>Was dazu kommt</h2>
        <p className="intro">Die Beilagen, ohne die kaum eine Wirtshauskarte auskommt.</p>
        <ul className="bay bay-s">
          {bay.sides.map(s => {
            const t = topicUrl(s.topic);
            return (
              <li key={s.name}>
                <div className="bay-h"><h3>{t ? <a href={t}>{s.name}</a> : <a href={searchUrl(s.q)}>{s.name}</a>}</h3><span className="bay-n">{s.pct} %</span></div>
                <div className="bay-bar"><span style={{ width: `${s.pct}%` }} /></div>
              </li>
            );
          })}
        </ul>
      </div></section>

      <section className="sec faq"><div className="w">
        <h2>Häufige Fragen</h2>
        <div className="grid">{faq.map(([q, a]) => <details key={q}><summary>{q}</summary><p>{a}</p></details>)}</div>
      </div></section>

      <section className="sec"><div className="w">
        <p className="intro">Mehr aus {bay.cityName}: <a href={`/de/${bay.city}/`}>Alle Gerichte mit Rezepten</a> · <a href="/de/suche/">Gerichte-Suche über alle {bay.menus} Speisekarten</a></p>
      </div></section>
    </main>
  );
}
