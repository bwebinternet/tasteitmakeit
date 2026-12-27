import Search from '../../../components/Search';
import { topics, recipes } from '../../../lib/data';

export const metadata = {
  title: 'Gericht suchen – Münchner Speisekarten',
  description: 'Such ein Gericht und finde die Münchner Restaurants, auf deren Speisekarte es steht – mit Entfernung, Bewertung und Reservierung.',
  alternates: { canonical: '/de/suche/' },
  robots: { index: false, follow: true }, // Suchergebnisse nicht indexieren, Themenseiten schon
};

export default function Page() {
  const t = topics.map(({ slug, city, keyword, variants, title }) => ({ slug, city, keyword, variants, title }));
  // Rezeptseiten zuletzt, damit allgemeine Begriffe weiter zur Themenseite führen
  t.push(...recipes.map(g => ({ slug: `rezept/${g.slug}`, city: g.city, keyword: g.keyword, variants: g.variants, title: g.h1 })));
  return <main><Search topics={t} /></main>;
}
