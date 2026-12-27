import { topics, recipes, recipeUrl, SITE } from '../lib/data';
import { bay } from '../lib/bayern';

export const dynamic = 'force-static';

export default function sitemap() {
  return [
    { url: `${SITE.url}/de/`, changeFrequency: 'weekly', priority: 1 },
    ...[...new Set(topics.map(t => t.city))].map(c => ({ url: `${SITE.url}/de/${c}/`, changeFrequency: 'weekly', priority: 0.9 })),
    { url: `${SITE.url}/de/${bay.city}/bayerische-gerichte/`, lastModified: bay.updated, changeFrequency: 'weekly', priority: 0.9 },
    { url: `${SITE.url}/de/ueber-uns/`, changeFrequency: 'monthly', priority: 0.4 },
    ...topics.map(t => ({ url: `${SITE.url}/de/${t.city}/${t.slug}/`, lastModified: t.checkedAt, changeFrequency: 'weekly', priority: 0.8 })),
    ...recipes.map(g => ({ url: SITE.url + recipeUrl(g), lastModified: g.dateModified || g.datePublished, changeFrequency: 'monthly', priority: 0.8 })),
  ];
}
