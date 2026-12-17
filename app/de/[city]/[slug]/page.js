import { notFound } from 'next/navigation';
import { topics, getTopic, SITE } from '../../../../lib/data';
import DishList from '../../../../components/DishList';

export const dynamicParams = false;

export function generateStaticParams() {
  return topics.map(t => ({ city: t.city, slug: t.slug }));
}

export async function generateMetadata({ params }) {
  const { city, slug } = await params;
  const t = getTopic(city, slug);
  if (!t) return {};
  const url = `/de/${city}/${slug}/`;
  // Markenname nur anhängen, wenn der Titel dann noch in die Google-Anzeige passt (~60 Zeichen)
  const title = t.seoTitle.length <= 38 ? t.seoTitle : { absolute: t.seoTitle };
  return {
    title,
    description: t.metaDescription,
    alternates: { canonical: url },
    openGraph: { title: t.seoTitle, description: t.metaDescription, url, images: t.hero ? [t.hero.src] : [], locale: 'de_DE', type: 'article', siteName: 'Taste it. Make it.' },
  };
}

const fmtDate = s => s.split('-').reverse().join('.');

function jsonLd(t) {
  const base = `${SITE.url}/de/${t.city}/${t.slug}/`;
  return {
    '@context': 'https://schema.org',
    '@graph': [
      {
        '@type': 'Recipe', name: t.base.title, ...(t.hero ? { image: [SITE.url + t.hero.src] } : {}), description: t.base.intro,
        author: { '@type': 'Organization', name: SITE.name, url: SITE.url }, datePublished: t.checkedAt, dateModified: t.checkedAt,
        publisher: { '@type': 'Organization', name: 'b.web.de Internet Solutions UG (haftungsbeschränkt)', url: SITE.url + '/de/ueber-uns/' },
        recipeYield: t.base.yield, prepTime: `PT${t.base.prep}M`, cookTime: `PT${t.base.cook}M`, totalTime: `PT${t.base.prep + t.base.cook}M`,
        recipeCategory: t.base.category, recipeCuisine: t.base.cuisine, keywords: t.variants.slice(0, 6).join(', '),
        recipeIngredient: t.base.ingredients,
        recipeInstructions: t.base.steps.map(([h, x], i) => ({ '@type': 'HowToStep', position: i + 1, name: h, text: x })),
      },
      {
        '@type': 'ItemList', name: `Restaurants in ${t.cityName} und Umgebung mit ${t.base.title}`,
        itemListElement: t.dishes.flatMap(d => d.restaurants).map((r, i) => ({
          '@type': 'ListItem', position: i + 1,
          item: {
            '@type': 'Restaurant', name: r.name, url: r.website, hasMenu: r.menuUrl,
            geo: { '@type': 'GeoCoordinates', latitude: r.lat, longitude: r.lon },
            makesOffer: { '@type': 'Offer', itemOffered: { '@type': 'MenuItem', name: r.menuName }, ...(r.price ? { price: r.price, priceCurrency: 'EUR' } : {}) },
          },
        })),
      },
      ...(t.faq?.length ? [{
        '@type': 'FAQPage', mainEntity: t.faq.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })),
      }] : []),
      {
        '@type': 'BreadcrumbList', itemListElement: [
          { '@type': 'ListItem', position: 1, name: 'Start', item: SITE.url + '/de/' },
          { '@type': 'ListItem', position: 2, name: t.cityName, item: `${SITE.url}/de/${t.city}/` },
          { '@type': 'ListItem', position: 3, name: t.base.title, item: base },
        ],
      },
    ],
  };
}

export default async function TopicPage({ params }) {
  const { city, slug } = await params;
  const t = getTopic(city, slug);
  if (!t) notFound();
  const restaurants = new Set(t.dishes.flatMap(d => d.restaurants.map(r => r.name))).size;
  return (
    <main>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd(t)).replace(/</g, '\\u003c') }} />
      <section className="hd"><div className="w">
        <div className="kick">{t.kicker}</div>
        <h1>{t.title}</h1>
        <p className="stand">{t.standfirst}</p>
        <div className="by">Taste it. Make it. Redaktion · Speisekarten geprüft am {fmtDate(t.checkedAt)}</div>
      </div>
      <div className="w">
        {t.hero && <figure className="hero">
          <img src={t.hero.src} alt={t.hero.alt} width="1024" height="688" fetchPriority="high" />
          <figcaption className="cap">{t.hero.caption} Symbolbild.</figcaption>
        </figure>}
        <div className="nums">
          <div><b>{t.dishes.length}</b><span>Gerichte auf {t.cityName}er Karten</span></div>
          <div><b>{restaurants}</b><span>Restaurants</span></div>
          <div><b>{t.base.prep + t.base.cook} Min.</b><span>Grundrezept</span></div>
        </div>
      </div></section>

      <section className="sec" id="grundrezept"><div className="w">
        <h2>Das Grundrezept</h2>
        <p className="intro">{t.base.intro}</p>
        <div className="base">
          <div className="ing">
            <h3>Zutaten</h3>
            <div className="meta">{t.base.yield} · {t.base.prep} Min. Vorbereitung · {t.base.cook} Min. Garen · {t.base.difficulty}</div>
            <ul>{t.base.ingredients.map(i => <li key={i}>{i}</li>)}</ul>
          </div>
          <div className="st">
            <h3>Zubereitung</h3>
            <ol>{t.base.steps.map(([h, x]) => <li key={h}><span><b>{h}</b>{x}</span></li>)}</ol>
          </div>
        </div>
      </div></section>

      <section className="sec dishes" id="gerichte"><div className="w">
        <h2>Wo es {t.base.title.split(' ')[0]} gerade gibt</h2>
        <p className="intro">Diese Gerichte stehen auf den Speisekarten {t.cityName}er Restaurants. Zu jedem gibt es unsere eigene Version zum Nachkochen – inspiriert von der Karte, nicht das Originalrezept des Hauses.</p>
        <DishList dishes={t.dishes} />
      </div></section>

      <section className="sec faq" id="faq"><div className="w">
        <h2>Fragen zu {t.base.title.split(' ')[0]}</h2>
        <div className="grid">
          {t.faq.map(([q, a]) => <details key={q}><summary>{q}</summary><p>{a}</p></details>)}
        </div>
      </div></section>
    </main>
  );
}
