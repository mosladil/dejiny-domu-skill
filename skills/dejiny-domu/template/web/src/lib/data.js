// Data exported from the research repo by tools/export_web.py (re-run `npm run data` after changes).
import site from '../data/site.json';

export const { village, houses, stats, issues, docs, config, maps, places } = site;
export const mapGroups = site.mapGroups ?? {};
export const mainHouse = site.mainHouse ? houses[site.mainHouse] : null;
// Jak se říká místu webu (web.json → pojmy): misto = 1. pád, misto_2 = 2. pád, stred = 2. pád za „… od“ ve vzdálenosti
// v bublině mapy. Bez nastavení obec / obce / návsi; vlastni = projekt pojem nastavil (pak se přeformulují věty,
// kde výchozí text říká „ves“ nebo potřebuje jiný pád). Jiný typ než neprázdný text = výchozí hodnota.
const pojem = (v, vychozi) => (typeof v === 'string' && v.trim() ? v.trim() : vychozi);
const p = config.pojmy ?? {};
const vlastni = !!pojem(p.misto, '');
const misto_2 = pojem(p.misto_2, 'obce');
export const pojmy = {
  misto: pojem(p.misto, 'obec'), misto_2, stred: pojem(p.stred, vlastni ? `středu ${misto_2}` : 'návsi'), vlastni,
};
export const velke = (s) => s.charAt(0).toUpperCase() + s.slice(1);
// Popisky menu podle adresy (web.json → menu.popisky) mají přednost; /obec/ jinak z pojmy.misto.
const popisky = config.menu?.popisky;
export const popiskyMenu = {
  ...(vlastni ? { '/obec/': velke(pojmy.misto) } : {}),
  ...Object.fromEntries(Object.entries(popisky && typeof popisky === 'object' ? popisky : {})
    .filter(([, v]) => pojem(v, '')).map(([k, v]) => [k, v.trim()])),
};
export const records = Object.fromEntries(site.records.map((r) => [r.key, r]));
export const recordList = site.records;
export const people = site.osoby ?? {};   // lidé z lide.json s vlastní stránkou (tools/lide.py)
export const houseList = Object.values(houses).sort((a, b) => a.order - b.order);

export const href = {
  house: (slug) => `/dum/${slug}/`,
  record: (key) => `/zdroj/${key}/`,
  person: (id) => `/clovek/${people[id].slug}/`,
};

/** Rok pro řazení ze století („16. století“ → 1501), 0 = století v textu není. Stejně počítá rok_stoleti v export_web.py. */
function rokStoleti(text) {
  const t = text.toLowerCase();
  const m = t.match(/(?<!\d)(\d{1,2})\.(?:\s*(?:[–-]|až|a)\s*\d{1,2}\.)?\s*stol/);
  if (!m) return 0;
  const pred = t.slice(0, m.index);
  const posun = /kon(ec|ce|cem)|závěr/.test(pred) ? 90 : /(2\.|druh\S+) pol/.test(pred) ? 51
    : /(1\.|prvn\S+) pol/.test(pred) ? 1 : /polovin|střed/.test(pred) ? 50 : 1;
  return (Number(m[1]) - 1) * 100 + posun;
}

/** Sortable number from dates like "12. 5. 1811", "3/1867", "12/1790", "1797", "asi 1600", "16. století". */
export function dateKey(date) {
  const text = String(date ?? '');
  const y = text.match(/\d{4}/)?.[0];
  if (!y) return (rokStoleti(text) || 9999) * 10000;
  const parts = text.slice(0, text.indexOf(y)).match(/\d+/g) || [];
  const [d, m] = parts.length >= 2 ? [parts[0], parts[1]] : [0, parts[0] || 0];
  return Number(y) * 10000 + Number(m) * 100 + Number(d);
}

// h.part = část obce (pole `cast`), když má obec víc částí se stejnými čísly
export const houseTitle = (h) => `${h.part ? `${h.part} ` : ''}čp. ${h.cp}${h.name ? ` – ${h.name}` : ''}`;
export const houseAddress = (h) => `${h.part || village.name} čp. ${h.cp}`.trim();
export const houseFullTitle = (h) => `${houseAddress(h)}${h.name ? ` – ${h.name}` : ''}`;
// Krátký text z dat po kusech: odkaz [text](adresa) → { text, href, ven }, **zvýraznění** → { text, silne }, zbytek → { text }. Adresa podle pravidla
// platnost.chyba_odkazu (reference/data.md → Adresy odkazů): http(s)://… (ven = nová záložka), stránka webu /… nebo
// kotva #…; zpětné lomítko jako lomítko, jak ho čte prohlížeč („/\x“ = „//x“, cizí server). Jinak celý zápis zůstane
// doslova textem (kontrola.py ho hlásí). Text se nikdy nestane HTML: šablona ho vypisuje přes {…}.
export function odkazyVTextu(text) {
  const s = String(text ?? ''), kusy = [];
  let konec = 0;
  for (const m of s.matchAll(/\[([^\]]+)\]\(([^)\s]+)\)/g)) {
    const href = m[2].replace(/\\/g, '/');
    if (!/^(?:https?:\/\/|\/(?!\/)|#)/i.test(href)) continue;
    if (m.index > konec) kusy.push({ text: s.slice(konec, m.index) });
    kusy.push({ text: m[1], href, ven: /^https?:/i.test(href) });
    konec = m.index + m[0].length;
  }
  if (konec < s.length) kusy.push({ text: s.slice(konec) });
  // Zvýraznění **text** v kusech bez odkazu → { text, silne: true }. Nepárové hvězdičky zůstanou doslova.
  return kusy.flatMap((k) => {
    if (k.href || !k.text.includes('**')) return [k];
    const out = [];
    let od = 0;
    for (const m of k.text.matchAll(/\*\*([^*]+)\*\*/g)) {
      if (m.index > od) out.push({ text: k.text.slice(od, m.index) });
      out.push({ text: m[1], silne: true });
      od = m.index + m[0].length;
    }
    if (od < k.text.length) out.push({ text: k.text.slice(od) });
    return out;
  });
}
// Týž text bez značek odkazů (alt obrázku, popis stránky pro vyhledávače).
export const textBezOdkazu = (text) => odkazyVTextu(text).map((k) => k.text).join('');
export const statusClass = (st) => ({ doc: 'st-doc', lit: 'st-fam', prob: 'st-prob', fam: 'st-fam' })[st] ?? 'st-unk';
