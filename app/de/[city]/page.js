import { notFound } from 'next/navigation';
import { topics, recipes, recipeUrl } from '../../../lib/data';

export const dynamicParams = false;

export function generateStaticParams() {
  return [...new Set(topics.map(t => t.city))].map(city => ({ city }));
}

export async function generateMetadata({ params }) {
  const { city } = await params;
  const list = topics.filter(x => x.city === city);
  const t = list[0];
  if (!t) return {};
  return {
    title: { absolute: `Alle Gerichte aus ${t.cityName} – Rezepte zum Nachkochen` },
    description: `${list.length} Gerichte von ${t.cityName}s Speisekarten im Überblick: von Rosenkohl bis Risotto, jedes mit Grundrezept, Varianten und den Restaurants, die es servieren.`,
    alternates: { canonical: `/de/${city}/` },
  };
}

export default async function City({ params }) {
  const { city } = await params;
  const list = topics.filter(t => t.city === city);
  if (!list.length) notFound();
  const name = list[0].cityName;
  return (
    <main>
      <section className="hd"><div className="w">
        <div className="kick">{name} · {list.length} Themen</div>
        <h1>Alle Gerichte aus {name}</h1>
        <p className="stand">Was {name}s Küchen gerade kochen – jedes Thema mit Grundrezept, Varianten von den Karten und den Restaurants, die sie servieren.</p>
      </div></section>
      <section className="sec" style={{ paddingTop: 0, paddingBottom: 28 }}><div className="w">
        <a className="feat" href={`/de/${city}/bayerische-gerichte/`}>
          <span className="kick">Ausgezählt</span>
          <strong>Bayerische Gerichte: Was auf {name}s Wirtshauskarten steht →</strong>
        </a>
      </div></section>
      <section className="sec" style={{ paddingTop: 0 }}><div className="w">
        <div className="tiles">
          {list.map(t => (
            <a className="tile" key={t.slug} href={`/de/${t.city}/${t.slug}/`}>
              {t.hero ? <img src={t.hero.src} alt={t.hero.alt} width="1024" height="688" /> : <div className="noimg" />}
              <div className="kick" style={{ marginBottom: 6 }}>{t.dishes.length} Gerichte</div>
              <h3>{t.title}</h3>
              <p>{t.standfirst}</p>
            </a>
          ))}
        </div>
      </div></section>
      {recipes.some(g => g.city === city) && <section className="sec" style={{ paddingTop: 0 }}><div className="w">
        <h2>Einzelne Rezepte</h2>
        <div className="tiles">
          {recipes.filter(g => g.city === city).map(g => (
            <a className="tile" key={g.slug} href={recipeUrl(g)}>
              {g.image ? <img src={g.image.src} alt={g.image.alt} loading="lazy" width="1600" height="1067" /> : <div className="noimg" />}
              <h3>{g.h1}</h3>
              <p>{g.standfirst}</p>
            </a>
          ))}
        </div>
      </div></section>}
    </main>
  );
}
