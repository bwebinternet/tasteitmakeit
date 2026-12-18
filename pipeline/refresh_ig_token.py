#!/usr/bin/env python3
"""Verlängert den Instagram-Token (gilt 60 Tage) und gibt den neuen auf stdout aus – für `gh secret set`."""
import os, sys, requests
r = requests.get("https://graph.instagram.com/refresh_access_token",
                 params={"grant_type": "ig_refresh_token", "access_token": os.environ["IG_ACCESS_TOKEN"]}, timeout=30)
if not r.ok:
    sys.exit(f"Token-Verlängerung fehlgeschlagen: {r.status_code} {r.text[:200]}")
j = r.json()
print(f"::add-mask::{j['access_token']}", file=sys.stderr)
print(f"Token gilt noch {j.get('expires_in', 0) // 86400} Tage", file=sys.stderr)
print(j["access_token"])
