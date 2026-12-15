#!/usr/bin/env python3
"""
Schritt 0: Rezept-Keywords aus Google Trends holen.

Ablauf: Start-Keyword (z.B. "rezepte" oder "rosenkohl rezepte")
  -> verwandte Suchanfragen (Top + Steigend)
  -> nur Anfragen mit "rezept" bzw. Gerichts-Kombinationen behalten
  -> optional eine Ebene tiefer (--depth 2): "rosenkohl rezepte" -> "rosenkohl mit speck"

Quelle 1 (empfohlen): SerpAPI, Engine google_trends  -> SERPAPI_KEY setzen
Quelle 2: pytrends (inoffiziell, von Servern oft gesperrt; vom eigenen Rechner meist ok)

Ergebnis: data/trend_keywords.json  [{keyword, parent, type: top|rising, value}]

Aufruf:
  SERPAPI_KEY=... python3 trends_keywords.py --seed rezepte --depth 2 --timeframe "today 1-m"
"""
import argparse, json, os, re, time

STOP = re.compile(r"\b(chefkoch|thermomix|lidl|aldi|youtube|pdf|kalorien|einfach|schnell|lecker|kinder|airfryer|heißluftfritteuse)\b", re.I)


def related_serpapi(q, geo, timeframe):
    import requests
    r = requests.get("https://serpapi.com/search.json", timeout=60, params={
        "engine": "google_trends", "q": q, "geo": geo, "date": timeframe,
        "data_type": "RELATED_QUERIES", "hl": "de", "api_key": os.environ["SERPAPI_KEY"]})
    rq = r.json().get("related_queries", {})
    out = []
    for typ in ("top", "rising"):
        for it in rq.get(typ, []) or []:
            out.append({"keyword": it["query"], "type": typ, "value": it.get("extracted_value", it.get("value"))})
    return out


def related_pytrends(q, geo, timeframe):
    from pytrends.request import TrendReq
    p = TrendReq(hl="de-DE", tz=60, timeout=(10, 25), retries=2, backoff_factor=2)
    p.build_payload([q], geo=geo, timeframe=timeframe)
    res = p.related_queries().get(q, {})
    out = []
    for typ in ("top", "rising"):
        df = res.get(typ)
        if df is not None:
            out += [{"keyword": k, "type": typ, "value": v} for k, v in zip(df["query"], df["value"])]
    return out


def keep(kw):
    return not STOP.search(kw) and len(kw.split()) <= 6


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", action="append", default=None, help="mehrfach möglich")
    ap.add_argument("--geo", default="DE")
    ap.add_argument("--timeframe", default="today 1-m")
    ap.add_argument("--depth", type=int, default=2)
    ap.add_argument("--max-children", type=int, default=15)
    ap.add_argument("--out", default="data/trend_keywords.json")
    a = ap.parse_args()
    fetch = related_serpapi if os.environ.get("SERPAPI_KEY") else related_pytrends
    seeds = a.seed or ["rezepte"]
    seen, result, frontier = set(), [], [(s, None) for s in seeds]
    for level in range(a.depth):
        nxt = []
        for q, parent in frontier:
            try:
                rel = fetch(q, a.geo, a.timeframe)
            except Exception as e:
                print("Fehler bei", q, e); time.sleep(10); continue
            for it in rel:
                kw = it["keyword"].lower().strip()
                if kw in seen or not keep(kw):
                    continue
                seen.add(kw)
                result.append({**it, "keyword": kw, "parent": q, "level": level + 1})
                nxt.append((kw, q))
            time.sleep(2)
        # nur die stärksten Kinder weiter vertiefen; Rezept-Anfragen bevorzugen
        nxt.sort(key=lambda x: ("rezept" not in x[0],))
        frontier = nxt[: a.max_children]
    json.dump(result, open(a.out, "w"), ensure_ascii=False, indent=1)
    for r in result:
        print(f'{r["level"]} {r["type"]:<6} {str(r["value"]):>8}  {r["keyword"]}   <- {r["parent"]}')


if __name__ == "__main__":
    main()
