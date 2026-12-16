import { SITE, topics } from '../../../lib/data';

export const metadata = {
  title: 'Über uns – so entstehen unsere Rezepte',
  description: 'Taste it. Make it. zeigt, was Münchens Restaurants gerade kochen, und liefert das Rezept zum Nachkochen. Wer dahintersteht und wie die Inhalte entstehen.',
  alternates: { canonical: '/de/ueber-uns/' },
};

const H = ({ children }) => <h2 style={{ fontSize: 'clamp(26px,3.2vw,34px)', margin: '44px 0 12px' }}>{children}</h2>;

export default function UeberUns() {
  const n = topics.length;
  const jsonLd = {
    '@context': 'https://schema.org',
    '@type': 'AboutPage',
    url: `${SITE.url}/de/ueber-uns/`,
    name: 'Über Taste it. Make it.',
    publisher: {
      '@type': 'Organization',
      name: 'b.web.de Internet Solutions UG (haftungsbeschränkt)',
      url: SITE.url,
      email: 'info@bwebinternet.global',
      telephone: '+49 89 96118868',
      address: { '@type': 'PostalAddress', streetAddress: 'Stuntzstr. 2', postalCode: '81677', addressLocality: 'München', addressCountry: 'DE' },
    },
  };
  return (
    <main>
      <section className="hd"><div className="w">
        <div className="kick">Über uns</div>
        <h1>Was Münchens Küchen kochen – und wie du es nachkochst</h1>
        <p className="stand">Taste it. Make it. verbindet zwei Fragen, die sonst getrennt gestellt werden: Wo kann ich das essen? Und wie mache ich das zuhause?</p>
      </div></section>

      <section className="sec"><div className="w" style={{ maxWidth: 760 }}>
        <H>Die Idee</H>
        <p>Rezeptseiten erklären, wie ein Gericht geht. Restaurantportale zeigen, wo man essen kann. Wir bringen beides zusammen: Zu jedem Gericht, das gerade auf Münchner Speisekarten steht, gibt es ein Rezept zum Nachkochen – und daneben die Restaurants und Wirtshäuser, in denen du das Original probieren kannst, mit Entfernung, Bewertung und Reservierung.</p>
        <p>Mit der Suche findest du jedes Gericht auf den Karten von über 1.400 Münchner Restaurants. Derzeit gibt es {n} Themen mit eigenem Rezept, und es kommen laufend neue dazu.</p>

        <H>Wie unsere Inhalte entstehen</H>
        <p><b>Speisekarten:</b> Wir lesen die öffentlich zugänglichen Speisekarten Münchner Restaurants von deren eigenen Websites. Dabei beachten wir die Vorgaben der Betreiber (robots.txt). Jedes Gericht steht mit dem Datum, an dem wir es auf der Karte gesehen haben. Karten ändern sich – bitte prüfe vor deinem Besuch beim Restaurant, ob es das Gericht noch gibt.</p>
        <p><b>Rezepte und Texte:</b> Unsere Rezepte orientieren sich an den klassischen Zubereitungen der Gerichte, wie sie auf den Karten beschrieben sind. Wir erstellen sie mit Unterstützung von künstlicher Intelligenz. Sie sind keine Rezepte der genannten Restaurants und geben nicht deren Zubereitung wieder.</p>
        <p><b>Fotos:</b> Die Bilder sind KI-generierte Symbolbilder. Sie zeigen, wie ein Gericht aussehen kann, nicht den Teller eines bestimmten Restaurants.</p>
        <p><b>Restaurantdaten:</b> Namen und Lage stammen aus OpenStreetMap (© OpenStreetMap-Mitwirkende, ODbL), Bewertungen und Öffnungszeiten werden beim Aufruf live von Google abgefragt.</p>

        <H>Unabhängigkeit</H>
        <p>Welche Restaurants erscheinen, entscheidet allein, was auf ihrer Speisekarte steht – Restaurants können sich bei uns keinen Platz kaufen. Manche Reservierungslinks können künftig Partnerlinks sein; für dich ändert sich dadurch nichts am Preis. Solche Links kennzeichnen wir.</p>

        <H>Wer dahintersteht</H>
        <p>Taste it. Make it. ist ein Projekt der <b>b.web.de Internet Solutions UG (haftungsbeschränkt)</b>, einer Digitalagentur aus München. Wir arbeiten seit vielen Jahren an Websites, Suchmaschinenoptimierung und Content für Unternehmen – und essen gern in der Stadt, in der wir arbeiten.</p>

        <H>Fehler gefunden? Restaurant betroffen?</H>
        <p>Steht ein Gericht nicht mehr auf der Karte, stimmt eine Angabe nicht oder möchtest du als Restaurant nicht aufgeführt werden? Schreib uns an <a href="mailto:info@bwebinternet.global">info@bwebinternet.global</a> – wir korrigieren das zeitnah.</p>
        <p style={{ marginTop: 32 }}>b.web.de Internet Solutions UG (haftungsbeschränkt) · Stuntzstr. 2 · 81677 München · <a href="/de/impressum/">Impressum</a></p>
      </div></section>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(jsonLd) }} />
    </main>
  );
}
