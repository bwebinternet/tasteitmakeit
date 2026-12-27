# Taste it. Make it.

Gerichte, die gerade auf Speisekarten stehen – mit eigenem Rezept zum Nachkochen und dem Restaurant, das sie serviert.

## Aufbau
- `data/site.json` – alle Themenseiten (Grundrezept, Gerichte, Restaurants, FAQ). Wird von der Pipeline erzeugt.
- `app/de/[city]/[slug]/` – Vorlage für jede Themenseite, z. B. `/de/muenchen/rosenkohl/`
- `data/gerichte.json` + `app/de/[city]/rezept/[dish]/` – einzelne Gerichte mit eigener Adresse, von Hand gepflegt (z. B. `/de/muenchen/rezept/schwabentopf/`)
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

## Gerichte-Suche (/suche/)

- `pipeline/build_search_index.py` schreibt die Speisekarten-Zeilen nach `public/idx/muenchen/` (manifest + Teildateien).
- Der Worker gleicht diese Dateien alle 10 Minuten mit der D1-Datenbank `tasteitmakeit` ab (nur geänderte Restaurants).
  Die Dateien sind von außen nicht abrufbar (`/idx/*` → 404).
- `/api/search?q=…` sucht per Volltext (FTS5, Trigramme, ohne Umlaut-Unterschiede) und zählt den Suchbegriff anonym.
- `/api/trending` liefert Begriffe mit mind. 2 Suchen und mind. 3 Restaurants; der nächtliche Ablauf „Inhalte erzeugen“
  holt sie über `fetch_search_terms.py` und baut daraus Themenseiten.
- Datenbankschema: `db/schema.sql` (lokal: `npx wrangler d1 execute tasteitmakeit --local --file db/schema.sql`,
  dann `npx wrangler dev --var DEV_SYNC:1` und `/api/_sync` aufrufen).

## Speisekarten crawlen

GitHub → Actions → „Speisekarten crawlen“: crawlt alle Restaurants aus `pipeline/data/osm.json`, die noch fehlen,
ergänzt Buchungslinks und place_ids und baut den Suchindex neu.

## Sprachstruktur

Jede Sprache hat einen eigenen Ordner: `/de/…` (später `/en/…`, `/fr/…`). Die Startseite `/` leitet vorübergehend (302)
auf `/de/` weiter und wird später zur Sprachauswahl (x-default). Alte Adressen ohne `/de/` leitet der Worker dauerhaft (301) um.
