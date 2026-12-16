import { notFound } from 'next/navigation';
import { topics } from '../../../lib/data';

export const dynamicParams = false;

export function generateStaticParams() {
  return [...new Set(topics.map(t => t.city))].map(city => ({ city }));
}

export async function generateMetadata({ params }) {
  const { city } = await params;
  const t = topics.find(x => x.city === city);
  if (!t) return {};
  return {
    title: `Rezepte von ${t.cityName}s Speisekarten`,
    description: `Alle Gerichte, die wir auf ${t.cityName}s Speisekarten gefunden haben – mit Rezept zum Nachkochen und den Restaurants, die sie servieren.`,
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
    </main>
  );
}
