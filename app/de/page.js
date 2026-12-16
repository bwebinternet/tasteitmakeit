import { topics } from '../../lib/data';
import { SearchBox, Examples } from '../../components/Search';

export const metadata = { alternates: { canonical: '/de/' } };

export default function Home() {
  return (
    <main>
      <section className="hd"><div className="w">
        <div className="kick">München · Speisekarten zum Nachkochen</div>
        <h1>Was Münchens Küchen gerade kochen</h1>
        <p className="stand">Wir lesen die Speisekarten der Stadt und schreiben zu jedem Gericht ein Rezept für zuhause – mit den Restaurants, in denen du es probieren kannst: vom Wirtshaus bis zum Vietnamesen um die Ecke.</p>
        <div style={{ marginTop: 30 }}><SearchBox big /></div>
        <Examples />
      </div></section>
      <section className="sec" style={{ paddingTop: 0 }}><div className="w">
        <div className="tiles">
          {topics.map(t => (
            <a className="tile" key={t.slug} href={`/de/${t.city}/${t.slug}/`}>
              {t.hero ? <img src={t.hero.src} alt={t.hero.alt} width="1024" height="688" /> : <div className="noimg" />}
              <div className="kick" style={{ marginBottom: 6 }}>{t.cityName} · {t.dishes.length} Gerichte</div>
              <h3>{t.title}</h3>
              <p>{t.standfirst}</p>
            </a>
          ))}
        </div>
      </div></section>
    </main>
  );
}
