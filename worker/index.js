// Einstiegspunkt des Workers: /api/* sind Server-Funktionen, alles andere sind statische Seiten.
import { onRequestGet as place } from '../functions/api/place.js';
import { search, trending, sync } from './search.js';

export default {
  async fetch(request, env, ctx) {
    const { pathname } = new URL(request.url);
    if (pathname === '/api/place') return place({ request, env, waitUntil: p => ctx.waitUntil(p) });
    if (pathname === '/api/search') return search(request, env, ctx);
    if (pathname === '/api/trending') return trending(env);
    // nur lokal (wrangler dev --var DEV_SYNC:1): Abgleich von Hand auslösen
    if (pathname === '/api/_sync' && env.DEV_SYNC === '1') return Response.json(await sync(env));
    // Rohdaten des Suchindex nur intern (Abgleich mit der Datenbank), nicht öffentlich
    if (pathname.startsWith('/idx/') || pathname.startsWith('/api/')) return new Response('Not found', { status: 404 });
    return env.ASSETS.fetch(request);
  },
  async scheduled(event, env, ctx) {
    ctx.waitUntil(sync(env).then(r => console.log('sync', JSON.stringify(r))));
  },
};
