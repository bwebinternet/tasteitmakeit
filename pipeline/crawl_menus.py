#!/usr/bin/env python3
"""
Schritt 1+2: Restaurants aus OSM laden, Speisekarte auf der Restaurant-Website finden
und als Text speichern (HTML + PDF). Beachtet robots.txt.

Aufruf:
  python3 crawl_menus.py --osm data/osm.json --out data/menus --cuisine bavarian,regional,german --limit 80
"""
import argparse, json, os, re, subprocess, tempfile, time, hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urljoin, urlparse
from urllib import robotparser

import requests
from bs4 import BeautifulSoup

UA = "GerichtFinderBot/0.1 (+kontakt@example.com)"  # vor Livebetrieb echte Kontaktadresse eintragen
TIMEOUT = 15
MENU_WORDS = ["speisekarte", "karte", "menu", "menü", "essen", "food", "gerichte",
              "mittag", "lunch", "tageskarte", "wochenkarte", "küche", "kueche", "dinner", "abendkarte"]
SKIP_WORDS = ["getränke", "getraenke", "drinks", "wein", "wine", "impressum", "datenschutz",
              "jobs", "karriere", "gutschein", "allergen", "kinderkarte"]

session = requests.Session()
session.headers.update({"User-Agent": UA, "Accept-Language": "de-DE,de;q=0.9"})
_robots = {}


def allowed(url):
    p = urlparse(url)
    base = f"{p.scheme}://{p.netloc}"
    if base not in _robots:
        rp = robotparser.RobotFileParser()
        try:
            r = session.get(base + "/robots.txt", timeout=8)
            rp.parse(r.text.splitlines() if r.status_code == 200 else [])
        except Exception:
            rp.parse([])
        _robots[base] = rp
    return _robots[base].can_fetch(UA, url)


def fetch(url):
    if not allowed(url):
        return None, None
    r = session.get(url, timeout=TIMEOUT, allow_redirects=True)
    if r.status_code != 200:
        return None, None
    return r, r.headers.get("content-type", "").lower()


def pdf_text(content):
    with tempfile.NamedTemporaryFile(suffix=".pdf") as f:
        f.write(content); f.flush()
        out = subprocess.run(["pdftotext", "-layout", f.name, "-"], capture_output=True, timeout=60)
        return out.stdout.decode("utf-8", "ignore")


def html_text(html):
    soup = BeautifulSoup(html, "html.parser")
    for t in soup(["script", "style", "noscript", "header", "footer", "nav", "form"]):
        t.decompose()
    lines = [l.strip() for l in soup.get_text("\n").splitlines()]
    return "\n".join(l for l in lines if l)


def score_link(text, href):
    s = (text + " " + href).lower()
    if any(w in s for w in SKIP_WORDS):
        return -1
    sc = sum(3 if w in text.lower() else 1 for w in MENU_WORDS if w in s)
    if href.lower().endswith(".pdf") and sc > 0:
        sc += 2
    return sc


def find_menu(home_url):
    r, ct = fetch(home_url)
    if r is None:
        return {"status": "blocked_or_error"}
    soup = BeautifulSoup(r.text, "html.parser")
    home_host = urlparse(r.url).netloc
    cands = {}
    for a in soup.find_all("a", href=True):
        href = urljoin(r.url, a["href"])
        if urlparse(href).scheme not in ("http", "https"):
            continue
        # externe Links nur, wenn es PDFs sind (z.B. Karte auf CDN)
        if urlparse(href).netloc != home_host and not href.lower().endswith(".pdf"):
            continue
        sc = score_link(a.get_text(" ", strip=True), href)
        if sc > 0:
            cands[href] = max(sc, cands.get(href, 0))
    texts, sources = [], []
    for href, _ in sorted(cands.items(), key=lambda x: -x[1])[:3]:
        try:
            rr, cct = fetch(href)
            if rr is None:
                continue
            t = pdf_text(rr.content) if ("pdf" in cct or href.lower().endswith(".pdf")) else html_text(rr.text)
            if len(t) > 200:
                texts.append(t); sources.append(href)
        except Exception:
            continue
        time.sleep(0.5)
    if not texts:  # Fallback: Startseite selbst (One-Pager)
        texts, sources = [html_text(r.text)], [r.url]
    return {"status": "ok", "sources": sources, "text": "\n\n".join(texts)[:60000]}


def process(el, outdir):
    tags = el["tags"]
    url = tags.get("website") or tags.get("contact:website")
    if not url.startswith("http"):
        url = "https://" + url
    oid = f'{el["type"]}_{el["id"]}'
    path = os.path.join(outdir, oid + ".json")
    if os.path.exists(path):
        return oid, "cached"
    lat = el.get("lat") or el.get("center", {}).get("lat")
    lon = el.get("lon") or el.get("center", {}).get("lon")
    rec = {"osm_id": oid, "name": tags.get("name"), "cuisine": tags.get("cuisine"),
           "website": url, "lat": lat, "lon": lon,
           "address": " ".join(filter(None, [tags.get("addr:street"), tags.get("addr:housenumber"),
                                              tags.get("addr:postcode"), tags.get("addr:city")])),
           "place_id": None}  # wird später über Places Text Search ergänzt (nur place_id speichern!)
    try:
        rec.update(find_menu(url))
    except Exception as e:
        rec.update({"status": "error", "error": str(e)[:200]})
    rec["crawled_at"] = time.strftime("%Y-%m-%d")
    json.dump(rec, open(path, "w"), ensure_ascii=False, indent=1)
    return oid, rec["status"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--osm", default="data/osm.json")
    ap.add_argument("--out", default="data/menus")
    ap.add_argument("--cuisine", default="")
    ap.add_argument("--limit", type=int, default=50)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    els = [e for e in json.load(open(a.osm))["elements"] if e.get("tags", {}).get("name")]
    if a.cuisine:
        want = set(a.cuisine.split(","))
        els = [e for e in els if want & set(e["tags"].get("cuisine", "").split(";"))]
    els = els[: a.limit]
    print(f"{len(els)} Restaurants werden gecrawlt …")
    with ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(process, e, a.out) for e in els]
        for f in as_completed(futs):
            oid, st = f.result()
            print(st, oid)


if __name__ == "__main__":
    main()
