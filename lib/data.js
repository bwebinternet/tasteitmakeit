import site from '../data/site.json';

export const SITE = site.site;
export const topics = site.topics;
export const getTopic = (city, slug) => topics.find(t => t.city === city && t.slug === slug);
