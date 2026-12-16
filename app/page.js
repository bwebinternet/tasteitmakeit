// Eingang der Domain. Der Worker leitet "/" vorübergehend (302) auf /de/ weiter; später wird hier
// die Sprachauswahl (x-default) stehen. Diese Seite ist nur der Rückfall, falls der Worker nicht greift.
export const metadata = {
  title: { absolute: 'Taste it. Make it.' },
  robots: { index: false, follow: true },
};

export default function Root() {
  return (
    <main className="sec"><div className="w">
      <p><a href="/de/">Weiter zur deutschen Ausgabe</a></p>
    </div></main>
  );
}
