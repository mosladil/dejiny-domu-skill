// Seznam pro hledání podle názvu: lidé, domy, místa, příběhy a zajímavosti (hledá v něm lib/hledani.js).
import { people, houseList, places, village, config, href, houseFullTitle, pojmy, velke, textBezOdkazu } from '../lib/data.js';
import { getHeadings } from '../generated/zajimavosti.md';

export function GET() {
  const domy = (klice) => houseList.filter((h) => klice.includes(h.key)).map((h) => `čp. ${h.cp}`).join(', ');
  const zajimavosti = getHeadings().filter((h) => h.slug !== 'footnote-label');
  const jenTrojky = zajimavosti.some((h) => h.depth === 3);   // seskupená stránka: ## je název skupiny
  const out = [
    ...Object.entries(people).map(([id, o]) => ({ t: 'lide', n: o.jmeno, u: href.person(id), r: o.let || '', k: (o.povolani ?? []).join(', '), p: domy(o.domy ?? []) })),
    // obyvatelé bez vlastní stránky mají kartu na stránce domu
    ...houseList.flatMap((h) => h.people.map((p, i) => ({ p, i })).filter(({ p }) => !p.osoba)
      .map(({ p, i }) => ({ t: 'lide', n: p.name, u: `${href.house(h.slug)}#obyvatel-${i}`, r: p.years || '', k: textBezOdkazu(p.role), p: `čp. ${h.cp}` }))),
    ...houseList.map((h) => ({ t: 'mista', n: houseFullTitle(h), u: href.house(h.slug), p: h.kind || 'dům', g: h.order })),
    ...(village.name ? [{ t: 'mista', n: village.name, u: '/obec/', p: velke(pojmy.misto), k: village.otherNames || '', g: 0 }] : []),
    ...places.filter((p) => p.name).map((p) => ({ t: 'mista', n: p.name, u: p.link || (config.mapa_v_obci ? '/obec/#mapa' : '/mapa/'), p: 'místo na mapě' })),
    ...(config.dalsiPribehy ?? []).map((s) => ({ t: 'pribehy', n: s.title, u: `/pribehy/${s.slug}/`, p: ['příběh', s.obdobi].filter(Boolean).join(' · '), k: s.lead || '' })),
    ...zajimavosti.filter((h) => !jenTrojky || h.depth === 3).map((h) => ({ t: 'pribehy', n: h.text, u: `/zajimavosti/#${h.slug}`, p: 'zajímavost' })),
  ];
  return new Response(JSON.stringify(out), { headers: { 'Content-Type': 'application/json' } });
}
