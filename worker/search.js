// Gerichte-Suche über die Speisekarten (Cloudflare D1, Volltextsuche mit Trigrammen)
//  GET /api/search?q=rouladen  -> Restaurants, auf deren Karte das Gericht steht (+ passende Zeilen)
//  GET /api/trending           -> häufig gesuchte Gerichte (für die nächtliche Themenseiten-Erzeugung)
//  scheduled()                 -> gleicht public/idx/muenchen/* mit der Datenbank ab (nur Änderungen)

const FILL = new Set(['rezept', 'rezepte', 'mit', 'und', 'in', 'im', 'aus', 'vom', 'von', 'der', 'die', 'das', 'dem',
  'den', 'ein', 'eine', 'münchen', 'muenchen', 'restaurant', 'restaurants', 'wo', 'gibt', 'es', 'essen', 'beste',
  'besten', 'bester', 'gericht', 'gerichte', 'nähe', 'naehe', 'der', 'bei', 'mir', 'heute', 'für', 'zum', 'zur']);
const SYN = [
  ['rotkohl', 'blaukraut', 'rotkraut', 'blaukohl'],
  ['kartoffelpuffer', 'reiberdatschi', 'reibekuchen'],
  ['pilz', 'schwammerl', 'champignon', 'pfifferling', 'steinpilz'],
  ['hähnchen', 'hendl', 'huhn', 'poularde', 'hühnchen'],
  ['frikadelle', 'fleischpflanzerl', 'fleischküchl', 'bulette'],
  ['meerrettich', 'kren'],
  ['pflaume', 'zwetschge'],
  ['quark', 'topfen'],
  ['brokkoli', 'broccoli'],
  ['pommes', 'fritten'],
];
// Wortverbindungen, die den Suchbegriff enthalten, aber etwas anderes sind
const FALSE = { reis: /(preis|kreis|reise|weis|greis)/, kuchen: /(pfann(en)?kuchen|flamm(en)?kuchen|reibekuchen)/,
  torte: /(tortellini|tortilla|tortelloni)/, nudel: /(dampfnudel|rohrnudel)/ };

const fold = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
const stem = w => (w.length > 5 ? w.replace(/(en|n|e|s)$/, '') : w);

export function parseQuery(q) {
  const words = (q || '').toLowerCase().replace(/[^a-zäöüß\s-]/g, ' ').split(/[\s-]+/)
    .filter(w => w.length >= 3 && !FILL.has(w)).slice(0, 4);
  const groups = words.map(w => {
    const vs = new Set([stem(w)]);
    for (const g of SYN) if (g.some(x => w.startsWith(stem(x)) || x.startsWith(stem(w)))) g.forEach(x => vs.add(stem(x)));
    return [...vs].map(fold).filter(v => v.length >= 3);
  }).filter(g => g.length);
  return { term: words.join(' '), groups };
}

// Kurze Begriffe nur am Wortanfang oder -ende ("Ramen" nicht in "temperamentvoll", "Pho" nicht in "Phosphat")
const esc = v => v.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
const reCache = new Map();
function shortRe(v) {
  if (!reCache.has(v)) {
    const e = esc(v), B = '[^a-zß]';
    reCache.set(v, v.length <= 3 ? new RegExp(`(^|${B})${e}($|${B})`) : new RegExp(`(^|${B})${e}|${e}($|${B})`));
  }
  return reCache.get(v);
}

function lineHits(line, groups) {
  const f = fold(line);
  return groups.every(g => g.some(v => {
    if (!f.includes(v)) return false;
    if (v.length <= 5 && !shortRe(v).test(f)) return false;
    const fp = Object.entries(FALSE).find(([k]) => v.startsWith(k));
    if (!fp) return true;
    // mindestens ein Wort mit dem Begriff, das kein Scheintreffer ist
    return f.split(/[^a-zß]+/).some(w => w.includes(v) && !fp[1].test(w));
  }));
}

const json = (data, status = 200, extra = {}) => new Response(JSON.stringify(data), {
  status, headers: { 'content-type': 'application/json; charset=utf-8', ...extra },
});

export async function search(request, env, ctx) {
  if (!env.DB) return json({ error: 'not configured' }, 503);
  const url = new URL(request.url);
  const { term, groups } = parseQuery(url.searchParams.get('q'));
  ctx.waitUntil(maybeSync(env).catch(e => console.log('sync error', e?.message)));
  if (!groups.length) return json({ term, results: [] });

  const cache = caches.default;
  const key = new Request(`https://cache.local/search?t=${encodeURIComponent(term)}`);
  let res = await cache.match(key);
  let count = null;
  if (!res) {
    const match = groups.map(g => '(' + g.map(v => `"${v.replace(/"/g, '""')}"`).join(' OR ') + ')').join(' AND ');
    const { results } = await env.DB.prepare(
      `SELECT r.id, r.name, r.lat, r.lon, r.address, r.website, r.menu_url AS menuUrl, r.place_id AS placeId,
              r.booking, d.body FROM docs d JOIN rest r ON r.n = d.rowid WHERE docs MATCH ?1 LIMIT 250`,
    ).bind(match).all();
    const out = [];
    for (const r of results) {
      const lines = r.body.split('\n').filter(l => lineHits(l, groups)).slice(0, 3);
      if (!lines.length) continue;
      delete r.body;
      out.push({ ...r, lines });
    }
    count = out.length;
    res = json({ term, count, results: out }, 200, { 'cache-control': 'public, max-age=600', 'x-count': String(count) });
    if (count > 0) ctx.waitUntil(cache.put(key, res.clone()));
  } else {
    count = Number(res.headers.get('x-count') || -1);
  }
  // Suchbegriff anonym zählen (ohne IP, ohne Cookie): nur der normalisierte Begriff
  if (term.length >= 3 && term.length <= 40) {
    const today = new Date().toISOString().slice(0, 10);
    ctx.waitUntil(env.DB.prepare(
      `INSERT INTO searches (term, n, results, first_seen, last_seen) VALUES (?1, 1, ?2, ?3, ?3)
       ON CONFLICT(term) DO UPDATE SET n = n + 1, results = COALESCE(?2, results), last_seen = ?3`,
    ).bind(term, count >= 0 ? count : null, today).run().catch(() => {}));
  }
  return res;
}

export async function trending(env) {
  if (!env.DB) return json({ error: 'not configured' }, 503);
  const { results } = await env.DB.prepare(
    `SELECT term, n, results FROM searches WHERE n >= 2 AND results >= 3 ORDER BY n DESC LIMIT 100`,
  ).all();
  return json({ terms: results }, 200, { 'cache-control': 'public, max-age=3600' });
}

// --- Abgleich Suchindex-Dateien -> D1 (läuft per Zeitplan, höchstens ein paar Dateien pro Lauf) ---
const MAX_CHUNKS_PER_RUN = 6;
const asset = (env, path) => env.ASSETS.fetch(new Request(`https://assets.local${path}`));

export async function sync(env) {
  const base = '/idx/muenchen/';
  const mres = await asset(env, base + 'manifest.json');
  if (!mres.ok) return { error: 'manifest ' + mres.status };
  const mtext = await mres.text();
  const digest = [...new Uint8Array(await crypto.subtle.digest('SHA-1', new TextEncoder().encode(mtext)))]
    .map(b => b.toString(16).padStart(2, '0')).join('');
  const done = await env.DB.prepare(`SELECT v FROM meta WHERE k = 'synced'`).first('v');
  if (done === digest) return { upToDate: true };

  const man = JSON.parse(mtext);
  const { results } = await env.DB.prepare('SELECT id, n, hash FROM rest').all();
  const have = new Map(results.map(r => [r.id, r]));
  const want = new Set(man.items.map(i => i[0]));
  const stmts = [];
  for (const r of results) if (!want.has(r.id)) {
    stmts.push(env.DB.prepare('DELETE FROM docs WHERE rowid = ?').bind(r.n));
    stmts.push(env.DB.prepare('DELETE FROM rest WHERE id = ?').bind(r.id));
  }
  const changed = man.items.filter(([id, h]) => have.get(id)?.hash !== h);
  const chunks = [...new Set(changed.map(c => c[2]))].slice(0, MAX_CHUNKS_PER_RUN);
  const ids = new Set(changed.map(c => c[0]));
  for (const c of chunks) {
    const recs = await (await asset(env, base + man.chunks[c])).json();
    for (const r of recs) if (ids.has(r.id)) {
      stmts.push(env.DB.prepare('DELETE FROM docs WHERE rowid = ?').bind(r.n));
      stmts.push(env.DB.prepare('INSERT INTO docs (rowid, body) VALUES (?, ?)').bind(r.n, r.body));
      stmts.push(env.DB.prepare(`INSERT OR REPLACE INTO rest (id, n, name, lat, lon, address, website, menu_url, place_id, booking, hash)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`).bind(r.id, r.n, r.name, r.lat, r.lon, r.address, r.website,
        r.menuUrl, r.placeId, r.booking, r.hash));
    }
  }
  for (let i = 0; i < stmts.length; i += 300) await env.DB.batch(stmts.slice(i, i + 300));
  const remaining = new Set(changed.map(c => c[2])).size - chunks.length;
  if (remaining === 0) {
    await env.DB.prepare(`INSERT OR REPLACE INTO meta (k, v) VALUES ('synced', ?)`).bind(digest).run();
  }
  await env.DB.prepare(`INSERT OR REPLACE INTO meta (k, v) VALUES ('pending', ?)`).bind(String(remaining)).run();
  return { imported: chunks.length, remainingChunks: remaining };
}

// Rückfall, falls der Zeitplan nicht läuft: höchstens alle 10 Minuten ein Abgleich, angestoßen durch eine Suche
export async function maybeSync(env) {
  const now = Date.now();
  const { results } = await env.DB.prepare(`SELECT k, v FROM meta WHERE k IN ('sync_try', 'pending')`).all();
  const m = Object.fromEntries(results.map(r => [r.k, r.v]));
  // solange noch Teile fehlen: jede Minute, sonst alle 9 Minuten
  const gap = Number(m.pending || 0) > 0 ? 60 * 1000 : 9 * 60 * 1000;
  if (now - Number(m.sync_try || 0) < gap) return;
  await env.DB.prepare(`INSERT OR REPLACE INTO meta (k, v) VALUES ('sync_try', ?)`).bind(String(now)).run();
  console.log('sync', JSON.stringify(await sync(env)));
}
