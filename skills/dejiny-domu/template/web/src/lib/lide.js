// Data stránek Jména a Statistiky: počítá je tools/lide.py z data/lide.json, tady jen pomůcky na texty.
import site from '../data/site.json';

export const lide = site.lide ?? null;   // null = projekt lide.json nemá (nebo je v něm málo lidí) → stránky se nevytvoří
const dalsi = site.lide_domy ?? [];         // web.json → lide.podle_domu: každý dům má vlastní stránky, první je hlavní dům
export const osoby = Object.assign({}, ...[...dalsi, lide].filter(Boolean).map((l) => l.osoby));
/** Adresy stránek (getStaticPaths): /statistiky/ a /statistiky/<slug domu>/ */
export const stranky = () => [lide, ...dalsi].filter(Boolean).map((l, i) => ({ params: { index: i ? domLidi(l).slug : undefined }, props: { lide: l } }));
const domLidi = (l) => Object.values(site.houses).find((h) => h.key === l.dum);
/** Přepínač mezi domy: [{ url, nazev, dum }]; s jedním domem prázdný. */
export const prepinac = (stranka) => (dalsi.length ? [lide, ...dalsi].map((l, i) => {
  const h = domLidi(l);
  return { url: `/${stranka}/${i ? `${h.slug}/` : ''}`, nazev: `čp. ${h.cp}${h.name ? ` – ${h.name}` : ''}`, dum: l.dum };
}) : []);
/** Odkazy na stránky jednoho domu (stránka domu), jen při podle_domu. */
export const strankyDomu = (klic) => ['jmena', 'statistiky'].map((s) => prepinac(s).find((d) => d.dum === klic)?.url).filter(Boolean);
/** „v domě čp. 12“, u dvou domů se stejným číslem i s názvem */
export const vDome = (l) => {
  const h = Object.values(site.houses).find((x) => x.key === (l.dum ?? (l.domy.length === 1 ? l.domy[0] : null)));
  return h ? `v domě čp. ${h.cp}${dalsi.length && h.name ? ` (${h.name})` : ''}` : 'v domech, o kterých tu píšeme';
};
const SERIE = [{ name: 'muži', color: '#4f7aa8' }, { name: 'ženy', color: '#bf6a5d' }, { name: 'pohlaví neznáme', color: '#948a7c' }];

/** 1 dítě, 2 děti, 5 dětí */
export const pocet = (n, jeden, dva, pet) => `${n} ${n === 1 ? jeden : n >= 2 && n <= 4 ? dva : pet}`;
export const cislo = (n) => String(n).replace('.', ',');
export const roky = (a, b) => (a == null ? '' : a === b || b == null ? `${a}` : `${a}–${b}`);
export const soucet = (radky) => radky.reduce((s, r) => s + r.vals.reduce((a, b) => a + b, 0), 0);
/** Řada „neznáme“ se ukáže, jen když v ní něco je. */
export function grafMZ(radky, nazvy = ['muži', 'ženy']) {
  const n = radky.some((r) => r.vals[2] > 0) ? 3 : 2;
  return { rows: radky.map((r) => ({ ...r, vals: r.vals.slice(0, n) })), series: SERIE.slice(0, n).map((s, i) => ({ ...s, name: nazvy[i] ?? s.name })) };
}
/** „červen“ / „červen a říjen“: řádky s nejvyšším součtem; víc než tři stejné = nic výrazného. */
export function nejvic(radky) {
  const s = radky.map((r) => r.vals.reduce((a, b) => a + b, 0));
  const max = Math.max(0, ...s);
  const kde = radky.filter((_, i) => s[i] === max).map((r) => r.label);
  return max > 1 && kde.length <= 3 ? { kde: kde.join(kde.length === 2 ? ' a ' : ', '), n: max } : null;
}
