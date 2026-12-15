#!/usr/bin/env python3
"""
Schritt 3: Gerichte aus den Speisekarten-Texten erkennen und auf kanonische Gerichte abbilden.

Modus A (Standard, kostenlos): Gerichte-Katalog mit Synonymen (dish_catalog.json).
Modus B (--llm): Claude API extrahiert ALLE Gerichte strukturiert und ordnet sie dem
                 Katalog zu bzw. schlägt neue kanonische Gerichte vor.
                 Benötigt: pip install anthropic  +  ANTHROPIC_API_KEY

Ergebnis: data/dishes.json  -> {gericht_slug: {name, restaurants:[{osm_id, name, menu_line, price, ...}]}}
"""
import argparse, glob, json, re, os

PRICE = re.compile(r"(\d{1,3}[,.]\d{2})\s*(?:€|eur|euro)?|€\s*(\d{1,3}[,.]\d{2})", re.I)


def load_catalog(path):
    cat = json.load(open(path))
    for d in cat:
        d["_re"] = [re.compile(p, re.I) for p in d["patterns"]]
        d["_ex"] = [re.compile(p, re.I) for p in d.get("exclude", [])]
    return cat


def menu_lines(text):
    """Zeilen zusammenfassen: Gericht steht oft auf einer Zeile, Preis auf der nächsten."""
    raw = [l.strip() for l in text.splitlines() if l.strip()]
    out = []
    for i, l in enumerate(raw):
        if len(l) > 250:
            continue
        nxt = raw[i + 1] if i + 1 < len(raw) else ""
        only_price = bool(PRICE.search(nxt)) and len(nxt) <= 12
        out.append(re.sub(r"\s{2,}", " ", f"{l} {nxt}" if (not PRICE.search(l) and only_price) else l))
    return out


def price_of(line):
    m = PRICE.search(line)
    if not m:
        return None
    v = float((m.group(1) or m.group(2)).replace(",", "."))
    return v if 2 <= v <= 80 else None


def match_catalog(text, cat):
    hits = {}
    for line in menu_lines(text):
        for d in cat:
            if any(r.search(line) for r in d["_re"]) and not any(r.search(line) for r in d["_ex"]):
                # pro Restaurant & Gericht die Zeile mit Preis bevorzugen
                cur = hits.get(d["slug"])
                p = price_of(line)
                if cur is None or (cur["price"] is None and p is not None):
                    hits[d["slug"]] = {"menu_line": line[:160], "price": p}
    return hits


def match_llm(text, cat):
    import anthropic
    client = anthropic.Anthropic()
    slugs = [{"slug": d["slug"], "name": d["name"]} for d in cat]
    prompt = (
        "Hier ist der Text einer Restaurant-Speisekarte. Extrahiere jedes Hauptgericht/Vorspeise/Dessert "
        "(keine Getränke). Ordne jedes Gericht, wenn passend, einem dieser kanonischen Gerichte zu: "
        + json.dumps(slugs, ensure_ascii=False)
        + ". Wenn keins passt, schlage einen neuen kanonischen Namen vor (allgemein, ohne Beilagen-Details).\n"
        "Antworte NUR mit JSON-Liste: [{\"menu_name\":..., \"price\":zahl|null, \"slug\":vorhandener slug|null, "
        "\"new_canonical\":name|null, \"variant\":z.B. 'in Biersoße'|null}]\n\nSPEISEKARTE:\n" + text[:25000]
    )
    msg = client.messages.create(model="claude-haiku-4-5", max_tokens=4000,
                                 messages=[{"role": "user", "content": prompt}])
    raw = msg.content[0].text
    items = json.loads(raw[raw.find("["): raw.rfind("]") + 1])
    hits = {}
    for it in items:
        slug = it.get("slug") or (re.sub(r"[^a-z0-9]+", "-", (it.get("new_canonical") or "").lower()).strip("-") or None)
        if slug and slug not in hits:
            hits[slug] = {"menu_line": it["menu_name"], "price": it.get("price"), "variant": it.get("variant")}
    return hits


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--menus", default="data/menus")
    ap.add_argument("--catalog", default="dish_catalog.json")
    ap.add_argument("--out", default="data/dishes.json")
    ap.add_argument("--llm", action="store_true")
    a = ap.parse_args()
    cat = load_catalog(a.catalog)
    names = {d["slug"]: d["name"] for d in cat}
    dishes = {}
    for f in sorted(glob.glob(os.path.join(a.menus, "*.json"))):
        r = json.load(open(f))
        if r.get("status") != "ok":
            continue
        hits = match_llm(r["text"], cat) if a.llm else match_catalog(r["text"], cat)
        for slug, h in hits.items():
            d = dishes.setdefault(slug, {"slug": slug, "name": names.get(slug, slug), "restaurants": []})
            d["restaurants"].append({"osm_id": r["osm_id"], "name": r["name"], "address": r["address"],
                                     "lat": r["lat"], "lon": r["lon"], "website": r["website"],
                                     "place_id": r.get("place_id"), "seen_at": r["crawled_at"],
                                     "source": r["sources"][0] if r.get("sources") else r["website"], **h})
    json.dump(dishes, open(a.out, "w"), ensure_ascii=False, indent=1)
    for s, d in sorted(dishes.items(), key=lambda x: -len(x[1]["restaurants"])):
        ps = [x["price"] for x in d["restaurants"] if x["price"]]
        pr = f"{min(ps):.2f}–{max(ps):.2f} €" if ps else "–"
        print(f'{len(d["restaurants"]):3d}  {d["name"]:<32} {pr}')


if __name__ == "__main__":
    main()
