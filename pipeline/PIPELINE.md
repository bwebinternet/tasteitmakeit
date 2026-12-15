# Gerichte-Finder – Pilot München

## Ablauf
```bash
pip install requests beautifulsoup4 --break-system-packages   # pdftotext (poppler-utils) muss installiert sein

# 1. Restaurants mit Website aus OpenStreetMap (München, Bounding Box)
curl -s --data-urlencode 'data=[out:json][timeout:90];(nwr["amenity"="restaurant"]["website"](48.06,11.36,48.25,11.72);nwr["amenity"="restaurant"]["contact:website"](48.06,11.36,48.25,11.72););out center tags;' \
  https://maps.mail.ru/osm/tools/overpass/api/interpreter > data/osm.json

# 2. Speisekarten crawlen (robots.txt wird beachtet, HTML + PDF)
python3 crawl_menus.py --cuisine bavarian,regional,german --limit 80
#    ohne --cuisine und mit --limit 2000 = alle Münchner Restaurants

# 3. Gerichte erkennen und zuordnen
python3 extract_dishes.py            # Katalog-Modus (dish_catalog.json), kostenlos
python3 extract_dishes.py --llm      # Claude-Modus: erkennt ALLE Gerichte, braucht ANTHROPIC_API_KEY

# 4. Google place_id ergänzen (nur die ID wird gespeichert)
GOOGLE_MAPS_API_KEY=... python3 add_place_ids.py
```

## Dateien
- `data/osm.json` – 1.842 Münchner Restaurants mit Website (OSM, Lizenz ODbL → Quellenangabe nötig)
- `data/menus/*.json` – je Restaurant: Name, Adresse, Koordinaten, Website, Karten-URL, Kartentext
- `data/dishes.json` – je Gericht: alle Restaurants mit Kartenzeile, Preis, Koordinaten, Quelle, Datum
- `dish_catalog.json` – kanonische Gerichte mit Synonym-Mustern (beliebig erweiterbar)

## Vor dem Livebetrieb
- In `crawl_menus.py` beim User-Agent eine echte Kontaktadresse eintragen
- Monatlich neu crawlen, „zuletzt gesehen am“ auf der Seite anzeigen
- OSM-Quellenangabe („© OpenStreetMap-Mitwirkende“) auf der Seite

## Neu: Trend-Keywords → Rezeptseiten → Restaurants (auch Beilagen)
```bash
# 0. Rezept-Keywords aus Google Trends (verwandte Suchanfragen, 2 Ebenen tief)
SERPAPI_KEY=... python3 trends_keywords.py --seed rezepte --seed "rosenkohl rezepte" --depth 2 --timeframe "today 1-m"
#    ohne SERPAPI_KEY wird pytrends genutzt (vom eigenen Rechner meist ok, von Servern oft Fehler 429)

# 3b. Keywords in den Speisekarten suchen – als Hauptgericht oder als Beilage
python3 match_keywords.py                       # nimmt data/trend_keywords.json
python3 match_keywords.py --kw "rosenkohl mit speck" --kw "rotkohl mit apfel"   # einzelne Keywords testen
```
- Füllwörter („rezept“, „mit“, „einfach“ …) werden entfernt, übrig bleiben die Kernbegriffe
- Regionale Synonyme in `match_keywords.py` (SYN): Rotkohl = Blaukraut, Kartoffelpuffer = Reiberdatschi, Pilze = Schwammerl …
- Gesucht wird in Gerichtszeile + nächster Zeile, damit „Hirschragout · Spätzle · Speckrosenkohl“ zählt
- Ergebnis: `data/keyword_matches.json` (Testlauf: `data/keyword_matches_test.json`)

## Neu: Keyword → echte Gerichte → Rezepte → Restaurants
```bash
python3 match_keywords.py                         # Keywords in Speisekarten finden (speichert Kontext)
python3 build_dish_pages.py --dry-run             # Struktur + Prompts prüfen, ohne KI-Kosten
ANTHROPIC_API_KEY=... python3 build_dish_pages.py --min-restaurants 1
```
Ergebnis `data/pages.json`: pro Keyword eine Übersichtsseite → mehrere echte Gerichte (zusammengefasst über
Restaurants) → je Gericht ein eigenes KI-Rezept + Restaurantliste mit Kartenname, Preis, Rolle (Hauptgericht/Beilage).

## Neu: schema.org (JSON-LD)
```bash
python3 schema_jsonld.py --pages data/pages.json --base https://www.deine-domain.de --out data/jsonld
```
- Gerichtsseite: `Recipe` + `ItemList` der Restaurants (`Restaurant` mit Adresse, Geo, Speisekarten-Link, Gericht als `MenuItem` mit Preis) + `BreadcrumbList`
- Keyword-Übersicht: `ItemList` aller Gerichtsseiten (für das Rezept-Karussell) + `BreadcrumbList`
- `_site.json`: `WebSite` + `Organization` einmal in den Seitenkopf
- Pflicht für Rezept-Rich-Results: Bild des fertigen Gerichts (`image_url` je Gericht) – das Skript warnt, wenn es fehlt
- Keine Google-Bewertungen ins Markup; `aggregateRating` erst bei echten Bewertungen auf der eigenen Seite
- Vor dem Livegang jede Vorlage einmal im Google Rich Results Test prüfen

## Neu: Buchungssysteme erkennen + Partnerlinks
```bash
python3 detect_booking.py      # findet OpenTable/TheFork/Quandoo/resmio/aleno … auf den Restaurant-Websites
```
- `links.py` -> `booking_link(restaurant)`: Partnerlink, wenn in `affiliate_config.json` eine Vorlage hinterlegt ist,
  sonst direkter Buchungslink, sonst Website
- Nach Freischaltung bei AWIN (TheFork) bzw. Partnerize (OpenTable) nur die `template` in `affiliate_config.json` eintragen
- Hinweis: Restaurants, die bei TheFork gelistet sind, aber keinen Button auf ihrer Website haben, werden so nicht erkannt.
  Die echte Abdeckung ist also höher – später per Abgleich mit dem TheFork-Produktfeed bzw. der OpenTable-Restaurantliste.
