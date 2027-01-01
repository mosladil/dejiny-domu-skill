// Co z dlouhého století na časové ose ukázat hned. Bez dat webu, zkouší tests/test_pribehy_web.py.
export const DLOUHE = 15, ZACATEK = 10;

/** Události, které začnou schované pod „Ukázat všech N událostí“: co nemá `hlavni`; bez jediné značky všechno po prvních deseti. */
export function vedlejsi(events) {
  if (events.length <= DLOUHE) return new Set();
  const maZnacky = events.some((e) => e.hlavni);
  return new Set(events.filter((e, i) => (maZnacky ? !e.hlavni : i >= ZACATEK)));
}
