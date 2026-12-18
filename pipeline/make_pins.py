#!/usr/bin/env python3
"""
Erzeugt Pinterest-Bilder (1000×1500, Hochformat 2:3) aus den vorhandenen Fotos:
oben das Foto, darunter groß der Rezepttitel, eine Unterzeile und klein der Absender.

  public/pins/<slug>/p0.jpg   Grundrezept des Themas
  public/pins/<slug>/pN.jpg   Gericht N

Vorhandene Pins werden übersprungen (--force erzeugt alle neu). Kostet keine Bild-Credits.
"""
import argparse, json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts")
W, H, PHOTO_H, PAD = 1000, 1500, 860, 64
INK, RED, MUTED, BG = (20, 20, 20), (210, 58, 28), (95, 95, 95), (255, 255, 255)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def wrap(draw, text, fnt, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = f"{cur} {w}".strip()
        if draw.textlength(t, font=fnt) <= width:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def fit_title(draw, text, width, max_lines=3):
    for size in range(112, 54, -4):
        f = font("Archivo-Condensed-ExtraBold.ttf", size)
        lines = wrap(draw, text, f, width)
        if len(lines) <= max_lines and all(draw.textlength(l, font=f) <= width for l in lines):
            return f, lines
    f = font("Archivo-Condensed-ExtraBold.ttf", 54)
    lines = wrap(draw, text, f, width)[:max_lines]
    lines[-1] = lines[-1].rstrip(".,;:") + " …"
    return f, lines


def cover(img, w, h):
    s = max(w / img.width, h / img.height)
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    l, t = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((l, t, l + w, t + h))


def make_pin(photo, kicker, title, sub, out):
    pin = Image.new("RGB", (W, H), BG)
    pin.paste(cover(Image.open(photo).convert("RGB"), W, PHOTO_H), (0, 0))
    d = ImageDraw.Draw(pin)
    d.rectangle([0, PHOTO_H, W, PHOTO_H + 10], fill=RED)
    y = PHOTO_H + 52
    k = font("Archivo-SemiBold.ttf", 28)
    d.text((PAD, y), kicker.upper(), font=k, fill=RED)
    y += 54
    tf, lines = fit_title(d, title, W - 2 * PAD)
    lh = round(tf.size * 1.02)
    for l in lines:
        d.text((PAD, y), l, font=tf, fill=INK)
        y += lh
    y += 18
    # Unterzeile darf nicht in die Trennlinie unten laufen: Schrift verkleinern, notfalls nur eine Zeile
    room = (H - 78 - 26 - 14) - y
    for size in (34, 30, 27):
        sf = font("SourceSerif4-Regular.ttf", size)
        step = round(size * 1.35)
        sl = wrap(d, sub, sf, W - 2 * PAD)
        if len(sl) <= 2 and len(sl) * step <= room:
            break
    sl = sl[:max(0, min(2, room // step))]
    for l in sl:
        d.text((PAD, y), l, font=sf, fill=MUTED)
        y += step
    # Absender klein unten
    bf, uf = font("Archivo-Condensed-ExtraBold.ttf", 40), font("Archivo-SemiBold.ttf", 26)
    by = H - 78
    d.line([PAD, by - 26, W - PAD, by - 26], fill=(225, 225, 225), width=2)
    d.text((PAD, by), "Taste it. Make it", font=bf, fill=INK)
    d.text((PAD + d.textlength("Taste it. Make it", font=bf), by), ".", font=bf, fill=RED)
    url = "tasteitmakeit.com"
    d.text((W - PAD - d.textlength(url, font=uf), by + 10), url, font=uf, fill=MUTED)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    pin.save(out, "JPEG", quality=82, optimize=True, progressive=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--only", help="nur dieses Thema (Slug)")
    a = ap.parse_args()
    site = json.load(open(os.path.join(ROOT, "data", "site.json")))
    made = 0
    for t in site["topics"]:
        if a.only and t["slug"] != a.only:
            continue
        city = t.get("cityName", "München")
        n = len(t["dishes"])
        jobs = []
        if t.get("hero"):
            jobs.append((t["hero"]["src"], f"Rezept · {city}", t["base"]["title"],
                         f"Grundrezept zum Nachkochen – und {n} Varianten von {city}s Speisekarten", 0))
        for i, d in enumerate(t["dishes"], 1):
            if d.get("image"):
                jobs.append((d["image"], f"Rezept · gesehen in {city}", d["title"],
                             f"Zum Nachkochen – und wo es das Original in {city} gibt", i))
        for src, kick, title, sub, i in jobs:
            photo = os.path.join(ROOT, "public", src.lstrip("/"))
            out = os.path.join(ROOT, "public", "pins", t["slug"], f"p{i}.jpg")
            if not os.path.exists(photo) or (os.path.exists(out) and not a.force):
                continue
            make_pin(photo, kick, title, sub, out)
            made += 1
    print(f"{made} Pinterest-Bilder erzeugt.")


if __name__ == "__main__":
    main()
