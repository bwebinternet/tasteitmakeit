export const metadata = { title: 'Impressum', robots: { index: false } };

export default function Impressum() {
  return (
    <main className="sec"><div className="w" style={{ maxWidth: 760 }}>
      <h1 style={{ fontSize: 56, marginBottom: 24 }}>Impressum</h1>

      <p><b>Angaben gemäß § 5 DDG</b><br />
        b.web.de Internet Solutions UG (haftungsbeschränkt)<br />
        Stuntzstr. 2<br />
        81677 München<br />
        Deutschland</p>

      <p><b>Vertreten durch die Geschäftsführerin</b><br />Karolin Bierbrauer</p>

      <p><b>Kontakt</b><br />
        Telefon: +49 89 96118868<br />
        E-Mail: <a href="mailto:info@bwebinternet.global">info@bwebinternet.global</a></p>

      <p><b>Registereintrag</b><br />
        Eingetragen im Handelsregister des Amtsgerichts München<br />
        Registernummer: HRB 198716</p>

      <p><b>Umsatzsteuer-Identifikationsnummer</b> gemäß § 27a UStG<br />DE283221375</p>

      <p><b>Verantwortlich für den Inhalt nach § 18 Abs. 2 MStV</b><br />
        Karolin Bierbrauer, Stuntzstr. 2, 81677 München</p>

      <p><b>Verbraucherstreitbeilegung</b><br />
        Wir sind nicht bereit oder verpflichtet, an Streitbeilegungsverfahren vor einer Verbraucherschlichtungsstelle teilzunehmen.</p>

      <p><b>Hinweis zu Inhalten</b><br />
        Die Rezepte auf dieser Website sind eigene Versionen, inspiriert von Gerichten auf öffentlich einsehbaren Speisekarten. Sie sind nicht die Originalrezepte der genannten Restaurants. Fotos sind Symbolbilder. Angaben zu Gerichten, Preisen und Öffnungszeiten können sich ändern; maßgeblich ist die aktuelle Speisekarte des Restaurants.</p>
    </div></main>
  );
}
