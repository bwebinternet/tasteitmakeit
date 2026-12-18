'use client';
// Gemeinsamer Zwischenspeicher für Google-Daten im Browser: jede place_id wird pro Besuch nur einmal geladen.
const cache = new Map(); // id -> Promise<data|null>

export function loadPlace(id) {
  if (!cache.has(id)) {
    cache.set(id, fetch(`/api/place?id=${encodeURIComponent(id)}`)
      .then(r => (r.ok ? r.json() : null)).catch(() => null));
  }
  return cache.get(id);
}

// Viele auf einmal (für die Sortierung nach Bewertung), in Paketen zu 25
export async function loadPlaces(ids) {
  const todo = [...new Set(ids)].filter(id => !cache.has(id));
  for (let i = 0; i < todo.length; i += 25) {
    const part = todo.slice(i, i + 25);
    const req = fetch(`/api/places?ids=${part.map(encodeURIComponent).join(',')}`)
      .then(r => (r.ok ? r.json() : {})).catch(() => ({}));
    part.forEach(id => cache.set(id, req.then(m => m[id] || null)));
  }
  const res = await Promise.all(ids.map(id => cache.get(id)));
  return Object.fromEntries(ids.map((id, i) => [id, res[i]]));
}

// Sterne gewichtet nach Anzahl der Bewertungen: 5,0 bei 3 Bewertungen zählt weniger als 4,7 bei 900
export const score = p => {
  if (!p || !p.rating) return -1;
  const v = p.userRatingCount || 0, m = 30, C = 4.3;
  return (v / (v + m)) * p.rating + (m / (v + m)) * C;
};

export const MAX_RATED = 50; // Kostenbremse: höchstens so viele nächstgelegene Restaurants werden für die Sortierung geladen
