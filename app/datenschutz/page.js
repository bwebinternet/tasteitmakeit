export const metadata = { title: 'Datenschutz', robots: { index: false } };

// TODO vor dem Livegang: vollständige Datenschutzerklärung (z. B. über einen Generator) einsetzen.
// Muss u. a. abdecken: Hosting bei Cloudflare, Google Fonts, Google Places (Bewertungen/Öffnungszeiten),
// Standortabfrage im Browser (wird nur lokal zur Entfernungsberechnung genutzt), später AdSense/Partnerlinks.
export default function Datenschutz() {
  return (
    <main className="sec"><div className="w" style={{ maxWidth: 760 }}>
      <h1 style={{ fontSize: 56, marginBottom: 24 }}>Datenschutz</h1>
      <p>Die Datenschutzerklärung wird vor dem Start ergänzt.</p>
    </div></main>
  );
}
