// Namaluje zem z ploch v datech, když ves nemá vlastní obrázek země: 'krajina' = malovaná, 'mapa' = jako katastrální mapa.
import { CanvasTexture, SRGBColorSpace } from 'three';
import { rohy } from './model.js';
const POLE = ['#decda2', '#d6c496', '#cfc192', '#c7b58a', '#cdc992', '#e4d6ae', '#bec186'];
const KRAJINA = { louka: '#aebd83', pastvina: '#bec792', zahrada: '#96ad71', ves: '#e0d3b8', cesta: '#cdb896', voda: '#8cacb6' };
const MAPA = { pole: '#f3e3c3', louka: '#cfe3bd', pastvina: '#dcead0', zahrada: '#a9cf9f', ves: '#f7f0e2', cesta: '#d9b48a', voda: '#a9cfe0' };
export function namaluj(V, styl, px = 2048) {
  const D = V.teren.sirka, k = px / D, c = document.createElement('canvas'), g = c.getContext('2d'), B = (p) => [(p[0] + D / 2) * k, (D / 2 - p[1]) * k], mapa = styl === 'mapa';
  c.width = c.height = px; g.lineJoin = g.lineCap = 'round';
  const cesta = (p, zavrit) => { g.beginPath(); p.forEach((q, i) => (i ? g.lineTo(...B(q)) : g.moveTo(...B(q)))); if (zavrit) g.closePath(); };
  g.fillStyle = mapa ? MAPA.louka : KRAJINA.louka; g.fillRect(0, 0, px, px);
  (V.plochy ?? []).forEach((q, i) => {
    cesta(q.p, true); g.fillStyle = mapa ? MAPA[q.druh] : q.druh === 'pole' ? POLE[i * 3 % POLE.length] : KRAJINA[q.druh]; g.fill();
    if (q.druh === 'pole' || (mapa && q.druh === 'zahrada')) {          // brázdy podél nejdelší strany; v mapě šrafování zahrad
      let a = [1, 0], d = 0; q.p.forEach((r, j) => { const s = q.p[(j + 1) % q.p.length], l = Math.hypot(s[0] - r[0], s[1] - r[1]); if (l > d) { d = l; a = [(s[0] - r[0]) / l, (r[1] - s[1]) / l]; } });
      if (mapa && q.druh === 'pole') a = null;
      if (a) { const [x, y] = B(q.p[0]); g.save(); g.clip(); g.strokeStyle = mapa ? '#5f8f5a66' : '#7a62301c'; g.lineWidth = mapa ? 1.5 : k * .9; const e = k * (mapa ? 3 : 2.2); for (let t = -px; t < px; t += e) { g.beginPath(); g.moveTo(x - a[1] * t - a[0] * px * 2, y + a[0] * t - a[1] * px * 2); g.lineTo(x - a[1] * t + a[0] * px * 2, y + a[0] * t + a[1] * px * 2); g.stroke(); } g.restore(); }
    }
    cesta(q.p, true); g.strokeStyle = mapa ? '#4a4036' : '#70704855'; g.lineWidth = mapa ? 2 : 3; g.stroke();
  });
  for (const q of V.cesty ?? []) { cesta(q.p); g.strokeStyle = mapa ? '#4a4036' : '#a4937055'; g.lineWidth = q.sirka * k + 4; g.stroke(); g.strokeStyle = (mapa ? MAPA : KRAJINA).cesta; g.lineWidth = q.sirka * k; g.stroke(); }
  for (const q of V.potoky ?? []) { cesta(q); g.strokeStyle = mapa ? '#6fa9c4' : '#8aacb8'; g.lineWidth = 1.6 * k; g.stroke(); }
  for (const q of V.rybniky ?? []) { cesta(q.p, true); g.fillStyle = (mapa ? MAPA : KRAJINA).voda; g.fill(); g.strokeStyle = mapa ? '#3d6f8a' : '#96926e'; g.lineWidth = mapa ? 2 : k; g.stroke(); }
  if (mapa) {
    for (const b of V.stavby) for (const d of b.dily) { cesta(rohy(d), true); g.fillStyle = b.material === 'zdivo' ? '#ef9aa6' : '#f6dc3c'; g.fill(); g.strokeStyle = '#4a4036'; g.lineWidth = 2; g.stroke(); }
  }
  const t = new CanvasTexture(c); t.colorSpace = SRGBColorSpace; t.anisotropy = 8; return t;
}
