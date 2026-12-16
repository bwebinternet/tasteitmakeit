import { topics, SITE } from '../lib/data';

export const dynamic = 'force-static';

export default function sitemap() {
  return [
    { url: `${SITE.url}/`, changeFrequency: 'weekly', priority: 1 },
    { url: `${SITE.url}/ueber-uns/`, changeFrequency: 'monthly', priority: 0.4 },
    ...topics.map(t => ({ url: `${SITE.url}/de/${t.city}/${t.slug}/`, lastModified: t.checkedAt, changeFrequency: 'weekly', priority: 0.8 })),
  ];
}
