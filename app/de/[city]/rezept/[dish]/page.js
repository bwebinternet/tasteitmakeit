import { notFound } from 'next/navigation';
import { recipes, getRecipe, recipeUrl, SITE } from '../../../../../lib/data';
import DishList from '../../../../../components/DishList';

export const dynamicParams = false;

export function generateStaticParams() {
  return recipes.map(g => ({ city: g.city, dish: g.slug }));
}

export async function generateMetadata({ params }) {
  const { city, dish } = await params;
  const g = getRecipe(city, dish);
  if (!g) return {};
  const url = recipeUrl(g);
  return {
    title: { absolute: g.seoTitle },
    description: g.metaDescription,
    alternates: { canonical: url },
    openGraph: { title: g.seoTitle, description: g.metaDescription, url, images: g.image ? [g.image.src] : [], locale: 'de_DE', type: 'article', siteName: SITE.name },
  };
}

function jsonLd(g) {
  const r = g.recipe, parent = `${SITE.url}/de/${g.city}/${g.parent.slug}/`;
  return {
    '@context': 'https://schema.org',
    '@graph': [
      {
        '@type': 'Recipe', name: g.h1, ...(g.image ? { image: [SITE.url + g.image.src] } : {}), description: g.metaDescription,
        author: { '@type': 'Organization', name: SITE.name, url: SITE.url }, datePublished: g.datePublished, dateModified: g.dateModified || g.datePublished,
        publisher: { '@type': 'Organization', name: 'b.web.de Internet Solutions UG (haftungsbeschränkt)', url: SITE.url + '/de/ueber-uns/' },
        recipeYield: r.yield, prepTime: `PT${r.prep}M`, cookTime: `PT${r.cook}M`, totalTime: `PT${r.prep + r.cook}M`,
        recipeCategory: r.category, recipeCuisine: r.cuisine, keywords: [g.keyword, ...g.variants].join(', '),
        recipeIngredient: r.ingredients.flatMap(([, items]) => items),
        recipeInstructions: r.steps.map(([h, x], i) => ({ '@type': 'HowToStep', position: i + 1, name: h, text: x })),
      },
      { '@type': 'FAQPage', mainEntity: g.faq.map(([q, a]) => ({ '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a } })) },
      {
        '@type': 'BreadcrumbList', itemListElement: [
          { '@type': 'ListItem', position: 1, name: 'Start', item: SITE.url + '/de/' },
          { '@type': 'ListItem', position: 2, name: g.cityName, item: `${SITE.url}/de/${g.city}/` },
          { '@type': 'ListItem', position: 3, name: g.parent.label, item: parent },
          { '@type': 'ListItem', position: 4, name: g.name, item: SITE.url + recipeUrl(g) },
        ],
      },
    ],
  };
}

export default async function RecipePage({ params }) {
  const { city, dish } = await params;
  const g = getRecipe(city, dish);
  if (!g) notFound();
  const r = g.recipe;
  const dishes = g.restaurants.map(({ title, ...x }) => ({ slug: x.placeId, title, restaurants: [x] }));
  return (
    <main>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd(g)).replace(/</g, '\\u003c') }} />
      <section className="hd"><div className="w">
        <nav className="crumb" aria-label="Brotkrumen"><a href={`/de/${g.city}/`}>{g.cityName}</a> › <a href={`/de/${g.city}/${g.parent.slug}/`}>{g.parent.label}</a></nav>
        <div className="kick">{g.kicker}</div>
        <h1>{g.h1}</h1>
        <p className="stand">{g.standfirst}</p>
      </div>
      <div className="w">
        {g.image && <figure className="hero">
          <img src={g.image.src} alt={g.image.alt} width="1600" height="1067" fetchPriority="high" />
          <figcaption className="cap">Symbolbild.</figcaption>
        </figure>}
      </div></section>

      <section className="sec" id="rezept" style={{ paddingTop: 20 }}><div className="w">
        <h2>Das Rezept</h2>
        <p className="intro">{r.intro}</p>
        <div className="base">
          <div className="ing">
            <h3>Zutaten</h3>
            <div className="meta">{r.yield} · {r.prep} Min. Vorbereitung · {r.cook} Min. Garen · {r.difficulty}</div>
            {r.ingredients.map(([group, items]) => <div key={group}><div className="grp">{group}</div><ul>{items.map(i => <li key={i}>{i}</li>)}</ul></div>)}
          </div>
          <div className="st">
            <h3>Zubereitung</h3>
            <ol>{r.steps.map(([h, x]) => <li key={h}><span><b>{h}</b>{x}</span></li>)}</ol>
            <h3>Tipps</h3>
            <ul className="tipps">{r.tips.map(x => <li key={x}>{x}</li>)}</ul>
          </div>
        </div>
      </div></section>

      <section className="sec dishes" id="restaurants"><div className="w">
        <h2>{g.listTitle}</h2>
        <p className="intro">{g.listIntro}</p>
        <DishList dishes={dishes} compact />
      </div></section>

      <section className="sec faq" id="faq"><div className="w">
        <h2>Fragen zu {g.name}</h2>
        <div className="grid">{g.faq.map(([q, a]) => <details key={q}><summary>{q}</summary><p>{a}</p></details>)}</div>
      </div></section>
    </main>
  );
}
