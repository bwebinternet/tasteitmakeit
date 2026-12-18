#!/usr/bin/env python3
"""
Erzeugt Instagram-Karussells (1080×1350, 4:5) pro Thema aus data/site.json:

  public/ig/<slug>/s1.jpg      Titelbild mit Foto
  public/ig/<slug>/s2.jpg …    Zutaten, Zubereitung (so viele Folien wie nötig)
  public/ig/<slug>/sN.jpg      "Gesehen in München": Gerichte und Restaurants
  public/ig/<slug>/sN+1.jpg    Abschluss: Link in Bio
  public/ig/<slug>/caption.txt Bildunterschrift mit Hashtags

Vorhandene Karussells werden übersprungen (--force erzeugt neu). Kostet keine Bild-Credits.
"""
import argparse, json, os, re
from PIL import Image, ImageDraw
from make_pins import font, wrap, fit_title, cover, INK, RED, MUTED, BG, ROOT

W, H, PAD = 1080, 1350, 80
TINT = (243, 242, 238)
MAX_SLIDES = 10  # Instagram erlaubt höchstens 10 Bilder pro Karussell


def base_slide(n=None, total=None):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, W, 14], fill=RED)
    bf = font("Archivo-Condensed-ExtraBold.ttf", 34)
    y = H - 74
    d.text((PAD, y), "Taste it. Make it", font=bf, fill=INK)
    d.text((PAD + d.textlength("Taste it. Make it", font=bf), y), ".", font=bf, fill=RED)
    if n and total:
        sf = font("Archivo-SemiBold.ttf", 26)
        t = f"{n} / {total}"
        d.text((W - PAD - d.textlength(t, font=sf), y + 6), t, font=sf, fill=MUTED)
    return img, d


def title_slide(t, photo):
    img, d = base_slide()
    ph = 860
    img.paste(cover(Image.open(photo).convert("RGB"), W, ph), (0, 0))
    d.rectangle([0, ph, W, ph + 12], fill=RED)
    y = ph + 46
    d.text((PAD, y), f"REZEPT · GESEHEN IN {t.get('cityName', 'München').upper()}", font=font("Archivo-SemiBold.ttf", 28), fill=RED)
    y += 50
    tf, lines = fit_title(d, t["base"]["title"], W - 2 * PAD, max_lines=2)
    tf = font("Archivo-Condensed-ExtraBold.ttf", min(tf.size, 96))
    lines = wrap(d, t["base"]["title"], tf, W - 2 * PAD)[:2]
    for l in lines:
        d.text((PAD, y), l, font=tf, fill=INK)
        y += round(tf.size * 1.02)
    sf = font("SourceSerif4-Regular.ttf", 32)
    d.text((PAD, y + 10), f"Grundrezept + {len(t['dishes'])} Ideen von Münchner Karten – wischen", font=sf, fill=MUTED)
    return img


def text_slides(heading, blocks):
    """blocks: Liste von (Kopf, Text) – gleichmäßig auf so wenige Folien wie nötig verteilt."""
    hf = font("Archivo-Condensed-ExtraBold.ttf", 96)
    kf = font("Archivo-SemiBold.ttf", 40)
    tf = font("SourceSerif4-Regular.ttf", 38)
    lh, top, bottom = 54, 210, H - 140
    probe = ImageDraw.Draw(Image.new("RGB", (10, 10)))

    def layout(head, text):
        indent = 64 if head else 44
        tl = wrap(probe, text, tf, W - 2 * PAD - indent) if text else []
        return tl, (58 if head else 0) + len(tl) * lh + (30 if head else 14)

    items = [(h, x, *layout(h, x)) for h, x in blocks]
    room = bottom - top
    # 1. wie viele Folien braucht es mindestens?
    n, used = 1, 0
    for *_, need in items:
        if used + need > room and used:
            n, used = n + 1, 0
        used += need
    # 2. gleichmäßig aufteilen, damit keine Folie fast leer bleibt
    total = sum(i[3] for i in items)
    groups, cur, acc = [], [], 0
    for it in items:
        target = total * (len(groups) + 1) / n
        if cur and acc + it[3] / 2 > target and len(groups) < n - 1:
            groups.append(cur)
            cur = []
        cur.append(it)
        acc += it[3]
    groups.append(cur)

    slides = []
    for g in groups:
        img, d = base_slide()
        d.text((PAD, 70), heading, font=hf, fill=INK)
        y = top
        for head, _, tl, _ in g:
            if head:
                num, _, h = head.partition("|")
                d.ellipse([PAD, y + 2, PAD + 46, y + 48], fill=RED)
                d.text((PAD + 23 - d.textlength(num, font=kf) / 2, y + 1), num, font=kf, fill=BG)
                d.text((PAD + 64, y), h, font=kf, fill=INK)
                y += 58
            for k, l in enumerate(tl):
                if head:
                    d.text((PAD + 64, y), l, font=tf, fill=INK)
                else:
                    if k == 0:
                        d.ellipse([PAD + 4, y + 20, PAD + 18, y + 34], fill=RED)
                    d.text((PAD + 44, y), l, font=tf, fill=INK)
                y += lh
            y += 30 if head else 14
        slides.append(img)
    return slides


def places_slide(t):
    img, d = base_slide()
    d.text((PAD, 70), f"Gesehen in {t.get('cityName', 'München')}", font=font("Archivo-Condensed-ExtraBold.ttf", 96), fill=INK)
    y = 220
    gf, rf = font("Archivo-SemiBold.ttf", 40), font("SourceSerif4-Regular.ttf", 36)
    for dish in t["dishes"][:6]:
        names = list(dict.fromkeys(r["name"] for r in dish["restaurants"]))
        rest = ", ".join(names[:2]) + (f" + {len(names) - 2} weitere" if len(names) > 2 else "")
        gl = wrap(d, dish["title"], gf, W - 2 * PAD)[:2]
        rl = wrap(d, rest, rf, W - 2 * PAD)[:2]
        if y + len(gl) * 52 + len(rl) * 48 + 40 > H - 150:
            break
        for l in gl:
            d.text((PAD, y), l, font=gf, fill=INK)
            y += 52
        for l in rl:
            d.text((PAD, y), l, font=rf, fill=RED)
            y += 48
        d.line([PAD, y + 16, W - PAD, y + 16], fill=(225, 225, 225), width=2)
        y += 40
    return img


def end_slide(t):
    img, d = base_slide()
    d.rectangle([0, 14, W, H - 130], fill=TINT)
    hf = font("Archivo-Condensed-ExtraBold.ttf", 104)
    y = 300
    for l in ["Ganzes Rezept", "& alle Restaurants:"]:
        d.text((PAD, y), l, font=hf, fill=INK)
        y += 106
    d.text((PAD, y + 20), "Link in Bio", font=hf, fill=RED)
    sf = font("SourceSerif4-Regular.ttf", 34)
    y += 180
    for l in wrap(d, "Speichern, nachkochen – oder direkt im Wirtshaus bestellen. tasteitmakeit.com", sf, W - 2 * PAD):
        d.text((PAD, y), l, font=sf, fill=MUTED)
        y += 48
    return img


def short(text, n=150):
    """Schritt für die Folie kürzen: ganze Sätze, bis die Länge erreicht ist."""
    out = ""
    for s in re.split(r"(?<=[.!?])\s+", text):
        if out and len(out) + len(s) > n:
            break
        out = f"{out} {s}".strip()
    return out


HANDLES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "instagram_handles.json")
STOP = {"restaurant", "gasthof", "gasthaus", "wirtshaus", "cafe", "bar", "muenchen", "munich", "munchen", "official", "zum", "zur", "der", "die", "das", "und", "the", "www", "com"}


def norm(x):
    x = x.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    return re.sub(r"[^a-z0-9]+", " ", x)


def plausible(handle, name, website):
    """Profil gehört erkennbar zum Restaurant: ein Wortteil (ab 4 Zeichen) aus Name oder Domain steckt im Handle."""
    h = norm(handle).replace(" ", "")
    dom = re.sub(r"^https?://(www\.)?", "", website or "").split("/")[0].rsplit(".", 1)[0]
    words = {w for w in (norm(name) + " " + norm(dom)).split() if len(w) >= 4 and w not in STOP}
    return any(w in h for w in words)


def mentions(t, limit=6):
    known = json.load(open(HANDLES)) if os.path.exists(HANDLES) else {}
    out = []
    for dish in t["dishes"][:6]:
        for r in dish["restaurants"]:
            h = known.get(r.get("website") or "")
            if h and plausible(h, r["name"], r.get("website")) and h not in out:
                out.append(h)
    return out[:limit]


def caption(t):
    tags = ["#rezept", "#rezepte", "#münchen", "#kochen", "#nachkochen", "#foodmunich", "#münchenisst", "#tasteitmakeit"]
    kw = re.sub(r"[^a-zäöüß]", "", (t.get("keyword") or t["slug"]).lower().split()[0])
    if kw:
        tags.insert(0, f"#{kw}")
    if re.search(r"wirtshaus|bayer", json.dumps(t, ensure_ascii=False).lower()):
        tags += ["#wirtshaus", "#bayerischeküche"]
    return (f"{t['title']}\n\n{t['standfirst']}\n\n"
            f"Im Karussell: Grundrezept und wo es das in {t.get('cityName', 'München')} gerade gibt. "
            "Ganzes Rezept mit allen Restaurants: Link in Bio.\n\n"
            + (("Gesehen bei " + " ".join("@" + h for h in mentions(t)) + "\n\n") if mentions(t) else "")
            +
            "Rezept mit KI-Unterstützung erstellt, Fotos sind Symbolbilder.\n\n" + " ".join(dict.fromkeys(tags)))


def make(t, out):
    photo = os.path.join(ROOT, "public", (t.get("hero") or {}).get("src", "").lstrip("/"))
    if not t.get("hero") or not os.path.exists(photo):
        return False
    b = t["base"]
    slides = [title_slide(t, photo)]
    slides += text_slides("Zutaten", [(None, i) for i in b["ingredients"]])
    slides += text_slides("Zubereitung", [(f"{i}|{h}", short(x)) for i, (h, x) in enumerate(b["steps"], 1)])
    slides += [places_slide(t), end_slide(t)]
    if len(slides) > MAX_SLIDES:  # zu lang: Zubereitung kürzen, Anfang und Ende behalten
        slides = slides[:MAX_SLIDES - 2] + slides[-2:]
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    total = len(slides)
    for i, s in enumerate(slides, 1):
        if i > 1:  # Seitenzahl unten rechts
            d = ImageDraw.Draw(s)
            sf = font("Archivo-SemiBold.ttf", 26)
            txt = f"{i} / {total}"
            d.text((W - PAD - d.textlength(txt, font=sf), H - 68), txt, font=sf, fill=MUTED)
        s.save(os.path.join(out, f"s{i}.jpg"), "JPEG", quality=86, progressive=True)
    open(os.path.join(out, "caption.txt"), "w").write(caption(t))
    return True


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    site = json.load(open(os.path.join(ROOT, "data", "site.json")))
    made = 0
    for t in site["topics"]:
        if a.only and t["slug"] != a.only:
            continue
        out = os.path.join(ROOT, "public", "ig", t["slug"])
        if os.path.exists(os.path.join(out, "caption.txt")) and not a.force:
            continue
        made += make(t, out)
    print(made, "Instagram-Karussells erzeugt.")


if __name__ == "__main__":
    main()
