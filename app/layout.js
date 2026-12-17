// Schriften werden selbst ausgeliefert (keine Verbindung zu Google Fonts → keine IP-Weitergabe an Google)
import '@fontsource-variable/archivo/wdth.css';
import '@fontsource-variable/source-serif-4/opsz.css';
import '@fontsource-variable/source-serif-4/opsz-italic.css';
import './globals.css';
import { SITE } from '../lib/data';

export const metadata = {
  metadataBase: new URL(SITE.url),
  title: { default: 'Rezepte von Münchner Speisekarten | Taste it. Make it.', template: '%s | Taste it. Make it.' },
  description: 'Was Münchens Restaurants gerade kochen – mit eigenem Rezept zum Nachkochen. Such ein Gericht und finde die Restaurants, die es servieren.',
  openGraph: {
    siteName: 'Taste it. Make it.', locale: 'de_DE', type: 'website',
    title: 'Rezepte von Münchner Speisekarten',
    description: 'Was Münchens Restaurants gerade kochen – mit eigenem Rezept zum Nachkochen.',
    images: ['/img/muenchen/rosenkohl/d0.jpg'],
  },
  twitter: { card: 'summary_large_image' },
  alternates: { types: { 'text/plain': '/llms.txt' } },
};

export default function RootLayout({ children }) {
  return (
    <html lang="de">
      <body>
        <header className="mast"><div className="w">
          <a className="logo" href="/de/">Taste it. Make it<span>.</span></a>
          <nav><a href="/de/">Alle Gerichte</a><a href="/de/suche/">Suche</a><a href="/de/muenchen/rosenkohl/">Saison: Rosenkohl</a></nav>
        </div></header>
        {children}
        <footer className="foot"><div className="w">
          <div><span className="logo">Taste it. Make it<span>.</span></span><p style={{ marginTop: 8 }}>Gerichte von Münchner Speisekarten – zum Nachkochen.</p></div>
          <div><b>Quellen</b><p>Restaurantdaten © OpenStreetMap-Mitwirkende (ODbL). Gerichte von den Speisekarten der Restaurants, mit Datum. Ortsdetails von Google.</p></div>
          <div><b>Hinweis</b><p>Rezepte sind eigene Versionen, inspiriert von den Speisekarten. Fotos sind Symbolbilder, nicht die Gerichte der Restaurants. Karten ändern sich – „gesehen am“ beachten.</p></div>
          <div><b>Rechtliches</b><p><a href="/de/ueber-uns/">Über uns</a> · <a href="/de/impressum/">Impressum</a> · <a href="/de/datenschutz/">Datenschutz</a></p></div>
        </div></footer>
      </body>
    </html>
  );
}
