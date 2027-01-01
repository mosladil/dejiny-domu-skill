// Pomůcky stránek Jména a Statistiky: barvy století, skupiny grafů a nadpisy složené z čísel. Podle lib/pocty.js a lib/jmena.js ze skillu rodokmen (MIT).

/** Tvar podle počtu: sklon(2, 'dítě', 'děti', 'dětí') → „děti“. */
export const sklon = (n, jeden, dva, pet) => (n === 1 ? jeden : n >= 2 && n <= 4 ? dva : pet);

/** Skupiny věkového rozdílu manželů (kladný = muž starší): [popisek, od, do] včetně krajů. */
export const ROZDILY = [
  ['žena starší o 11 a víc let', -Infinity, -11], ['žena starší o 6–10 let', -10, -6], ['žena starší o 1–5 let', -5, -1], ['narozeni ve stejném roce', 0, 0],
  ['muž starší o 1–5 let', 1, 5], ['muž starší o 6–10 let', 6, 10], ['muž starší o 11–15 let', 11, 15], ['muž starší o 16 a víc let', 16, Infinity],
];

const MESICE_V = ['v lednu', 'v únoru', 'v březnu', 'v dubnu', 'v květnu', 'v červnu', 'v červenci', 'v srpnu', 'v září', 'v říjnu', 'v listopadu', 'v prosinci'];
const DNY_V = ['v pondělí', 'v úterý', 've středu', 've čtvrtek', 'v pátek', 'v sobotu', 'v neděli'];
const nej = (a) => a.map((v, i) => i).filter((i) => a[i] === Math.max(...a));

/** Nadpis o svatbách: „Nejvíc svateb bylo v listopadu a v úterý“. Při shodě víc dnů nebo měsíců se nic nevybírá. */
export function kdySeBrali(mesice, dny) {
  const m = nej(mesice), d = nej(dny);
  const co = [m.length === 1 && MESICE_V[m[0]], d.length === 1 && DNY_V[d[0]]].filter(Boolean);
  return co.length ? `Nejvíc svateb bylo ${co.join(' a ')}` : 'Kdy se brali';
}

/** Nadpis o úmrtích: porovná leden až duben s červnem až zářím, tedy čtyři měsíce proti čtyřem. */
export function kdyUmirali(mesice) {
  const s = (a, b) => mesice.slice(a, b).reduce((x, y) => x + y, 0), zima = s(0, 4), leto = s(5, 9), vic = Math.max(zima, leto), min = Math.min(zima, leto);
  return { zima, leto, nadpis: vic < min * 1.25 ? 'Umíralo se po celý rok podobně' : zima > leto ? 'Nejvíc se umíralo od ledna do dubna' : 'Nejvíc se umíralo od června do září' };
}

/** Kdy se jméno nosilo: kolik lidí v každém půlstoletí mezi od a do (roky; lidé bez roku se vynechají). */
export function poPulstoletich(roky, od, do_) {
  const kde = (r) => Math.floor((r - 1) / 50) - Math.floor((od - 1) / 50), zac = Math.floor((od - 1) / 50) * 50 + 1;   // rok 1800 patří do 18. století
  const out = Array.from({ length: kde(do_) + 1 }, (_, i) => ({ od: zac + i * 50, stoleti: Math.floor((zac + i * 50) / 100) + 1, pocet: 0 }));
  for (const r of roky) if (r != null && out[kde(r)]) out[kde(r)].pocet++;
  return out;
}

/** Barva století: starší světlejší. */
const STOLETI = { 16: '#dfc9a4', 17: '#c9a878', 18: '#a87a45', 19: '#7d5024', 20: '#4a2c10', 21: '#24140a' };
export const barvaStoleti = (c) => STOLETI[Math.min(21, Math.max(16, c))];
