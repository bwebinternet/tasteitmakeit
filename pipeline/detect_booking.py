#!/usr/bin/env python3
"""
Erkennt Buchungssysteme auf den Restaurant-Websites (Startseite + gefundene Karten-Seiten)
und speichert den direkten Buchungslink je Anbieter in data/menus/*.json -> "booking".

Später auf der Seite: Partnerlink, wenn für den Anbieter ein Partnerprogramm hinterlegt ist
(affiliate_config.json), sonst normaler Buchungslink, sonst Website/Telefon.
"""
import glob, json, re, time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urljoin
import requests
from bs4 import BeautifulSoup
from crawl_menus import session, allowed

PROVIDERS = {
    "opentable": r"opentable\.(de|com|co\.uk|at)",
    "thefork": r"(thefork\.|lafourchette|eltenedor|bookatable)",
    "quandoo": r"quandoo\.",
    "resmio": r"resmio\.",
    "aleno": r"aleno\.",
    "formitable": r"formitable\.",
    "dish_reservation": r"(reservation\.dish\.co|dish\.co/.*reserv)",
    "tablein": r"tablein\.",
    "google_reserve": r"(reserve\.google|google\.com/maps/reserve)",
}


def scan(path):
    r = json.load(open(path))
    if r.get("status") != "ok" or "booking" in r:
        return r["name"], r.get("booking")
    found = {}
    for url in [r["website"]] + (r.get("sources") or [])[:1]:
        try:
            if not allowed(url):
                continue
            html = session.get(url, timeout=15).text
        except Exception:
            continue
        soup = BeautifulSoup(html, "html.parser")
        cands = [urljoin(url, a["href"]) for a in soup.find_all("a", href=True)]
        cands += [s.get("src", "") for s in soup.find_all(["script", "iframe"])]
        for c in cands:
            for prov, pat in PROVIDERS.items():
                if prov not in found and re.search(pat, c, re.I):
                    found[prov] = c
        time.sleep(0.3)
    r["booking"] = found
    json.dump(r, open(path, "w"), ensure_ascii=False, separators=(",", ":"))
    return r["name"], found


if __name__ == "__main__":
    import collections
    with ThreadPoolExecutor(10) as ex:
        res = list(ex.map(scan, sorted(glob.glob("data/menus/*.json"))))
    cnt = collections.Counter(p for _, f in res if f for p in f)
    print(f"{len(res)} Restaurants geprüft, {sum(1 for _, f in res if f)} mit erkennbarem Buchungssystem")
    for p, n in cnt.most_common():
        print(f"  {p:<18} {n}")
