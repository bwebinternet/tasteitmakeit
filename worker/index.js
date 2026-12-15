// Einstiegspunkt des Workers: /api/place geht an die Google-Places-Funktion, alles andere sind statische Seiten.
import { onRequestGet as place } from '../functions/api/place.js';

export default {
  async fetch(request, env, ctx) {
    const { pathname } = new URL(request.url);
    if (pathname === '/api/place') {
      return place({ request, env, waitUntil: p => ctx.waitUntil(p) });
    }
    return env.ASSETS.fetch(request);
  },
};
