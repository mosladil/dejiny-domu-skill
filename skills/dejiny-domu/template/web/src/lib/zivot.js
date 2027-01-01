// Život člověka na časové ose z údajů v lide.json (vlastní narození, rodina, smrt). Bez dat webu, aby šlo zkoušet samostatně.
const datum = (t) => {
  const m = /(?:(\d{1,2})\.\s*)?(?:(\d{1,2})\.\s*)?(\d{4})/.exec(String(t ?? ''));
  if (!m) return null;
  const mes = m[2] ?? (m[1] ? m[1] : null), den = m[2] ? m[1] : null;
  return { rok: +m[3], mes: +mes || 0, den: +den || 0, presne: !!den && /^\s*\d/.test(t), text: String(t) };
};
const klic = (d) => d.rok * 1e4 + d.mes * 100 + d.den;

/** Věk v letech: u dvou celých dat přesně, jinak jen rozdíl let (presne: false = „asi“). */
export function vek(od, kdy) {
  const a = datum(od), b = datum(kdy);
  if (!a || !b) return null;
  if (!a.presne || !b.presne) return { let: b.rok - a.rok, presne: false };
  return { let: b.rok - a.rok - (b.mes * 100 + b.den < a.mes * 100 + a.den ? 1 : 0), presne: true };
}

/** Události života podle data: [{ druh, datum, vek, id? (koho se týká), dum? }]. Jen co má letopočet a padá do života člověka. */
export function zivot(o, lide) {
  const out = [], zena = o.pohlavi === 'Z', zac = datum(o.narozeni?.datum), konec = datum(o.umrti?.datum);
  // narození jen pravděpodobné a bez domu = nejistý je samotný den, věk je pak „asi“
  const nejisty = o.narozeni?.st === 'prob' && !o.narozeni?.dum, stari = (kdy) => { const v = vek(o.narozeni?.datum, kdy); return v && nejisty ? { ...v, presne: false } : v; };
  const pridej = (druh, kdy, dalsi = {}) => { const d = datum(kdy); if (d) out.push({ druh, datum: d.text, klic: klic(d), vek: stari(kdy), ...dalsi }); };
  const behem = (kdy) => { const d = datum(kdy); return d && (!zac || klic(d) > klic(zac)) && (!konec || klic(d) <= klic(konec)); };
  pridej('narozeni', o.narozeni?.datum, { dum: o.narozeni?.dum, nejiste: o.narozeni?.st === 'prob' });
  for (const id of o.rodice ?? []) { const u = lide[id]?.umrti?.datum; if (behem(u)) pridej(lide[id].pohlavi === 'Z' ? 'umrti_matky' : 'umrti_otce', u, { id }); }
  for (const m of o.manzele ?? []) {
    pridej('svatba', m.datum, { id: m.id, jmeno: m.jmeno });
    const u = m.id && lide[m.id]?.umrti?.datum;
    if (behem(u)) pridej(zena ? 'umrti_manzela' : 'umrti_manzelky', u, { id: m.id });
  }
  for (const id of o.deti ?? []) {
    const n = lide[id]?.narozeni, u = lide[id]?.umrti?.datum;
    if (n?.datum) pridej(lide[id].pohlavi === 'Z' ? 'dcera' : 'syn', n.datum, { id, dum: n.dum });
    if (behem(u)) pridej(lide[id].pohlavi === 'Z' ? 'umrti_dcery' : 'umrti_syna', u, { id });
  }
  const konecna = o.umrti?.datum;
  out.sort((a, b) => a.klic - b.klic);
  pridej('umrti', konecna, { dum: o.umrti?.dum, nejiste: o.umrti?.st === 'prob', pricina: o.umrti?.pricina });
  return out;
}
