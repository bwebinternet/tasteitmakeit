# Taste it. Make it.

Gerichte, die gerade auf Speisekarten stehen – mit eigenem Rezept zum Nachkochen und dem Restaurant, das sie serviert.

## Aufbau
- `data/site.json` – alle Themenseiten (Grundrezept, Gerichte, Restaurants, FAQ). Wird von der Pipeline erzeugt.
- `app/de/[city]/[slug]/` – Vorlage für jede Themenseite, z. B. `/de/muenchen/rosenkohl/`
- `components/DishList.js` – Entfernung, Standort, Rezepte aufklappen, Buchungsknopf, Google-Live-Daten
- `functions/api/place.js` – Cloudflare-Funktion für Google Places (Schlüssel bleibt geheim, 6 h Cache)
- `public/img/<stadt>/<thema>/` – Fotos (Higgsfield, als Symbolbild gekennzeichnet)
- `pipeline/` – Python-Skripte: Speisekarten crawlen, Trend-Keywords, Gerichte erkennen, Rezepte, schema.org

## Lokal
```bash
npm install
npm run dev          # http://localhost:3000
npx next build       # statischer Export nach ./out
```

## Cloudflare Workers (Workers Builds, verbunden mit GitHub)
- Build-Befehl: `npx next build`
- Deploy-Befehl: `npx wrangler deploy` (liest `wrangler.jsonc`)
- Statische Seiten kommen aus `out/`, `/api/place` läuft über `worker/index.js`
- Laufzeit-Secret im Worker (Settings → „Runtime variables and secrets“, Typ Secret, danach Deploy): `GOOGLE_MAPS_API_KEY`
- Build-Variable: `NODE_VERSION=22`

## Vor dem Livegang
- Impressum ergänzen (Registergericht, HRB, USt-IdNr.) – `app/impressum/page.js`
- Datenschutzerklärung einsetzen – `app/datenschutz/page.js`
- Google-Schlüssel in der Cloud Console auf „Places API (New)“ beschränken
