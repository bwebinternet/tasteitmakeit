// Reservierungslinks: direkt zum Anbieter, oder – sobald ein Sovrn-Schlüssel in data/affiliate.json steht –
// über Sovrn Commerce als Partnerlink (serverseitige Umleitung, kein Skript und keine Cookies auf unserer Seite).
import cfg from '../data/affiliate.json';

const host = u => { try { return new URL(u).hostname.replace(/^www\./, ''); } catch { return ''; } };

export function affiliate(url) {
  if (!url || !cfg.sovrnKey) return { url, partner: false };
  const h = host(url);
  if (!cfg.domains.some(d => h === d || h.endsWith('.' + d))) return { url, partner: false };
  return { url: `https://redirect.viglink.com?key=${cfg.sovrnKey}&u=${encodeURIComponent(url)}`, partner: true };
}

const BOOKING = ['thefork', 'opentable', 'quandoo', 'resmio', 'aleno', 'formitable', 'google_reserve'];

// r.booking ist entweder ein Objekt {anbieter: url} (Themenseiten) oder eine URL (Suche)
export function bookingLink(r) {
  const b = r.booking || {};
  const direct = typeof b === 'string' ? b : (b.affiliateUrl || b[BOOKING.find(k => b[k])]);
  if (!direct) return { url: r.website, label: 'Website & reservieren', rel: 'noopener', partner: false };
  const a = affiliate(direct);
  return { url: a.url, label: 'Tisch reservieren', rel: a.partner ? 'sponsored noopener' : 'noopener', partner: a.partner };
}
