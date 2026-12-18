#!/usr/bin/env python3
"""
Plant die Instagram-Karussells: ein Thema pro Tag, feste Reihenfolge, nichts doppelt.

  pipeline/data/ig_schedule.json   {"2026-12-18": "rosenkohl", ...}
  public/ig/day/<datum>.json       was Make an diesem Tag postet (Bilder + Caption)

Make ruft täglich /ig/day/<heutiges Datum>.json ab. Fehlt die Datei, wird nichts gepostet.
"""
import datetime, json, os
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = "https://tasteitmakeit.com"
PLAN = os.path.join(HERE, "data", "ig_schedule.json")
DONE = os.path.join(HERE, "data", "ig_done.json")  # Tage, die schon (z. B. von Hand) gepostet wurden – keine Datei mehr
DAYDIR = os.path.join(ROOT, "public", "ig", "day")
AHEAD = 14


def slides(slug):
    d = os.path.join(ROOT, "public", "ig", slug)
    if not os.path.exists(os.path.join(d, "caption.txt")):
        return []
    fs = [f for f in os.listdir(d) if f.startswith("s") and f.endswith(".jpg")]
    return sorted(fs, key=lambda f: int(f[1:-4]))


def main():
    today = datetime.datetime.now(ZoneInfo("Europe/Berlin")).date()
    plan = json.load(open(PLAN)) if os.path.exists(PLAN) else {}
    topics = {t["slug"]: t for t in json.load(open(os.path.join(ROOT, "data", "site.json")))["topics"]}
    used = set(plan.values())
    queue = [s for s in topics if s not in used and len(slides(s)) >= 2]
    for i in range(AHEAD):
        day = (today + datetime.timedelta(days=i)).isoformat()
        if day not in plan and queue:
            plan[day] = queue.pop(0)
    json.dump(dict(sorted(plan.items())), open(PLAN, "w"), ensure_ascii=False, indent=1)

    done = set(json.load(open(DONE))) if os.path.exists(DONE) else set()
    os.makedirs(DAYDIR, exist_ok=True)
    for f in os.listdir(DAYDIR):
        os.remove(os.path.join(DAYDIR, f))
    for day, slug in plan.items():
        if day < today.isoformat() or day in done or slug not in topics:
            continue
        fs = slides(slug)
        if len(fs) < 2:
            continue
        cap = open(os.path.join(ROOT, "public", "ig", slug, "caption.txt")).read()
        out = {"date": day, "slug": slug, "title": topics[slug]["title"], "caption": cap,
               "files": [{"media_type": "IMAGE", "image_url": f"{SITE}/ig/{slug}/{f}"} for f in fs[:10]],
               "link": f"{SITE}/de/{topics[slug].get('city', 'muenchen')}/{slug}/"}
        json.dump(out, open(os.path.join(DAYDIR, f"{day}.json"), "w"), ensure_ascii=False, indent=1)
    print("Geplant:", ", ".join(f"{d} {s}" for d, s in sorted(plan.items()) if d >= today.isoformat())[:400])


if __name__ == "__main__":
    main()
