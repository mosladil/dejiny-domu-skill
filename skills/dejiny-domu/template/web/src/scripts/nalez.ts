// Po kliknutí ve výsledcích hledání: najde na stránce místo z úryvku, otevře sbalený oddíl, posune na něj a výskyty zvýrazní (lib/nalez.js).
import { bezDiakritiky } from '../lib/hledani.js';
import { najdiNalez } from '../lib/nalez.js';

function skoc(posun = true) {
  const H = (globalThis as any).Highlight, zvyrazni = (CSS as any).highlights;
  zvyrazni?.delete('nalezy'); zvyrazni?.delete('nalez');
  const main = document.querySelector('main');
  if (!main || !location.hash.startsWith('#najdi=')) return;
  const slova: string[] = [], kde: [Text, number, number][] = [];
  const w = document.createTreeWalker(main, NodeFilter.SHOW_TEXT, { acceptNode: (n) => (n.parentElement!.closest('script, style, template, [data-pagefind-ignore]') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT) });
  for (let n = w.nextNode() as Text | null; n; n = w.nextNode() as Text | null) for (const m of n.data.matchAll(/[\p{L}\p{M}\d]+/gu)) { slova.push(bezDiakritiky(m[0])); kde.push([n, m.index!, m.index! + m[0].length]); }
  const nalez = najdiNalez(location.hash, slova);
  if (!nalez) return;
  const rozsah = (i: number) => { const r = document.createRange(); r.setStart(kde[i][0], kde[i][1]); r.setEnd(kde[i][0], kde[i][2]); return r; };
  const ukaz = (i: number) => {   // otevřít, co ho skrývá; false = na stránce vidět není
    const el = kde[i][0].parentElement!;
    for (let d = el.closest<HTMLDetailsElement>('details:not([open])'); d; d = d.parentElement!.closest<HTMLDetailsElement>('details:not([open])')) { if (el.closest('summary')?.parentElement === d) { if (!d.parentElement!.closest('details:not([open])')) break; continue; } d.open = true; }
    el.closest('.vedlejsi')?.parentElement!.classList.remove('zkracena');   // zkrácená časová osa
    return rozsah(i).getClientRects().length > 0;
  };
  const cil = nalez.poradi.find(ukaz);
  if (H && zvyrazni) {
    zvyrazni.set('nalezy', new H(...nalez.vse.map(rozsah)));
    if (cil !== undefined) zvyrazni.set('nalez', new H(rozsah(cil)));
  }
  if (cil === undefined || !posun) return;
  const naMisto = () => scrollTo({ top: scrollY + rozsah(cil).getBoundingClientRect().top - innerHeight * 0.35, behavior: 'instant' });
  naMisto();
  // obrázky nad nálezem se ještě načítají a posouvají ho; jakmile čtenář sám posune, už se mu do toho nesahá
  const konec = new AbortController(), pozor = new ResizeObserver(naMisto);
  const dost = () => { konec.abort(); pozor.disconnect(); };
  pozor.observe(main);
  for (const e of ['wheel', 'touchstart', 'pointerdown', 'keydown']) addEventListener(e, dost, { signal: konec.signal, passive: true });
  setTimeout(dost, 4000);
}
// při návratu zpět nebo obnovení zůstane stránka tam, kde byla
skoc((performance.getEntriesByType('navigation')[0] as PerformanceNavigationTiming)?.type === 'navigate');
addEventListener('hashchange', () => skoc());
