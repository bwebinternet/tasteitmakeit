#!/usr/bin/env python3
"""
Holt die Zahlen aus Cloudflare Web Analytics (nur lesend, Secret CF_ANALYTICS_TOKEN)
und schreibt sie nach pipeline/data/stats/web.json:

  days       Besuche und Seitenaufrufe pro Tag (bleibt dauerhaft erhalten, wird fortgeschrieben)
  last30     Top-Seiten, Referrer, Länder, Geräte der letzten 30 Tage
  searches   Suchbegriffe auf der Seite (aus D1, falls CF_ACCOUNT_ID/D1 erreichbar) – optional
"""
import datetime, json, os, sys
import requests

HOST = "tasteitmakeit.com"
API = "https://api.cloudflare.com/client/v4"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "stats", "web.json")
TOKEN = os.environ.get("CF_ANALYTICS_TOKEN", "")
ACCOUNT = "a62167c36b8424635d51e6e7c1d1f653"  # Cloudflare-Konto-ID (nicht geheim)


def gql(query, variables):
    r = requests.post(f"{API}/graphql", json={"query": query, "variables": variables},
                      headers={"Authorization": f"Bearer {TOKEN}"}, timeout=60)
    r.raise_for_status()
    j = r.json()
    if j.get("errors"):
        sys.exit("GraphQL-Fehler: " + json.dumps(j["errors"])[:600])
    return j["data"]


def account_id():
    if os.environ.get("CF_ACCOUNT_ID"):
        return os.environ["CF_ACCOUNT_ID"]
    if ACCOUNT:
        return ACCOUNT
    r = requests.get(f"{API}/accounts", headers={"Authorization": f"Bearer {TOKEN}"}, timeout=30).json()
    accs = r.get("result") or []
    if not accs:
        sys.exit("Kein Konto für den Token gefunden: " + json.dumps(r.get("errors"))[:300])
    return accs[0]["id"]


Q = """query($acc: String!, $from: Date!, $to: Date!, $host: String!) {
  viewer { accounts(filter: {accountTag: $acc}) {
    days: rumPageloadEventsAdaptiveGroups(limit: 100, orderBy: [date_ASC],
      filter: {date_geq: $from, date_leq: $to, requestHost: $host}) { count sum { visits } dimensions { date } }
    pages: rumPageloadEventsAdaptiveGroups(limit: 40, orderBy: [count_DESC],
      filter: {date_geq: $from, date_leq: $to, requestHost: $host}) { count sum { visits } dimensions { requestPath } }
    refs: rumPageloadEventsAdaptiveGroups(limit: 25, orderBy: [sum_visits_DESC],
      filter: {date_geq: $from, date_leq: $to, requestHost: $host}) { count sum { visits } dimensions { refererHost } }
    countries: rumPageloadEventsAdaptiveGroups(limit: 15, orderBy: [sum_visits_DESC],
      filter: {date_geq: $from, date_leq: $to, requestHost: $host}) { sum { visits } dimensions { countryName } }
    devices: rumPageloadEventsAdaptiveGroups(limit: 5, orderBy: [sum_visits_DESC],
      filter: {date_geq: $from, date_leq: $to, requestHost: $host}) { sum { visits } dimensions { deviceType } }
  } } }"""


def main():
    if not TOKEN:
        print("Kein CF_ANALYTICS_TOKEN – Statistik übersprungen.")
        return
    today = datetime.date.today()
    frm = (today - datetime.timedelta(days=30)).isoformat()
    acc = account_id()
    d = gql(Q, {"acc": acc, "from": frm, "to": today.isoformat(), "host": HOST})["viewer"]["accounts"][0]
    old = json.load(open(OUT)) if os.path.exists(OUT) else {}
    days = {x["date"]: x for x in old.get("days", [])}
    for x in d["days"]:
        days[x["dimensions"]["date"]] = {"date": x["dimensions"]["date"], "visits": x["sum"]["visits"], "pageviews": x["count"]}
    flat = lambda rows, key: [{key: r["dimensions"][key] or "(direkt)", "visits": r["sum"]["visits"], **({"pageviews": r["count"]} if "count" in r else {})} for r in rows]
    out = {
        "updated": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
        "host": HOST,
        "days": [days[k] for k in sorted(days)],
        "last30": {
            "from": frm, "to": today.isoformat(),
            "visits": sum(x["sum"]["visits"] for x in d["days"]),
            "pageviews": sum(x["count"] for x in d["days"]),
            "pages": flat(d["pages"], "requestPath"),
            "referrers": flat(d["refs"], "refererHost"),
            "countries": flat(d["countries"], "countryName"),
            "devices": flat(d["devices"], "deviceType"),
        },
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(out, open(OUT, "w"), ensure_ascii=False, indent=1)
    print(f"30 Tage: {out['last30']['visits']} Besuche, {out['last30']['pageviews']} Seitenaufrufe")


if __name__ == "__main__":
    main()
