// Postaví ves z dat (ves.json): terén, domy, ploty, stromy, rybníky a volitelně dnešní budovy.
// Souřadnice v datech: x východ, y sever, z výška (metry). three.js: x východ, y výška, z jih.
import { BufferAttribute, BufferGeometry, Color, CylinderGeometry, DoubleSide, EdgesGeometry, Group, IcosahedronGeometry, InstancedMesh, FrontSide, LineBasicMaterial, LineSegments, Matrix4, Mesh, MeshBasicMaterial, MeshLambertMaterial, Quaternion, ShapeUtils, SRGBColorSpace, TextureLoader, Vector2, Vector3 } from 'three';
import { namaluj } from './namaluj.js';

const BARVY = {
  zdivo: [238, 229, 211], zdivo2: [231, 220, 199], drevo: [141, 107, 77], drevo2: [124, 95, 71], drevo3: [153, 120, 88], stit: [156, 127, 96], 
  dosky: [166, 148, 113], dosky2: [152, 136, 106], dosky3: [178, 159, 121], hreben: [128, 112, 85], okno: [74, 72, 68], ram: [246, 240, 226], dvere: [104, 78, 56], komin: [221, 208, 186],
  omitka: [236, 226, 203], omitka2: [222, 209, 184], omitka3: [229, 219, 206], tasky: [170, 88, 62], tasky2: [156, 80, 60], tasky3: [142, 84, 68], hrebenac: [128, 66, 50], cihla: [158, 98, 78],
  plot: [176, 154, 122], voda: [138, 166, 174], puda: [172, 146, 112], kmen: [112, 90, 68], kamen: [214, 206, 190], kriz: [92, 72, 54], znacka: [178, 88, 62], dnes: [226, 226, 222],
};
const LISTI = [[126, 152, 92], [140, 163, 99], [116, 143, 90], [151, 170, 106], [136, 157, 116], [149, 166, 121]];
const barva = (c) => new Color().setRGB(c[0] / 255, c[1] / 255, c[2] / 255, SRGBColorSpace);

// Náhoda se stálým semínkem: model vyjde pokaždé stejně
function nahoda(s) { return () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ (s >>> 15), 1 | s); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

// Sběrač ploch: pro každý materiál jedna síť
class Sit {
  constructor() { this.m = new Map(); this.kdo = null; }
  plocha(body, mat) {                              // vypuklý mnohoúhelník, proti směru hodin při pohledu zvenku
    if (!this.m.has(mat)) this.m.set(mat, { a: [], kdo: [] });
    const { a, kdo } = this.m.get(mat);
    for (let i = 1; i < body.length - 1; i++) { kdo.push(this.kdo); for (const p of [body[0], body[i], body[i + 1]]) a.push(p[0], p[2], -p[1]); }
  }
  site() {
    return [...this.m].map(([mat, { a, kdo }]) => {
      const g = new BufferGeometry(); g.setAttribute('position', new BufferAttribute(new Float32Array(a), 3)); g.computeVertexNormals();
      const o = new Mesh(g, new MeshLambertMaterial({ color: barva(BARVY[mat]), side: DoubleSide })); o.name = mat; o.userData.kdo = kdo; o.receiveShadow = true; return o;
    });
  }
}

function kvadr(plocha, a, b, m) {
  const q = [a[2], b[2]].flatMap((z) => [[a[0], a[1], z], [b[0], a[1], z], [b[0], b[1], z], [a[0], b[1], z]]);
  for (const f of [[0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7], [4, 5, 6, 7]]) plocha(f.map((i) => q[i]), m);
}

// Jeden díl stavby. Místní osy: x podél hřebene (kladný konec = štít k návsi), y napříč (kladná strana = dvůr).
function dum(T, b, d, prvni) {
  const { c, u, v, L, W, zc } = d, sgn = u[0] * v[1] - u[1] * v[0] > 0;
  const P = (pts, m) => { const q = pts.map((p) => [c[0] + u[0] * p[0] + v[0] * p[1], c[1] + u[1] * p[0] + v[1] * p[1], p[2]]); T.plocha(sgn ? q : q.reverse(), m); };
  const druh = prvni ? b.druh : 'hospodářská', zd = b.material !== 'dřevo', mesto = b.krytina === 'tašky', pater = mesto && druh === 'obytná' ? Math.min(Math.max(b.podlazi ?? 1, 1), 4) : 1;
  const h = pater * 2.9 + .5 > 3.3 && mesto && druh === 'obytná' ? pater * 2.9 + .5 : { obytná: 2.5, stodola: 3.1, hospodářská: 2.4, malá: 1.95 }[druh], ea = Math.max(zc + h, d.zmax + h * .72), sk = Math.tan((mesto ? (druh === 'obytná' ? 36 : 22) : W > 9 ? 43 : 47) * Math.PI / 180);
  const wm = mesto && zd ? ['omitka', 'omitka2', 'omitka3'][b.id % 3] : zd ? ['zdivo', 'zdivo2', 'zdivo'][b.id % 3] : ['drevo', 'drevo2', 'drevo3'][b.id % 3];
  const rm = (mesto ? ['tasky', 'tasky2', 'tasky3'] : ['dosky', 'dosky2', 'dosky3'])[(b.id * 7 + 3) % 3], gm = zd && !mesto ? 'stit' : wm, hm = mesto ? 'hrebenac' : 'hreben';
  const z0 = d.zmin - .8, X = L / 2, Y = W / 2, r = ea + Y * sk;
  P([[-X, -Y, z0], [X, -Y, z0], [X, -Y, ea], [-X, -Y, ea]], wm); P([[X, Y, z0], [-X, Y, z0], [-X, Y, ea], [X, Y, ea]], wm);
  P([[X, -Y, z0], [X, Y, z0], [X, Y, ea], [X, -Y, ea]], wm); P([[-X, Y, z0], [-X, -Y, z0], [-X, -Y, ea], [-X, Y, ea]], wm);
  P([[X, -Y, ea], [X, Y, ea], [X, 0, r]], gm); P([[-X, Y, ea], [-X, -Y, ea], [-X, 0, r]], gm);
  // střecha s přesahem a tloušťkou došků
  const o = W > 3.5 ? .45 : .25, t = mesto ? .14 : W > 4.5 ? .34 : .22, a = Y + o, ze = ea - o * sk, XX = X + (d.radova ? 0 : L > 5 ? .4 : .2), top = r + t * 1.25, et = ze + t * .9;
  for (const s of [1, -1]) {                       // obě poloviny střechy, druhá otočená o 180°
    const R = (pts) => P(pts.map((p) => [s * p[0], s * p[1], p[2]]), rm);
    R([[-XX, -a, et], [XX, -a, et], [XX, 0, top], [-XX, 0, top]]); R([[-XX, -a, ze], [XX, -a, ze], [XX, -a, et], [-XX, -a, et]]);
    R([[XX, -a, ze], [XX, 0, r], [XX, 0, top], [XX, -a, et]]); R([[XX, 0, r], [XX, a, ze], [XX, a, et], [XX, 0, top]]);
    R([[-XX, -a, ze], [-XX, 0, r], [XX, 0, r], [XX, -a, ze]]);
    if (W > 4) {
      const w = .38, k = top - w * sk + .1, H = (pts) => P(pts.map((p) => [s * p[0], s * p[1], p[2]]), hm);
      H([[-XX, -w, k], [XX, -w, k], [XX, 0, top + .13], [-XX, 0, top + .13]]); H([[XX, -w, k], [XX, 0, top - .05], [XX, w, k], [XX, 0, top + .13]]);
    }
  }
  const dvur = (x, z, w, hh, m, e = .03) => P([[x + w / 2, Y + e, z], [x - w / 2, Y + e, z], [x - w / 2, Y + e, z + hh], [x + w / 2, Y + e, z + hh]], m);
  const celo = (y, z, w, hh, m, e = .03) => P([[X + e, y - w / 2, z], [X + e, y + w / 2, z], [X + e, y + w / 2, z + hh], [X + e, y - w / 2, z + hh]], m);
  if (druh === 'obytná' && mesto) {                // městský dům: okna v řadách po patrech na ulici i do dvora, dveře ze dvora
    const f = ea - pater * 2.9, okna = (n, kresli) => { for (let i = 0; i < n; i++) for (let k = 0; k < pater; k++) kresli((i + .5) / n - .5, f + k * 2.9 + .95, i, k); };
    const ulice = (x, z, w, hh, m, e) => P([[x - w / 2, -Y - e, z], [x + w / 2, -Y - e, z], [x + w / 2, -Y - e, z + hh], [x - w / 2, -Y - e, z + hh]], m);
    const n = Math.max(1, Math.round(L / 3.2)), q = Math.max(1, Math.round(W / 4));
    okna(n, (x, z) => { ulice(x * L, z, 1.35, 1.5, 'ram', .03); ulice(x * L, z + .12, 1.1, 1.26, 'okno', .05); });
    okna(n, (x, z, i, k) => { if (i || k) { dvur(x * L, z, 1.35, 1.5, 'ram'); dvur(x * L, z + .12, 1.1, 1.26, 'okno', .05); } else dvur(x * L, f + .1, 1.05, 2.1, 'dvere'); });
    okna(q, (y, z) => { celo(y * W, z, 1.25, 1.5, 'ram'); celo(y * W, z + .12, 1, 1.26, 'okno', .05); });
    if (Y * sk > 2) { celo(0, ea + .5, 1, 1.1, 'ram'); celo(0, ea + .6, .8, .9, 'okno', .05); }
    kvadr(P, [L * .12 - .35, -.35, r - .8], [L * .12 + .35, .35, top + .9], 'cihla');
  } else if (druh === 'obytná') {
    const f = ea - 2.5; dvur(-L * .08, f + .05, 1.05, 1.95, 'dvere');
    for (const x of [...(L > 9 ? [L * .16, L * .33] : [L * .25]), ...(L > 13 ? [-L * .3] : [])]) { dvur(x, f + .85, 1, 1.1, 'ram'); dvur(x, f + .97, .72, .86, 'okno', .05); }
    for (const y of W > 5 ? [-W * .2, W * .2] : [0]) { celo(y, f + .85, 1, 1.1, 'ram'); celo(y, f + .97, .72, .86, 'okno', .05); }
    celo(0, ea + Y * sk * .32, .55, .6, 'okno');
    kvadr(P, [L * .02 - .38, -.38, r - .6], [L * .02 + .38, .38, top + .95], 'komin');
  } else if (druh === 'stodola') { dvur(0, ea - 3, 3.3, 2.7, 'dvere'); dvur(0, ea - 3, .12, 2.7, 'okno', .05); }
  else if (druh === 'hospodářská') { dvur(0, ea - 2.35, 1.2, 1.9, 'dvere'); if (L > 10) { dvur(L * .3, ea - 2.35, 1.2, 1.9, 'dvere'); dvur(-L * .28, ea - 1.4, .6, .5, 'okno'); } }
  else dvur(0, ea - 1.85, .9, 1.6, 'dvere');
}

function socha(T, s) {
  const cx = s.p.reduce((a, p) => a + p[0], 0) / s.p.length, cy = s.p.reduce((a, p) => a + p[1], 0) / s.p.length, z = s.z;
  const hranol = (r0, r1, z0, z1, k, m, f = Math.PI / 8) => {
    const kruh = (r, h) => Array.from({ length: k }, (_, i) => [cx + r * Math.cos(f + 2 * Math.PI * i / k), cy + r * Math.sin(f + 2 * Math.PI * i / k), z + h]), a = kruh(r0, z0), e = kruh(r1, z1);
    a.forEach((_, i) => { const j = (i + 1) % k; T.plocha([a[i], a[j], e[j], e[i]], m); }); T.plocha(e, m);
  }, q = Math.PI / 4;
  hranol(2.85, 2.85, -1, .35, 8, 'kamen'); hranol(2.2, 2.2, .35, .65, 8, 'kamen'); hranol(.85, .8, .65, 1, 4, 'kamen', q); hranol(.6, .55, 1, 2.5, 4, 'kamen', q); hranol(.78, .78, 2.5, 2.7, 4, 'kamen', q);
  hranol(.42, .26, 2.7, 4, 8, 'zdivo2'); hranol(.3, .12, 4, 4.35, 8, 'zdivo2'); hranol(.16, .17, 4.35, 4.6, 8, 'zdivo2'); hranol(.24, .18, 4.6, 4.75, 4, 'stit');
}

// Tvar stromu: kmen a koruna ze čtyř zvlněných koulí
function strom(k) {
  const poz = [], nor = [], bar = [], pridej = (g, f, c) => {
    g = g.index ? g.toNonIndexed() : g; const p = g.attributes.position, q = g.attributes.normal, w = new Vector3(), n = new Vector3();
    for (let i = 0; i < p.count; i++) { w.fromBufferAttribute(p, i); n.fromBufferAttribute(q, i); f(w, n); poz.push(w.x, w.y, w.z); nor.push(n.x, n.y, n.z); bar.push(c.r, c.g, c.b); }
  };
  pridej(new CylinderGeometry(.16, .26, 2.6, 6, 1, true), (w) => { w.y += 1; }, barva(BARVY.kmen));
  for (const [x, y, z, R] of k < 4 ? [[0, 0, 3.6, 1.9], [.9, .35, 3, 1.35], [-.8, -.5, 3.1, 1.4], [.1, -.7, 4.4, 1.25]] : [[0, 0, 3, 1.35], [.25, .15, 4.5, 1.05], [-.5, .2, 2.4, 1], [.45, -.3, 2.6, .95]])
    pridej(new IcosahedronGeometry(R, 2), (w, n) => { n.copy(w).normalize(); const s = 1 + .1 * Math.sin(5 * n.x + k * 2 + z) + .09 * Math.sin(6 * -n.z + 3 * n.y + k); w.set(w.x * s + x, w.y * s * .86 + z, w.z * s - y); }, barva(LISTI[k]));
  const g = new BufferGeometry(); for (const [n, a] of [['position', poz], ['normal', nor], ['color', bar]]) g.setAttribute(n, new BufferAttribute(new Float32Array(a), 3)); return g;
}

// Díl zapsaný jen středem, směrem hřebene (stupně od severu, kam míří přední štít) a rozměry doplnit o osy a výšky z terénu
function dopln(d, vyska) {
  if (!d.u) { const a = d.smer * Math.PI / 180, s = d.dvur === 'vlevo' ? 1 : -1; d.u = [Math.sin(a), Math.cos(a)]; d.v = [-d.u[1] * s, d.u[0] * s]; }
  if (d.zmin === undefined) { const z = [[0, 0], [1, 1], [1, -1], [-1, 1], [-1, -1]].map(([p, q]) => vyska(d.c[0] + d.u[0] * p * d.L / 2 + d.v[0] * q * d.W / 2, -(d.c[1] + d.u[1] * p * d.L / 2 + d.v[1] * q * d.W / 2))); d.zc = z[0]; d.zmin = Math.min(...z); d.zmax = Math.max(...z); }
  return d;
}
export const rohy = (d) => [[1, 1], [-1, 1], [-1, -1], [1, -1]].map(([p, q]) => [0, 1].map((i) => d.c[i] + d.u[i] * p * d.L / 2 + d.v[i] * q * d.W / 2));
export async function obrazek(url) { const t = await new TextureLoader().loadAsync(url); t.colorSpace = SRGBColorSpace; t.anisotropy = 8; return t; }

// Zvýraznění kopců (V.prevyseni, třeba 2.5): zvedne terén a všechno, co na něm stojí. Výšky domů a stromů nemění. Volat jednou před stavbou.
export function prevys(V) {
  const f = V.prevyseni ?? 1; if (f === 1) return;
  V.teren.cm = V.teren.cm.map((v) => v * f);
  for (const b of V.stavby) for (const d of b.dily) for (const k of ['zmin', 'zmax', 'zc']) if (d[k] !== undefined) d[k] *= f;
  for (const s of V.stromy ?? []) s[2] *= f;
  for (const p of [...(V.ploty ?? []).flat(), ...(V.krizky ?? []), ...(V.misto ? [V.misto.p] : []), ...[V.pohledy, V.fotky].flatMap((q) => Object.values(q ?? {}).map((p) => p.c))]) p[2] *= f;
  for (const r of V.rybniky ?? []) r.h *= f;
  if (V.socha) V.socha.z *= f;
}

export async function postavVes(V) {
  const G = new Group(), { n, krok: K, sirka: D } = V.teren, H = V.teren.cm.map((v) => v / 100);
  // výška terénu na stejných trojúhelnících, jaké se kreslí; mimo model -20
  const vyska = (x, z) => {
    const a = (x + D / 2) / K, b = (z + D / 2) / K; if (a < 0 || b < 0 || a > n - 1 || b > n - 1) return -20;
    const i = Math.min(Math.floor(a), n - 2), j = Math.min(Math.floor(b), n - 2), f = a - i, g = b - j, q = j * n + i;
    return f + g <= 1 ? H[q] + f * (H[q + 1] - H[q]) + g * (H[q + n] - H[q]) : H[q + n + 1] + (1 - f) * (H[q + n] - H[q + n + 1]) + (1 - g) * (H[q + 1] - H[q + n + 1]);
  };
  for (const b of V.stavby) b.dily.forEach((d) => dopln(d, vyska));
  // ---------- terén; na něj jde prolnout druhý obrázek (stará mapa, letecký snímek)
  const p = new Float32Array(n * n * 3), uv = new Float32Array(n * n * 2), ix = [];
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const q = j * n + i; p.set([-D / 2 + i * K, H[q], -D / 2 + j * K], q * 3); uv.set([i / (n - 1), 1 - j / (n - 1)], q * 2); if (i < n - 1 && j < n - 1) ix.push(q, q + n, q + 1, q + 1, q + n, q + n + 1); }
  const tg = new BufferGeometry(); tg.setAttribute('position', new BufferAttribute(p, 3)); tg.setAttribute('uv', new BufferAttribute(uv, 2)); tg.setIndex(ix); tg.computeVertexNormals();
  const tx = V.zeme ? await obrazek(V.zeme) : namaluj(V, 'krajina'), druhy = { value: tx }, podil = { value: 0 };
  const zmat = new MeshLambertMaterial({ map: tx });
  zmat.onBeforeCompile = (s) => { Object.assign(s.uniforms, { druhy, podil }); s.fragmentShader = 'uniform sampler2D druhy; uniform float podil;\n' + s.fragmentShader.replace('#include <map_fragment>', '#include <map_fragment>\ndiffuseColor.rgb = mix(diffuseColor.rgb, texture2D(druhy, vMapUv).rgb, podil);'); };
  const zem = new Mesh(tg, zmat); zem.receiveShadow = true; G.add(zem);
  const S = new Sit(), dno = H.reduce((a, b) => Math.min(a, b)) - 9, bod = (i, j) => [-D / 2 + i * K, D / 2 - j * K, H[j * n + i]];
  const bok = (a, b) => S.plocha([b, a, [a[0], a[1], dno], [b[0], b[1], dno]], 'puda');
  for (let i = 0; i < n - 1; i++) { bok(bod(i, 0), bod(i + 1, 0)); bok(bod(n - 1, i), bod(n - 1, i + 1)); bok(bod(i + 1, n - 1), bod(i, n - 1)); bok(bod(0, i + 1), bod(0, i)); }
  G.add(...S.site());
  const krajina = [], domy = [];                                       // co se při prolnutí ztrácí
  const R = new Sit(), kladne = (q) => ((q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[2][0] - q[0][0]) * (q[1][1] - q[0][1]) > 0 ? q : q.reverse());
  for (const r of V.rybniky ?? []) for (const t of ShapeUtils.triangulateShape(r.p.map((q) => new Vector2(...q)), [])) R.plocha(kladne(t.map((i) => [...r.p[i], r.h])), 'voda');
  krajina.push(...R.site());
  // ---------- stavby a drobné památky (s obrysy hran)
  const T = new Sit(), U = new Sit(); for (const b of V.stavby) { T.kdo = b.id; b.dily.forEach((d, i) => dum(T, b, d, i === 0)); }
  if (V.socha) socha(U, V.socha);
  for (const [x, y, z] of V.krizky ?? []) { const f = (q, m) => U.plocha(q.map((r) => [r[0] + x, r[1] + y, r[2] + z]), m); kvadr(f, [-.45, -.45, -.5], [.45, .45, .7], 'kamen'); kvadr(f, [-.1, -.1, .7], [.1, .1, 3.6], 'kriz'); kvadr(f, [-.75, -.09, 2.6], [.75, .09, 2.8], 'kriz'); }
  const hrana = new LineBasicMaterial({ color: 0x584634, transparent: true, opacity: .5 }), hranaU = hrana.clone();
  const obrys = (o, m) => { o.castShadow = true; if (!/okno|ram/.test(o.name)) o.add(new LineSegments(new EdgesGeometry(o.geometry, 25), m)); return o; };
  for (const o of T.site()) domy.push(obrys(o, hrana)); for (const o of U.site()) krajina.push(obrys(o, hranaU));
  const F = new Sit(); for (const q of V.ploty ?? []) for (let i = 0; i < q.length - 1; i++) { const [a, b] = [q[i], q[i + 1]]; F.plocha([[a[0], a[1], a[2] + .12], [b[0], b[1], b[2] + .12], [b[0], b[1], b[2] + .9], [a[0], a[1], a[2] + .9]], 'plot'); }
  for (const o of F.site()) { o.castShadow = true; krajina.push(o); }
  // ---------- stromy
  const nah = nahoda(V.rok), osa = new Vector3(0, 1, 0), M = new Matrix4(), Q = new Quaternion(), svet = new Color();
  for (let k = 0; k < LISTI.length; k++) {
    const st = (V.stromy ?? []).filter((s) => s[4] === k); if (!st.length) continue;
    const o = new InstancedMesh(strom(k), new MeshLambertMaterial({ vertexColors: true }), st.length);
    st.forEach(([x, y, z, s], i) => { o.setMatrixAt(i, M.compose(new Vector3(x, z - .1, -y), Q.setFromAxisAngle(osa, nah() * 6.283), new Vector3(s, s * (.92 + .2 * nah()), s))); o.setColorAt(i, svet.setScalar(.93 + .14 * nah())); });
    o.castShadow = o.receiveShadow = true; o.frustumCulled = false; krajina.push(o);
  }
  G.add(...krajina, ...domy);
  // ---------- dnešní budovy: kvádry nad obrysem z katastru, výška je odhad podle podlaží
  const dnesni = [], N = new Sit(), strecha = new Sit();
  for (const b of V.dnes ?? []) {
    N.kdo = strecha.kdo = b.id; const obr = [b.p, ...(b.diry ?? [])].map((q) => q.map((r) => new Vector2(...r))), z = b.p.map(([x, y]) => vyska(Math.max(-D / 2, Math.min(D / 2, x)), Math.max(-D / 2, Math.min(D / 2, -y))));
    const a = Math.min(...z) - .5, h = (z.reduce((s, v) => s + v, 0) / z.length) + 1.6 + 2.7 * Math.min(Math.max(b.podlazi ?? 1, 1), 2);
    obr.forEach((q, i) => { if (ShapeUtils.isClockWise(q) === (i === 0)) q.reverse(); q.forEach((r, j) => { const s = q[(j + 1) % q.length]; N.plocha([[r.x, r.y, a], [s.x, s.y, a], [s.x, s.y, h], [r.x, r.y, h]], 'dnes'); }); });
    const vse = obr.flat(); for (const t of ShapeUtils.triangulateShape(obr[0], obr.slice(1))) strecha.plocha(kladne(t.map((i) => [vse[i].x, vse[i].y, h])), 'dnes');
  }
  const hranaD = new LineBasicMaterial({ color: 0x2f4654, transparent: true, opacity: .55 });
  for (const o of N.site()) dnesni.push(obrys(o, hranaD));
  for (const o of strecha.site()) {                                     // na střeše je kousek leteckého snímku, je-li
    const q = o.geometry.attributes.position, w = new Float32Array(q.count * 2); for (let i = 0; i < q.count; i++) w.set([(q.getX(i) + D / 2) / D, .5 - q.getZ(i) / D], i * 2);
    o.geometry.setAttribute('uv', new BufferAttribute(w, 2)); o.castShadow = true; o.userData.strecha = true; dnesni.push(o);
  }
  dnesni.forEach((o) => { o.visible = false; G.add(o); });
  // ---------- zvýraznění vybraných domů a vypínatelná značka místa
  const vyber = new Mesh(new BufferGeometry(), new MeshBasicMaterial({ color: 0xc8571c, transparent: true, opacity: .42, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, side: DoubleSide })); vyber.visible = false; vyber.renderOrder = 5; G.add(vyber);
  let znacka = null;
  if (V.misto) {
    const Z = new Sit(), [x, y, z] = V.misto.p, b = (i, r) => [x + r * Math.cos(Math.PI * i / 20), y + r * Math.sin(Math.PI * i / 20), z + .35];
    for (let i = 0; i < 40; i++) Z.plocha([b(i, 5), b(i, 5.7), b(i + 1, 5.7), b(i + 1, 5)], 'znacka');
    [znacka] = Z.site(); znacka.visible = false; G.add(znacka);
  }
  const pruhledne = (o, a) => { const m = o.material, t = a < .99; if (m.transparent !== t) { m.transparent = t; m.needsUpdate = true; } m.opacity = a; m.depthWrite = !t; m.side = t ? FrontSide : DoubleSide; o.visible = a > .02; };
  let stin = '';
  return {
    skupina: G, znacka, vyska, domy, dnesni,
    vrstva(t) { druhy.value = t ?? tx; dnesni.forEach((o) => { if (o.userData.strecha) { o.material.map = t; o.material.color.set(t ? 0xffffff : 0xc9cdcf); o.material.needsUpdate = true; } }); },
    // k = podíl vrstvy (0 = jen model), dnes = ukázat dnešní budovy. Vrací, jestli je třeba přepočítat stíny.
    prolni(k, dnes) {
      podil.value = k; krajina.forEach((o) => { pruhledne(o, 1 - k); if (o.name !== 'voda') o.castShadow = k < .5; }); hranaU.opacity = .5 * (1 - k);
      domy.forEach((o) => { pruhledne(o, 1 - k * (dnes ? .86 : .78)); o.castShadow = k < .5; }); hrana.opacity = .5 + .4 * k; hrana.color.set(dnes && k > .5 ? 0xb3410f : 0x584634); hrana.depthTest = !(dnes && k > .5);
      dnesni.forEach((o) => { pruhledne(o, dnes ? k * .9 : 0); o.castShadow = dnes && k >= .5; }); hranaD.opacity = .55 * k;
      const s = `${k < .5}${dnes && k >= .5}`, zmena = s !== stin; stin = s; return zmena;
    },
    zvyrazni(site, ids) {
      const a = []; for (const o of site) o.userData.kdo.forEach((id, i) => { if (ids.has(id)) for (let j = 0; j < 9; j++) a.push(o.geometry.attributes.position.array[i * 9 + j]); });
      vyber.geometry.dispose(); vyber.geometry = new BufferGeometry(); vyber.geometry.setAttribute('position', new BufferAttribute(new Float32Array(a), 3)); vyber.visible = a.length > 0;
    },
  };
}
