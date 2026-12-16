#!/usr/bin/env python3
"""
Schritt 1+2: Restaurants aus OSM laden, Speisekarte auf der Restaurant-Website finden
und als Text speichern (HTML + PDF). Beachtet robots.txt.

Aufruf:
  python3 crawl_menus.py                      # alle Restaurants aus data/osm.json
  python3 crawl_menus.py --cuisine bavarian --limit 80 --max-minutes 30
"""
import argparse, json, os, re, subprocess, tempfile, time, hashlib
from concurrent.futures import ThreadPoolExecutor, as_completed
from urllib.parse import urljoin, urlparse
from urllib import robotparser

import requests
from bs4 import BeautifulSoup

UA = "TasteItMakeItBot/1.0 (+https://tasteitmakeit.com/impressum/)"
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


def process(el, outdir, refresh=False):
    tags = el["tags"]
    url = tags.get("website") or tags.get("contact:website")
    if not url.startswith("http"):
        url = "https://" + url
    oid = f'{el["type"]}_{el["id"]}'
    path = os.path.join(outdir, oid + ".json")
    old = json.load(open(path)) if os.path.exists(path) else None
    if old and not refresh:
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
    if old:
        if rec.get("status") != "ok" and old.get("status") == "ok":
            # Website gerade nicht erreichbar: alte Karte behalten, nur den Versuch vermerken
            old["checked_at"] = rec["crawled_at"]
            rec = old
        else:
            for k in ("place_id", "place_checked", "booking"):  # bereits ermittelte Angaben übernehmen
                if old.get(k) is not None:
                    rec[k] = old[k]
    json.dump(rec, open(path, "w"), ensure_ascii=False, separators=(",", ":"))
    return oid, rec["status"] + ("_refresh" if old else "")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--osm", default="data/osm.json")
    ap.add_argument("--out", default="data/menus")
    ap.add_argument("--cuisine", default="")
    ap.add_argument("--limit", type=int, default=0, help="0 = alle")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--max-minutes", type=float, default=0, help="danach sauber aufhören (0 = ohne Grenze)")
    ap.add_argument("--refresh-days", type=int, default=0, help="Karten neu lesen, die älter sind als so viele Tage (0 = nie)")
    ap.add_argument("--refresh-max", type=int, default=80, help="höchstens so viele Karten pro Lauf neu lesen")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    els = [e for e in json.load(open(a.osm))["elements"] if e.get("tags", {}).get("name")]
    if a.cuisine:
        want = set(a.cuisine.split(","))
        els = [e for e in els if want & set(e["tags"].get("cuisine", "").split(";"))]
    if a.limit:
        els = els[: a.limit]
    todo = [e for e in els if not os.path.exists(os.path.join(a.out, f'{e["type"]}_{e["id"]}.json'))]
    stale = []
    if a.refresh_days:
        cutoff = time.strftime("%Y-%m-%d", time.localtime(time.time() - a.refresh_days * 86400))
        for e in els:
            f = os.path.join(a.out, f'{e["type"]}_{e["id"]}.json')
            if os.path.exists(f):
                m = json.load(open(f))
                if max(m.get("crawled_at", ""), m.get("checked_at", "")) < cutoff:
                    stale.append((max(m.get("crawled_at", ""), m.get("checked_at", "")), e))
        stale = [e for _, e in sorted(stale, key=lambda x: x[0])[: a.refresh_max]]
    refresh_ids = {id(e) for e in stale}
    todo += stale
    print(f"{len(els)} Restaurants, {len(todo) - len(stale)} neu, {len(stale)} werden neu gelesen …", flush=True)
    deadline = time.time() + a.max_minutes * 60 if a.max_minutes else None

    def job(e):
        if deadline and time.time() > deadline:
            return None, "skipped_time"
        return process(e, a.out, refresh=id(e) in refresh_ids)

    stats = {}
    with ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(job, e) for e in todo]
        for i, f in enumerate(as_completed(futs), 1):
            try:
                oid, st = f.result()
            except Exception as ex_:
                oid, st = None, "crash"
            stats[st] = stats.get(st, 0) + 1
            if i % 50 == 0 or i == len(futs):
                print(f"{i}/{len(futs)} {stats}", flush=True)
    print("Fertig:", stats)


if __name__ == "__main__":
    main()
