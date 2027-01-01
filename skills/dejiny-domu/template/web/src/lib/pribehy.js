// Pořadí příběhů pro rozcestník a pro čtení po sobě. Bez dat webu, aby šlo zkoušet samostatně (tests/test_pribehy_web.py).

/** Rok, kterým příběh začíná: první čtyřčíslí z „obdobi“ („1654–dnes“, „asi 1649“), jinak null. */
export const rokPribehu = (obdobi) => Number(/\d{4}/.exec(String(obdobi ?? ''))?.[0]) || null;

/** Příběhy podle roku; stejný rok a příběhy bez roku zůstanou v pořadí z dat (poradi), ty bez roku na konci. */
export const serad = (pribehy) => pribehy.map((p) => ({ ...p, rok: rokPribehu(p.obdobi) }))
  .sort((a, b) => (a.rok ?? 9999) - (b.rok ?? 9999));

/** Oddíly rozcestníku: [['Od roku 1700', [...]], …]. Století s méně než „nejmin“ příběhy se spojí s dalším (poslední
 *  s předchozím), ať nezůstane skoro prázdný řádek. Do KRATKY příběhů jeden oddíl bez názvu. */
export function oddily(serazene, nejmin = 2, KRATKY = 6) {
  if (serazene.length <= KRATKY || !serazene.some((p) => p.rok)) return [['', serazene]];
  const stoleti = [];   // nejdřív celá století, pak spojit krátká: jedno století se nikdy nerozdělí
  for (const p of serazene.filter((x) => x.rok)) {
    const od = Math.floor(p.rok / 100) * 100;
    if (stoleti.at(-1)?.od === od) stoleti.at(-1).p.push(p); else stoleti.push({ od, do: od + 99, p: [p] });
  }
  const out = [];
  const spoj = (a, b) => { a.p.push(...b.p); a.do = b.do; };
  for (const s of stoleti) if (out.length && out.at(-1).p.length < nejmin) spoj(out.at(-1), s); else out.push(s);
  if (out.length > 1 && out.at(-1).p.length < nejmin) { const x = out.pop(); spoj(out.at(-1), x); }
  const bez = serazene.filter((x) => !x.rok);
  // spojená století mají v názvu i konec, ať pod „Od roku 1700“ nepřekvapí příběh z roku 1838; poslední skupina jde do dneška
  const nazev = (x, i) => (x.do - x.od > 99 && i < out.length - 1 ? `Roky ${x.od}–${x.do}` : `Od roku ${x.od}`);
  return [...out.map((x, i) => [nazev(x, i), x.p]), ...(bez.length ? [['Další příběhy', bez]] : [])];
}

/** Předchozí a další příběh a pořadí (od 1); null, když příběh v seznamu není nebo je jediný. */
export function sousedi(serazene, slug) {
  const i = serazene.findIndex((p) => p.slug === slug);
  return i < 0 || serazene.length < 2 ? null : { cislo: i + 1, celkem: serazene.length, pred: serazene[i - 1], dalsi: serazene[i + 1] };
}
