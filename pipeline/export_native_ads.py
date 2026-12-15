#!/usr/bin/env python3
"""Schreibt alle Native-Ad-Schlagzeilen aus data/site.json nach pipeline/data/native_ads.csv
(eine Zeile pro Anzeige: Ziel-URL, Bild-URL, Schlagzeile, Text) – zum Import in Taboola, Outbrain & Co."""
import csv, json, os

ROOT = os.path.join(os.path.dirname(__file__), "..")
site = json.load(open(os.path.join(ROOT, "data", "site.json")))
base = site["site"]["url"]
out = os.path.join(os.path.dirname(__file__), "data", "native_ads.csv")
n = 0
with open(out, "w", newline="", encoding="utf-8-sig") as f:  # utf-8-sig: Umlaute korrekt in Excel
    w = csv.writer(f, delimiter=";")
    w.writerow(["thema", "url", "bild", "schlagzeile", "text"])
    for t in site["topics"]:
        url = f"{base}/de/{t['city']}/{t['slug']}/?utm_source=native&utm_medium=cpc&utm_campaign={t['slug']}"
        img = f"{base}{t['hero']['src']}" if t.get("hero") else ""
        for i, a in enumerate(t.get("nativeAds") or []):
            w.writerow([t["slug"], url + f"&utm_content=v{i + 1}", img, a["headline"], a.get("text", "")])
            n += 1
print(f"{n} Native-Ad-Schlagzeilen -> {out}")
