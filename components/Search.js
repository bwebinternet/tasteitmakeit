'use client';
import { useEffect, useMemo, useState } from 'react';
import { SPOTS, km, PlaceInfo, useSort, SortSelect } from './DishList';
import { bookingLink } from '../lib/links';

const PAGE = 10; // Google-Daten nur für sichtbare Einträge laden (Kosten)
const EXAMPLES = ['Rouladen', 'Schweinsbraten', 'Kaiserschmarrn', 'Käsespätzle', 'Ramen', 'Tafelspitz'];
const fold = s => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');

export function SearchBox({ autoFocus = false, big = false, defaultValue = '' }) {
  return (
    <form action="/de/suche/" method="get" role="search" className={big ? 'qs big' : 'qs'}>
      <label className="vh" htmlFor={big ? 'q-big' : 'q'}>Gericht suchen</label>
      <input id={big ? 'q-big' : 'q'} name="q" type="search" defaultValue={defaultValue} autoFocus={autoFocus}
        placeholder="Gericht suchen, z. B. Rouladen" autoComplete="off" minLength={3} maxLength={60} required />
      <button type="submit">Suchen</button>
    </form>
  );
}

export function Examples() {
  return (
    <div className="chips">
      {EXAMPLES.map(e => <a key={e} href={`/de/suche/?q=${encodeURIComponent(e)}`}>{e}</a>)}
    </div>
  );
}

export default function Search({ topics }) {
  const [q, setQ] = useState('');
  const [data, setData] = useState(null);
  const [state, setState] = useState('idle'); // idle | loading | done | error
  const [from, setFrom] = useState(SPOTS[0]);
  const [geoMsg, setGeoMsg] = useState('');
  const [shown, setShown] = useState(PAGE);

  useEffect(() => {
    const v = new URLSearchParams(location.search).get('q') || '';
    setQ(v);
    if (v.trim().length < 3) return;
    setState('loading');
    fetch(`/api/search?q=${encodeURIComponent(v)}`)
      .then(r => (r.ok ? r.json() : Promise.reject(r.status)))
      .then(j => { setData(j); setState('done'); })
      .catch(() => setState('error'));
  }, []);

  const rows = useMemo(() => (data?.results || [])
    .map(r => ({ ...r, dist: km(from[1], from[2], r.lat, r.lon) }))
    .sort((a, b) => a.dist - b.dist), [data, from]);

  const sort = useSort(rows, r => r.placeId);

  // Gibt es zu dem Begriff schon eine Themenseite mit Rezept?
  const topic = useMemo(() => {
    const t = fold(data?.term || '');
    if (t.length < 3) return null;
    return topics.find(x => [x.keyword, ...(x.variants || []), x.slug].some(k => {
      const f = fold(k || '').replace(/ rezepte?$/, '');
      return f && (f.includes(t) || t.includes(f));
    })) || null;
  }, [data, topics]);

  const locate = () => {
    if (!navigator.geolocation) return setGeoMsg('Standort wird von deinem Browser nicht unterstützt.');
    setGeoMsg('Standort wird ermittelt …');
    navigator.geolocation.getCurrentPosition(
      pos => { setFrom(['Dein Standort', pos.coords.latitude, pos.coords.longitude]); setGeoMsg(''); setShown(PAGE); },
      () => setGeoMsg('Standort nicht freigegeben – wähle einen Startpunkt.'),
      { enableHighAccuracy: false, timeout: 8000, maximumAge: 600000 },
    );
  };

  return (
    <>
      <section className="hd"><div className="w">
        <div className="kick">Suche · Münchner Speisekarten</div>
        <h1>{q ? <>„{q}“ in München</> : 'Welches Gericht suchst du?'}</h1>
        <div style={{ marginTop: 26 }}><SearchBox defaultValue={q} big autoFocus={!q} /></div>
        {!q && <Examples />}
      </div></section>

      {q && <section className="sec dishes"><div className="w">
        {topic && (
          <a className="topic" href={`/de/${topic.city}/${topic.slug}/`}>
            <span className="kick">Rezept &amp; Hintergrund</span>
            <b>{topic.title}</b>
            <span>Zum Nachkochen, mit allen Restaurants →</span>
          </a>
        )}
        {state === 'loading' && <p className="intro">Speisekarten werden durchsucht …</p>}
        {state === 'error' && <p className="intro">Die Suche ist gerade nicht erreichbar. Bitte versuch es gleich noch einmal.</p>}
        {state === 'done' && !rows.length && (
          <div className="intro">
            <p>Auf den Münchner Speisekarten, die wir kennen, haben wir „{q}“ gerade nicht gefunden.
              Probier eine andere Schreibweise oder einen einzelnen Begriff (z. B. „Roulade“ statt „Rinderrouladen mit Rotkohl“).</p>
            <p>Wir merken uns, wonach gesucht wird, und nehmen beliebte Gerichte in die nächste Runde auf.</p>
            <Examples />
          </div>
        )}
        {state === 'done' && rows.length > 0 && <>
          <div className="bar ui">
            <b>{rows.length} {rows.length === 1 ? 'Restaurant' : 'Restaurants'}</b>
            <label htmlFor="from">Entfernung ab</label>
            <select id="from" value={from[0]} onChange={e => { setFrom(SPOTS.find(s => s[0] === e.target.value) || from); setShown(PAGE); }}>
              {from[0] === 'Dein Standort' && <option>Dein Standort</option>}
              {SPOTS.map(s => <option key={s[0]}>{s[0]}</option>)}
            </select>
            <button type="button" onClick={locate}>Meinen Standort verwenden</button>
            {geoMsg && <small>{geoMsg}</small>}
            <span className="sep" /><SortSelect sort={sort} />
          </div>
          {sort.sorted.slice(0, shown).map(r => (
            <article className="res" key={r.id}>
              <div className="km">{r.dist.toFixed(1).replace('.', ',')} km</div>
              <h3>{r.name}</h3>
              {r.address && <div className="where"><span>{r.address}</span></div>}
              <ul className="lines">{r.lines.map(l => <li key={l}><q>{l}</q></li>)}</ul>
              <div className="note">Von der Speisekarte · Karten ändern sich, bitte vorher prüfen</div>
              {r.placeId && <PlaceInfo placeId={r.placeId} />}
              <div className="acts">
                {r.menuUrl && <a className="b" href={r.menuUrl} rel="noopener">Speisekarte</a>}
                {(() => { const bl = bookingLink(r); return <>
                  <a className="b r" href={bl.url} rel={bl.rel}>{bl.label}</a>
                  {bl.partner && <small className="pl">Partnerlink</small>}
                </>; })()}
              </div>
            </article>
          ))}
          {shown < rows.length && (
            <div className="acts" style={{ marginTop: 28 }}>
              <button className="b" type="button" onClick={() => setShown(s => s + PAGE)}>Weitere {Math.min(PAGE, rows.length - shown)} anzeigen</button>
            </div>
          )}
        </>}
      </div></section>}
    </>
  );
}
