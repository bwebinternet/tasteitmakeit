import fs from 'node:fs';
import path from 'node:path';
import site from '../data/site.json';
import gerichte from '../data/gerichte.json';

// Bilder nur verwenden, wenn die Datei wirklich existiert (neue Themen haben anfangs noch keine Fotos)
const has = src => !!src && fs.existsSync(path.join(process.cwd(), 'public', src));

export const SITE = site.site;

// Einzelne Gerichte mit eigener Adresse (/de/<stadt>/rezept/<gericht>/). Von Hand gepflegt in data/gerichte.json,
// die Pipeline fasst diese Datei nicht an.
export const recipes = gerichte.map(g => ({ ...g, image: has(g.image?.src) ? g.image : null }));
export const recipeUrl = g => `/de/${g.city}/rezept/${g.slug}/`;
export const getRecipe = (city, slug) => recipes.find(g => g.city === city && g.slug === slug);
// Verweis von einem Gericht auf einer Themenseite zur eigenen Rezeptseite
function pageFor(topic, dish) {
  const hit = (k, g) => g.city === topic.city && g[k]?.topic === topic.slug && g[k]?.dish === dish.slug;
  const same = recipes.find(g => hit('replaces', g));
  if (same) return { url: recipeUrl(same), label: 'Rezept lesen', replaces: true };
  const rel = recipes.find(g => hit('related', g));
  return rel ? { url: recipeUrl(rel), label: rel.related.label } : null;
}

export const topics = site.topics.map(t => ({
  ...t,
  hero: has(t.hero?.src) ? t.hero : null,
  dishes: t.dishes.map(d => ({ ...d, image: has(d.image) ? d.image : null, page: pageFor(t, d) })),
}));
export const getTopic = (city, slug) => topics.find(t => t.city === city && t.slug === slug);
