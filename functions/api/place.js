// Cloudflare Pages Function: /api/place?id=<Google place_id>
// Holt Bewertung, Öffnungsstatus und Adresse live von der Google Places API (New).
// Der Schlüssel liegt als Umgebungsvariable GOOGLE_MAPS_API_KEY in Cloudflare, nie im Browser.
// Antworten werden 6 Stunden im Cloudflare-Cache gehalten – das spart Kosten.

const FIELDS = 'rating,userRatingCount,currentOpeningHours.openNow,shortFormattedAddress,googleMapsUri';
const TTL = 6 * 60 * 60;

// Ein Restaurant laden (aus dem Cache oder live von Google); gibt ein Objekt zurück oder null
export async function getPlace(id, env, waitUntil) {
  const cache = caches.default;
  const key = new Request(`https://cache.local/place/${id}`);
  const hit = await cache.match(key);
  if (hit) return hit.json();
  const r = await fetch(`https://places.googleapis.com/v1/places/${id}?languageCode=de`, {
    headers: { 'X-Goog-Api-Key': env.GOOGLE_MAPS_API_KEY, 'X-Goog-FieldMask': FIELDS },
  });
  if (!r.ok) return null;
  const p = await r.json();
  const data = {
    rating: p.rating ?? null,
    userRatingCount: p.userRatingCount ?? 0,
    openNow: p.currentOpeningHours?.openNow ?? null,
    address: p.shortFormattedAddress ?? null,
    mapsUrl: p.googleMapsUri ?? null,
  };
  waitUntil(cache.put(key, json(data, 200, TTL)));
  return data;
}

const ok = id => /^[A-Za-z0-9_-]{10,300}$/.test(id);

export async function onRequestGet({ request, env, waitUntil }) {
  const id = new URL(request.url).searchParams.get('id') || '';
  if (!ok(id)) return json({ error: 'bad id' }, 400);
  // Schlüssel muss unter Settings → "Runtime variables and secrets" als Secret stehen (nicht bei den Build-Variablen)
  if (!env.GOOGLE_MAPS_API_KEY) return json({ error: 'not configured' }, 503);
  const data = await getPlace(id, env, waitUntil);
  return data ? json(data, 200, TTL) : json({ error: 'upstream' }, 502);
}

// Sammelabfrage für die Sortierung nach Bewertung: /api/places?ids=a,b,c (höchstens 25 auf einmal)
export async function onRequestBatch({ request, env, waitUntil }) {
  const ids = [...new Set((new URL(request.url).searchParams.get('ids') || '').split(',').filter(ok))].slice(0, 25);
  if (!ids.length) return json({ error: 'bad ids' }, 400);
  if (!env.GOOGLE_MAPS_API_KEY) return json({ error: 'not configured' }, 503);
  const out = {};
  await Promise.all(ids.map(async id => { out[id] = await getPlace(id, env, waitUntil).catch(() => null); }));
  return json(out, 200, 600);
}

function json(body, status = 200, maxAge = 60) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': `public, max-age=${maxAge}` },
  });
}
