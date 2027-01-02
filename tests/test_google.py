"""Přihlášení účtem Google (tools/pristup.py, web/pristup.sablona.js): brány pro Cloudflare i Netlify pustí jen platný
token Cloudflare Access nebo heslo, při každé chybě chtějí heslo. Klíče vydává napodobený fetch, na síť test nechodí.

Spuštění: python3 -B -m unittest tests.test_google (potřebuje Node.js)
"""
import json, os, shutil, subprocess, sys, tempfile, unittest

KOREN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(KOREN, "skills", "dejiny-domu")
WEB = os.path.join(SKILL, "template", "web")
sys.path.insert(0, os.path.join(SKILL, "tools"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pristup  # noqa: E402
from test_nastroje import Projekt  # noqa: E402

AUD = "ab" * 32
LOGIN = {"odpoved": "lipa", "google": {"tym": "novakovi", "aud": AUD}}

ZKOUSKA = r"""
const AUD = 'ab'.repeat(32), TYM = 'https://novakovi.cloudflareaccess.com', T0 = Date.now();
let posun = 0, dotazu = 0, rezim = 'ok', jwks;
Date.now = () => T0 + posun;
const alg = { name: 'RSASSA-PKCS1-v1_5', modulusLength: 2048, publicExponent: new Uint8Array([1, 0, 1]), hash: 'SHA-256' };
const novy = () => crypto.subtle.generateKey(alg, true, ['sign', 'verify']);
const [a, b, cizi] = [await novy(), await novy(), await novy()];
const jwk = async (k, kid) => ({ ...(await crypto.subtle.exportKey('jwk', k.publicKey)), kid, use: 'sig' });
jwks = [await jwk(a, 'a')];
globalThis.fetch = async (u) => {
  if (String(u).endsWith('/prihlaseni.html')) return new Response('HESLO');
  if (String(u) !== TYM + '/cdn-cgi/access/certs') throw new Error('cizí adresa ' + u);
  dotazu++;
  if (rezim === 'vypadek') throw new Error('výpadek');
  if (rezim === '500') return new Response('chyba', { status: 500 });
  return Response.json({ keys: jwks });
};
const b64 = (x) => Buffer.from(x).toString('base64url');
async function token(zmena = {}, hlava = {}, klic = a) {
  const ted = Math.floor(Date.now() / 1000);
  const s = b64(JSON.stringify({ alg: 'RS256', kid: 'a', typ: 'JWT', ...hlava })) + '.' +
    b64(JSON.stringify({ aud: [AUD], iss: TYM, iat: ted, nbf: ted, exp: ted + 3600, name: 'Žofie Nováková', ...zmena }));
  return s + '.' + b64(new Uint8Array(await crypto.subtle.sign('RSASSA-PKCS1-v1_5', klic.privateKey, new TextEncoder().encode(s))));
}
const brana = (await import(process.argv[2])).default;
async function pusti(jwt, cookie) {
  const headers = { ...(jwt ? { 'Cf-Access-Jwt-Assertion': jwt } : {}), ...(cookie ? { cookie } : {}) };
  const req = new Request('https://web.example.cz/img/x.jpg', { headers });
  const res = typeof brana === 'function'
    ? await brana(req, { next: async () => new Response('WEB'), cookies: { get: (n) => (cookie || '').split(n + '=')[1] } })
    : await brana.fetch(req, { ASSETS: { fetch: async (r) => new Response(new URL(r.url).pathname === '/prihlaseni' ? 'HESLO' : 'WEB') } });
  const text = await res.text();
  if ((res.status === 200) !== (text === 'WEB')) throw new Error('nečekaná odpověď ' + res.status + text);
  return res.status === 200;
}
const v = {}, ted = Math.floor(T0 / 1000);
v.nic = await pusti();
v.heslo = await pusti(null, 'rodokmen=OTISK');
v.spatne_heslo = await pusti(null, 'rodokmen=jine');
v.nesmysl = await pusti('ano');
v.nesmysl3 = await pusti('a.b.c');
v.bez_klicu_nic_nestahl = dotazu;
rezim = 'vypadek';
v.vypadek = await pusti(await token());
v.vypadek_heslo = await pusti(await token(), 'rodokmen=OTISK');
posun += 11e3; rezim = '500';
v.chyba500 = await pusti(await token());
posun += 11e3; rezim = 'ok'; dotazu = 0;
v.soubezne = (await Promise.all([1, 2, 3, 4].map(async () => pusti(await token())))).every(Boolean);
dotazu = 0;
v.platny = await pusti(await token());
v.aud_text = await pusti(await token({ aud: AUD }));
v.z_pameti = dotazu;
v.prosly = await pusti(await token({ exp: ted - 1 }));
v.bez_exp = await pusti(await token({ exp: undefined }));
v.exp_text = await pusti(await token({ exp: '9999999999' }));
v.budouci = await pusti(await token({ nbf: ted + 600 }));
v.cizi_aud = await pusti(await token({ aud: ['cd'.repeat(32)] }));
v.bez_aud = await pusti(await token({ aud: undefined }));
v.cizi_iss = await pusti(await token({ iss: 'https://jini.cloudflareaccess.com' }));
v.cizi_podpis = await pusti(await token({}, {}, cizi));
const [h, , p] = (await token()).split('.');
v.zmeneny_obsah = await pusti(h + '.' + (await token({ name: 'Jiný' })).split('.')[1] + '.' + p);
v.alg_none = await pusti((await token({}, { alg: 'none' })).replace(/[^.]*$/, ''));
v.alg_hs = await pusti(await token({}, { alg: 'HS256' }));
v.bez_kid = await pusti(await token({}, { kid: undefined }));
posun += 11e3; dotazu = 0;
for (let i = 0; i < 5; i++) v.neznamy_kid = await pusti(await token({}, { kid: 'x' + i }, cizi));
v.dotazu_na_podvrhy = dotazu;
posun += 11e3; jwks = [await jwk(a, 'a'), await jwk(b, 'b')];
v.po_vymene = await pusti(await token({}, { kid: 'b' }, b));
v.stary_klic_jeste = await pusti(await token());
posun += 3601e3; jwks = [await jwk(b, 'b')];
v.stary_klic_zrusen = await pusti(await token());
console.log(JSON.stringify(v));
"""
CEKAM = dict(nic=False, heslo=True, spatne_heslo=False, nesmysl=False, nesmysl3=False, bez_klicu_nic_nestahl=0, vypadek=False,
             vypadek_heslo=True, chyba500=False, soubezne=True, platny=True, aud_text=True, z_pameti=0, prosly=False, bez_exp=False,
             exp_text=False, budouci=False, cizi_aud=False, bez_aud=False, cizi_iss=False, cizi_podpis=False, zmeneny_obsah=False,
             alg_none=False, alg_hs=False, bez_kid=False, neznamy_kid=False, dotazu_na_podvrhy=1, po_vymene=True,
             stary_klic_jeste=True, stary_klic_zrusen=False)


def cti(*c):
    with open(os.path.join(*c), encoding="utf-8") as f:
        return f.read()


def spust(brana):
    with tempfile.TemporaryDirectory() as d:
        for n, t in (("brana.mjs", brana.replace("{{HASH}}", "OTISK").replace("{{OTEVRENY}}", "false")), ("zkouska.mjs", ZKOUSKA)):
            with open(os.path.join(d, n), "w", encoding="utf-8") as f:
                f.write(t)
        r = subprocess.run(["node", "zkouska.mjs", "./brana.mjs"], cwd=d, capture_output=True, text=True, encoding="utf-8")
        if r.returncode:
            raise AssertionError(r.stderr)
        return json.loads(r.stdout)


class Google(unittest.TestCase):
    maxDiff = None
    BRANY = [(WEB, "netlify", "brana.sablona.js"), (SKILL, "nasazeni_cloudflare", "brana.sablona.js")]

    def test_s_googlem(self):
        for c in self.BRANY:
            with self.subTest(c[-1]):
                self.assertEqual(spust(pristup.vloz(cti(*c), LOGIN, WEB)), CEKAM)

    def test_bez_nastaveni_jen_heslo(self):
        for c in self.BRANY:
            with self.subTest(c[-1]):
                kod = pristup.vloz(cti(*c), {"odpoved": "lipa"}, WEB)
                self.assertNotIn("cloudflareaccess", kod)
                v = spust(kod)
                self.assertEqual([k for k, x in v.items() if x is True], ["heslo", "vypadek_heslo"])

    def test_nastaveni(self):
        self.assertIsNone(pristup.chyba_google(None))
        self.assertIsNone(pristup.chyba_google({"odpoved": "lipa"}))
        self.assertIsNone(pristup.chyba_google(LOGIN))
        g = LOGIN["google"]
        for zle in ({**LOGIN, "google": {**g, "tym": "novakovi.cloudflareaccess.com"}}, {**LOGIN, "google": {**g, "aud": "x"}},
                    {**LOGIN, "google": {"tym": "novakovi"}}, {**LOGIN, "google": {**g, "emaily": []}}, {**LOGIN, "google": {}},
                    {"google": g, "hosting": True}, {**LOGIN, "otevreny": True}, {**LOGIN, "google": {**g, "tym": 'a";x'}}):
            self.assertTrue(pristup.chyba_google(zle), zle)

    def test_jen_google_bez_hesla(self):
        login = pristup.priprav({"google": LOGIN["google"]})
        self.assertIsNone(pristup.chyba_google({"google": LOGIN["google"]}))
        self.assertRegex(login["odpoved"], "^[0-9a-f]{64}$")
        self.assertNotEqual(login["odpoved"], pristup.priprav({"google": LOGIN["google"]})["odpoved"])
        self.assertEqual(pristup.priprav({"odpoved": "lipa", "google": LOGIN["google"]})["odpoved"], "lipa")
        self.assertEqual(pristup.priprav({}), {})   # bez Googlu se web sám nezamkne ani neotevře
        html = cti(WEB, "prihlaseni.sablona.html")
        self.assertEqual(pristup.stranka(html, LOGIN), html)
        html = pristup.stranka(html, login)
        self.assertIn("data-jen-google", html)
        for stopa in ("<form", "<input", "<script", "{{OTAZKA}}", login["odpoved"]):
            self.assertNotIn(stopa, html)

    def test_stara_brana_nespadne_potichu(self):
        with self.assertRaises(SystemExit):
            pristup.vloz("const HASH = '{{HASH}}';", LOGIN, WEB)

    @unittest.skipIf(os.name == "nt", "nasadit.sh je pro bash")
    def test_nasadit_sh_slozi_branu(self):
        """Skládací řádky z nasadit.sh: ověření se do brány pro Workers přenese z brány pro Netlify, kterou vyrobil export."""
        sh = cti(SKILL, "nasazeni_cloudflare", "nasadit.sh")
        kus = sh[sh.index("HASH=$(grep"):sh.index("rm -rf nasazeni/public")]
        for login in (LOGIN, {"odpoved": "lipa"}):
            with tempfile.TemporaryDirectory() as d:
                os.makedirs(os.path.join(d, "web", "netlify", "edge-functions"))
                os.makedirs(os.path.join(d, "nasazeni"))
                with open(os.path.join(d, "web", "netlify", "edge-functions", "brana.js"), "w", encoding="utf-8") as f:
                    f.write(pristup.vloz(cti(WEB, "netlify", "brana.sablona.js"), login, WEB).replace("{{HASH}}", "0" * 64))
                with open(os.path.join(d, "nasazeni", "brana.sablona.js"), "w", encoding="utf-8") as f:
                    f.write(cti(SKILL, "nasazeni_cloudflare", "brana.sablona.js"))
                subprocess.run(["bash", "-euo", "pipefail", "-c", kus], cwd=d, check=True)
                self.assertEqual(cti(d, "nasazeni", "brana.js"),
                                 pristup.vloz(cti(SKILL, "nasazeni_cloudflare", "brana.sablona.js"), login, WEB).replace("{{HASH}}", "0" * 64))

    @unittest.skipIf(os.name == "nt", "nasadit.sh je pro bash")
    def test_nasadit_sh_odmitne_starou_branu(self):
        sh = cti(SKILL, "nasazeni_cloudflare", "nasadit.sh")
        kus = sh[sh.index("HASH=$(grep"):sh.index("rm -rf nasazeni/public")]
        with tempfile.TemporaryDirectory() as d:
            os.makedirs(os.path.join(d, "web", "netlify", "edge-functions"))
            os.makedirs(os.path.join(d, "nasazeni"))
            with open(os.path.join(d, "web", "netlify", "edge-functions", "brana.js"), "w", encoding="utf-8") as f:
                f.write(pristup.vloz(cti(WEB, "netlify", "brana.sablona.js"), LOGIN, WEB).replace("{{HASH}}", "0" * 64))
            with open(os.path.join(d, "nasazeni", "brana.sablona.js"), "w", encoding="utf-8") as f:
                f.write("const HASH = '{{HASH}}';\n")
            p = subprocess.run(["bash", "-euo", "pipefail", "-c", kus], cwd=d, capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(p.returncode, 1)
            self.assertIn("je stará", p.stdout)


class KontrolaGoogle(Projekt):
    def test_kontrola_hlasi_chybu_i_starou_branu(self):
        def chyby(google):
            cfg = self.data("web")
            cfg["prihlaseni"] = {"google": google}
            with open(self.path("data", "web.json"), "w", encoding="utf-8") as f:
                json.dump(cfg, f)
            p = self.nastroj("kontrola.py")
            return p.stdout + p.stderr
        self.assertIn("dvě položky", chyby({"tym": "x"}))
        os.makedirs(self.path("nasazeni"), exist_ok=True)
        with open(self.path("nasazeni", "brana.sablona.js"), "w", encoding="utf-8") as f:
            f.write("const HASH = '{{HASH}}';")
        self.assertIn("neumí přihlášení účtem Google", chyby(LOGIN["google"]))
        shutil.copyfile(os.path.join(SKILL, "nasazeni_cloudflare", "brana.sablona.js"), self.path("nasazeni", "brana.sablona.js"))
        self.assertNotIn("účtem Google", chyby(LOGIN["google"]))


if __name__ == "__main__":
    unittest.main()
