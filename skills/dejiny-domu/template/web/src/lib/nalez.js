// Skok z hledání na místo výskytu. Odkaz výsledku nese v kotvě kousek textu kolem nálezu („#najdi=maminka *Alena* přišla“) a hledaná slova;
// za # proto, že se tahle část adresy neposílá na server. Bez stránky, ať jde zkoušet samostatně (tests/test_hledani.py).
import { slova, sediSlovo } from './hledani.js';
const OKOLI = 7;

/** Kotva z úryvku: části [{ text, nalez }] v pořadí, místo prvního nálezu je v hvězdičkách. */
export function kotvaNalezu(casti, dotaz) {
  const s = casti.flatMap((c) => slova(c.text).map((w) => ({ w, nalez: c.nalez })));
  const i = s.findIndex((x) => x.nalez);
  if (i < 0) return '';
  const text = s.slice(Math.max(0, i - OKOLI), i + OKOLI + 1).map((x) => (x === s[i] ? `*${x.w}*` : x.w)).join(' ');
  return `#${new URLSearchParams({ najdi: text, co: slova(dotaz).join(' ') })}`;
}

/** Kde ve slovech stránky to je: { poradi: pozice od nejlepší shody s okolím, vse: všechny výskyty }; bez kotvy null. */
export function najdiNalez(hash, stranka) {
  const h = new URLSearchParams(hash.replace(/^#/, '')), okoli = (h.get('najdi') ?? '').split(' ');
  const i = okoli.findIndex((w) => w.startsWith('*'));
  if (i < 0) return null;
  const hit = okoli[i].replaceAll('*', ''), co = (h.get('co') ?? '').split(' ').filter(Boolean);
  const body = (p) => okoli.reduce((b, w, j) => b + (j !== i && stranka[p + j - i] === w ? 1 : 0), 0);
  const poradi = stranka.flatMap((w, p) => (w === hit ? [[p, body(p)]] : [])).sort((a, b) => b[1] - a[1] || a[0] - b[0]).map(([p]) => p);
  return { poradi, vse: stranka.flatMap((w, p) => (w === hit || co.some((c) => sediSlovo(c, w)) ? [p] : [])) };
}
