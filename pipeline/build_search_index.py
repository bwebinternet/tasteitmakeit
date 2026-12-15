#!/usr/bin/env python3
"""
Baut den Suchindex für die Gerichte-Suche: public/idx/muenchen/manifest.json + c000.json …

Pro Restaurant: Name, Lage, Links, place_id und die Zeilen der Speisekarte, die nach
einem Gericht aussehen (keine Cookie-Texte, Navigation, Öffnungszeiten …).
Der Cloudflare-Worker liest die Dateien per Zeitplan und schreibt geänderte Restaurants
in die D1-Datenbank (Volltextsuche). Die Dateien selbst sind von außen nicht abrufbar.

Aufruf: python3 build_search_index.py [--menus data/menus] [--out ../public/idx/muenchen]
"""
import argparse, glob, hashlib, json, os, re, shutil, time

from match_keywords import BOILER

PROVIDER_ORDER = ["thefork", "opentable", "quandoo", "resmio", "aleno", "formitable", "google_reserve"]
NOISE = re.compile(r"(©|copyright|instagram|facebook|telefon|tel\.|e-mail|@|www\.|https?:|anfahrt|"
                   r"parkpl|uhr\b|montag|dienstag|mittwoch|donnerstag|freitag|samstag|sonntag|"
                   r"ruhetag|allergen|zusatzstoff|mwst|inkl\.|preise in|alle preise|warenkorb|"
                   r"akzeptieren|einstellungen|mehr erfahren|weiterlesen|startseite|kontakt)", re.I)
LETTERS = re.compile(r"[A-Za-zÄÖÜäöüß]{3,}")
PRICE_ONLY = re.compile(r"^[\d\s.,€$-]+$")


def dish_lines(text, limit=500):
    seen, out = set(), []
    for raw in text.splitlines():
        l = re.sub(r"\s{2,}", " ", raw).strip(" •·-–|*\t")
        if not (4 <= len(l) <= 140) or PRICE_ONLY.match(l) or not LETTERS.search(l):
            continue
        if BOILER.search(l) or NOISE.search(l) or len(l.split()) > 20:
            continue
        key = l.lower()
        if key in seen:
            continue
        seen.add(key)
        # Beschreibungszeile ("mit Blaukraut und Knödel") an das Gericht davor hängen
        if out and (l[0].islower() or re.match(r"(mit|dazu|an|auf|in|und|serviert) ", l)) and len(out[-1]) < 120:
            out[-1] = f"{out[-1]} – {l}"[:220]
            continue
        out.append(l)
        if len(out) >= limit:
            break
    return out


def num_id(oid):
    t, i = oid.split("_")
    return int(i) * 3 + {"node": 0, "way": 1, "relation": 2}[t]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--menus", default="data/menus")
    ap.add_argument("--out", default="../public/idx/muenchen")
    ap.add_argument("--chunk", type=int, default=40)
    a = ap.parse_args()
    recs = []
    for f in sorted(glob.glob(os.path.join(a.menus, "*.json"))):
        m = json.load(open(f))
        if m.get("status") != "ok" or not m.get("text") or not m.get("lat"):
            continue
        dl = dish_lines(m["text"])
        if len(dl) < 5:  # Startseite ohne Karte -> nicht durchsuchbar
            continue
        bk = m.get("booking") or {}
        rec = {"id": m["osm_id"], "n": num_id(m["osm_id"]), "name": m.get("name") or "",
               "lat": round(m["lat"], 5), "lon": round(m["lon"], 5), "address": m.get("address") or "",
               "website": m.get("website") or "", "menuUrl": (m.get("sources") or [""])[0],
               "placeId": m.get("place_id") or "",
               "booking": next((bk[p] for p in PROVIDER_ORDER if bk.get(p)), ""),
               "body": "\n".join(dl)}
        rec["hash"] = hashlib.sha1(json.dumps(rec, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]
        recs.append(rec)
    if os.path.isdir(a.out):
        shutil.rmtree(a.out)
    os.makedirs(a.out)
    manifest = {"city": "muenchen", "updated": time.strftime("%Y-%m-%d"), "chunks": [], "items": []}
    for c in range(0, len(recs), a.chunk):
        name = f"c{c // a.chunk:03d}.json"
        json.dump(recs[c:c + a.chunk], open(os.path.join(a.out, name), "w"), ensure_ascii=False, separators=(",", ":"))
        manifest["chunks"].append(name)
        manifest["items"] += [[r["id"], r["hash"], c // a.chunk] for r in recs[c:c + a.chunk]]
    json.dump(manifest, open(os.path.join(a.out, "manifest.json"), "w"), separators=(",", ":"))
    size = sum(os.path.getsize(os.path.join(a.out, f)) for f in os.listdir(a.out))
    print(f"Suchindex: {len(recs)} Restaurants, {sum(r['body'].count(chr(10)) + 1 for r in recs)} Zeilen, "
          f"{len(manifest['chunks'])} Dateien, {size / 1e6:.1f} MB -> {a.out}")


if __name__ == "__main__":
    main()
