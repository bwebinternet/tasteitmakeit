"""Zählt bayerische Klassiker auf den gecrawlten Münchner Wirtshauskarten -> data/bayern.json"""
import json, glob, re, hashlib, datetime, os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
WIRT = re.compile(r'bavarian|regional|german')

# name, Muster, Suchbegriff, Themen-Slug (optional), Kurzbeschreibung
MAINS = [
 ('Schweinsbraten', r'schweinsbraten|schweinebraten|krustenbraten', 'Schweinsbraten', None, 'Schulter oder Bauch mit Kruste, Dunkelbiersoße und Knödel – der Sonntagsbraten schlechthin.'),
 ('Wiener Schnitzel', r'wiener schnitzel|schnitzel wiener art', 'Wiener Schnitzel', None, 'Dünn geklopft, in Butterschmalz gebacken; oft mit Kartoffelsalat oder Preiselbeeren.'),
 ('Kaiserschmarrn', r'kaiserschmarr', 'Kaiserschmarrn', None, 'Zerrupfter Pfannkuchen mit Puderzucker und Apfelmus oder Zwetschgenröster.'),
 ('Käsespätzle', r'k(ä|a)ses(p|ch)(ä|a)tz|kasspatz|k(ä|a)sspatz', 'Käsespätzle', 'spaetzle', 'Spätzle mit würzigem Bergkäse überbacken, obendrauf Röstzwiebeln.'),
 ('Zwiebelrostbraten', r'zwiebelrostbraten', 'Zwiebelrostbraten', None, 'Rumpsteak mit Bratensoße und einem Berg knuspriger Röstzwiebeln.'),
 ('Gulasch', r'gulasch', 'Gulasch', None, 'Rindergulasch mit viel Zwiebel und Paprika, im Wirtshaus meist mit Knödel oder Spätzle.'),
 ('Obatzda', r'obatzd|obazd', 'Obatzda', None, 'Camembert mit Butter, Zwiebel und Paprika angemacht – zur Brezn.'),
 ('Backhendl', r'backhend|wiesnhend|brathend|halbes hendl|\bhendl', 'Hendl', None, 'Brathendl vom Grill oder paniertes Backhendl, gern mit Kartoffelsalat.'),
 ('Wurstsalat', r'wurstsalat', 'Wurstsalat', None, 'Regensburger in Streifen mit Zwiebel und Essig-Öl, „schweizer“ mit Käse.'),
 ('Weißwürste', r'wei(ß|ss)w(ü|u)rst', 'Weißwurst', None, 'Mit süßem Senf und Brezn, traditionell vor dem Mittagsläuten.'),
 ('Fleischpflanzerl', r'fleischpflanzerl|fleischpflanzl|frikadelle', 'Fleischpflanzerl', 'hackfleisch', 'Münchens Frikadelle, mit eingeweichter Semmel und Majoran.'),
 ('Apfelstrudel', r'apfelstrudel', 'Apfelstrudel', None, 'Hauchdünner Teig, Äpfel, Rosinen, Zimt – warm mit Vanillesoße.'),
 ('Leberkäs', r'leberk(ä|a)s', 'Leberkäse', None, 'Frisch aus dem Ofen, mit Spiegelei, Kartoffelsalat oder in der Semmel.'),
 ('Schweinshaxe', r'haxe|haxn|schweinshax|stelze', 'Schweinshaxe', None, 'Langsam gebraten, mit krachender Schwarte, dazu Knödel und Kraut.'),
 ('Tafelspitz', r'tafelspitz', 'Tafelspitz', None, 'Gekochtes Rindfleisch mit Meerrettich, Bouillon und Bratkartoffeln.'),
 ('Rostbratwürste', r'rostbratw(ü|u)rst|n(ü|u)rnberger', 'Nürnberger', None, 'Kleine Nürnberger vom Grill, auf Sauerkraut.'),
 ('Radi', r'\bradi\b|radieserl', 'Radi', None, 'Spiralig geschnittener Rettich mit Salz – Biergartenbrotzeit.'),
 ('Rinderrouladen', r'roulade', 'Rouladen', None, 'Mit Speck, Gurke, Senf und Zwiebel gefüllt und lange geschmort.'),
 ('Leberknödelsuppe', r'leberkn(ö|oe)del', 'Leberknödel', None, 'Kräftige Rinderbrühe mit einem großen Leberknödel.'),
 ('Saibling', r'saibling', 'Saibling', None, 'Fisch aus bayerischen Seen, meist im Ganzen oder als Filet gebraten.'),
 ('Ochsenbackerl', r'ochsenback|rinderback', 'Ochsenbacke', None, 'Stundenlang geschmorte Backe in Rotweinsoße, butterzart.'),
 ('Schupfnudeln', r'schupfnudel', 'Schupfnudeln', None, 'Fingernudeln aus Kartoffelteig, mit Sauerkraut und Speck geschwenkt.'),
 ('Dampfnudeln', r'dampfnudel', 'Dampfnudeln', None, 'Hefeklöße mit Karamellkruste und Vanillesoße.'),
 ('Krautwickerl', r'krautwickerl|kohlroulade', 'Krautwickerl', None, 'Weißkohlblätter mit Hackfleisch gefüllt und geschmort.'),
 ('Germknödel', r'germkn(ö|oe)del', 'Germknödel', None, 'Hefeknödel mit Powidl, Mohn und zerlassener Butter.'),
 ('Saures Lüngerl', r'l(ü|u)ngerl', 'Lüngerl', None, 'Innereien-Klassiker in säuerlicher Rahmsoße mit Semmelknödel.'),
]
SIDES = [
 ('Knödel (alle)', r'kn(ö|oe)del', 'Knödel', None),
 ('Bratkartoffeln & Reiberdatschi', r'bratkartoffel|röstkartoffel|reiberdatschi|kartoffelpuffer', 'Bratkartoffeln', None),
 ('Blaukraut', r'blaukraut|rotkohl|rotkraut', 'Blaukraut', 'rotkohl'),
 ('Kartoffelsalat', r'kartoffelsalat', 'Kartoffelsalat', None),
 ('Brezn', r'\bbrez(e|n|en|el)\b|brezn', 'Brezn', None),
 ('Sauerkraut', r'sauerkraut', 'Sauerkraut', None),
 ('Semmelknödel', r'semmelkn(ö|oe)del', 'Semmelknödel', None),
]

def stable(s):
    return hashlib.md5(s.encode()).hexdigest()

def main():
    rests = []
    all_ok = 0
    for f in glob.glob(os.path.join(HERE, 'data/menus/*.json')):
        d = json.load(open(f))
        if d.get('status') != 'ok' or not d.get('text'):
            continue
        all_ok += 1
        if WIRT.search(str(d.get('cuisine') or '').lower()):
            rests.append(d)
    n = len(rests)

    def count(pat):
        rx = re.compile(pat)
        hits = [r for r in rests if rx.search(r['text'].lower())]
        hits.sort(key=lambda r: stable(r['osm_id'] + pat))
        ex = [{'name': r['name'], 'website': r.get('website') or '', 'address': r.get('address') or ''} for r in hits[:3]]
        return len(hits), ex

    mains = []
    for name, pat, q, topic, desc in MAINS:
        c, ex = count(pat)
        mains.append({'name': name, 'n': c, 'pct': round(100 * c / n) if n else 0, 'q': q, 'topic': topic, 'desc': desc, 'examples': ex})
    mains.sort(key=lambda x: -x['n'])
    sides = []
    for name, pat, q, topic in SIDES:
        c, _ = count(pat)
        sides.append({'name': name, 'n': c, 'pct': round(100 * c / n) if n else 0, 'q': q, 'topic': topic})
    sides.sort(key=lambda x: -x['n'])
    out = {'city': 'muenchen', 'cityName': 'München', 'updated': datetime.date.today().isoformat(),
           'wirtshaeuser': n, 'menus': all_ok, 'mains': mains, 'sides': sides}
    json.dump(out, open(os.path.join(ROOT, 'data/bayern.json'), 'w'), ensure_ascii=False, indent=1)
    print(n, 'Wirtshauskarten;', ', '.join(f"{m['name']} {m['n']}" for m in mains[:6]))

if __name__ == '__main__':
    main()
