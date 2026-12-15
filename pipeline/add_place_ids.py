#!/usr/bin/env python3
"""
Schritt 4: Für jedes gecrawlte Restaurant die Google place_id suchen und speichern.
Gespeichert wird NUR die place_id (laut Google-Richtlinien dauerhaft erlaubt).
Bewertung, Öffnungszeiten, Fotos etc. werden später live auf der Seite geladen.

Benötigt: GOOGLE_MAPS_API_KEY mit aktivierter "Places API (New)".
Field-Mask nur "places.id" -> günstigste Abrechnungsstufe der Text Search.
"""
import glob, json, os, sys, time
import requests

KEY = os.environ.get("GOOGLE_MAPS_API_KEY")
if not KEY:
    sys.exit("GOOGLE_MAPS_API_KEY fehlt")

for f in sorted(glob.glob("data/menus/*.json")):
    r = json.load(open(f))
    if r.get("place_id") or r.get("place_checked") or r.get("status") != "ok":
        continue
    body = {"textQuery": f'{r["name"]} {r["address"] or "München"}',
            "locationBias": {"circle": {"center": {"latitude": r["lat"], "longitude": r["lon"]}, "radius": 150.0}},
            "maxResultCount": 1}
    resp = requests.post("https://places.googleapis.com/v1/places:searchText", json=body, timeout=15,
                         headers={"X-Goog-Api-Key": KEY, "X-Goog-FieldMask": "places.id"})
    if resp.status_code != 200:
        print("Fehler", resp.status_code, resp.text[:200]); time.sleep(2); continue
    places = resp.json().get("places", [])
    r["place_id"] = places[0]["id"] if places else None
    r["place_checked"] = time.strftime("%Y-%m-%d")
    json.dump(r, open(f, "w"), ensure_ascii=False, separators=(",", ":"))
    print(r["name"], "->", r["place_id"])
    time.sleep(0.1)
