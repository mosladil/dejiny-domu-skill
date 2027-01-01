// Obsluha Hledani.astro. Názvy hledá hned v /hledat.json (lib/hledani.js), text stránek potom přes Pagefind.
import { hledej, platiNalez } from '../lib/hledani.js';
import { kotvaNalezu } from '../lib/nalez.js';

const esc = (t: unknown) => String(t ?? '').replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);   // text do HTML i do atributu
const SKUPINY = [['lide', 'Lidé', 8], ['mista', 'Domy a místa', 5], ['pribehy', 'Příběhy a zajímavosti', 4]] as const;
const TEXTY = [['pribehy', 'V příbězích a zajímavostech'], ['mista', 'O domech a okolí'], ['lide', 'Na stránkách lidí'], ['zapisy', 'V zápisech z pramenů'], ['ostatni', 'Jinde na webu']] as const;
// úryvek s <mark> → odkaz přímo na to místo stránky
const naMisto = (uryvek: string, q: string) => { const t = document.createElement('template'); t.innerHTML = uryvek;
  return kotvaNalezu([...t.content.childNodes].map((n) => ({ text: n.textContent ?? '', nalez: n.nodeName === 'MARK' })), q); };
let seznam: Promise<any[]> | null = null, pagefind: Promise<any> | null = null;
const nactiSeznam = () => (seznam ??= fetch('/hledat.json').then((r) => r.json()).catch(() => []));
const cesta = '/pagefind/pagefind.js';   // vzniká až při sestavení; v náhledu `npm run dev` není
const nactiPagefind = () => (pagefind ??= import(/* @vite-ignore */ cesta).catch(() => null));

for (const box of document.querySelectorAll<HTMLElement>('.hledani:has(.hl-vysledky)')) {
  const pole = box.querySelector('input')!, ven = box.querySelector<HTMLElement>('.hl-vysledky')!;
  const cela = !box.closest('dialog');   // na stránce /hledat/ se dotaz pamatuje v adrese
  let kolik: Record<string, number> = {}, cislo = 0;
  const radek = (u: string, nazev: string, popis: string, r = '') => `<li><a href="${esc(u)}"><b>${esc(nazev)}</b>${r ? ` <span class="hl-roky">${esc(r)}</span>` : ''}${popis ? `<small>${popis}</small>` : ''}</a></li>`;
  const oddil = (klic: string, nadpis: string, radky: string[], n: number, max: number) => radky.length
    ? `<section><h2>${nadpis} <span>${n}</span></h2><ul>${radky.join('')}</ul>${n > max ? `<button type="button" data-vic="${klic}">Ukázat další</button>` : ''}</section>` : '';

  async function ukaz(dotaz: string) {
    const ja = ++cislo, q = dotaz.trim();
    if (q.length < 2) { ven.innerHTML = ''; return; }
    const nalez = hledej(await nactiSeznam(), q);
    if (ja !== cislo) return;
    let html = SKUPINY.map(([t, nadpis, zaklad]) => {
      const max = kolik[t] ?? zaklad, x = nalez.filter((y: any) => y.t === t);
      return oddil(t, nadpis, x.slice(0, max).map((y: any) => radek(y.u, y.n, esc([y.p, y.t === 'lide' && y.k].filter(Boolean).join(' · ')), y.r)), x.length, max);
    }).join('');
    ven.innerHTML = html + '<p class="hl-stav">Hledám v textu…</p>';
    await new Promise((ok) => setTimeout(ok, 250));   // text až když se přestane psát
    if (ja !== cislo) return;
    const pf = await nactiPagefind();
    if (pf) for (const [druh, nadpis] of TEXTY) {
      const klic = `text-${druh}`, max = kolik[klic] ?? 4;
      const v = await pf.search(q, { filters: { druh } });
      const nalezene = await Promise.all(v.results.slice(0, max).map((x: any) => x.data()));
      if (ja !== cislo) return;
      const data = nalezene.filter((d) => platiNalez((d.excerpt.match(/<mark>.*?<\/mark>/g) ?? []).join(' ').replace(/<[^>]+>/g, ' '), q));
      if (!data.length) continue;
      html += oddil(klic, nadpis, data.map((d) => radek(d.url + naMisto(d.excerpt, q), d.meta.title ?? '', d.excerpt)), data.length < nalezene.length ? data.length : v.results.length, max);   // excerpt je z našeho webu, už ošetřený
    }
    ven.innerHTML = html || '<p class="hl-stav">Nic jsme nenašli. Zkuste jen příjmení nebo číslo domu.</p>';
  }
  pole.addEventListener('focus', () => { nactiSeznam(); nactiPagefind(); });
  pole.addEventListener('input', () => { kolik = {}; ukaz(pole.value); if (cela) history.replaceState(null, '', pole.value.trim() ? `?q=${encodeURIComponent(pole.value.trim())}` : location.pathname); });
  pole.addEventListener('keydown', (e) => { if (e.key === 'Enter') ven.querySelector<HTMLAnchorElement>('a')?.click(); });
  ven.addEventListener('click', (e) => { const a = (e.target as Element).closest('a');   // nález na téhle stránce: zavřít okno a skočit
    if (a && a.pathname === location.pathname && a.hash) { box.closest('dialog')?.close(); if (a.hash === location.hash) dispatchEvent(new Event('hashchange')); } });
  ven.addEventListener('click', (e) => { const b = (e.target as Element).closest<HTMLElement>('[data-vic]'); if (b) { const k = b.dataset.vic!; kolik[k] = (kolik[k] ?? 8) + 30; ukaz(pole.value); } });
  if (cela) { pole.value = new URLSearchParams(location.search).get('q') ?? ''; pole.focus(); ukaz(pole.value); }
}
