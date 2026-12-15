"""Buchungsknopf je Restaurant: Partnerlink > direkter Buchungslink > Website."""
import json
from urllib.parse import quote, urlsplit, urlunsplit, parse_qsl, urlencode

STALE = {"datetime", "searchdatetime", "covers", "partysize", "date", "time", "dateTime", "persons"}


def clean_url(u):
    """Widget-URLs in klickbare Buchungslinks umwandeln und fest eingebaute
    Datums-/Personen-Parameter entfernen (Buttons sind oft Jahre alt)."""
    if u.startswith("//"):
        u = "https:" + u
    p = urlsplit(u)
    qs = dict(parse_qsl(p.query))
    if "opentable" in p.netloc and "rid" in qs:          # Widget-Loader -> Buchungsseite
        return f"https://www.opentable.de/restref/client/?rid={qs['rid']}&lang=de-DE"
    if "resmio" in p.netloc and p.path.endswith("/widget"):
        return f"https://{p.netloc}{p.path}"
    if p.path in ("", "/") and not p.query:              # nur Startseite des Anbieters -> unbrauchbar
        return None
    q = [(k, v) for k, v in parse_qsl(p.query) if k not in STALE]
    return urlunsplit((p.scheme, p.netloc, p.path, urlencode(q), ""))

CFG = json.load(open("affiliate_config.json"))
ORDER = ["thefork", "opentable", "quandoo", "resmio", "aleno", "formitable", "dish_reservation", "tablein", "google_reserve"]


def booking_link(restaurant):
    b = restaurant.get("booking") or {}
    # zuerst Anbieter mit freigeschaltetem Partnerprogramm
    b = {k: clean_url(v) for k, v in b.items()}
    b = {k: v for k, v in b.items() if v}
    for prov in ORDER:
        tpl = CFG.get(prov, {}).get("template")
        if prov in b and tpl:
            return {"url": tpl.replace("{url}", quote(b[prov], safe="")), "provider": prov, "affiliate": True}
    for prov in ORDER:
        if prov in b:
            return {"url": b[prov], "provider": prov, "affiliate": False}
    return {"url": restaurant.get("website"), "provider": "website", "affiliate": False}
