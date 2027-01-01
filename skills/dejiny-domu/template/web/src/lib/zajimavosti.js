// Stránka Zajímavosti po kartách: z HTML vygenerovaného z data/zajimavosti.md skupiny, karty a jejich prameny.
// Bez dat webu, aby šlo zkoušet samostatně (tests/test_pribehy_web.py).
import { rozdel } from './sloupce.js';
const bezZnacek = (html) => html.replace(/<[^>]+>/g, '').trim();

/** → { uvod, skupiny: [{ id, nazev, uvod, dalsi, karty: [{ id, nazev, html, domy: [slug], prameny: [html] }] }] }.
 *  Skupina = ## s položkami ###; ## bez položek je sama karta (skupina bez názvu). Čísla poznámek z textu zmizí, prameny
 *  jsou u karty pod „Odkud to víme“. `domy` = ruční značka (řádek „domy:“ pod nadpisem karty nebo skupiny), jinak domy z odkazů. `dalsi` = tlačítko na konci skupiny. */
export function rozeber(html) {
  const [telo, konec = ''] = html.split(/(?=<section[^>]*data-footnotes)/);
  const poznamky = Object.fromEntries([...konec.matchAll(/<li id="([^"]+)">([\s\S]*?)<\/li>/g)]
    .map(([, id, t]) => [id, t.replace(/\s*<a [^>]*data-footnote-backref[\s\S]*?<\/a>/g, '').replace(/^\s*<p>|<\/p>\s*$/g, '').trim()]));
  const ZNACKA = /<p data-domy="([^"]*)"><\/p>\s*/g;
  const znacka = (h) => { const m = [...h.matchAll(ZNACKA)][0]; return m && m[1].split(' ').filter(Boolean); };
  const karta = (id, nazev, zdroj, skupina) => {
    const h = zdroj.replace(ZNACKA, '');
    const domy = znacka(zdroj) ?? skupina ?? [...new Set([...h.matchAll(/href="\/dum\/([a-z0-9-]+)(?=["/#?])/g)].map((m) => m[1]))];
    const ids = [...new Set([...h.matchAll(/<a href="#([^"]+)"[^>]*data-footnote-ref/g)].map((m) => m[1]))];
    return { id, nazev, domy, html: h.replace(/\s*<sup>\s*<a [^>]*data-footnote-ref[\s\S]*?<\/sup>/g, '').trim(), prameny: ids.map((i) => poznamky[i]).filter(Boolean) };
  };
  const casti = (h, n) => h.split(new RegExp(`(?=<h${n} id=)`)).map((c) => {
    const m = new RegExp(`^<h${n} id="([^"]*)"[^>]*>([\\s\\S]*?)</h${n}>([\\s\\S]*)$`).exec(c);
    return m ? { id: m[1], nazev: bezZnacek(m[2]), zbytek: m[3] } : { zbytek: c };
  });
  const out = { uvod: '', skupiny: [] };
  for (const c of casti(telo, 2)) {
    if (!c.nazev) { out.uvod += c.zbytek.trim(); continue; }
    const tlacitko = /<p class="group-more">[\s\S]*?<\/p>/.exec(c.zbytek)?.[0] ?? '';
    const [uvod, ...polozky] = casti(c.zbytek.replace(tlacitko, ''), 3);
    if (polozky.length && uvod.nazev) { polozky.unshift(uvod); uvod.zbytek = ''; }
    else if (uvod.nazev) { polozky.push(uvod); uvod.zbytek = ''; }
    if (polozky.length) out.skupiny.push({ id: c.id, nazev: c.nazev, uvod: uvod.zbytek.replace(ZNACKA, '').trim(), dalsi: tlacitko, karty: polozky.map((p) => karta(p.id, p.nazev, p.zbytek, znacka(uvod.zbytek))) });
    else {
      let volna = out.skupiny.at(-1);
      if (!volna || volna.nazev) { volna = { id: '', nazev: '', uvod: '', dalsi: '', karty: [] }; out.skupiny.push(volna); }
      volna.karty.push(karta(c.id, c.nazev, c.zbytek));
    }
  }
  return out;
}

/** Karty do sloupců stejně vysokých podle odhadu (délka textu): [[{ k, poradi }]]. */
export function doSloupcu(karty, nejvic = 3) {
  const s = Array.from({ length: Math.min(nejvic, karty.length) }, () => []);
  rozdel(karty.map((k) => 110 + 25 * Math.ceil(bezZnacek(k.html).length / 48) + (k.prameny.length ? 40 : 0) + (k.html.includes('<img') ? 250 : 0)), s.length)
    .forEach((kam, poradi) => s[kam].push({ k: karty[poradi], poradi }));
  return s;
}
