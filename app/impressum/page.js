export const metadata = { title: 'Impressum', robots: { index: false } };

// TODO vor dem Livegang: Angaben prüfen und Registergericht, HRB-Nummer, Geschäftsführung und USt-IdNr. ergänzen.
export default function Impressum() {
  return (
    <main className="sec"><div className="w" style={{ maxWidth: 760 }}>
      <h1 style={{ fontSize: 56, marginBottom: 24 }}>Impressum</h1>
      <p><b>Angaben gemäß § 5 DDG</b><br />b.web.de Internet Solutions UG (haftungsbeschränkt)<br />Stuntzstr. 2<br />81677 München</p>
      <p><b>Vertreten durch</b><br />Karolin Bierbrauer</p>
      <p><b>Kontakt</b><br />E-Mail: hallo@tasteitmakeit.com</p>
      <p><b>Registereintrag</b><br />Registergericht: [ergänzen] · Registernummer: [ergänzen]</p>
      <p><b>Umsatzsteuer-ID</b><br />[ergänzen]</p>
      <p><b>Verantwortlich für den Inhalt</b><br />Karolin Bierbrauer, Anschrift wie oben</p>
    </div></main>
  );
}
