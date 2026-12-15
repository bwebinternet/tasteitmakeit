#!/usr/bin/env python3
"""
Schritt 3b: Trend-Keywords ("rosenkohl mit speck") in den Speisekarten finden –
als Hauptgericht ODER als Beilage.

- "rezept(e)", Füllwörter und Zubereitungs-Wörter werden entfernt -> Kernbegriffe (rosenkohl, speck)
- Suche in einem Fenster aus Gerichtszeile + Beschreibungszeile(n), damit
  "Gänsebraten / dazu Rosenkohl mit Speck und Knödel" auch zählt
- Einfache Wortstamm-Toleranz (knödel/knödeln, kartoffel/kartoffeln, speck/speckwürfel)
- Typ: "Hauptgericht" wenn der erste Begriff am Zeilenanfang steht, sonst "Beilage"

Eingabe: data/trend_keywords.json (oder --kw "rosenkohl mit speck" mehrfach)
Ergebnis: data/keyword_matches.json
"""
import argparse, glob, json, os, re

FILL = {"rezept", "rezepte", "mit", "und", "in", "im", "aus", "vom", "von", "der", "die", "das", "dem", "den",
        "ein", "eine", "einfach", "schnell", "lecker", "klassisch", "selber", "machen", "selbstgemacht",
        "zubereiten", "backen", "kochen", "gebraten", "gebratener", "gebratene", "ofen", "pfanne",
        # zu allgemein -> treffen jede Website (Cookie-Banner, "Essen & Trinken" im Menü …)
        "essen", "gerichte", "gericht", "ideen", "idee", "leckere", "einfache", "schnelle", "schnelles",
        "gesund", "gesunde", "mittagessen", "abendessen", "frühstück", "brunch", "hauptgericht", "trinken",
        "weihnachten", "weihnachtsessen", "winter", "sommer", "heute", "für", "zu", "ohne", "cm", "kleine"}
# Sendungen, Zeitschriften, Portale: kein Gericht -> Keyword verwerfen
BRANDS = re.compile(r"\b(ndr|wdr|swr|br|mdr|zdf|ard|wir in bayern|hier und heute|essen (und|&) trinken|chefkoch|"
                    r"lecker\.de|lidl|aldi|rewe|edeka|thermomix|tasty|kitchen stories|schnee)\b", re.I)
# Zeilen, die keine Gerichte sind (Cookie-Banner, Navigation, Werbetexte)
BOILER = re.compile(r"(cookie|tracking|website|datenschutz|zum inhalt|online bestellen|newsletter|impressum|"
                    r"\bwir\b|\bunser|\bihnen\b|öffnungszeiten|reservier|gutschein|seit \d{4})", re.I)
# Wortverbindungen, die den Suchbegriff enthalten, aber etwas anderes sind
FALSE_COMPOUND = {
    "kuchen": r"(pfann(en)?kuchen|flamm(en)?kuchen|reibekuchen|eierkuchen|kuchenstreifen)",
    "torte": r"(tortellini|tortilla|tortelloni)",
    "reis": r"(preis|kreis|reise|weis|greis|reisig)",
    "lachs": r"(lachsforelle)",
    "nudel": r"(dampfnudel|rohrnudel)",
    "kartoffel": r"(süßkartoffel)",
}
SIDE_HINTS = re.compile(r"\b(dazu|beilage|beilagen|serviert mit|an |auf |mit )", re.I)
PRICE = re.compile(r"\d{1,3}[,.]\d{2}")


def core_terms(kw):
    words = re.findall(r"[a-zäöüß]+", kw.lower())
    return [w for w in words if w not in FILL and len(w) > 2]


# Regionale Synonyme: Suchbegriff (Hochdeutsch) -> Schreibweisen auf bayerischen/österr. Karten
SYN = [
    ["rotkohl", "blaukraut", "rotkraut", "blaukohl"],
    ["weißkohl", "weißkraut", "kraut"],
    ["kartoffelknödel", "reiberknödel", "reiberdatschi", "kartoffelkloß", "kartoffelklöße", "knödel"],
    ["semmelknödel", "brezenknödel", "serviettenknödel"],
    ["kartoffelpuffer", "reiberdatschi", "reibekuchen"],
    ["pilze", "schwammerl", "champignon", "pfifferling", "steinpilz"],
    ["hähnchen", "hendl", "huhn", "poularde"],
    ["sahne", "rahm"],
    ["frikadelle", "fleischpflanzerl", "fleischküchl"],
    ["meerrettich", "kren"],
    ["aprikose", "marille"],
    ["pflaume", "zwetschge", "zwetschgen"],
    ["quark", "topfen"],
    ["soße", "sauce", "jus", "rahmsoße", "bratensoße"],
    ["speck", "bauchspeck", "wammerl"],
]


def term_re(t):
    variants = {t}
    for grp in SYN:
        if any(t.startswith(g[:max(4, len(g) - 2)]) for g in grp):
            variants |= set(grp)
    # Stamm: Plural/Flexion tolerieren, Komposita (Speckwürfel, Rosenkohlgemüse) erlauben
    stems = sorted({re.sub(r"(en|n|e|s)$", "", v) if len(v) > 5 else v for v in variants}, key=len, reverse=True)
    return re.compile("(?:" + "|".join(map(re.escape, stems)) + r")[a-zäöüß]*", re.I)


def windows(text, size=2):
    lines = [re.sub(r"\s{2,}", " ", l.strip()) for l in text.splitlines() if l.strip() and len(l) < 300]
    for i, l in enumerate(lines):
        yield l, " ".join(lines[i:i + size]), " / ".join(lines[max(0, i - 2):i + 3])


SPELLING = {"broccoli": "brokkoli", "hühnchen": "hähnchen", "spaghetti": "nudel", "pasta": "nudel"}


def stem_key(kw):
    """Gleiche Suchabsicht -> gleicher Schlüssel:
    'kartoffel rezepte' == 'rezepte mit kartoffeln', 'kürbis suppe' == 'kürbissuppe', 'broccoli' == 'brokkoli'"""
    terms = [SPELLING.get(t, t) for t in core_terms(kw)]
    return re.sub(r"(en|n|e|s)$", "", "".join(sorted(terms)) if len(terms) > 1 and "".join(terms) != "".join(sorted(terms)) else "".join(terms))


def false_hit(line, terms):
    """True, wenn ALLE Wörter der Zeile, die den Hauptbegriff enthalten, nur Scheintreffer sind
    (z.B. 'Reisegruppen' bei reis, 'Pfannkuchensuppe' bei kuchen)."""
    t = terms[0]
    pat = next((p for k, p in FALSE_COMPOUND.items() if t.startswith(k)), None)
    if not pat:
        return False
    stem = re.sub(r"(en|n|e|s)$", "", t) if len(t) > 5 else t
    words = [w for w in re.findall(r"[a-zäöüß]+", line.lower()) if stem in w]
    return bool(words) and all(re.search(pat, w) for w in words)


def find(kw, text):
    terms = core_terms(kw)
    if not terms:
        return None
    res = [term_re(t) for t in terms]
    best = None
    for line, win, ctx in windows(text):
        if BOILER.search(line) or len(line) > 160:
            continue
        if not res[0].search(line) and not all(r.search(line) for r in res):
            continue  # Hauptbegriff muss in der Zeile selbst stehen
        if false_hit(line, terms):
            continue
        if all(r.search(win) for r in res):
            pos = res[0].search(line).start()
            kind = "Hauptgericht" if pos < 15 and not SIDE_HINTS.search(line[:pos]) else "Beilage"
            in_line = all(r.search(line) for r in res)
            hit = {"menu_line": win[:200], "context": ctx[:600], "type": kind, "exact_line": in_line}
            if best is None or (in_line and not best["exact_line"]):
                best = hit
    return best


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--menus", default="data/menus")
    ap.add_argument("--keywords", default="data/trend_keywords.json")
    ap.add_argument("--kw", action="append")
    ap.add_argument("--out", default="data/keyword_matches.json")
    a = ap.parse_args()
    raw = a.kw or [k["keyword"] for k in json.load(open(a.keywords))]
    groups, dropped = {}, []
    for kw in raw:
        if BRANDS.search(kw) or not core_terms(kw):
            dropped.append(kw); continue
        groups.setdefault(stem_key(kw), []).append(kw)
    # Hauptkeyword je Gruppe: das kürzeste mit "rezept", sonst das kürzeste
    kws = {}
    for key, vs in groups.items():
        # getrennte Schreibweise trifft flexibler ("kürbis suppe" findet auch "Kürbiscremesuppe")
        main = sorted(vs, key=lambda v: (-len(core_terms(v)), "rezept" not in v, len(v)))[0]
        kws[main] = vs
    print(f"{len(raw)} Keywords -> {len(kws)} Gruppen, {len(dropped)} verworfen (zu allgemein/Sendung): {', '.join(dropped[:12])}{' …' if len(dropped) > 12 else ''}")
    menus = [json.load(open(f)) for f in glob.glob(os.path.join(a.menus, "*.json"))]
    menus = [m for m in menus if m.get("status") == "ok"]
    out = {}
    for kw in kws:
        hits = []
        for m in menus:
            h = find(kw, m["text"])
            if h:
                hits.append({"osm_id": m["osm_id"], "name": m["name"], "address": m["address"],
                             "lat": m["lat"], "lon": m["lon"], "place_id": m.get("place_id"), "website": m["website"], "booking": m.get("booking") or {},
                             "menu_url": (m.get("sources") or [m["website"]])[0],
                             "seen_at": m["crawled_at"], **h})
        out[kw] = {"terms": core_terms(kw), "variants": kws[kw], "restaurants": hits}
        n_main = sum(h["type"] == "Hauptgericht" for h in hits)
        print(f"\n## {kw}  ->  {len(hits)} Restaurants ({n_main} Hauptgericht, {len(hits)-n_main} Beilage)")
        for h in hits[:6]:
            print(f'   [{h["type"][:5]}] {h["name"][:26]:<26} | {h["menu_line"][:110]}')
    json.dump(out, open(a.out, "w"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
