// Prohlížeč modelu vsi. Data jsou v window.VES (ves_data.js, vyrobí sestav.py), velké obrázky vrstev se načtou až na kliknutí.
import { AmbientLight, DirectionalLight, HemisphereLight, MathUtils, PCFShadowMap, PerspectiveCamera, Raycaster, Scene, Vector2, Vector3, WebGLRenderer } from 'three';
import { ovladani } from './ovladani.js';
import { obrazek, postavVes, prevys, rohy } from './model.js';
import { namaluj } from './namaluj.js';

const P = window.VES, RAD = Math.PI / 180;
prevys(P);
const el = (id) => document.getElementById(id), uzel = (t, trida, text) => { const d = document.createElement(t); if (trida) d.className = trida; if (text !== undefined) d.textContent = text; return d; };
const plocha = el('plocha'), popisky = el('popisky'), stav = el('stav'), karta = el('karta');
const v3 = (p, z = 0) => new Vector3(p[0], p[2] + z, -p[1]);            // data: x východ, y sever, z výška -> three.js
const klid = matchMedia('(prefers-reduced-motion: reduce)').matches;
const hlaska = (t) => { stav.hidden = !t; stav.textContent = t ?? ''; };
const chyba = (t) => { hlaska(t); document.body.classList.add('bez-modelu'); };

let r;
try { r = new WebGLRenderer({ canvas: plocha, antialias: true, alpha: true }); }
catch { chyba('Prohlížeč neumí 3D zobrazení (WebGL). Místo modelu vidíte obrázek.'); throw new Error('WebGL není k dispozici'); }
r.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
r.shadowMap.enabled = true; r.shadowMap.type = PCFShadowMap; r.shadowMap.autoUpdate = false;
const D = P.teren.sirka, sc = new Scene(); sc.add(new HemisphereLight(0xe9f0fa, 0xcfc3a6, 1.75), new AmbientLight(0xffffff, .25));
const sl = new DirectionalLight(0xfff3de, 2.7), sm = D * .6; sl.position.set(-560, 520, 230); sl.castShadow = true;
Object.assign(sl.shadow.camera, { left: -sm, right: sm, top: sm, bottom: -sm, near: 50, far: 1500 }); sl.shadow.mapSize.set(4096, 4096); sl.shadow.bias = -.0006; sl.shadow.normalBias = .35; sc.add(sl);
const kam = new PerspectiveCamera(30, 1, 2, 5000);
const odznac = () => document.querySelectorAll('[data-pohled]').forEach((b) => b.setAttribute('aria-pressed', 'false'));
const ov = ovladani(kam, plocha, { klid, mez: D * .47, daleko: D * 2.5, zmena: () => kresli(), zacatek: () => { anim = null; odznac(); }, tuk });
let model = null, anim = null, ceka = false, prol = null;

// ---------- pohledy: cíl, odkud (azimut od severu), výška nad obzorem, vzdálenost, šířka záběru
function pohled(k, hned) { odznac(); let_(P.pohledy[k], hned); document.querySelectorAll('[data-pohled]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.pohled === k)); }
function let_(p, hned) {
  const c = v3(p.c), a = p.a * RAD, e = p.e * RAD, sir = 2 * Math.tan(kam.fov * RAD / 2) * kam.aspect, d = Math.min(Math.max(p.d, p.s / sir), D * 2.36);
  const z = c.clone().add(new Vector3(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e)).multiplyScalar(d));
  ov.stop();
  if (hned || klid) { anim = null; ov.nastav(z, c); } else anim = { t0: performance.now(), z0: kam.position.clone(), c0: ov.stred(), z, c };
  kresli();
}
function kresli() { if (!ceka) { ceka = true; requestAnimationFrame(snimek); } }
const mekce = (q) => q * q * (3 - 2 * q);
function snimek(t) {
  ceka = false;
  if (anim) {
    const q = MathUtils.clamp((t - anim.t0) / 1100, 0, 1), s = mekce(q), p = new Vector3().lerpVectors(anim.z0, anim.z, s); p.y += Math.sin(Math.PI * s) * anim.z0.distanceTo(anim.z) * .08;
    ov.nastav(p, new Vector3().lerpVectors(anim.c0, anim.c, s)); if (q >= 1) anim = null;
  }
  if (prol) { const q = MathUtils.clamp((t - prol.t0) / 700, 0, 1), konec = prol.konec; nastavPodil(MathUtils.lerp(prol.z, prol.k, mekce(q))); if (q >= 1) { prol = null; konec?.(); } }
  const hnulo = ov.krok(); r.render(sc, kam); umisti();
  if (anim || prol || hnulo) kresli();
}
function velikost() { const w = plocha.parentElement.clientWidth, h = plocha.parentElement.clientHeight; r.setSize(w, h, false); kam.aspect = w / h; kam.updateProjectionMatrix(); kresli(); }
addEventListener('resize', velikost);

// ---------- popisky; číslo hlavního domu je vidět pořád
let znacky = [], vybrane = new Set(), cislaZap = false, staraZap = false, stara = null; const w = new Vector3();
function popis() {
  const hlavni = (k) => k.find((b) => b.druh === 'obytná') ?? k.reduce((a, b) => (b.dily[0].L * b.dily[0].W > a.dily[0].L * a.dily[0].W ? b : a));
  znacky = [...new Set(P.stavby.map((b) => b.cp))].map((cp) => {
    const k = P.stavby.filter((b) => b.cp === cp), s = hlavni(k), d = s.dily[0], o = uzel('span', 'cislo' + (cp === P.nase ? ' nase' : ''), cp + (k.some((b) => b.jiste) ? '' : '?'));
    popisky.append(o); return { d: o, p: v3([...d.c, d.zmax + 5.1 + d.W / 2]), nase: cp === P.nase, s, cp: String(cp), text: o.textContent, pul: 13 };
  }).sort((a, b) => b.nase - a.nase);
  if (P.misto) { const o = uzel('span', 'cislo misto', P.misto.text); popisky.append(o); stara = { d: o, p: v3(P.misto.p, 5) }; }
}
function umisti() {
  const W = plocha.clientWidth, H = plocha.clientHeight, plno = [];
  const dej = (o, zap, pul, vys, uhni) => {
    w.copy(o.p).project(kam); let x = (w.x + 1) / 2 * W, y = (1 - w.y) / 2 * H; const kryje = () => plno.some((q) => Math.abs(q[0] - x) < q[2] + pul && Math.abs(q[1] - y) < q[3] + vys);
    if (uhni) { if (x > 0 && x < W) x = MathUtils.clamp(x, pul + 4, W - pul - 4); const y0 = y; for (const i of [-1, 1, -2, 2]) if (kryje()) y = y0 + i * (2 * vys + 2); }   // vybrané domy vedle sebe: štítek uhne nahoru nebo dolů
    const vid = zap && w.z < 1 && x > 12 && x < W - 12 && y > 28 && y < H - 10 && !kryje();
    if (vid && o === stara) x = MathUtils.clamp(x, pul, W - pul);
    o.d.style.visibility = vid ? 'visible' : 'hidden'; if (vid) { plno.push([x, y, pul, vys]); o.d.style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px) translate(-50%,-100%)`; }
  };
  if (stara) dej(stara, staraZap, 95, 26);
  for (const v of [true, false]) for (const z of znacky) if (vybrane.has(z.cp) === v) dej(z, v || cislaZap || z.nase, z.pul, 12, v);
}

// ---------- vybrané domy: tlačítko skupiny nebo odkaz na model s #cp=31 či #cp=17,18,31. U štítku je i jméno z dat.
const stejne = (g) => g.cp.length === vybrane.size && g.cp.every((c) => vybrane.has(String(c)));
function vyber(cisla) {
  vybrane = new Set(cisla);
  for (const z of znacky) { const v = vybrane.has(z.cp), jm = v && P.domy?.[z.cp]?.jmeno; z.d.textContent = z.text + (jm ? ` ${jm}` : ''); z.d.classList.toggle('vybrane', v); z.pul = jm ? z.d.offsetWidth / 2 : 13; }
  document.querySelectorAll('[data-skupina]').forEach((b) => b.setAttribute('aria-pressed', stejne(P.skupiny[b.dataset.skupina])));
}
function ukazDomy(cisla, hned) {
  const k = znacky.filter((z) => cisla.includes(z.cp)); if (!k.length) return false;
  const B = k.flatMap((z) => P.stavby.filter((b) => String(b.cp) === z.cp).flatMap((b) => b.dily.flatMap(rohy))), x = B.map((p) => p[0]), y = B.map((p) => p[1]), sx = [Math.min(...x), Math.max(...x)], sy = [Math.min(...y), Math.max(...y)];
  const c = [(sx[0] + sx[1]) / 2, (sy[0] + sy[1]) / 2], s = Math.max(sx[1] - sx[0], (sy[1] - sy[0]) * 1.15), jeden = k.length === 1;
  zavri(); vyber(k.map((z) => z.cp));
  if (jeden) kartaDomu(k[0].s);
  else {
    const q = Object.values(P.skupiny ?? {}).find(stejne);
    model.zvyrazni(model.domy, new Set(P.stavby.filter((b) => vybrane.has(String(b.cp))).map((b) => b.id))); if (q?.text) ukazKartu(q.nazev, [[q.text]], q.odkaz);
  }
  // karta přes celou šířku (mobil) zakrývá spodek obrazu: cíl posunout ke kameře, ať domy zůstanou nad ní
  const e = jeden ? 38 : 42, sir = 2 * Math.tan(kam.fov * RAD / 2), S = Math.max(80, s * 1.3), d = Math.min(Math.max(jeden ? 150 : 200, s * (jeden ? 0 : 2.1), S / sir / kam.aspect), D * 2.36), a = 165 * RAD;
  const q = !karta.hidden && karta.offsetWidth > plocha.clientWidth * .7 ? karta.offsetHeight / 2 / plocha.clientHeight * sir * d / Math.sin(e * RAD) : 0;
  let_({ c: [c[0] + Math.sin(a) * q, c[1] + Math.cos(a) * q, model.vyska(c[0], -c[1])], a: 165, e, d, s: S }, hned); odznac(); return true;
}
const zAdresy = (hned) => { const q = /^#cp=([\w,]+)$/.exec(decodeURIComponent(location.hash)); return !!q && ukazDomy(P.skupiny?.[q[1]]?.cp.map(String) ?? q[1].split(','), hned); };
addEventListener('hashchange', () => model && zAdresy());

// ---------- vrstvy: ves v daném roce / stará mapa / dnešek
const nacti = (src) => new Promise((ok, ne) => { const s = uzel('script'); s.src = src; s.onload = ok; s.onerror = () => ne(new Error(src)); document.head.append(s); });
const obr = {}; let vrstva = 'model', podil = 0, poradi = 0;
async function textura(k) {
  if (!obr[k]) { const q = P.vrstvy[k]; if (q.soubor) { await nacti(q.soubor); obr[k] = await obrazek(window.VES_VRSTVY[k]); } else obr[k] = q.kresba ? namaluj(P, q.kresba) : null; }
  return obr[k];
}
function nastavPodil(k) { podil = k; el('podil').value = Math.round(k * 100); if (model.prolni(k, !!P.vrstvy[vrstva]?.budovy)) r.shadowMap.needsUpdate = true; kresli(); }
function plynule(k, konec) { if (klid) { nastavPodil(k); konec?.(); } else { prol = { t0: performance.now(), z: podil, k, konec }; kresli(); } }
async function prepni(k) {
  const ja = ++poradi; prol = null; if (vybrane.size) karta.hidden = true; else zavri(); document.querySelectorAll('[data-vrstva]').forEach((b) => b.setAttribute('aria-pressed', b.dataset.vrstva === k)); el('prolnuti').hidden = k === 'model';
  if (k === 'model') { plynule(0, () => { vrstva = 'model'; }); return; }
  const q = P.vrstvy[k]; el('vrstvatext').textContent = q.popis;
  try { hlaska('Načítám obrázek…'); const t = await textura(k); if (ja !== poradi) return; hlaska(); if (podil > .02) nastavPodil(0); vrstva = k; model.vrstva(t); plynule(1); }
  catch (e) { console.error(e); if (ja === poradi) { await prepni('model'); hlaska('Obrázek se nepodařilo načíst.'); setTimeout(() => hlaska(), 4000); } }
}
el('podil').addEventListener('input', (e) => { prol = null; nastavPodil(e.target.value / 100); });

// ---------- kliknutí na dům
const uvnitr = (x, y, p) => { let a = false; for (let i = 0, j = p.length - 1; i < p.length; j = i++) if ((p[i][1] > y) !== (p[j][1] > y) && x < (p[j][0] - p[i][0]) * (y - p[i][1]) / (p[j][1] - p[i][1]) + p[i][0]) a = !a; return a; };
const vBudove = (x, y, b) => uvnitr(x, y, b.p) && !(b.diry ?? []).some((q) => uvnitr(x, y, q));
function dnesNa(st) {                                                  // které dnešní budovy leží na půdorysu staré stavby
  const n = new Map(); let vse = 0;
  for (const d of st.dily) for (let i = -9; i <= 9; i += 2) for (let j = -9; j <= 9; j += 2) { vse++; const x = d.c[0] + d.u[0] * i / 20 * d.L + d.v[0] * j / 20 * d.W, y = d.c[1] + d.u[1] * i / 20 * d.L + d.v[1] * j / 20 * d.W; for (const b of P.dnes) if (vBudove(x, y, b)) n.set(b, (n.get(b) ?? 0) + 1); }
  return [...n].map(([b, k]) => ({ b, k: k / vse })).filter((q) => q.k > .15).sort((a, b) => b.k - a.k);
}
const dnesJmeno = (b) => (b.cp ? `dům ${b.evid ? 'číslo evidenční' : 'číslo popisné'} ${b.cp}` : 'budova bez čísla');
const DRUH = { obytná: 'Obytný dům', stodola: 'Stodola', hospodářská: 'Hospodářská stavba', malá: 'Malá stavba' };
const staveb = (n) => (n === 1 ? '1 další stavba' : n < 5 ? `${n} další stavby` : `${n} dalších staveb`), m = (v) => Math.round(v);
function ukazKartu(nadpis, radky, odkaz) {
  karta.replaceChildren(); const x = uzel('button', 'zavrit', '×'); x.type = 'button'; x.setAttribute('aria-label', 'Zavřít'); x.addEventListener('click', zavri);
  karta.append(x, uzel('h2', '', nadpis), ...radky.map(([t, tr]) => uzel('p', tr, t))); if (odkaz) { const a = uzel('a', '', odkaz.text); a.href = odkaz.url; const p = uzel('p'); p.append(a); karta.append(p); } karta.hidden = false;
}
function zavri() { karta.hidden = true; if (vybrane.size) vyber([]); model?.zvyrazni([], new Set()); kresli(); }
const rc = new Raycaster();
function stitek(x, y) {                                                // viditelné číslo domu pod prstem či myší (s rezervou 6 px), jinak nic
  const o = plocha.getBoundingClientRect(); let n = null, nej = Infinity;
  for (const z of znacky) {
    if (z.d.style.visibility !== 'visible') continue;
    const q = z.d.getBoundingClientRect(), dx = Math.abs(x + o.left - (q.left + q.right) / 2), dy = Math.abs(y + o.top - (q.top + q.bottom) / 2);
    if (dx <= q.width / 2 + 6 && dy <= q.height / 2 + 6 && dx + dy < nej) { nej = dx + dy; n = z; }
  }
  return n;
}
plocha.addEventListener('pointermove', (e) => { if (e.buttons || e.pointerType === 'touch') return; const o = plocha.getBoundingClientRect(); plocha.style.cursor = stitek(e.clientX - o.left, e.clientY - o.top) ? 'pointer' : ''; });
function tuk(x, y) {
  if (!model) return; const c = stitek(x, y); if (c) { kartaDomu(c.s); return; }
  rc.setFromCamera(new Vector2(x / plocha.clientWidth * 2 - 1, 1 - y / plocha.clientHeight * 2), kam);
  const nove = podil >= .5 && P.vrstvy[vrstva]?.budovy, h = rc.intersectObjects(nove ? model.dnesni : model.domy, false)[0]; if (!h) { zavri(); return; }
  const id = h.object.userData.kdo[h.faceIndex];
  if (nove) {
    const b = P.dnes.find((q) => q.id === id), drive = P.stavby.filter((s) => dnesNa(s).some((q) => q.b === b)), cp = [...new Set(drive.map((s) => s.cp))]; model.zvyrazni(model.dnesni, new Set([id]));
    ukazKartu(b.cp ? `Dnešní ${dnesJmeno(b)}` : 'Dnešní budova bez čísla', [[cp.length ? `Částečně stojí na místě, kde v roce ${P.rok} byla stavba patřící k číslu ${cp.join(', ')}. Jestli je to tatáž stavba, z mapy nepoznáme.` : `V roce ${P.rok} na tomto místě žádná stavba nebyla.`], ['Obrys je z dnešního katastru, výška je odhad.', 'tise']]); kresli(); return;
  }
  kartaDomu(P.stavby.find((q) => q.id === id));
}
function kartaDomu(s) {
  const k = P.stavby.filter((q) => q.cp === s.cp), d = s.dily[0]; model.zvyrazni(model.domy, new Set(k.map((q) => q.id)));
  const radky = [[`${DRUH[s.druh]}, ${{ zdivo: 'zděná stavba', dřevo: 'dřevěná stavba' }[s.material] ?? 'materiál mapa neuvádí'}, asi ${m(d.L)} × ${m(d.W)} m.${k.length > 1 ? ` K číslu patří ještě ${staveb(k.length - 1)}.` : ''}`]];
  if (!s.jiste) radky.push(['Číslo domu je nejisté.']);
  if (P.dnes) { const n = dnesNa(s); radky.push([n.length ? `Dnes na tomto místě stojí ${n.slice(0, 2).map((q) => dnesJmeno(q.b)).join(' a ')}. Jestli jde o tutéž stavbu, z mapy nepoznáme.` : 'Dnes na tomto místě žádná budova nestojí.']); }
  const info = P.domy?.[s.cp]; if (info?.text) radky.unshift([info.text]);
  radky.push([P.karta ?? 'Z mapy je půdorys a materiál. Účel stavby, výška a střecha jsou odhad.', 'tise']); ukazKartu(`Číslo ${s.cp}${info?.jmeno ? ` – ${info.jmeno}` : ''}`, radky, info?.odkaz); kresli();
}
addEventListener('keydown', (e) => { if (e.key === 'Escape') zavri(); });

// ---------- tlačítka podle dat
const tlacitko = (kam_, text, data, f) => { const b = uzel('button', '', text); b.type = 'button'; b.setAttribute('aria-pressed', 'false'); Object.assign(b.dataset, data); b.addEventListener('click', () => f(b)); kam_.append(b); return b; };
// značka místa: s pohledem jedno tlačítko (zapne značku a přiletí k ní, podruhé ji jen vypne), bez pohledu jen přepínač
const znackaTl = (kam_, text, let2) => tlacitko(kam_, text, { volba: 'misto' }, (b) => { staraZap = !staraZap; b.setAttribute('aria-pressed', staraZap); if (model?.znacka) model.znacka.visible = staraZap; if (staraZap) let2?.(); kresli(); });
for (const [k, p] of Object.entries(P.pohledy)) if (P.misto?.pohled === k) znackaTl(el('pohledy'), p.nazev, () => pohled(k)); else tlacitko(el('pohledy'), p.nazev, { pohled: k }, () => pohled(k));
for (const [k, q] of Object.entries(P.skupiny ?? {})) tlacitko(el('volby'), q.nazev, { skupina: k }, (b) => { if (!model) return; if (b.getAttribute('aria-pressed') === 'true') zavri(); else ukazDomy(q.cp.map(String)); });
tlacitko(el('volby'), 'Čísla domů', { volba: 'cisla' }, (b) => { cislaZap = !cislaZap; b.setAttribute('aria-pressed', cislaZap); kresli(); });
if (P.misto && !P.pohledy[P.misto.pohled]) znackaTl(el('volby'), P.misto.tlacitko ?? 'Značka místa');
if (P.vrstvy) { for (const [k, q] of [['model', { nazev: `Rok ${P.rok}` }], ...Object.entries(P.vrstvy)]) tlacitko(el('vrstvy'), q.nazev, { vrstva: k }, () => model && prepni(k)); document.querySelector('[data-vrstva=model]').setAttribute('aria-pressed', 'true'); el('podilod').textContent = P.rok; el('krajina').hidden = false; }

velikost(); pohled(Object.keys(P.pohledy)[0], true);
postavVes(P).then((q) => { model = q; sc.add(q.skupina); ov.teren(q.vyska); if (q.znacka) q.znacka.visible = staraZap; popis(); r.shadowMap.needsUpdate = true; hlaska(); zAdresy(true); document.body.dataset.hotovo = '1'; kresli(); })
  .catch((e) => { console.error(e); chyba('Model se nepodařilo postavit. Místo něj vidíte obrázek.'); });

// jen pro testy (adresa s #test): bod země pod místem na obrazovce a zpět
if (location.hash === '#test') {
  const R = () => plocha.getBoundingClientRect(), naObr = (p) => { const q = new Vector3(...p).project(kam); return [(q.x + 1) / 2 * plocha.clientWidth + R().left, (1 - q.y) / 2 * plocha.clientHeight + R().top]; };
  window.TEST = { zem: (x, y) => ov.zem(x - R().left, y - R().top)?.toArray(), naObr, dum: (id, dnes) => { const b = (dnes ? P.dnes : P.stavby).find((q) => q.id === id), [x, y] = dnes ? b.p.reduce((a, q) => [a[0] + q[0] / b.p.length, a[1] + q[1] / b.p.length], [0, 0]) : b.dily[0].c; return naObr([x, model.vyska(x, -y) + 3, -y]); } };
}
