'use client';
import { bookingLink } from '../lib/links';
import { useEffect, useMemo, useState } from 'react';
import { loadPlace, loadPlaces, score, MAX_RATED } from '../lib/places';

// Startpunkte, falls der Besucher seinen Standort nicht freigibt
export const SPOTS = [
  ['Marienplatz', 48.1374, 11.5755],
  ['Schwabing (Münchner Freiheit)', 48.1622, 11.5865],
  ['Sendling (Harras)', 48.1178, 11.5363],
  ['Neuperlach', 48.1007, 11.6466],
  ['Moosach', 48.1797, 11.5106],
];
// Reihenfolge der Buchungsanbieter; Partnerlinks kommen später über die Daten (booking.affiliateUrl)

export const km = (a, b, c, d) => {
  const t = x => (x * Math.PI) / 180, R = 6371;
  const h = Math.sin(t(c - a) / 2) ** 2 + Math.cos(t(a)) * Math.cos(t(c)) * Math.sin(t(d - b) / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
};
const fmtDate = s => s.split('-').reverse().join('.');
const euro = p => p.toFixed(2).replace('.', ',') + ' €';


// Live-Daten von Google über unsere eigene Server-Funktion (/api/place), der Schlüssel bleibt geheim
export function PlaceInfo({ placeId }) {
  const [p, setP] = useState(null);
  useEffect(() => {
    let alive = true;
    loadPlace(placeId).then(j => alive && setP(j || { error: true }));
    return () => { alive = false; };
  }, [placeId]);
  if (!p) return <div className="gl">Bewertung und Öffnungszeiten werden geladen …</div>;
  if (p.error) return null;
  return (
    <div className="gl">
      {p.rating ? <><b>{p.rating.toFixed(1).replace('.', ',')} ★</b> ({p.userRatingCount} Bewertungen) · </> : null}
      {p.openNow === true && <span className="open">Jetzt geöffnet</span>}
      {p.openNow === false && <span className="closed">Gerade geschlossen</span>}
      {p.address ? <> · {p.address}</> : null}
      {p.mapsUrl ? <> · <a href={p.mapsUrl} rel="noopener">In Google Maps öffnen</a></> : null}
      <small>Daten von Google</small>
    </div>
  );
}

// Sortierung: Entfernung (Standard) oder Bewertung. Für die Bewertung werden die nächsten MAX_RATED Restaurants geladen.
export function useSort(rows, idOf) {
  const [mode, setMode] = useState('dist');
  const [ratings, setRatings] = useState(null);
  const [busy, setBusy] = useState(false);
  const pool = useMemo(() => rows.slice(0, MAX_RATED), [rows]);
  useEffect(() => {
    if (mode !== 'rating') return;
    const ids = [...new Set(pool.map(idOf).filter(Boolean))];
    if (!ids.length) return setRatings({});
    let alive = true;
    setBusy(true);
    loadPlaces(ids).then(m => { if (alive) { setRatings(m); setBusy(false); } });
    return () => { alive = false; };
  }, [mode, pool]);
  const sorted = useMemo(() => {
    if (mode !== 'rating' || !ratings) return rows;
    const s = x => score(ratings[idOf(x)]);
    return [...pool].sort((a, b) => s(b) - s(a) || (a.dist ?? 0) - (b.dist ?? 0)).concat(rows.slice(MAX_RATED));
  }, [mode, ratings, rows, pool]);
  return { mode, setMode, sorted, busy, capped: rows.length > MAX_RATED };
}

export function SortSelect({ sort }) {
  return (
    <>
      <label htmlFor="sort">Sortieren nach</label>
      <select id="sort" value={sort.mode} onChange={e => sort.setMode(e.target.value)}>
        <option value="dist">Entfernung</option>
        <option value="rating">Bewertung (Google-Sterne)</option>
      </select>
      {sort.mode === 'rating' && <small>{sort.busy ? 'Bewertungen werden geladen …'
        : `Sterne gewichtet nach Anzahl der Bewertungen${sort.capped ? ` · unter den ${MAX_RATED} nächsten Restaurants` : ''}`}</small>}
    </>
  );
}

function Recipe({ r }) {
  return (
    <div className="rec">
      <p className="lead">{r.intro}</p>
      <div className="meta">4 Portionen · {r.prep_minutes} Min. Vorbereitung · {r.cook_minutes} Min. Garen · {r.difficulty}</div>
      <h4>Zutaten</h4>
      {(r.ingredients || []).map(g => (
        <div key={g.group}><div className="grp">{g.group}</div><ul>{(g.items || []).map(i => <li key={i}>{i}</li>)}</ul></div>
      ))}
      <h4>Zubereitung</h4><ol>{(r.steps || []).map(s => <li key={s}>{s}</li>)}</ol>
      {r.tips?.length ? <><h4>Tipps</h4><ul>{r.tips.map(s => <li key={s}>{s}</li>)}</ul></> : null}
    </div>
  );
}

// compact: Restaurantliste auf einer Rezeptseite (ohne Bild und Rezeptknopf, das Rezept steht dort schon)
export default function DishList({ dishes, compact = false }) {
  const [from, setFrom] = useState(null); // [label, lat, lon]
  const [open, setOpen] = useState({});
  const [geoMsg, setGeoMsg] = useState('');

  // Ein Eintrag pro Restaurant-Gericht, damit jedes Restaurant seine Entfernung bekommt
  const rows = useMemo(() => {
    const list = dishes.flatMap((d, di) => d.restaurants.map((r, ri) => ({ d, r, key: `${di}-${ri}` })));
    if (!from) return list;
    return list.map(x => ({ ...x, dist: km(from[1], from[2], x.r.lat, x.r.lon) })).sort((a, b) => a.dist - b.dist);
  }, [dishes, from]);

  useEffect(() => { setFrom(SPOTS[0]); }, []);
  const sort = useSort(rows, x => x.r.placeId);

  const locate = () => {
    if (!navigator.geolocation) return setGeoMsg('Standort wird von deinem Browser nicht unterstützt.');
    setGeoMsg('Standort wird ermittelt …');
    navigator.geolocation.getCurrentPosition(
      pos => { setFrom(['Dein Standort', pos.coords.latitude, pos.coords.longitude]); setGeoMsg(''); },
      () => setGeoMsg('Standort nicht freigegeben – wähle einen Startpunkt.'),
      { enableHighAccuracy: false, timeout: 8000, maximumAge: 600000 },
    );
  };

  return (
    <>
      <div className="bar ui">
        <label htmlFor="from">Entfernung ab</label>
        <select id="from" value={from ? from[0] : SPOTS[0][0]} onChange={e => setFrom(SPOTS.find(s => s[0] === e.target.value) || from)}>
          {from && from[0] === 'Dein Standort' && <option>Dein Standort</option>}
          {SPOTS.map(s => <option key={s[0]}>{s[0]}</option>)}
        </select>
        <button type="button" onClick={locate}>Meinen Standort verwenden</button>
        {geoMsg && <small>{geoMsg}</small>}
        <span className="sep" /><SortSelect sort={sort} />
      </div>
      {sort.sorted.map(({ d, r, key, dist }) => {
        const bl = bookingLink(r);
        return (
          <article className={compact ? 'dish compact' : 'dish'} key={key}>
            {!compact && <figure>
              {d.image ? <><img src={d.image} alt={d.title} loading="lazy" width="1000" height="753" /><figcaption className="sym">Symbolbild</figcaption></>
                : <div className="noimg" aria-hidden="true" />}
            </figure>}
            <div>
              <div className="km">{dist != null ? dist.toFixed(1).replace('.', ',') + ' km' : ''}</div>
              <h3>{compact ? r.name : d.title}</h3>
              <div className="where">{compact ? <b>{d.title}</b> : <b>{r.name}</b>}{r.address ? <span> · {r.address}</span> : null}</div>
              <p className="card">Auf der Karte: <q>{r.menuName}</q>{r.price ? <> – <b>{euro(r.price)}</b></> : null}</p>
              <div className="note">
                {!compact && <>{r.role === 'beilage' ? 'Als Beilage' : 'Im Hauptgericht'} · </>}<a href={r.menuUrl} rel="noopener">Speisekarte</a>, gesehen am {fmtDate(r.seenAt)}
                {r.weekly && <> · <span className="chg">Wochen- oder Tageskarte, kann wechseln</span></>}
              </div>
              {r.placeId && <PlaceInfo placeId={r.placeId} />}
              <div className="acts">
                {!compact && !d.page?.replaces && <button className="b r" aria-expanded={!!open[key]} onClick={() => setOpen(o => ({ ...o, [key]: !o[key] }))}>
                  {open[key] ? 'Rezept schließen' : 'Rezept lesen'}
                </button>}
                {d.page && <a className={d.page.replaces ? 'b r' : 'b'} href={d.page.url}>{d.page.label}</a>}
                <a className="b" href={bl.url} rel={bl.rel}>{bl.label}</a>
                {bl.partner && <small className="pl">Partnerlink</small>}
              </div>
            </div>
            {open[key] && <Recipe r={d.recipe} />}
          </article>
        );
      })}
    </>
  );
}
