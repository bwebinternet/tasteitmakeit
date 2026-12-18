import bay from '../data/bayern.json';

export { bay };
export const fmt = s => s.split('-').reverse().join('.');

export function bayFaq() {
  const m = bay.mains, w = bay.wirtshaeuser;
  const sw = m.find(x => x.name === 'Weißwürste'), ob = m.find(x => x.name === 'Obatzda');
  return [
    [`Welches bayerische Gericht steht in Münchner Wirtshäusern am häufigsten auf der Karte?`,
     `${m[0].name}: Er steht auf ${m[0].n} von ${w} ausgewerteten Wirtshauskarten (${m[0].pct} %). Dahinter folgen ${m[1].name} (${m[1].n}) und ${m[2].name} (${m[2].n}).`],
    [`Wie viele Münchner Wirtshäuser haben Weißwürste auf der Karte?`,
     `${sw.n} von ${w} Wirtshäusern führen Weißwürste. Traditionell isst man sie vormittags mit süßem Senf und Brezn; viele Häuser servieren sie deshalb nur bis Mittag.`],
    [`Wo gibt es in München Obatzda?`,
     `Obatzda steht auf ${ob.n} Wirtshauskarten. Über die Gerichte-Suche auf dieser Seite findest du alle Restaurants, deren Karte ihn gerade führt.`],
    [`Wie wurden die Zahlen ermittelt?`,
     `Wir lesen die Speisekarten Münchner Restaurants direkt von ihren Websites. Gezählt wurden ${w} Häuser mit bayerischer, regionaler oder deutscher Küche; ein Gericht zählt, wenn es irgendwo auf der Karte vorkommt. Das sind noch nicht alle Wirtshäuser der Stadt, sondern die, deren Karte wir bisher online lesen konnten. Wir erfassen laufend weitere Karten und zählen jede Nacht neu, die Rangliste wird also ständig aktualisiert. Stand: ${fmt(bay.updated)}. Angaben ohne Gewähr.`],
  ];
}

