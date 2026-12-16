import Search from '../../../components/Search';
import { topics } from '../../../lib/data';

export const metadata = {
  title: 'Gericht suchen – Münchner Speisekarten',
  description: 'Such ein Gericht und finde die Münchner Restaurants, auf deren Speisekarte es steht – mit Entfernung, Bewertung und Reservierung.',
  alternates: { canonical: '/de/suche/' },
  robots: { index: false, follow: true }, // Suchergebnisse nicht indexieren, Themenseiten schon
};

export default function Page() {
  const t = topics.map(({ slug, city, keyword, variants, title }) => ({ slug, city, keyword, variants, title }));
  return <main><Search topics={t} /></main>;
}
