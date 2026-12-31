// Obrázky z prohlížeče: průměr mnoha vykreslení, slunce se lehce chvěje a obloha svítí pokaždé odjinud -> měkké stíny.
import { DirectionalLight, FloatType, HemisphereLight, Mesh, NearestFilter, OrthographicCamera, PCFShadowMap, PerspectiveCamera, PlaneGeometry, Scene, ShaderMaterial, Vector3, WebGLRenderer, WebGLRenderTarget } from 'three';
import { postavVes, prevys } from './model.js';
const r = new WebGLRenderer({ antialias: false, alpha: false, preserveDrawingBuffer: true }); document.body.append(r.domElement);
r.shadowMap.enabled = true; r.shadowMap.type = PCFShadowMap;
const V = window.VES, sc = new Scene(), rad = Math.PI / 180; prevys(V);
const svetlo = (barva, i) => { const l = new DirectionalLight(barva, i); l.castShadow = true; Object.assign(l.shadow.camera, { left: -500, right: 500, top: 500, bottom: -500, near: 50, far: 1700 }); l.shadow.mapSize.set(8192, 8192); l.shadow.bias = -.0004; l.shadow.normalBias = .2; sc.add(l); return l; };
const slunce = svetlo(0xfff0da, 2.75), nebe = svetlo(0xe9f0fa, 3.5); sc.add(new HemisphereLight(0x000000, 0xd8c9a6, .9));
const smer = (az, e, d = 800) => new Vector3(Math.sin(az) * Math.cos(e), Math.sin(e), -Math.cos(az) * Math.cos(e)).multiplyScalar(d);
const vdc = (i) => { let x = 0, f = .5; while (i) { x += f * (i & 1); i >>= 1; f /= 2; } return x; };
const hotovo = postavVes(V).then((m) => { sc.add(m.skupina); });
const vs = 'varying vec2 u; void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}', ok = new OrthographicCamera(), deska = new Mesh(new PlaneGeometry(2, 2)); deska.frustumCulled = false; const s2 = new Scene().add(deska);
const mix = new ShaderMaterial({ uniforms: { a: { value: null }, b: { value: null }, w: { value: 1 } }, vertexShader: vs, fragmentShader: 'uniform sampler2D a,b;uniform float w;varying vec2 u;void main(){gl_FragColor=mix(texture2D(a,u),texture2D(b,u),w);}', depthTest: false });
const ven = new ShaderMaterial({ uniforms: { a: { value: null }, pomer: { value: 1 } }, vertexShader: vs, depthTest: false, fragmentShader: `uniform sampler2D a;varying vec2 u;
float s(float c){return c<=.0031308?c*12.92:1.055*pow(c,1./2.4)-.055;}
void main(){vec4 c=texture2D(a,u);vec3 q=c.a>.001?c.rgb/c.a:vec3(0.);q=vec3(s(q.r),s(q.g),s(q.b));vec2 d=u-.5;vec3 p=vec3(245.,238.,226.)/255.*(1.-.1*dot(d,d));gl_FragColor=vec4(mix(p,q,c.a),1.);}` });
window.vyfot = async ({ c, a, e, d, fov, w, h, n = 192 }) => {
  await hotovo; r.setPixelRatio(1); r.setSize(w, h); const cil = () => new WebGLRenderTarget(w, h, { type: FloatType, minFilter: NearestFilter, magFilter: NearestFilter });
  const novy = new WebGLRenderTarget(w, h, { type: FloatType, samples: 4 }); let A = cil(), B = cil();
  const kam = new PerspectiveCamera(2 * Math.atan(Math.tan(fov * rad / 2) * h / w) / rad, w / h, 5, 6000), C = new Vector3(c[0], c[2], -c[1]);
  kam.position.copy(C).add(smer(a * rad, e * rad, d)); if (e > 89) kam.up.set(0, 0, -1); kam.lookAt(C); r.setClearColor(0, 0);
  for (let i = 0; i < n; i++) {
    const x = (i + .5) / n, y = vdc(i + 1), k = (i * .7548777) % 1, l = (i * .5698403) % 1, q = 1.6 * Math.sqrt(k);
    slunce.position.copy(smer((248 + q * Math.cos(6.283 * l) / Math.cos(41 * rad)) * rad, (41 + q * Math.sin(6.283 * l)) * rad));
    nebe.position.copy(smer(6.283 * y, Math.asin(.04 + .96 * x)));
    kam.setViewOffset(w, h, k - .5, l - .5, w, h);
    r.setRenderTarget(novy); r.clear(); r.render(sc, kam);
    deska.material = mix; mix.uniforms.a.value = A.texture; mix.uniforms.b.value = novy.texture; mix.uniforms.w.value = 1 / (i + 1); r.setRenderTarget(B); r.render(s2, ok); [A, B] = [B, A];
    if (i % 8 === 7) await new Promise((f) => setTimeout(f));
  }
  deska.material = ven; ven.uniforms.a.value = A.texture; r.setRenderTarget(null); r.render(s2, ok); const url = r.domElement.toDataURL('image/jpeg', .88);
  [novy, A, B].forEach((t) => t.dispose()); return url;
};
document.body.dataset.hotovo = '1';
