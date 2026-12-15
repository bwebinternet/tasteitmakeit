// Cloudflare Pages Function: /api/place?id=<Google place_id>
// Holt Bewertung, Öffnungsstatus und Adresse live von der Google Places API (New).
// Der Schlüssel liegt als Umgebungsvariable GOOGLE_MAPS_API_KEY in Cloudflare, nie im Browser.
// Antworten werden 6 Stunden im Cloudflare-Cache gehalten – das spart Kosten.

const FIELDS = 'rating,userRatingCount,currentOpeningHours.openNow,shortFormattedAddress,googleMapsUri';
const TTL = 6 * 60 * 60;

export async function onRequestGet({ request, env, waitUntil }) {
  const params = new URL(request.url).searchParams;
  const id = params.get('id') || '';
  const debug = params.get('debug') === '1'; // Diagnose: Fehlergrund mit Status 200 zurückgeben (ohne Schlüssel)
  if (!/^[A-Za-z0-9_-]{10,300}$/.test(id)) return json({ error: 'bad id' }, 400);
  if (!env.GOOGLE_MAPS_API_KEY) return json({ error: 'not configured: GOOGLE_MAPS_API_KEY fehlt im Worker' }, debug ? 200 : 503);

  const cache = caches.default;
  const key = new Request(`https://cache.local/place/${id}`);
  const hit = debug ? null : await cache.match(key);
  if (hit) return hit;

  const r = await fetch(`https://places.googleapis.com/v1/places/${id}?languageCode=de`, {
    headers: { 'X-Goog-Api-Key': env.GOOGLE_MAPS_API_KEY, 'X-Goog-FieldMask': FIELDS },
  });
  if (!r.ok) {
    const detail = debug ? (await r.text()).slice(0, 600) : undefined;
    return json({ error: 'upstream ' + r.status, detail }, debug ? 200 : 502);
  }
  const p = await r.json();
  const res = json({
    rating: p.rating ?? null,
    userRatingCount: p.userRatingCount ?? 0,
    openNow: p.currentOpeningHours?.openNow ?? null,
    address: p.shortFormattedAddress ?? null,
    mapsUrl: p.googleMapsUri ?? null,
  }, 200, TTL);
  waitUntil(cache.put(key, res.clone()));
  return res;
}

function json(body, status = 200, maxAge = 60) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': `public, max-age=${maxAge}` },
  });
}
