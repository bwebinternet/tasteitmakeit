#!/usr/bin/env python3
"""
Erzeugt die offenen Fotos aus data/image_prompts.json über die Higgsfield-API und legt sie als JPEG
unter public/img/... ab (Titelbild 1600×1067, Gerichte 1000×750). Erledigte Aufträge werden entfernt.

Umgebung: HF_API_KEY (GitHub-Secret; alternativ HF_API_KEY_ID + HF_API_KEY_SECRET)
          HF_IMAGE_MODEL (optional, Standard: higgsfield-ai/soul/v2/standard)
Aufruf:   python3 make_images.py [--max 40]
"""
import argparse, io, json, os, sys, time, uuid
import requests
from PIL import Image

API = "https://api.higgsfield.ai"
MODEL = os.environ.get("HF_IMAGE_MODEL", "higgsfield-ai/soul/v2/standard")
STYLE = (" Editorial food photography for a modern food magazine, natural window light, real home kitchen or rustic "
         "restaurant table, shallow depth of field, appetizing, true-to-life colors, no text, no logos, no people's faces.")
SIZES = {"3:2": (1600, 1067), "4:3": (1000, 750)}
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
TODO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "image_prompts.json")


def credential():
    """Ein Schlüssel (HF_API_KEY, oft schon „ID:Secret“) oder getrennt HF_API_KEY_ID + HF_API_KEY_SECRET."""
    if os.environ.get("HF_API_KEY_ID") and os.environ.get("HF_API_KEY_SECRET"):
        return f"{os.environ['HF_API_KEY_ID']}:{os.environ['HF_API_KEY_SECRET']}"
    return os.environ.get("HF_API_KEY", "").strip()


def headers():
    key = credential()
    h = {"Authorization": f"Key {key}", "Content-Type": "application/json"}
    if ":" not in key:  # älteres Format mit nur einem Schlüssel
        h["hf-api-key"] = key
    return h


def generate(prompt):
    r = requests.post(f"{API}/{MODEL}", headers={**headers(), "Idempotency-Key": str(uuid.uuid4())},
                      json={"prompt": prompt + STYLE}, timeout=60)
    r.raise_for_status()
    job = r.json()
    url = job.get("status_url") or f"{API}/requests/{job['request_id']}/status"
    for _ in range(90):  # höchstens ~6 Minuten
        try:
            s = requests.get(url, headers=headers(), timeout=30).json()
        except (requests.RequestException, ValueError):  # kurze Netzstörung: einfach weiter abfragen
            time.sleep(5)
            continue
        st = s.get("status")
        if st == "completed":
            return s["images"][0]["url"]
        if st in ("failed", "nsfw", "canceled"):
            raise RuntimeError(f"Status {st}")
        time.sleep(4)
    raise TimeoutError("keine Antwort")


def save(url, path, aspect):
    img = Image.open(io.BytesIO(requests.get(url, timeout=60).content)).convert("RGB")
    w, h = SIZES.get(aspect, SIZES["4:3"])
    # mittig auf das Seitenverhältnis zuschneiden, dann verkleinern
    tw, th = (img.width, round(img.width * h / w)) if img.width * h / w <= img.height else (round(img.height * w / h), img.height)
    left, top = (img.width - tw) // 2, (img.height - th) // 2
    img = img.crop((left, top, left + tw, top + th)).resize((w, h), Image.LANCZOS)
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    img.save(full, "JPEG", quality=82, optimize=True, progressive=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--max", type=int, default=40, help="höchstens so viele Bilder pro Lauf (Kosten)")
    a = ap.parse_args()
    if not credential():
        sys.exit("Kein Higgsfield-Schlüssel gesetzt – Fotos übersprungen.")
    todo = json.load(open(TODO)) if os.path.exists(TODO) else []
    rest, done = [], 0
    for job in todo:
        if done >= a.max or not job.get("prompt") or os.path.exists(os.path.join(ROOT, job["path"])):
            rest.append(job) if done >= a.max else None
            continue
        try:
            save(generate(job["prompt"]), job["path"], job.get("aspect", "4:3"))
            done += 1
            print("✓", job["path"], flush=True)
        except Exception as e:
            print("FEHLER", job["path"], type(e).__name__, str(e)[:200], flush=True)
            job["tries"] = job.get("tries", 0) + 1
            if job["tries"] < 3:
                rest.append(job)
    json.dump(rest, open(TODO, "w"), ensure_ascii=False, indent=1)
    print(f"{done} Fotos erzeugt, {len(rest)} offen.")


if __name__ == "__main__":
    main()
