import REDIRECTS from '../data/redirects.json';
// Einstiegspunkt des Workers: /api/* sind Server-Funktionen, alles andere sind statische Seiten.
import { onRequestGet as place, onRequestBatch as places } from '../functions/api/place.js';
import { search, trending, sync, maybeSync } from './search.js';

export default {
  async fetch(request, env, ctx) {
    const { pathname } = new URL(request.url);
    // Sprachstruktur: deutsche Seiten liegen unter /de/. Alte Adressen dauerhaft umleiten,
    // die Startseite vorübergehend (302), bis es weitere Sprachen und eine Sprachauswahl gibt.
    const url = new URL(request.url);
    // Eine Adresse für alles: https und ohne www (sonst doppelte Inhalte bei Google)
    if (url.hostname !== 'localhost' && (url.hostname.startsWith('www.') || url.protocol === 'http:')) {
      return Response.redirect(`https://${url.hostname.replace(/^www\./, '')}${url.pathname}${url.search}`, 301);
    }
    if (pathname === '/' || pathname === '/index.html') return Response.redirect(`${url.origin}/de/${url.search}`, 302);
    // Zusammengelegte Themen dauerhaft umleiten (data/redirects.json)
    const to = REDIRECTS[pathname.endsWith('/') ? pathname : pathname + '/'];
    if (to) return Response.redirect(`${url.origin}${to}${url.search}`, 301);
    const moved = pathname.match(/^\/(suche|ueber-uns|impressum|datenschutz)(\/.*)?$/);
    if (moved) return Response.redirect(`${url.origin}/de/${moved[1]}/${url.search}`, 301);
    if (pathname === '/api/place') return place({ request, env, waitUntil: p => ctx.waitUntil(p) });
    if (pathname === '/api/places') return places({ request, env, waitUntil: p => ctx.waitUntil(p) });
    if (pathname === '/api/search') return search(request, env, ctx);
    if (pathname === '/api/trending') return trending(env);
    // nur lokal (wrangler dev --var DEV_SYNC:1): Abgleich von Hand auslösen
    if (pathname === '/api/_sync' && env.DEV_SYNC === '1') return Response.json(await sync(env));
    // Rohdaten des Suchindex nur intern (Abgleich mit der Datenbank), nicht öffentlich
    if (pathname.startsWith('/idx/') || pathname.startsWith('/api/')) return new Response('Not found', { status: 404 });
    return env.ASSETS.fetch(request);
  },
  async scheduled(event, env, ctx) {
    ctx.waitUntil(maybeSync(env));
  },
};
