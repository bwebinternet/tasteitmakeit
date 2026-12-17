import { SITE } from '../lib/data';

export const dynamic = 'force-static';

export default function robots() {
  // Ausdrücklich erlaubt: Such- und KI-Crawler, damit Inhalte in KI-Antworten (ChatGPT, Claude, Perplexity, Google) zitiert werden können
  const ai = ['GPTBot', 'OAI-SearchBot', 'ChatGPT-User', 'ClaudeBot', 'Claude-SearchBot', 'Claude-User', 'PerplexityBot',
    'Perplexity-User', 'Google-Extended', 'Applebot-Extended', 'CCBot', 'Bingbot'];
  return {
    rules: [{ userAgent: '*', allow: '/', disallow: ['/api/', '/idx/'] }, { userAgent: ai, allow: '/' }],
    sitemap: `${SITE.url}/sitemap.xml`,
  };
}
