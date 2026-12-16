export const metadata = { title: 'Datenschutz', robots: { index: false } };

// Stand der Erklärung. Bei jeder Änderung an Diensten (z. B. AdSense, Analytics, Newsletter) hier ergänzen und Datum anpassen.
const STAND = '15. Dezember 2026';

const H = ({ children }) => <h2 style={{ fontSize: 30, margin: '36px 0 10px' }}>{children}</h2>;

export default function Datenschutz() {
  return (
    <main className="sec"><div className="w" style={{ maxWidth: 760 }}>
      <h1 style={{ fontSize: 56, marginBottom: 8 }}>Datenschutzerklärung</h1>
      <p className="by">Stand: {STAND}</p>

      <H>1. Verantwortlicher</H>
      <p>b.web.de Internet Solutions UG (haftungsbeschränkt)<br />
        Geschäftsführerin: Karolin Bierbrauer<br />
        Stuntzstr. 2, 81677 München, Deutschland<br />
        Telefon: +49 89 96118868 · E-Mail: <a href="mailto:info@bwebinternet.global">info@bwebinternet.global</a></p>

      <H>2. Das Wichtigste in Kürze</H>
      <p>Diese Website setzt keine Cookies, verwendet keine Werbedienste und speichert nichts in deinem Browser. Für eine anonyme Reichweitenmessung nutzen wir Cloudflare Web Analytics, das ohne Cookies und ohne Wiedererkennung auskommt. Gekennzeichnete Partnerlinks laufen beim Anklicken über Sovrn (siehe Abschnitt 10). Schriftarten werden von unserem eigenen Server ausgeliefert. Beim Aufruf der Seiten werden technisch notwendige Daten durch unseren Hosting-Anbieter verarbeitet. Deinen Standort nutzen wir nur, wenn du ihn selbst freigibst, und auch dann nur in deinem Browser. Von der Suche zählen wir nur die Suchbegriffe, ohne Bezug zu dir.</p>

      <H>3. Hosting und Auslieferung über Cloudflare</H>
      <p>Diese Website wird über die Cloudflare-Plattform ausgeliefert (Anbieter: Cloudflare, Inc., 101 Townsend Street, San Francisco, CA 94107, USA). Beim Aufruf einer Seite verarbeitet Cloudflare technisch notwendige Verbindungsdaten, insbesondere deine IP-Adresse, Datum und Uhrzeit des Abrufs, die aufgerufene Adresse, Browsertyp und Betriebssystem. Das ist erforderlich, um die Website auszuliefern und vor Angriffen und Missbrauch zu schützen.</p>
      <p>Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO; unser berechtigtes Interesse liegt in einer sicheren, schnellen und zuverlässigen Bereitstellung der Website. Mit Cloudflare besteht ein Vertrag zur Auftragsverarbeitung nach Art. 28 DSGVO. Eine Verarbeitung in den USA ist möglich. Cloudflare ist nach dem EU-U.S. Data Privacy Framework zertifiziert; zusätzlich sind die EU-Standardvertragsklauseln vereinbart. Weitere Informationen: <a href="https://www.cloudflare.com/privacypolicy/" rel="noopener">cloudflare.com/privacypolicy</a>.</p>

      <H>4. Reichweitenmessung mit Cloudflare Web Analytics</H>
      <p>Um zu sehen, welche Seiten gelesen werden, nutzen wir Cloudflare Web Analytics von Cloudflare, Inc. (Anbieter siehe Abschnitt 3). Erfasst werden zusammengefasste Angaben wie aufgerufene Seite, verweisende Website, Land, Browser, Gerätetyp und Ladezeit. Cloudflare Web Analytics setzt keine Cookies, speichert nichts auf deinem Gerät, nutzt keinen Fingerabdruck deines Geräts und verfolgt dich nicht über Websites hinweg. Deine IP-Adresse wird für die Auswertung nicht gespeichert. Wir sehen nur Gesamtzahlen, keine einzelnen Besucher. Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO; unser berechtigtes Interesse liegt darin, unser Angebot anhand der Nutzung zu verbessern. Eine Einwilligung nach § 25 TDDDG ist nicht erforderlich, weil keine Informationen auf deinem Gerät gespeichert oder daraus ausgelesen werden.</p>

      <H>5. Schriftarten</H>
      <p>Die verwendeten Schriftarten sind lokal auf unserem Server eingebunden. Beim Laden der Seite besteht keine Verbindung zu Servern von Google oder anderen Schriftanbietern.</p>

      <H>6. Restaurantinformationen von Google</H>
      <p>Zu den genannten Restaurants zeigen wir Bewertung, Öffnungsstatus und Adresse an. Diese Daten fragt unser Server bei der Google Places API ab (Anbieter für Nutzer im EWR: Google Ireland Limited, Gordon House, Barrow Street, Dublin 4, Irland). Dabei übermittelt unser Server nur die Kennung des jeweiligen Restaurants. Deine IP-Adresse oder andere Daten über dich werden dabei nicht an Google weitergegeben. Die Antworten werden bis zu sechs Stunden zwischengespeichert.</p>

      <H>7. Entfernung zu Restaurants und Standortfreigabe</H>
      <p>Wenn du auf „Meinen Standort verwenden“ klickst, fragt dein Browser um Erlaubnis. Erteilst du sie, berechnet die Seite die Entfernung zu den Restaurants ausschließlich in deinem Browser. Dein Standort wird nicht an uns oder Dritte übertragen und nicht gespeichert. Rechtsgrundlage ist deine Einwilligung nach Art. 6 Abs. 1 lit. a DSGVO, die du jederzeit in den Einstellungen deines Browsers widerrufen kannst. Ohne Freigabe wird die Entfernung von einem festen Startpunkt aus berechnet.</p>

      <H>8. Gerichte-Suche</H>
      <p>Wenn du die Suche nutzt, schickt dein Browser den Suchbegriff an unseren Server, der ihn mit den gespeicherten Speisekarten abgleicht. Zusätzlich zählen wir, wie oft ein Begriff gesucht wurde, um beliebte Gerichte als eigene Seiten aufzubereiten. Gespeichert werden dabei nur der vereinfachte Suchbegriff (Kleinbuchstaben, ohne Satzzeichen und Füllwörter), die Anzahl der Suchen, die Anzahl der Treffer sowie das Datum der ersten und letzten Suche. Deine IP-Adresse, dein Standort oder andere Angaben zu dir werden dabei nicht gespeichert; ein Rückschluss auf dich ist nicht möglich, solange du keine persönlichen Angaben in das Suchfeld eingibst. Bitte tu das nicht. Die Daten liegen in einer Datenbank bei Cloudflare (siehe Abschnitt 3). Rechtsgrundlage ist Art. 6 Abs. 1 lit. f DSGVO; unser berechtigtes Interesse liegt darin, die Suche bereitzustellen und unser Angebot an den Interessen der Besucher auszurichten.</p>

      <H>9. Links zu anderen Websites</H>
      <p>Wir verlinken auf die Websites und Speisekarten der Restaurants, auf Google Maps sowie auf Reservierungsdienste. Erst wenn du einen solchen Link anklickst, verlässt du unsere Website; für die Datenverarbeitung dort ist der jeweilige Anbieter verantwortlich. Einige Reservierungslinks können künftig Partnerlinks sein, für die wir bei einer Buchung eine Provision erhalten. Der Anbieter kann dabei auf seiner Seite erfassen, dass du über unsere Website gekommen bist; für dich entstehen keine Mehrkosten.</p>

      <H>10. Partnerlinks (Sovrn Commerce)</H>
      <p>Einige „Tisch reservieren“-Schaltflächen sind als „Partnerlink“ gekennzeichnet. Sie führen zu Reservierungsplattformen wie OpenTable, TheFork oder Quandoo und laufen dabei über eine Weiterleitung von Sovrn Commerce (Sovrn, Inc., 5541 Central Avenue, Suite 100, Boulder, CO 80301, USA). Kommt über einen solchen Link eine Reservierung zustande, erhalten wir unter Umständen eine Provision; für dich ändert sich am Preis nichts. Auf unserer Website selbst wird dafür kein Skript geladen und kein Cookie gesetzt. Erst wenn du einen Partnerlink anklickst, ruft dein Browser die Server von Sovrn auf. Dabei werden technische Daten wie IP-Adresse, Browser, Zeitpunkt und die aufgerufene Zieladresse an Sovrn übermittelt; Sovrn und die jeweilige Plattform können Cookies setzen, um die Reservierung unserer Website zuzuordnen. Näheres findest du in der Datenschutzerklärung von Sovrn unter sovrn.com/privacy-policy. Rechtsgrundlage für die Einbindung der Links ist Art. 6 Abs. 1 lit. f DSGVO; unser berechtigtes Interesse liegt in der Finanzierung unseres kostenlosen Angebots. Möchtest du das vermeiden, kannst du die Plattform auch direkt aufrufen.</p>

      <H>11. Kontakt per E-Mail</H>
      <p>Wenn du uns per E-Mail schreibst, verarbeiten wir deine Angaben, um deine Anfrage zu beantworten (Art. 6 Abs. 1 lit. b oder f DSGVO). Wir löschen die Daten, sobald sie nicht mehr erforderlich sind und keine gesetzlichen Aufbewahrungspflichten bestehen.</p>

      <H>12. Verschlüsselung</H>
      <p>Die Verbindung zu dieser Website ist per TLS verschlüsselt. Du erkennst das an „https://“ und dem Schloss-Symbol in der Adresszeile.</p>

      <H>13. Deine Rechte</H>
      <p>Du hast das Recht auf Auskunft (Art. 15 DSGVO), Berichtigung (Art. 16), Löschung (Art. 17), Einschränkung der Verarbeitung (Art. 18), Datenübertragbarkeit (Art. 20) und Widerspruch gegen Verarbeitungen auf Grundlage berechtigter Interessen (Art. 21). Eine erteilte Einwilligung kannst du jederzeit mit Wirkung für die Zukunft widerrufen. Wende dich dazu an die oben genannte Adresse.</p>
      <p>Außerdem kannst du dich bei einer Datenschutz-Aufsichtsbehörde beschweren. Für uns zuständig ist das Bayerische Landesamt für Datenschutzaufsicht (BayLDA), Promenade 18, 91522 Ansbach, <a href="https://www.lda.bayern.de" rel="noopener">lda.bayern.de</a>.</p>

      <H>14. Änderungen</H>
      <p>Wir passen diese Erklärung an, wenn sich die Website oder die eingesetzten Dienste ändern. Es gilt die jeweils hier veröffentlichte Fassung.</p>
    </div></main>
  );
}
