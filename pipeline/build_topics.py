#!/usr/bin/env python3
"""
Letzter Schritt: aus den Gerichte-Dateien (pages*.json von build_dish_pages.py) fertige
Themenseiten für die Website machen und in ../data/site.json eintragen.

Pro Keyword:
  1. KI fasst ähnliche Gerichte zusammen (sechs Kürbissuppen -> ein Gericht mit sechs Restaurants)
  2. KI schreibt Grundrezept, Titel, Vorspann, SEO-Texte, FAQ und Bildbeschreibungen
  3. Restaurants werden für die Website aufbereitet (Adresse, Wochenkarte, Buchungslink)

Bereits vorhandene Themen werden NICHT überschrieben (außer mit --force), damit von Hand
verbesserte Seiten (z. B. Rosenkohl) erhalten bleiben und nichts doppelt bezahlt wird.

Fotos: Für jedes neue Thema landen Bildbeschreibungen in data/image_prompts.json.
Bis Fotos da sind, zeigt die Website eine ruhige Fläche statt eines Bildes.

Aufruf:
  ANTHROPIC_API_KEY=... python3 build_topics.py --pages data/pages_batch1.json --max-topics 5
"""
import argparse, glob, json, os, re, sys, unicodedata
from datetime import date

sys.path.insert(0, os.path.dirname(__file__))
from build_dish_pages import ask, MODEL_RECIPE  # nutzt dieselbe robuste KI-Anbindung

SITE = os.path.join(os.path.dirname(__file__), "..", "data", "site.json")
WEEKLY = re.compile(r"(woka|woche|mittag|tageskarte|wochenkarte)", re.I)
BOOKING_ORDER = ["thefork", "opentable", "quandoo", "resmio", "aleno", "formitable", "google_reserve"]

CLUSTER_PROMPT = """Hier sind Gerichte von Münchner Speisekarten, alle gefunden zum Suchbegriff „{keyword}“:
{items}

Fasse Gerichte zusammen, die im Kern DASSELBE Gericht sind (z.B. „Kürbiscremesuppe mit Kernöl“ und
„Hokkaido-Kürbissuppe“ -> „Kürbiscremesuppe“). Unterschiedliche Gerichte bleiben getrennt
(z.B. „Hirschgulasch mit Rosenkohl“ und „Rehkeule mit Rosenkohl“).
Antworte nur mit JSON: {{"groups": [{{"title": "kurzer, allgemeiner deutscher Gerichtstitel", "members": [Nummern]}}]}}
Jede Nummer genau einmal."""

TOPIC_PROMPT = """Du schreibst für „Taste it. Make it.“, ein modernes deutsches Foodmagazin. Die Seite zeigt Gerichte,
die gerade auf Münchner Speisekarten stehen, mit eigenem Rezept zum Nachkochen.

Suchbegriff: „{keyword}“ (verwandte Suchen: {variants})
Gerichte auf Münchner Karten: {dishes}

Schreibe die Themenseite. Das Grundrezept ist die einfache Basis zum Suchbegriff (z.B. bei „rosenkohl rezept“
„Rosenkohl mit Speck“), auf die alle Gerichte aufbauen. Ton: klar, warm, kompetent, keine Werbesprache,
keine Superlative, keine Emojis. In Texten keine doppelten Anführungszeichen, stattdessen „…“.
Antworte nur mit JSON:
{{"name": "Hauptzutat oder Gericht in einem Wort/zwei Wörtern, z.B. Rosenkohl",
  "kicker": "Rubrik · Saison, z.B. Gemüse · Saison Oktober bis Februar",
  "title": "Magazin-Schlagzeile, max. 60 Zeichen (Regeln unten)",
  "seoTitle": "50 bis 60 Zeichen, ohne Markenname, beginnt mit dem Suchbegriff in korrekter Schreibweise (Gemüsecurry, Hähnchen-Gemüse-Pfanne), dann Nutzen, z. B. „Grundrezept und 7 Münchner Varianten“",
  "metaDescription": "130 bis 155 Zeichen, nennt Gericht, Grundrezept zum Nachkochen und den Münchner Bezug, endet ohne Abkürzung",
  "standfirst": "2 Sätze Vorspann",
  "base": {{"title": "...", "intro": "2 Sätze", "yield": "4 Portionen", "prep": Minuten, "cook": Minuten,
           "difficulty": "leicht|mittel|anspruchsvoll", "category": "...", "cuisine": "...",
           "ingredients": ["..."], "steps": [["Kurzer Schritt-Titel", "1-2 Sätze"]]}},
  "faq": [["Frage", "Antwort in 2-3 Sätzen"]],
  "heroPrompt": "englische Bildbeschreibung für ein Food-Foto des Grundrezepts",
  "dishPrompts": ["englische Bildbeschreibung je Gericht, in derselben Reihenfolge wie oben"],
  "nativeAds": [{{"headline": "max. 70 Zeichen", "text": "max. 100 Zeichen"}}]}}
5 bis 6 Schritte, 5 bis 7 FAQ, genau 5 nativeAds.

Regeln für „faq“ (Fragen, wie Leute sie bei Google stellen):
- Die erste FAQ beantwortet die naheliegende Grundfrage: bei Beilagen und Grundzutaten „Was passt zu …?“,
  bei Begriffen, die nicht jeder kennt, „Was ist …?“, sonst „Wie macht man … selber?“.
- Gibt es regionale oder gängige andere Namen (Rotkohl/Rotkraut/Blaukraut, Frikadelle/Fleischpflanzerl),
  nenne sie in Vorspann oder einer FAQ.
- Wenn das Grundrezept die klassische Variante ist, darf „klassisch“ oder „selber machen“ in seoTitle oder base.title stehen.

Regeln für „title“: Nennt München, Münchner Küchen oder Restaurants (Wirtshaus nur bei bayerischen Gerichten), aber nicht nach Schema
„X in München: …“ und nie „Was (gerade) auf den Karten steht“. Wechsle die Form ab: Aufzählung
(„Von A bis B: …“), Zahl („Sieben Münchner Teller …“), Gegensatz, Doppelpunkt mit Pointe.
Die Schlagzeile muss sich klar von diesen bestehenden unterscheiden: {existing}

Regeln für „nativeAds“ (Schlagzeilen für Native-Ad-Kampagnen, z. B. Taboola/Outbrain): neugierig machend,
konkret, ehrlich, kein Clickbait, das die Seite nicht einlöst, keine Superlative wie „beste“, keine Emojis.
Fünf verschiedene Winkel: Fehler/Trick, Zahl/Liste, Münchner Bezug, Zeit/Einfachheit, Überraschung."""


def slugify(s):
    s = s.lower().replace("ß", "ss").replace("ä", "ae").replace("ö", "oe").replace("ü", "ue")
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")


def clean_url(u):
    """Widget-Adressen in klickbare Buchungslinks umwandeln, alte Datumsparameter entfernen."""
    from urllib.parse import urlsplit, urlunsplit, parse_qsl, urlencode
    if not u:
        return None
    if u.startswith("//"):
        u = "https:" + u
    p = urlsplit(u)
    q = dict(parse_qsl(p.query))
    if "opentable" in p.netloc and "rid" in q:
        return f"https://www.opentable.de/restref/client/?rid={q['rid']}&lang=de-DE"
    if p.path in ("", "/") and not p.query:
        return None
    stale = {"datetime", "searchdatetime", "covers", "partysize", "date", "time", "persons"}
    return urlunsplit((p.scheme, p.netloc, p.path, urlencode([(k, v) for k, v in q.items() if k not in stale]), ""))


def restaurant(r):
    booking = {k: clean_url(v) for k, v in (r.get("booking") or {}).items() if k in BOOKING_ORDER}
    return {
        "name": r["name"], "address": re.sub(r"^\d+\s*", "", r.get("address") or ""),
        "lat": r["lat"], "lon": r["lon"], "placeId": r.get("place_id"),
        "website": r.get("website"), "menuUrl": r.get("menu_url") or r.get("website"),
        "menuName": r.get("menu_name"), "role": r.get("role"), "price": r.get("price"),
        "seenAt": r.get("seen_at"), "weekly": bool(WEEKLY.search(r.get("menu_url") or "")),
        "booking": {k: v for k, v in booking.items() if v},
    }


# Gleiche Gerichte unter anderem Namen (Rotkraut = Rotkohl) dürfen kein zweites Thema werden:
# sonst konkurrieren zwei Seiten bei Google um dieselben Suchanfragen.
SYNONYMS = {
    "rotkraut": "rotkohl", "blaukraut": "rotkohl",
    "fleischpflanzerl": "frikadellen", "buletten": "frikadellen", "fleischkuechle": "frikadellen", "frikadelle": "frikadellen",
    "spaetzli": "spaetzle", "knoepfle": "spaetzle", "weisskraut": "weisskohl",
    "erdaepfel": "kartoffel", "kartoffeln": "kartoffel", "paradeiser": "tomaten", "obatzter": "obatzda",
}
FILLER = r"\b(rezepte?|klassisch\w*|selber|machen|ideen|original|einfach\w*|bayrisch\w*|bayerisch\w*|traditionell\w*)\b"


def dish_key(text):
    t = text.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    t = re.sub(FILLER, " ", t)
    return " ".join(SYNONYMS.get(w, w) for w in re.findall(r"[a-z]+", t))


def duplicate_of(kw, page, topics):
    """Bestehendes Thema, das dasselbe Gericht abdeckt – per Synonym oder weil die Restaurants fast gleich sind."""
    key = dish_key(kw)
    rest = {r["name"] for d in page.get("dishes", []) for r in d.get("restaurants", [])}
    for t in topics:
        if dish_key(t["keyword"]) == key or dish_key(t["slug"].replace("-", " ")) == key:
            return t["slug"]
        other = {r["name"] for d in t["dishes"] for r in d["restaurants"]}
        if rest and other and len(rest & other) / len(rest) >= 0.6:
            return t["slug"]
    return None


def build_topic(client, kw, page, existing=()):
    dishes = [d for d in page["dishes"] if (d.get("recipe") or {}).get("steps")]
    if not dishes:
        return None, []
    # 1. Zusammenfassen
    items = "\n".join(f'{i}. {d["title"]} ({d["restaurants"][0]["name"]})' for i, d in enumerate(dishes))
    groups = ask(client, MODEL_RECIPE, CLUSTER_PROMPT.format(keyword=kw, items=items), 4000).get("groups") or []
    seen, merged = set(), []
    for g in groups:
        idx = [i for i in g.get("members", []) if isinstance(i, int) and 0 <= i < len(dishes) and i not in seen]
        if not idx:
            continue
        seen.update(idx)
        lead = dishes[idx[0]]
        merged.append({"title": g.get("title") or lead["title"], "recipe": lead["recipe"],
                       "restaurants": [restaurant(r) for i in idx for r in dishes[i]["restaurants"]]})
    for i, d in enumerate(dishes):  # was die KI vergessen hat, bleibt als eigenes Gericht
        if i not in seen:
            merged.append({"title": d["title"], "recipe": d["recipe"], "restaurants": [restaurant(r) for r in d["restaurants"]]})
    merged.sort(key=lambda d: -len(d["restaurants"]))

    # 2. Texte, Grundrezept, FAQ, Bildbeschreibungen
    meta = ask(client, MODEL_RECIPE, TOPIC_PROMPT.format(
        keyword=kw, variants=", ".join(page.get("variants", [])[:8]),
        dishes="; ".join(f'{i + 1}. {d["title"]}' for i, d in enumerate(merged)),
        existing=" | ".join(existing) or "–"), 16000)
    slug = slugify(meta.get("name") or kw.replace("rezepte", "").replace("rezept", ""))
    img = f"/img/muenchen/{slug}"
    recipe_keys = ("intro", "prep_minutes", "cook_minutes", "difficulty", "ingredients", "steps", "tips")
    topic = {
        "slug": slug, "city": "muenchen", "cityName": "München", "keyword": kw,
        "variants": page.get("variants", [kw]),
        "kicker": meta["kicker"], "title": meta["title"], "seoTitle": meta["seoTitle"],
        "metaDescription": meta["metaDescription"], "standfirst": meta["standfirst"],
        "checkedAt": max((r["seenAt"] for d in merged for r in d["restaurants"] if r.get("seenAt")), default=date.today().isoformat()),
        "hero": {"src": f"{img}/d0.jpg", "alt": meta["base"]["title"], "caption": meta["base"]["title"] + "."},
        "base": meta["base"], "faq": meta["faq"],
        "nativeAds": [a for a in (meta.get("nativeAds") or []) if isinstance(a, dict) and a.get("headline")][:5],
        "dishes": [{"slug": slugify(d["title"]), "title": d["title"], "image": f"{img}/d{i + 1}.jpg",
                    "restaurants": d["restaurants"], "recipe": {k: d["recipe"].get(k) for k in recipe_keys}}
                   for i, d in enumerate(merged)],
    }
    prompts = [{"path": f"public{img}/d0.jpg", "aspect": "3:2", "prompt": meta.get("heroPrompt", "")}]
    for i, p in enumerate((meta.get("dishPrompts") or [])[: len(merged)]):
        prompts.append({"path": f"public{img}/d{i + 1}.jpg", "aspect": "4:3", "prompt": p})
    return topic, prompts


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pages", action="append", help="pages-Datei(en); Standard: data/pages*.json")
    ap.add_argument("--max-topics", type=int, default=5, help="höchstens so viele neue Themen pro Lauf (Kosten)")
    ap.add_argument("--force", action="store_true", help="vorhandene Themen neu erzeugen")
    a = ap.parse_args()
    import anthropic
    client = anthropic.Anthropic()

    site = json.load(open(SITE))
    have = {t["keyword"] for t in site["topics"]} | {t["slug"] for t in site["topics"]}
    blocked_file = os.path.join(os.path.dirname(__file__), "data", "blocked_keywords.json")
    if os.path.exists(blocked_file):  # bewusst entfernte Themen (Keyword oder Slug) nicht neu erzeugen
        have |= set(json.load(open(blocked_file)))
    files = a.pages or sorted(glob.glob(os.path.join(os.path.dirname(__file__), "data", "pages*.json")))
    pages = {}
    for f in files:
        pages.update(json.load(open(f)))

    todo_file = os.path.join(os.path.dirname(__file__), "data", "image_prompts.json")
    todo = json.load(open(todo_file)) if os.path.exists(todo_file) else []
    made = 0
    for kw, page in pages.items():
        if made >= a.max_topics:
            break
        if not a.force and (kw in have or page.get("slug") in have):
            print("übersprungen (gibt es schon):", kw)
            continue
        dup = None if a.force else duplicate_of(kw, page, site["topics"])
        if dup:
            print(f"übersprungen (gleiches Gericht wie /{dup}/):", kw)
            continue
        try:
            topic, prompts = build_topic(client, kw, page, [t["title"] for t in site["topics"]])
        except Exception as e:
            print(f"FEHLER bei {kw}: {type(e).__name__}: {str(e)[:200]}")
            continue
        if not topic:
            print("keine Rezepte, übersprungen:", kw)
            continue
        if topic["slug"] in have and not a.force:
            print("übersprungen (gesperrt oder vorhanden):", topic["slug"])
            continue
        if topic["slug"] in {t["slug"] for t in site["topics"]} and not a.force:
            print("übersprungen (Slug existiert):", topic["slug"])
            continue
        site["topics"] = [t for t in site["topics"] if t["slug"] != topic["slug"]] + [topic]
        todo = [p for p in todo if not p["path"].startswith(f"public/img/muenchen/{topic['slug']}/")] + prompts
        made += 1
        print(f"✓ {topic['slug']}: {len(topic['dishes'])} Gerichte, {sum(len(d['restaurants']) for d in topic['dishes'])} Restaurants")
        json.dump(site, open(SITE, "w"), ensure_ascii=False, indent=1)  # nach jedem Thema sichern
        json.dump(todo, open(todo_file, "w"), ensure_ascii=False, indent=1)
    print(f"{made} neue Themen. Offene Fotos: {len(todo)} (data/image_prompts.json)")


if __name__ == "__main__":
    main()
