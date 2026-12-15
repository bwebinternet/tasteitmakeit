'use client';
import { useEffect, useMemo, useState } from 'react';

// Startpunkte, falls der Besucher seinen Standort nicht freigibt
export const SPOTS = [
  ['Marienplatz', 48.1374, 11.5755],
  ['Schwabing (Münchner Freiheit)', 48.1622, 11.5865],
  ['Sendling (Harras)', 48.1178, 11.5363],
  ['Neuperlach', 48.1007, 11.6466],
  ['Moosach', 48.1797, 11.5106],
];
// Reihenfolge der Buchungsanbieter; Partnerlinks kommen später über die Daten (booking.affiliateUrl)
const BOOKING = ['thefork', 'opentable', 'quandoo', 'resmio', 'aleno', 'formitable', 'google_reserve'];

export const km = (a, b, c, d) => {
  const t = x => (x * Math.PI) / 180, R = 6371;
  const h = Math.sin(t(c - a) / 2) ** 2 + Math.cos(t(a)) * Math.cos(t(c)) * Math.sin(t(d - b) / 2) ** 2;
  return 2 * R * Math.asin(Math.sqrt(h));
};
const fmtDate = s => s.split('-').reverse().join('.');
const euro = p => p.toFixed(2).replace('.', ',') + ' €';

function bookingLink(r) {
  const b = r.booking || {};
  if (b.affiliateUrl) return { url: b.affiliateUrl, label: 'Tisch reservieren', rel: 'sponsored noopener' };
  const p = BOOKING.find(k => b[k]);
  if (p) return { url: b[p], label: 'Tisch reservieren', rel: 'noopener' };
  return { url: r.website, label: 'Website & reservieren', rel: 'noopener' };
}

// Live-Daten von Google über unsere eigene Server-Funktion (/api/place), der Schlüssel bleibt geheim
export function PlaceInfo({ placeId }) {
  const [p, setP] = useState(null);
  useEffect(() => {
    let alive = true;
    fetch(`/api/place?id=${encodeURIComponent(placeId)}`)
      .then(r => (r.ok ? r.json() : { error: true })).then(j => alive && setP(j)).catch(() => alive && setP({ error: true }));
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

export default function DishList({ dishes }) {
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
      </div>
      {rows.map(({ d, r, key, dist }) => {
        const bl = bookingLink(r);
        return (
          <article className="dish" key={key}>
            <figure>
              {d.image ? <><img src={d.image} alt={d.title} loading="lazy" width="1000" height="753" /><figcaption className="sym">Symbolbild</figcaption></>
                : <div className="noimg" aria-hidden="true" />}
            </figure>
            <div>
              <div className="km">{dist != null ? dist.toFixed(1).replace('.', ',') + ' km' : ''}</div>
              <h3>{d.title}</h3>
              <div className="where"><b>{r.name}</b>{r.address ? <span> · {r.address}</span> : null}</div>
              <p className="card">Auf der Karte: <q>{r.menuName}</q>{r.price ? <> – <b>{euro(r.price)}</b></> : null}</p>
              <div className="note">
                {r.role === 'beilage' ? 'Als Beilage' : 'Im Hauptgericht'} · <a href={r.menuUrl} rel="noopener">Speisekarte</a>, gesehen am {fmtDate(r.seenAt)}
                {r.weekly && <> · <span className="chg">Wochen- oder Tageskarte, kann wechseln</span></>}
              </div>
              {r.placeId && <PlaceInfo placeId={r.placeId} />}
              <div className="acts">
                <button className="b r" aria-expanded={!!open[key]} onClick={() => setOpen(o => ({ ...o, [key]: !o[key] }))}>
                  {open[key] ? 'Rezept schließen' : 'Rezept lesen'}
                </button>
                <a className="b" href={bl.url} rel={bl.rel}>{bl.label}</a>
              </div>
            </div>
            {open[key] && <Recipe r={d.recipe} />}
          </article>
        );
      })}
    </>
  );
}
