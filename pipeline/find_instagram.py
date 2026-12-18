#!/usr/bin/env python3
"""
Sucht die Instagram-Profile der Restaurants, die in unseren Themen vorkommen.
Liest die Startseite der Restaurant-Website (robots.txt wird beachtet) und nimmt den Link auf instagram.com/<name>.

  pipeline/data/instagram_handles.json   {website: "handle" | ""}   ("" = geprüft, nichts gefunden)

Bereits geprüfte Websites werden übersprungen (--refresh prüft alle neu).
"""
import argparse, json, os, re
from concurrent.futures import ThreadPoolExecutor
from crawl_menus import fetch

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(HERE, "data", "instagram_handles.json")
RX = re.compile(r'instagram\.com/(?!p/|reel/|explore/|stories/|accounts/|share)([A-Za-z0-9_.]{2,30})', re.I)
BAD = {"instagram", "sharer", "about", "developer", "legal", "web", "direct", "tv"}


def handle(url):
    try:
        r, ctype = fetch(url)
    except Exception:
        return url, None
    if r is None:
        return url, None
    found = [h.rstrip(".") for h in RX.findall(r.text)]
    found = [h for h in found if h.lower() not in BAD]
    if not found:
        return url, ""
    # häufigster Treffer gewinnt (Footer, Header und Einbettungen zeigen meist auf dasselbe Profil)
    return url, max(set(found), key=found.count)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--refresh", action="store_true")
    ap.add_argument("--workers", type=int, default=12)
    a = ap.parse_args()
    known = json.load(open(OUT)) if os.path.exists(OUT) else {}
    topics = json.load(open(os.path.join(ROOT, "data", "site.json")))["topics"]
    sites = {r["website"] for t in topics for d in t["dishes"] for r in d["restaurants"] if r.get("website")}
    todo = sorted(s for s in sites if a.refresh or s not in known)
    with ThreadPoolExecutor(a.workers) as ex:
        for url, h in ex.map(handle, todo):
            if h is not None:  # None = Website nicht erreichbar → beim nächsten Lauf nochmal versuchen
                known[url] = h
    json.dump(dict(sorted(known.items())), open(OUT, "w"), ensure_ascii=False, indent=1)
    hits = sum(1 for s in sites if known.get(s))
    print(f"{len(todo)} Websites geprüft · {hits} von {len(sites)} Restaurants mit Instagram-Profil")


if __name__ == "__main__":
    main()
