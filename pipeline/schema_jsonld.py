#!/usr/bin/env python3
"""
Schritt 6: schema.org-Markup (JSON-LD) für jede Seite aus data/pages.json erzeugen.

Pro Gerichtsseite:  Recipe + ItemList der Restaurants (Restaurant mit Adresse/Geo/Speisekarte) + BreadcrumbList
Pro Keyword-Übersichtsseite:  ItemList aller Gerichtsseiten (Grundlage für das Rezept-Karussell) + BreadcrumbList
Einmal pro Website:  WebSite + Organization (in den Seitenkopf)

Wichtig:
- Google verlangt für Rezept-Rich-Results ein Bild des fertigen Gerichts -> image_url muss gesetzt sein.
- Restaurant-Daten nur aus EIGENEN Daten (OSM + Crawl). Keine Google-Places-Bewertungen ins Markup:
  Places-Inhalte dürfen nicht gespeichert werden, und fremde Bewertungen gehören nicht ins eigene Markup.
- aggregateRating beim Rezept erst setzen, wenn es echte Nutzerbewertungen auf deiner Seite gibt.

Aufruf:
  python3 schema_jsonld.py --pages data/pages.json --base https://www.deine-domain.de --out data/jsonld
"""
import argparse, json, os, re
from datetime import date

SITE_NAME = "Gerichte-Finder München"   # anpassen


def to_min(v):
    """'20', '20 Min.', 20, 20.0, None -> int oder None"""
    if v is None:
        return None
    m = re.search(r"\d+", str(v))
    return int(m.group()) if m else None


def iso_minutes(m):
    return f"PT{m}M" if m else None


def as_text(x):
    """Schritt/Zutat kann String oder Objekt sein ({'text':...}, {'amount':..,'name':..})."""
    if isinstance(x, str):
        return x.strip()
    if isinstance(x, dict):
        for k in ("text", "step", "instruction", "description"):
            if x.get(k):
                return str(x[k]).strip()
        return " ".join(str(x[k]) for k in ("amount", "quantity", "unit", "name", "item", "ingredient") if x.get(k)).strip()
    return str(x).strip()


def flat_ingredients(ing):
    out = []
    for g in ing or []:
        if isinstance(g, dict) and isinstance(g.get("items"), list):
            out += [as_text(i) for i in g["items"]]
        else:
            out.append(as_text(g))
    return [i for i in out if i]


def clean(d):
    """None/leere Werte entfernen, damit der Rich-Results-Test keine Warnungen wirft."""
    if isinstance(d, dict):
        return {k: clean(v) for k, v in d.items() if v not in (None, "", [], {})}
    if isinstance(d, list):
        return [clean(x) for x in d if x not in (None, "", [], {})]
    return d


def site_graph(base):
    return clean({"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "@id": f"{base}/#website", "url": base, "name": SITE_NAME, "inLanguage": "de-DE",
         "publisher": {"@id": f"{base}/#org"}},
        {"@type": "Organization", "@id": f"{base}/#org", "name": SITE_NAME, "url": base,
         "logo": f"{base}/logo.png"},
    ]})


def restaurant_node(r):
    addr = r.get("address") or ""
    m = re.match(r"(.*?)\s+(\d{5})\s+(.*)$", addr)
    return {
        "@type": "Restaurant",
        "name": r["name"],
        "url": r.get("website"),
        "address": {"@type": "PostalAddress", "streetAddress": m.group(1) if m else addr,
                    "postalCode": m.group(2) if m else None, "addressLocality": m.group(3) if m else "München",
                    "addressCountry": "DE"},
        "geo": {"@type": "GeoCoordinates", "latitude": r.get("lat"), "longitude": r.get("lon")},
        "hasMenu": r.get("menu_url"),
        # Das konkrete Gericht auf der Karte dieses Restaurants
        "makesOffer": {"@type": "Offer", "itemOffered": {"@type": "MenuItem", "name": r.get("menu_name")},
                       "price": r.get("price"), "priceCurrency": "EUR" if r.get("price") else None},
    }


def dish_graph(base, kw_page, dish):
    rec = dish.get("recipe") or {}
    if "_prompt" in rec:          # Probelauf ohne KI
        rec = {}
    url = f'{base}/{kw_page["slug"]}/{dish["slug"]}/'
    prep, cook = to_min(rec.get("prep_minutes")), to_min(rec.get("cook_minutes"))
    ingredients = flat_ingredients(rec.get("ingredients"))
    steps = [as_text(x) for x in (rec.get("steps") or [])]
    recipe = {
        "@type": "Recipe", "@id": url + "#recipe", "name": rec.get("title") or dish["title"],
        "description": rec.get("intro"),
        "image": dish.get("image_urls") or ([dish["image_url"]] if dish.get("image_url") else None),
        "author": {"@id": f"{base}/#org"},
        "datePublished": dish.get("published") or date.today().isoformat(),
        "prepTime": iso_minutes(prep), "cookTime": iso_minutes(cook),
        "totalTime": iso_minutes((prep or 0) + (cook or 0)) if (prep or cook) else None,
        "recipeYield": "4 Portionen",
        "recipeCategory": rec.get("category", "Hauptgericht"),
        "recipeCuisine": rec.get("cuisine", "Bayerisch"),
        "keywords": kw_page["keyword"].replace(" rezepte", "").replace(" rezept", ""),
        "recipeIngredient": ingredients,
        "recipeInstructions": [{"@type": "HowToStep", "position": i + 1, "text": re.sub(r"^(schritt\s*\d+[:.]\s*)", "", s, flags=re.I)}
                               for i, s in enumerate(t for t in steps if t)],
        "mainEntityOfPage": url,
    }
    restaurants = {"@type": "ItemList", "@id": url + "#restaurants",
                   "name": f'Restaurants in München und Umgebung mit {dish["title"]}',
                   "itemListElement": [{"@type": "ListItem", "position": i + 1, "item": restaurant_node(r)}
                                       for i, r in enumerate(dish["restaurants"])]}
    crumbs = {"@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Start", "item": base + "/"},
        {"@type": "ListItem", "position": 2, "name": kw_page["keyword"].title(), "item": f'{base}/{kw_page["slug"]}/'},
        {"@type": "ListItem", "position": 3, "name": dish["title"], "item": url}]}
    return clean({"@context": "https://schema.org", "@graph": [recipe, restaurants, crumbs]})


def hub_graph(base, kw_page):
    url = f'{base}/{kw_page["slug"]}/'
    return clean({"@context": "https://schema.org", "@graph": [
        {"@type": "ItemList", "@id": url + "#rezepte",
         "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": f'{url}{d["slug"]}/'}
                             for i, d in enumerate(kw_page["dishes"])]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Start", "item": base + "/"},
            {"@type": "ListItem", "position": 2, "name": kw_page["keyword"].title(), "item": url}]},
    ]})


def check(graph):
    """Kurzer Selbsttest gegen die Google-Pflichtfelder für Rezepte."""
    warn = []
    for n in graph["@graph"]:
        if n["@type"] == "Recipe":
            if not n.get("image"):
                warn.append("Recipe ohne image -> kein Rich Result möglich")
            if not n.get("recipeIngredient") or not n.get("recipeInstructions"):
                warn.append("Recipe ohne Zutaten/Schritte")
    return warn


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", default="data/pages.json")
    ap.add_argument("--base", required=True)
    ap.add_argument("--out", default="data/jsonld")
    a = ap.parse_args()
    base = a.base.rstrip("/")
    os.makedirs(a.out, exist_ok=True)
    json.dump(site_graph(base), open(f"{a.out}/_site.json", "w"), ensure_ascii=False, indent=1)
    errors = 0
    for kw, p in json.load(open(a.pages)).items():
        if not p.get("slug"):
            p["slug"] = re.sub(r"[^a-z0-9]+", "-", kw.lower()).strip("-") or "rezepte"
        if not p.get("dishes"):
            continue
        json.dump(hub_graph(base, p), open(f'{a.out}/{p["slug"]}.json', "w"), ensure_ascii=False, indent=1)
        for d in p["dishes"]:
            try:
                g = dish_graph(base, p, d)
            except Exception as e:
                errors += 1
                print(f'FEHLER bei {kw} / {d.get("title")}: {type(e).__name__}: {e}')
                continue
            json.dump(g, open(f'{a.out}/{p["slug"]}__{d["slug"]}.json', "w"), ensure_ascii=False, indent=1)
            for w in check(g):
                print(f'WARNUNG {d["slug"]}: {w}')
    print("JSON-LD geschrieben nach", a.out, f"({errors} Fehler)" if errors else "")


if __name__ == "__main__":
    main()
