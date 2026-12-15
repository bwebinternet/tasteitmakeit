import fs from 'node:fs';
import path from 'node:path';
import site from '../data/site.json';

// Bilder nur verwenden, wenn die Datei wirklich existiert (neue Themen haben anfangs noch keine Fotos)
const has = src => !!src && fs.existsSync(path.join(process.cwd(), 'public', src));

export const SITE = site.site;
export const topics = site.topics.map(t => ({
  ...t,
  hero: has(t.hero?.src) ? t.hero : null,
  dishes: t.dishes.map(d => ({ ...d, image: has(d.image) ? d.image : null })),
}));
export const getTopic = (city, slug) => topics.find(t => t.city === city && t.slug === slug);
