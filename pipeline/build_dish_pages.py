#!/usr/bin/env python3
"""
Schritt 5: Keyword -> echte Gerichte auf den Speisekarten -> Rezepte -> Restaurants.

Stufe 1 (KI, pro Treffer):  Aus dem Speisekarten-Ausschnitt das vollständige Gericht herauslösen,
                            in dem das Keyword vorkommt (inkl. Beilagen), plus allgemeiner Gerichtstitel.
                            "Hirschragout · Haselnussspätzle · Speckrosenkohl" -> "Hirschragout mit Spätzle und Speck-Rosenkohl"
Stufe 2 (Code):             Gleiche Gerichte über mehrere Restaurants zusammenfassen (Titel-Normalisierung).
Stufe 3 (KI, pro Gericht):  Eigenes Rezept schreiben – inspiriert vom Gericht, nicht das Originalrezept des Restaurants.

Ergebnis: data/pages.json  -> pro Keyword eine Übersichtsseite mit mehreren Gerichten,
          jedes Gericht mit Rezept + den Restaurants, die es auf der Karte haben.

Aufruf:
  python3 build_dish_pages.py --dry-run           # ohne KI: zeigt Struktur und die Prompts
  ANTHROPIC_API_KEY=... python3 build_dish_pages.py
"""
from concurrent.futures import ThreadPoolExecutor
import argparse, json, os, re, unicodedata

MODEL_EXTRACT = os.environ.get("MODEL_EXTRACT", "claude-haiku-5-5")
MODEL_RECIPE = os.environ.get("MODEL_RECIPE", "claude-sonnet-5-5")

EXTRACT_PROMPT = """Ausschnitt aus der Speisekarte von „{restaurant}“:
---
{context}
---
Das Suchwort ist „{keyword}“. Finde das EINE Gericht, in dem es vorkommt (als Hauptbestandteil oder Beilage).
Antworte nur mit JSON:
{{"menu_name": "Gericht so wie auf der Karte, inkl. Beilagen, ohne Preis/Allergene",
  "title": "allgemeiner deutscher Gerichtstitel, z.B. 'Hirschragout mit Spätzle und Speck-Rosenkohl'",
  "main": "Hauptkomponente, z.B. 'Hirschragout'",
  "role": "hauptgericht" oder "beilage",
  "price": Zahl oder null,
  "valid": true/false (false, wenn kein echtes Gericht erkennbar ist, z.B. Werbetext, Navigation, Allergen-Liste),
  "matches_keyword": true/false (passt das Gericht wirklich zum Suchwort? Beispiele für false:
      'Pfannkuchensuppe' bei 'kuchen', 'Flammkuchen' bei 'kuchen', 'Reiberdatschi' bei 'reis')}}"""

RECIPE_PROMPT = """Schreibe ein eigenes, alltagstaugliches Rezept für „{title}“ für 4 Personen.
Das Gericht steht so oder ähnlich auf Münchner Speisekarten, z.B.: {examples}.
Der Schwerpunkt liegt auf „{keyword}“ – diesen Teil besonders ausführlich erklären.
Nicht behaupten, es sei das Originalrezept eines Restaurants.
In Texten keine doppelten Anführungszeichen verwenden, stattdessen „…“.
Antworte nur mit JSON:
{{"title": ..., "intro": "2-3 Sätze", "prep_minutes": Zahl, "cook_minutes": Zahl, "difficulty": "leicht|mittel|anspruchsvoll",
  "ingredients": [{{"group": "z.B. Rosenkohl mit Speck", "items": ["500 g Rosenkohl", ...]}}],
  "steps": ["..."], "tips": ["..."], "faq": [{{"q": ..., "a": ...}}],
  "seo_title": "max 60 Zeichen", "meta_description": "max 155 Zeichen"}}"""


GENERIC = re.compile(r"\b(gemüse rezept|vegetarisch\w*|vegan\w*|ohne fleisch|fleischlos\w*|gesund\w*|schnell\w*|einfach\w*|leicht\w*|"
                     r"back rezepte|backen|kuchen rezept|essen|abendbrot|abendessen|mittagessen|rezeptideen|"
                     r"low carb|kalorien|diät|kinder|resteverwertung|party|fingerfood|weihnacht|silvester)\b", re.I)


def slug(s):
    s = unicodedata.normalize("NFKD", s.lower().replace("ß", "ss").replace("ä", "ae").replace("ö", "oe").replace("ü", "ue"))
    return re.sub(r"[^a-z0-9]+", "-", s.encode("ascii", "ignore").decode()).strip("-")


def norm_title(t):
    """Für das Zusammenfassen: Reihenfolge/Füllwörter egal, Plural tolerant."""
    words = re.findall(r"[a-zäöüß]+", t.lower())
    words = [re.sub(r"(en|n|e|s)$", "", w) for w in words if w not in {"mit", "und", "an", "auf", "in", "vom", "dazu"}]
    return " ".join(sorted(set(words)))


FALLBACK_MODELS = ["claude-haiku-5-5", "claude-sonnet-5-5", "claude-haiku-4-5", "claude-sonnet-4-5"]
_dead_models = set()


def parse_json(raw):
    """JSON aus der KI-Antwort holen – auch mit ```json-Rahmen, Text davor/danach,
    typografischen Anführungszeichen oder Komma vor der schließenden Klammer."""
    raw = re.sub(r"```(?:json)?", "", raw)
    start = raw.find("{")
    end = raw.rfind("}")
    if start < 0 or end < start:
        raise ValueError(f"kein JSON in der Antwort: {raw[:200]!r}")
    chunk = raw[start:end + 1]
    for attempt in (chunk, re.sub(r",\s*([}\]])", r"\1", chunk)):
        try:
            return json.loads(attempt)
        except json.JSONDecodeError:
            continue
    try:  # letzte Rettung: kaputtes JSON reparieren (z.B. Anführungszeichen im Text)
        import json_repair
        return json_repair.loads(chunk)
    except Exception:
        raise ValueError(f"JSON nicht lesbar: {chunk[:200]!r}")


def ask(client, model, prompt, max_tokens):
    """Ruft Claude auf. Gibt es das Modell im Konto nicht, wird automatisch das nächste probiert."""
    candidates = [model] + [m for m in FALLBACK_MODELS if m != model]
    last = None
    for m in candidates:
        if m in _dead_models:
            continue
        try:
            msg = client.messages.create(model=m, max_tokens=max_tokens,
                                         messages=[{"role": "user", "content": prompt}])
        except Exception as e:
            name = type(e).__name__
            if name in ("NotFoundError", "PermissionDeniedError") or "model" in str(e).lower():
                print(f"   Modell {m} nicht verfügbar ({name}) – nehme das nächste")
                _dead_models.add(m)
                last = e
                continue
            raise
        raw = "".join(getattr(b, "text", "") for b in msg.content)
        if msg.stop_reason == "max_tokens":
            raise ValueError(f"Antwort abgeschnitten (max_tokens={max_tokens})")
        out = parse_json(raw)
        if isinstance(out, list):  # manchmal kommt das Objekt in eine Liste verpackt zurück
            out = next((x for x in out if isinstance(x, dict)), {})
        return out
    raise last or RuntimeError("kein Modell verfügbar")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--matches", default="data/keyword_matches.json")
    ap.add_argument("--out", default=None, help="Standard: data/pages.json bzw. data/pages_dryrun.json beim Probelauf")
    ap.add_argument("--only", action="append", help="nur dieses Keyword verarbeiten (mehrfach möglich)")
    ap.add_argument("--max-hits", type=int, default=40, help="max. Restaurant-Treffer pro Keyword an die KI (Kosten)")
    ap.add_argument("--new-only", action="store_true", help="Keywords überspringen, die es schon in data/pages*.json oder auf der Website gibt")
    ap.add_argument("--max-keywords", type=int, default=0, help="höchstens so viele Keywords (die mit den meisten Restaurants zuerst)")
    ap.add_argument("--min-restaurants-kw", type=int, default=3, help="Keyword nur, wenn es mindestens so viele Restaurant-Treffer hat")
    ap.add_argument("--max-restaurants-kw", type=int, default=250, help="Keyword überspringen, wenn es mehr Treffer hat (zu allgemein)")
    ap.add_argument("--min-restaurants", type=int, default=1, help="Gericht erst ab so vielen Restaurants aufnehmen")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--workers", type=int, default=6, help="gleichzeitige KI-Anfragen")
    ap.add_argument("--max-dishes", type=int, default=10, help="höchstens so viele Gerichte (mit Rezept) pro Keyword")
    a = ap.parse_args()
    a.out = a.out or ("data/pages_dryrun.json" if a.dry_run else "data/pages.json")
    matches = json.load(open(a.matches))
    client = None
    if not a.dry_run:
        import anthropic
        client = anthropic.Anthropic()

    pages, recipes_ok = {}, 0
    items = [(k, m) for k, m in matches.items() if m["restaurants"]]
    if a.only:
        items = [(k, m) for k, m in items if k in a.only]
    if a.new_only:
        import glob as _g
        known = set()
        for f in _g.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "pages*.json")):
            known |= set(json.load(open(f)))
        site_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "site.json")
        if os.path.exists(site_file):
            known |= {t["keyword"] for t in json.load(open(site_file))["topics"]}
        blocked_file = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "blocked_keywords.json")
        if os.path.exists(blocked_file):  # bewusst entfernte Themen nicht neu erzeugen
            known |= set(json.load(open(blocked_file)))
        items = [(k, m) for k, m in items if k not in known]
    items = [(k, m) for k, m in items if len(m["restaurants"]) >= a.min_restaurants_kw]
    # Zu allgemeine Keywords ergeben beliebige Sammelseiten (Lachs auf der Seite „ohne Fleisch“) -> überspringen
    generic = [k for k, m in items if GENERIC.search(k) or len(m["restaurants"]) > a.max_restaurants_kw]
    if generic:
        print("zu allgemein, übersprungen:", ", ".join(generic))
    items = [(k, m) for k, m in items if k not in generic]
    items.sort(key=lambda x: -len(x[1]["restaurants"]))
    if a.max_keywords:
        items = items[: a.max_keywords]
    print("Keywords in diesem Lauf:", ", ".join(k for k, _ in items) or "keine")
    for kw, m in items:
        dishes, skipped = {}, 0
        hits = m["restaurants"][: a.max_hits]

        def extract(h):
            p = EXTRACT_PROMPT.format(restaurant=h["name"], context=h["context"], keyword=kw)
            if a.dry_run:
                return h, {"menu_name": h["menu_line"][:90], "title": h["menu_line"][:60], "main": "",
                           "role": h["type"].lower(), "price": None, "valid": True}
            try:
                return h, ask(client, MODEL_EXTRACT, p, 4000)
            except Exception as e:
                print(f"   Extraktion fehlgeschlagen ({h['name']}): {type(e).__name__}: {str(e)[:250]}")
                return h, None

        with ThreadPoolExecutor(a.workers) as ex:
            extracted = list(ex.map(extract, hits))
        for h, d in extracted:
            if d is None:
                continue
            if not d.get("valid") or d.get("matches_keyword") is False:
                skipped += 1
                continue
            key = norm_title(d["title"])
            g = dishes.setdefault(key, {"title": d["title"], "slug": slug(d["title"]), "restaurants": []})
            g["restaurants"].append({k: h[k] for k in ("osm_id", "name", "address", "lat", "lon", "place_id", "seen_at", "website", "menu_url", "booking")}
                                    | {"menu_name": d["menu_name"], "role": d["role"], "price": d["price"]})
        dishes = [d for d in dishes.values() if len(d["restaurants"]) >= a.min_restaurants]
        dishes.sort(key=lambda d: -len(d["restaurants"]))
        dishes = dishes[: a.max_dishes]  # nur die häufigsten Gerichte bekommen ein Rezept (Kosten, Laufzeit)

        def recipe(d):
            examples = "; ".join(f'„{r["menu_name"]}“ ({r["name"]})' for r in d["restaurants"][:3])
            p = RECIPE_PROMPT.format(title=d["title"], examples=examples, keyword=kw)
            if a.dry_run:
                d["recipe"] = {"_prompt": p}
                return False
            try:
                d["recipe"] = ask(client, MODEL_RECIPE, p, 16000)
                return True
            except Exception as e:
                print(f'   Rezept fehlgeschlagen ({d["title"]}): {type(e).__name__}: {e}')
                d["recipe"] = {"_error": str(e)[:300]}
                return False

        with ThreadPoolExecutor(a.workers) as ex:
            recipes_ok += sum(ex.map(recipe, dishes))
        pages[kw] = {"keyword": kw, "slug": slug(kw.replace("rezepte", "").replace("rezept", "")),
                     "restaurant_count": len({r["osm_id"] for d in dishes for r in d["restaurants"]}),
                     "dishes": dishes}
        pages[kw]["variants"] = m.get("variants", [kw])
        print(f"\n## {kw}: {len(dishes)} Gerichte, {pages[kw]['restaurant_count']} Restaurants, {skipped} Treffer aussortiert")
        for d in dishes[:5]:
            print(f'   - {d["title"][:70]}  ({len(d["restaurants"])} Restaurant/s)')
        json.dump(pages, open(a.out, "w"), ensure_ascii=False, indent=1)  # nach jedem Keyword sichern
    json.dump(pages, open(a.out, "w"), ensure_ascii=False, indent=1)
    print(f"\nGespeichert: {a.out}" + ("" if a.dry_run else f"  –  {recipes_ok} Rezepte erzeugt"))
    if a.dry_run:
        first = next(iter(matches.values()))["restaurants"][0]
        print("\n--- Beispiel-Prompt Stufe 1 ---\n" + EXTRACT_PROMPT.format(restaurant=first["name"], context=first["context"], keyword=next(iter(matches))))


if __name__ == "__main__":
    main()
