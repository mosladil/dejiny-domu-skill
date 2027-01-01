// Výběr domu na stránkách Příběhy, Zajímavosti a Prameny: co k domu patří a co výběr nabídne. Filtruje VyberDomu.astro.
import { config, houses, houseList, houseTitle, pojmy, velke } from './data.js';
import { rozeber } from './zajimavosti.js';
import { compiledContent } from '../generated/zajimavosti.md';

const OBEC = 'obec';   // klíč pro celou ves
const viceDomu = houseList.length > 1;
/** Položky výběru z domů jednotlivých karet [[slug, …], …] → [{ dum, nazev, n }]; prázdné = výběr se neukáže. */
export function volby(karty) {
  const n = (slug) => karty.filter((d) => d.includes(slug)).length;
  const v = [{ dum: OBEC, nazev: velke(pojmy.misto) }, ...houseList.map((h) => ({ dum: h.slug, nazev: houseTitle(h) }))]
    .map((x) => ({ ...x, n: n(x.dum) })).filter((x) => x.n);
  return viceDomu && (v.length > 1 || v[0]?.n < karty.length) ? v : [];
}
/** Štítky domů na kartě; dva domy se stejným číslem i s názvem. */
export const stitky = (domy) => (viceDomu ? domy : []).map((s) => (s === OBEC ? velke(pojmy.misto)
  : houseList.filter((h) => h.cp === houses[s].cp && h.part === houses[s].part).length > 1 ? houseTitle(houses[s]) : houseTitle({ ...houses[s], name: '' })));
export const zajimavosti = rozeber(await compiledContent());
for (const k of zajimavosti.skupiny.flatMap((s) => s.karty)) k.domy = k.domy.filter((s) => s === OBEC || houses[s]);
/** Na stránku domu: jeho příběhy a adresy vyfiltrovaných seznamů (null, když v nich nic není). */
export function oDome(slug) {
  const n = zajimavosti.skupiny.flatMap((s) => s.karty).filter((k) => k.domy.includes(slug)).length;
  return { pribehy: (config.dalsiPribehy ?? []).filter((p) => p.domy.includes(slug)), zajimavosti: viceDomu && n ? { href: `/zajimavosti/?dum=${slug}`, n } : null, prameny: viceDomu ? `/zapisy/?dum=${slug}` : null };
}
