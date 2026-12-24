// Ovládání pohledu: místo, které uživatel chytí nebo na které přibližuje, zůstává na obrazovce stát.
// Tažení = otáčení kolem místa pod myší či prstem, pravé tlačítko (nebo Shift) = posun, kolečko = přiblížení k myši,
// dva prsty = přiblížení, posun i natočení. Šipky otáčejí, + a - přibližují.
import { Euler, MathUtils, Quaternion, Vector3 } from 'three';
const RAD = Math.PI / 180;
export function ovladani(kam, el, { zmena, zacatek, tuk = () => {}, klid, mez = 330, blizko = 30, daleko = 1800, sklonMin = 10, sklonMax = 88 }) {
  let vyska = () => 0, az = 0, sk = 0;                                 // az = natočení, sk = sklon pohledu dolů (radiány)
  const q0 = new Quaternion(), q1 = new Quaternion(), e = new Euler(0, 0, 0, 'YXZ'), w = new Vector3();
  const natoc = () => { kam.quaternion.setFromEuler(e.set(-sk, az, 0)); kam.updateMatrixWorld(); };
  const paprsek = (x, y) => new Vector3(x / el.clientWidth * 2 - 1, 1 - y / el.clientHeight * 2, .5).unproject(kam).sub(kam.position).normalize();
  function rovina(d, h) { if (d.y > -.02) return null; const t = (h - kam.position.y) / d.y; return t > 0 && t < 5000 ? kam.position.clone().addScaledVector(d, t) : null; }
  function zem(x, y) {                                                  // bod terénu pod místem na obrazovce
    const d = paprsek(x, y), p = kam.position; let a = 0, b = 0;
    for (let i = 0; i < 400 && b < 4000; i++) { w.copy(p).addScaledVector(d, b); const v = w.y - vyska(w.x, w.z); if (v < 0) break; a = b; b += Math.max(.5, v * .4); }
    if (b >= 4000) return rovina(d, 0);
    for (let i = 0; i < 12; i++) { const m = (a + b) / 2; w.copy(p).addScaledVector(d, m); if (w.y > vyska(w.x, w.z)) a = m; else b = m; }
    return p.clone().addScaledVector(d, b);
  }
  const stred = () => zem(el.clientWidth / 2, el.clientHeight / 2) ?? kam.position.clone().addScaledVector(paprsek(el.clientWidth / 2, el.clientHeight / 2), 300);
  function chyt(x, y) { const s = stred(), b = zem(x, y); return b && b.distanceTo(kam.position) < 2.5 * s.distanceTo(kam.position) ? b : s; }   // daleko u obzoru raději střed
  const nadZem = () => { kam.position.y = Math.max(kam.position.y, vyska(kam.position.x, kam.position.z) + 3); };
  function otoc(c, da, ds) {
    q0.setFromEuler(e.set(-sk, az, 0)).invert(); az += da; sk = MathUtils.clamp(sk + ds, sklonMin * RAD, sklonMax * RAD); q1.setFromEuler(e.set(-sk, az, 0));
    kam.position.sub(c).applyQuaternion(q0).applyQuaternion(q1).add(c); nadZem(); natoc();
  }
  function priblizit(c, f) { const d = kam.position.distanceTo(c); kam.position.sub(c).multiplyScalar(MathUtils.clamp(d * f, Math.min(blizko, d), Math.max(daleko, d)) / d).add(c); nadZem(); natoc(); }
  function posun(c, x, y) {                                            // chycené místo přenést pod bod x, y
    const b = rovina(paprsek(x, y), c.y); if (!b) return; w.subVectors(c, b); w.clampLength(0, kam.position.distanceTo(c)); kam.position.add(w); natoc();
  }
  function vMezich() { const s = stred(); kam.position.x += MathUtils.clamp(s.x, -mez, mez) - s.x; kam.position.z += MathUtils.clamp(s.z, -mez, mez) - s.z; nadZem(); natoc(); }

  // ---------- myš a prsty
  const P = new Map(); let c = null, rezim = null, klep = null, dva = null, setrv = null, kolo = null;
  const misto = (ev) => { const r = el.getBoundingClientRect(); return [ev.clientX - r.left, ev.clientY - r.top]; };
  const stop = () => { setrv = kolo = null; };
  const mira = () => { const [a, b] = [...P.values()]; return { x: (a[0] + b[0]) / 2, y: (a[1] + b[1]) / 2, d: Math.max(20, Math.hypot(a[0] - b[0], a[1] - b[1])), u: Math.atan2(b[1] - a[1], b[0] - a[0]) }; };
  function zacni(ev) {
    if (P.size === 1) { const [x, y] = [...P.values()][0]; c = chyt(x, y); rezim = ev && (ev.button > 0 || ev.shiftKey || ev.ctrlKey || ev.metaKey) ? 'posun' : 'otoc'; }
    else if (P.size === 2) { dva = mira(); c = chyt(dva.x, dva.y); rezim = 'dva'; } else rezim = null;
  }
  el.addEventListener('contextmenu', (ev) => ev.preventDefault());
  el.addEventListener('pointerdown', (ev) => { if (P.size > 1) return; stop(); zacatek(); el.setPointerCapture(ev.pointerId); P.set(ev.pointerId, misto(ev)); klep = P.size === 1 && ev.button === 0 ? { m: misto(ev), t: performance.now() } : null; zacni(ev); });
  el.addEventListener('pointermove', (ev) => {
    if (!P.has(ev.pointerId) || !c) return;
    const [x0, y0] = P.get(ev.pointerId), [x, y] = misto(ev); if (klep) { if (Math.hypot(x - klep.m[0], y - klep.m[1]) < 6) return; klep = null; } P.set(ev.pointerId, [x, y]); const k = 2 * Math.PI / el.clientHeight * .8;
    if (rezim === 'otoc') { const da = -(x - x0) * k, ds = (y - y0) * k; otoc(c, da, ds); setrv = { c, da, ds, t: performance.now() }; }
    else if (rezim === 'posun') { posun(c, x, y); vMezich(); }
    else if (rezim === 'dva') { const m = mira(); let u = m.u - dva.u; u = Math.atan2(Math.sin(u), Math.cos(u)); otoc(c, u, 0); priblizit(c, dva.d / m.d); posun(c, m.x, m.y); vMezich(); dva = m; }
    zmena();
  });
  const pust = (ev) => {
    if (!P.delete(ev.pointerId)) return;
    if (klep && ev.type === 'pointerup' && performance.now() - klep.t < 600) tuk(...klep.m); klep = null;
    if (P.size) { setrv = null; zacni(); return; }
    if (rezim !== 'otoc' || klid || !setrv || performance.now() - setrv.t > 60) setrv = null; rezim = null; zmena();
  };
  el.addEventListener('pointerup', pust); el.addEventListener('pointercancel', pust);
  el.addEventListener('wheel', (ev) => {
    ev.preventDefault(); zacatek(); setrv = null; const [x, y] = misto(ev);
    const d = MathUtils.clamp(ev.deltaY * (ev.deltaMode === 1 ? 16 : ev.deltaMode === 2 ? 400 : 1) * (ev.ctrlKey ? 6 : 1), -300, 300) * .0011;
    if (!kolo || Math.hypot(kolo.x - x, kolo.y - y) > 3) kolo = { x, y, c: chyt(x, y), zb: kolo?.zb ?? 0 };
    kolo.zb = MathUtils.clamp(kolo.zb + d, -2, 2); zmena();
  }, { passive: false });
  el.addEventListener('keydown', (ev) => {
    const s = { ArrowLeft: [.12, 0], ArrowRight: [-.12, 0], ArrowUp: [0, .08], ArrowDown: [0, -.08] }[ev.key], z = { '+': .85, '=': .85, '-': 1.18 }[ev.key];
    if ((!s && !z) || ev.ctrlKey || ev.metaKey || ev.altKey) return; ev.preventDefault(); stop(); zacatek(); if (s) otoc(stred(), ...s); else priblizit(stred(), z); zmena();
  });
  return {
    stred, stop, zem,
    teren(f) { vyska = f; },
    nastav(p, cil) { kam.position.copy(p); w.subVectors(cil, p).normalize(); sk = MathUtils.clamp(Math.asin(-w.y), sklonMin * RAD, sklonMax * RAD); az = Math.atan2(-w.x, -w.z); natoc(); },
    krok() {                                                           // dojezd po puštění; vrací, jestli se pohled ještě hýbe
      if (setrv && !P.size) { otoc(setrv.c, setrv.da *= .9, setrv.ds *= .9); if (Math.abs(setrv.da) + Math.abs(setrv.ds) < .0004) setrv = null; }
      if (kolo) { const q = klid || Math.abs(kolo.zb) < .004 ? kolo.zb : kolo.zb * .2; priblizit(kolo.c, Math.exp(q)); vMezich(); kolo.zb -= q; if (!kolo.zb) kolo = null; }
      return !!kolo || !!(setrv && !P.size);
    },
  };
}
