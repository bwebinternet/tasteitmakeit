// Schriften werden selbst ausgeliefert (keine Verbindung zu Google Fonts → keine IP-Weitergabe an Google)
import '@fontsource-variable/archivo/wdth.css';
import '@fontsource-variable/source-serif-4/opsz.css';
import '@fontsource-variable/source-serif-4/opsz-italic.css';
import './globals.css';
import { SITE } from '../lib/data';

export const metadata = {
  metadataBase: new URL(SITE.url),
  title: { default: 'Taste it. Make it. – Speisekarten zum Nachkochen', template: '%s | Taste it. Make it.' },
  description: 'Gerichte, die gerade auf Münchner Speisekarten stehen – mit eigenem Rezept zum Nachkochen und dem Restaurant, das sie serviert.',
};

export default function RootLayout({ children }) {
  return (
    <html lang="de">
      <body>
        <header className="mast"><div className="w">
          <a className="logo" href="/">Taste it. Make it<span>.</span></a>
          <nav><a href="/">Alle Gerichte</a><a href="/suche/">Suche</a><a href="/de/muenchen/rosenkohl/">Saison: Rosenkohl</a></nav>
        </div></header>
        {children}
        <footer className="foot"><div className="w">
          <div><span className="logo">Taste it. Make it<span>.</span></span><p style={{ marginTop: 8 }}>Gerichte von Münchner Speisekarten – zum Nachkochen.</p></div>
          <div><b>Quellen</b><p>Restaurantdaten © OpenStreetMap-Mitwirkende (ODbL). Gerichte von den Speisekarten der Restaurants, mit Datum. Ortsdetails von Google.</p></div>
          <div><b>Hinweis</b><p>Rezepte sind eigene Versionen, inspiriert von den Speisekarten. Fotos sind Symbolbilder, nicht die Gerichte der Restaurants. Karten ändern sich – „gesehen am“ beachten.</p></div>
          <div><b>Rechtliches</b><p><a href="/impressum/">Impressum</a> · <a href="/datenschutz/">Datenschutz</a></p></div>
        </div></footer>
      </body>
    </html>
  );
}
