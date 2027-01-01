/** Karty s danými výškami do sloupců, ať jsou podobně vysoké a pořadí jde zleva: [sloupec každé karty]. */
export function rozdel(vysky, pocet) {
  const s = Array(pocet).fill(0);
  return vysky.map((v) => { const nejmene = Math.min(...s), kam = s.findIndex((x) => x <= nejmene + 40); s[kam] += v; return kam; });
}
