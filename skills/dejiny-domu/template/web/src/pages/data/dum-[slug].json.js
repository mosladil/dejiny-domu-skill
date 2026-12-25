// Podklad posuvníku „Dům v roce“ (components/DumVRoce.astro). Zvlášť, ať stránku domu nezdržuje: stáhne se, až je potřeba.
import { houses, village, maps, people, href, odkazyVTextu } from '../../lib/data.js';

export const getStaticPaths = () => Object.values(houses).filter((h) => h.rok).map((h) => ({ params: { slug: h.slug } }));

export function GET({ params }) {
  const h = houses[params.slug], r = h.rok;
  const udalost = (e, x) => ({ rok: e.year, useky: x.useky, jiste: e.st === 'doc', status: e.status, text: odkazyVTextu(e.text) });
  return new Response(JSON.stringify({
    od: r.od, do: r.do, scitani: r.scitani,
    drzitele: r.pas.map((x) => {
      const o = x.i == null ? null : h.owners[x.i];
      return { od: x.od, do: x.do, nezname: x.st === 'unk', presne: x.presne, jmeno: o?.name ?? '', jak: o?.how ?? '', status: o?.st === 'doc' ? '' : o?.status ?? '', kdy: o ? [o.since, o.until] : null };
    }),
    lide: r.lide.map(({ id, ...x }) => ({ ...x, jmeno: people[id].jmeno, url: href.person(id) })),
    udalosti: r.udalosti.map((x) => udalost(h.events[x.i], x)),
    obec: r.obec.map((x) => udalost(village.events[x.i], x)),
    mapy: r.mapy.map((x) => ({ od: x.od, do: x.do, rok: maps[x.i].year, nazev: maps[x.i].title, img: `/img/cas_${maps[x.i].img}.jpg` })),
  }), { headers: { 'content-type': 'application/json; charset=utf-8' } });
}
