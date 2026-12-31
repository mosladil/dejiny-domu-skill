// Test v bezhlavém Chromu: node test/test.mjs <adresa index.html> <složka na snímky> [cp k prokliknutí]. Skončí chybou, když něco nesedí.
import { spawn } from 'node:child_process'; import { mkdirSync, mkdtempSync, rmSync, writeFileSync } from 'node:fs'; import { tmpdir } from 'node:os';
const [url, out] = process.argv.slice(2), port = 9393, prof = mkdtempSync(tmpdir() + '/t3d-'), cekej = (ms) => new Promise((r) => setTimeout(r, ms)); mkdirSync(out, { recursive: true });
const ch = spawn(process.env.CHROME || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', ['--headless=new', '--remote-debugging-port=' + port, '--user-data-dir=' + prof, '--no-first-run', ...(process.platform === 'darwin' ? ['--use-angle=metal'] : []), '--disable-background-networking', 'about:blank'], { stdio: 'ignore' });
let t; for (let i = 0; i < 60 && !t; i++) { await cekej(250); try { t = (await (await fetch(`http://127.0.0.1:${port}/json`)).json()).find((q) => q.type === 'page'); } catch {} }
const jeDum = (nadpis, cp) => (nadpis ?? '').split(' – ')[0] === 'Číslo ' + cp;   // za pomlčkou může být jméno domu
let chyb = 0; const over = (n, ok, info = '') => { console.log(ok ? 'ok   ' : 'CHYBA', n, info); if (!ok) chyb++; };
const ws = new WebSocket(t.webSocketDebuggerUrl); await new Promise((r) => ws.onopen = r); let id = 0; const ck = new Map();
ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id) ck.get(d.id)(d.result ?? d.error); else if (d.method === 'Runtime.exceptionThrown') over('výjimka', false, d.params.exceptionDetails.exception?.description); else if (d.method === 'Runtime.consoleAPICalled' && /error|warning/.test(d.params.type)) over('konzole', false, d.params.args.map((a) => a.value ?? a.description).join(' ')); };
const c = (method, params = {}) => new Promise((r) => { ck.set(++id, r); ws.send(JSON.stringify({ id, method, params })); }), js = async (e) => { const q = await c('Runtime.evaluate', { expression: e, returnByValue: true, awaitPromise: true }); if (q.exceptionDetails) over('js ' + e, false, q.exceptionDetails.exception?.description); return q.result?.value; };
await c('Runtime.enable'); await c('Page.enable');
const foto = async (n) => writeFileSync(`${out}/${n}.jpg`, Buffer.from((await c('Page.captureScreenshot', { format: 'jpeg', quality: 85 })).data, 'base64'));
const klik = (s) => js(`document.querySelector('${s}').click()`), m = (type, x, y, o = {}) => c('Input.dispatchMouseEvent', { type, x, y, button: 'left', buttons: 1, clickCount: 1, ...o });
const tuk = async ([x, y], mob) => { if (mob) { await c('Input.dispatchTouchEvent', { type: 'touchStart', touchPoints: [{ x, y }] }); await cekej(60); await c('Input.dispatchTouchEvent', { type: 'touchEnd', touchPoints: [] }); } else { await m('mousePressed', x, y); await m('mouseReleased', x, y, { buttons: 0 }); } await cekej(400); };
for (const [w, h, mob] of [[1280, 800, false], [390, 844, true]]) {
  const n = mob ? 'mobil' : 'pocitac'; console.log('---', n);
  await c('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: mob ? 2 : 1, mobile: mob }); await c('Emulation.setTouchEmulationEnabled', { enabled: mob });
  await c('Page.navigate', { url: 'about:blank' }); await c('Page.navigate', { url: url + '#test' }); for (let i = 0; i < 80 && !(await js('document.body?.dataset.hotovo')); i++) await cekej(250); await cekej(700);
  over('načteno', await js('document.body.dataset.hotovo') === '1'); over('bez přesahu do šířky', (await js('document.documentElement.scrollWidth-innerWidth')) <= 0); await foto(n + '_model');
  const pohl = await js('Object.keys(VES.pohledy)'), dum = pohl[2]; await klik(`[data-pohled=${dum}]`); await cekej(1600);
  const st = await js('VES.stavby.find(b=>b.cp===VES.nase&&b.druh==="obytná").id'); await tuk(await js(`TEST.dum(${st})`), mob); over('klik na hlavní dům', jeDum(await js('document.querySelector("#karta:not([hidden]) h2")?.textContent'), await js('VES.nase')), await js('document.querySelector("#karta")?.innerText')); await foto(n + '_karta');
  await klik('#karta .zavrit'); await klik('[data-volba=cisla]'); await cekej(500);   // klepnutí na číslo domu otevře kartu téhož domu
  const cisla = await js('[...document.querySelectorAll(".cislo:not(.misto)")].filter(o=>o.style.visibility==="visible").map(o=>{const q=o.getBoundingClientRect();return [o.textContent.replace("?",""),q.left+q.width/2,q.top+q.height/2]})'); let mimo = [], klepnuto = 0;
  for (const [cp, x, y] of cisla) { if (await js(`document.elementFromPoint(${x},${y})?.id`) !== 'plocha') continue; klepnuto++; await tuk([x, y], mob); const h = await js('document.querySelector("#karta:not([hidden]) h2")?.textContent'); if (!jeDum(h, cp)) mimo.push(cp + ' → ' + h); await js('document.querySelector("#karta .zavrit")?.click()'); }
  over('klik na čísla domů', klepnuto > 0 && !mimo.length, `${klepnuto} z ${cisla.length} viditelných ${mimo.join(', ')}`); await klik('[data-volba=cisla]'); await cekej(300);
  const sk = await js('Object.keys(VES.skupiny??{})[0]'), nadp = 'document.querySelector("#karta:not([hidden]) h2")?.textContent', vyb = 'document.querySelectorAll(".cislo.vybrane").length';
  if (sk) { await klik(`[data-skupina=${sk}]`); await cekej(1600); over('skupina domů', (await js(vyb)) === (await js(`VES.skupiny.${sk}.cp.length`)) && (await js('[...document.querySelectorAll(".cislo.vybrane")].every(o=>o.style.visibility==="visible")'))); await foto(n + '_skupina'); await klik(`[data-skupina=${sk}]`); over('skupina vypnutá', (await js(vyb)) === 0); }
  await js('location.hash="#cp="+VES.nase'); await cekej(1600); over('odkaz na dům', jeDum(await js(nadp), await js('VES.nase'))); over('dům není pod kartou', await js('(()=>{const a=document.querySelector(".cislo.vybrane").getBoundingClientRect(),k=document.querySelector("#karta").getBoundingClientRect();return a.bottom<k.top||a.right<k.left})()')); await foto(n + '_odkaz'); await klik('#karta .zavrit'); await js(`document.querySelector('[data-pohled=${dum}]').click()`); await cekej(1600);
  const A = [w * .35, h * .5], a = await js(`TEST.zem(${A})`);
  if (!mob) { await m('mousePressed', ...A); for (let i = 1; i <= 15; i++) { await m('mouseMoved', A[0] + i * 12, A[1] + i * 3); await cekej(16); } await m('mouseReleased', A[0] + 180, A[1] + 45); }
  else { const T = (type, p) => c('Input.dispatchTouchEvent', { type, touchPoints: p.map(([x, y], id) => ({ x, y, id })) }); await T('touchStart', [A]); for (let i = 1; i <= 15; i++) { await T('touchMove', [[A[0] + i * 8, A[1] + i * 3]]); await cekej(16); } await T('touchEnd', []); }
  await cekej(1200); const b = await js(`TEST.naObr(${JSON.stringify(a)})`), u = Math.hypot(b[0] - A[0], b[1] - A[1]); over('chycené místo při otáčení stojí', u < 3, u.toFixed(1) + ' px');
  if (await js('!!VES.misto')) {                                       // jedno tlačítko: zapne značku a přiletí, podruhé ji vypne a pohled nechá být
    const mis = 'document.querySelector(".cislo.misto").style.visibility==="visible"', kde = () => js('TEST.zem(innerWidth/2,innerHeight/2)');
    await klik('[data-volba=misto]'); await cekej(1600); const k1 = await kde(); over('značka místa zapnutá', await js(mis)); await foto(n + '_misto');
    await klik('[data-volba=misto]'); await cekej(900); const k2 = await kde(); over('značka místa vypnutá, pohled stojí', !(await js(mis)) && JSON.stringify(k1) === JSON.stringify(k2));
  }
  await klik(`[data-pohled=${pohl[0]}]`); await cekej(1600);
  for (const k of await js('Object.keys(VES.vrstvy??{})')) {
    await klik(`[data-vrstva=${k}]`); await cekej(2500); over('vrstva ' + k, (await js('document.querySelector("#podil").value')) === '100'); await foto(`${n}_${k}`); await klik(`[data-pohled=${dum}]`); await cekej(1600); await foto(`${n}_${k}_dum`);
    if (k === 'dnes') { const cil = await js('(()=>{const b=VES.stavby.find(b=>b.cp===VES.nase&&b.druh==="obytná").dily[0].c;return VES.dnes.map(q=>[q.id,Math.hypot(q.p.reduce((a,r)=>a+r[0],0)/q.p.length-b[0],q.p.reduce((a,r)=>a+r[1],0)/q.p.length-b[1])]).sort((a,b)=>a[1]-b[1])[0][0]})()'); await tuk(await js(`TEST.dum(${cil},true)`), mob); over('klik na dnešní budovu', /Dnešní/.test(await js('document.querySelector("#karta:not([hidden]) h2")?.textContent')), await js('document.querySelector("#karta")?.innerText')); await foto(`${n}_dnes_karta`); }
    await klik(`[data-pohled=${pohl[0]}]`); await cekej(1300);
  }
  if (await js('!!VES.vrstvy')) { await klik('[data-vrstva=dnes]'); await klik('[data-vrstva=mapa]'); await klik('[data-vrstva=model]'); await cekej(1500); over('rychlé přepnutí zpět', (await js('document.querySelector("#podil").value+document.querySelector("#prolnuti").hidden')) === '0true'); await foto(n + '_zpet'); }
}
ws.close(); ch.kill(); await cekej(400); rmSync(prof, { recursive: true, force: true, maxRetries: 5, retryDelay: 300 }); console.log(chyb ? `${chyb} chyb` : 'vše v pořádku'); process.exit(chyb ? 1 : 0);
