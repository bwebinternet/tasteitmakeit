#!/usr/bin/env python3
"""
Holt die häufig gesuchten Gerichte von der Website (/api/trending: mind. 2 Suchen, mind. 3 Restaurants)
und hängt sie an data/trend_keywords.json an. So entstehen Themenseiten für das, was Besucher suchen.
"""
import json, os, sys
import requests

URL = os.environ.get("SITE_URL", "https://tasteitmakeit.com") + "/api/trending"
OUT = "data/trend_keywords.json"

try:
    terms = requests.get(URL, timeout=20, headers={"User-Agent": "TasteItMakeItBot/1.0"}).json().get("terms", [])
except Exception as e:
    sys.exit(f"Suchbegriffe nicht abrufbar: {e}")
kws = json.load(open(OUT)) if os.path.exists(OUT) else []
have = {k["keyword"].lower() for k in kws}
new = [{"keyword": t["term"], "parent": "suche", "type": "search", "value": t["n"]}
       for t in terms if t["term"].lower() not in have]
json.dump(kws + new, open(OUT, "w"), ensure_ascii=False, indent=1)
print(f"{len(terms)} beliebte Suchbegriffe, {len(new)} neu: {', '.join(t['keyword'] for t in new[:15])}")
