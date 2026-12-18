#!/usr/bin/env python3
"""
Veröffentlicht pro Lauf EIN Instagram-Karussell (public/ig/<slug>/) über die Instagram-API (Instagram-Login).

  Secrets: IG_ACCESS_TOKEN, IG_USER_ID
  Merkt sich veröffentlichte Themen in pipeline/data/ig_posted.json – nichts wird doppelt gepostet.
  Gepostet werden nur Karussells, die schon live auf der Website liegen (Instagram lädt die Bilder per URL).

  --dry-run   nur anzeigen, was gepostet würde
  --slug X    ein bestimmtes Thema posten
"""
import argparse, datetime, glob, json, os, sys, time
import requests

API = "https://graph.instagram.com/v23.0"
SITE = "https://tasteitmakeit.com"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
LOG = os.path.join(HERE, "data", "ig_posted.json")


def call(method, path, **params):
    params["access_token"] = os.environ["IG_ACCESS_TOKEN"]
    r = requests.request(method, f"{API}/{path}", params=params, timeout=60)
    if not r.ok:
        sys.exit(f"Instagram-Fehler {r.status_code} bei {path}: {r.text[:300]}")
    return r.json()


def wait_ready(cid):
    for _ in range(30):
        s = call("GET", cid, fields="status_code").get("status_code")
        if s == "FINISHED":
            return
        if s in ("ERROR", "EXPIRED"):
            sys.exit(f"Container {cid}: {s}")
        time.sleep(5)
    sys.exit(f"Container {cid} wurde nicht rechtzeitig fertig")


def slides(slug):
    fs = glob.glob(os.path.join(ROOT, "public", "ig", slug, "s*.jpg"))
    return sorted(fs, key=lambda f: int(os.path.basename(f)[1:-4]))


def live(url):
    try:
        return requests.head(url, timeout=20).status_code == 200
    except requests.RequestException:
        return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--slug")
    a = ap.parse_args()
    log = json.load(open(LOG)) if os.path.exists(LOG) else []
    done = {x["slug"] for x in log}
    topics = json.load(open(os.path.join(ROOT, "data", "site.json")))["topics"]
    pick = None
    for t in topics:
        if (a.slug and t["slug"] != a.slug) or (not a.slug and t["slug"] in done):
            continue
        fs = slides(t["slug"])
        if len(fs) < 2 or not os.path.exists(os.path.join(ROOT, "public", "ig", t["slug"], "caption.txt")):
            continue
        urls = [f"{SITE}/ig/{t['slug']}/{os.path.basename(f)}" for f in fs]
        if all(live(u) for u in urls):
            pick = (t, urls)
            break
    if not pick:
        print("Nichts zu posten (alle Themen veröffentlicht oder Karussells noch nicht live).")
        return
    t, urls = pick
    caption = open(os.path.join(ROOT, "public", "ig", t["slug"], "caption.txt")).read()
    print(f"Poste „{t['title']}“ mit {len(urls)} Bildern")
    if a.dry_run:
        print("\n".join(urls)); print("---"); print(caption)
        return
    uid = os.environ["IG_USER_ID"]
    children = [call("POST", f"{uid}/media", image_url=u, is_carousel_item="true")["id"] for u in urls]
    for c in children:
        wait_ready(c)
    cid = call("POST", f"{uid}/media", media_type="CAROUSEL", children=",".join(children), caption=caption)["id"]
    wait_ready(cid)
    mid = call("POST", f"{uid}/media_publish", creation_id=cid)["id"]
    link = call("GET", mid, fields="permalink").get("permalink")
    log.append({"slug": t["slug"], "media_id": mid, "permalink": link, "posted_at": datetime.date.today().isoformat()})
    json.dump(log, open(LOG, "w"), ensure_ascii=False, indent=1)
    print("Veröffentlicht:", link)


if __name__ == "__main__":
    main()
