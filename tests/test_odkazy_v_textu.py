"""Odkazy [text](adresa) v krátkých textech z dat – #62 bod 2. Bez internetu.

Pravidlo adresy je platnost.chyba_odkazu (bod 1). Šablona ho má v odkazyVTextu (web/src/lib/data.js), kontrola.py
v platnost.chyby_odkazu_v_textu; test hlídá, že obě strany pustí totéž (JS část jen s programem node)."""
import json, os, shutil, subprocess, sys, tempfile, unittest

TESTS = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(os.path.dirname(TESTS), "skills", "dejiny-domu")
sys.path.insert(0, os.path.join(SKILL, "tools"))
sys.path.insert(0, TESTS)
from platnost import ODKAZ_V_TEXTU, chyba_odkazu, chyby_odkazu_v_textu  # noqa: E402
from test_nastroje import DOMY, Projekt  # noqa: E402

DOBRE = ("[kaple](/zajimavosti/#kaple-na-návsi)", "[čp. 12](/dum/12/)", "[zápis](/zdroj/lhota_1890/)", "[výš](#kaple)",
         "[Vlastivěda, s. 389](https://example.org/vlastiveda)", "[web](HTTP://example.org/)", "[a](/a\\b)")
SPATNE = ("[x](javascript:alert(1))", "[x](JaVaScRiPt:alert(1))", "[x](data:text/html,x)", "[x](//cizi.example/x)",
          "[x](/\\cizi.example/x)", "[x](\\/cizi.example/x)", "[x](\\\\cizi.example/x)", "[x](mailto:a@b.cz)",
          "[x](cizi.example/x)", "[x](<javascript:alert(1)>)")
PREPIS = ("[…](?)", "Hauß[...](?)", "[Fieber](?)", "[n?](?)", "[1850](1850)")   # nečitelné, nejisté čtení
DOSLOVA = PREPIS + ("[x](/a b)", "[x](/a\t/b)", "[x]( /dum/12/)", "[x](/a \"titulek\")", "bez odkazu", "[]( /x)", "[x]")


class PravidloVPythonu(unittest.TestCase):

    def test_dobre_adresy_bez_chyby(self):
        for t in DOBRE:
            self.assertEqual(chyby_odkazu_v_textu(f"Viz {t}."), [], t)

    def test_spatne_adresy_hlasi(self):
        for t in SPATNE:
            c = chyby_odkazu_v_textu(f"Viz {t}.")
            self.assertEqual(len(c), 1, t)
            self.assertTrue(c[0].startswith("[x](…): odkaz "), c)

    def test_text_bez_adresy_neni_odkaz(self):
        for t in DOSLOVA + ("", None):
            self.assertEqual(chyby_odkazu_v_textu(t), [], repr(t))

    def test_prepisova_znacka_neni_chybny_odkaz(self):
        for t in PREPIS:
            self.assertEqual(chyby_odkazu_v_textu(f"Křest {t}, kmotr Jan."), [], t)

    def test_cizi_server_rekne_proc(self):
        self.assertIn("cizí server", chyby_odkazu_v_textu("[x](/\\cizi.example/x)")[0])


@unittest.skipUnless(shutil.which("node"), "bez programu node")
class SablonaOdkazyVTextu(unittest.TestCase):
    """odkazyVTextu z šablony v node: kopie data.js s malým site.json místo exportu."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="dejiny_odkazy_")
        with open(os.path.join(SKILL, "template", "web", "src", "lib", "data.js"), encoding="utf-8") as f:
            src = f.read()
        radek = "import site from '../data/site.json';"
        assert radek in src
        site = {"config": {}, "village": {}, "houses": {}, "records": [], "stats": {}, "issues": [], "docs": [],
                "maps": [], "places": []}
        with open(os.path.join(cls.tmp, "data.mjs"), "w", encoding="utf-8") as f:
            f.write(src.replace(radek, f"const site = {json.dumps(site)};"))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def kusy(self, texty):
        kod = ("import { odkazyVTextu, textBezOdkazu } from './data.mjs';\n"
               "let d = ''; process.stdin.on('data', (c) => d += c).on('end', () => process.stdout.write(JSON.stringify("
               "JSON.parse(d).map((t) => [odkazyVTextu(t), textBezOdkazu(t)]))));")
        with open(os.path.join(self.tmp, "beh.mjs"), "w", encoding="utf-8") as f:
            f.write(kod)
        p = subprocess.run(["node", os.path.join(self.tmp, "beh.mjs")], input=json.dumps(texty), capture_output=True,
                           text=True, encoding="utf-8", timeout=60)
        self.assertEqual(p.returncode, 0, p.stderr)
        return json.loads(p.stdout)

    def test_stoleti_bez_roku_se_radi_do_sve_doby(self):
        data = {"16. století": 15010000, "konec 13. stol.": 12900000, "2. polovina 19. století": 18510000,
                "první polovina 18. stol.": 17010000, "polovina 16. stol.": 15500000, "13.–14. století": 12010000,
                "1797": 17970000, "12. 5. 1811": 18110512, "3/1867": 18670300, "neznámo": 99990000}
        kod = ("import { dateKey } from './data.mjs';\n"
               f"process.stdout.write(JSON.stringify({json.dumps(list(data))}.map(dateKey)));")
        with open(os.path.join(self.tmp, "razeni.mjs"), "w", encoding="utf-8") as f:
            f.write(kod)
        p = subprocess.run(["node", os.path.join(self.tmp, "razeni.mjs")], capture_output=True, text=True,
                           encoding="utf-8", timeout=60)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(json.loads(p.stdout), list(data.values()))

    def test_odkaz_na_stranku_webu_a_ven(self):
        (kusy, prosty), = self.kusy(["1899 vyhořela [kaple](/zajimavosti/#kaple), viz [Wiki](https://example.org/k)."])
        self.assertEqual(kusy, [{"text": "1899 vyhořela "}, {"text": "kaple", "href": "/zajimavosti/#kaple", "ven": False},
                                {"text": ", viz "}, {"text": "Wiki", "href": "https://example.org/k", "ven": True},
                                {"text": "."}])
        self.assertEqual(prosty, "1899 vyhořela kaple, viz Wiki.")

    def test_spatna_adresa_zustane_doslova(self):
        for (kusy, prosty), t in zip(self.kusy([f"a {t} b" for t in SPATNE + DOSLOVA]), SPATNE + DOSLOVA):
            self.assertEqual(kusy, [{"text": f"a {t} b"}], t)
            self.assertEqual(prosty, f"a {t} b")

    def test_zpetne_lomitko_jako_lomitko(self):
        (kusy, _), = self.kusy(["[a](/a\\b)"])
        self.assertEqual(kusy, [{"text": "a", "href": "/a/b", "ven": False}])

    def test_sablona_a_kontrola_pusti_totez(self):
        texty = [f"x {t} y" for t in DOBRE + SPATNE + DOSLOVA] + ["[a](/x)[b](javascript:1)[c](#k)", "<b>[a](/x)</b>"]
        for t, (kusy, _) in zip(texty, self.kusy(texty)):
            sablona = [k["href"] for k in kusy if "href" in k]
            kontrola = [m.group(2).replace("\\", "/") for m in ODKAZ_V_TEXTU.finditer(t) if not chyba_odkazu(m.group(2))]
            self.assertEqual(sablona, kontrola, t)


class KontrolaKratkychTextu(Projekt):

    def test_spatny_odkaz_hlasi_dobry_ne(self):
        self.napln()
        domy = DOMY.replace('popis="Chalupa u návsi."', 'popis="Chalupa u [návsi](/obec/) a [kaple](javascript:alert(1))."') \
            .replace('zdroj="vlastivěda, s. 12"', 'zdroj="[vlastivěda](//cizi.example/v)"') \
            .replace('text="Sčítání lidu: 7 osob."', 'text="Sčítání lidu: 7 osob, [zápis](/zdroj/lhota_scitani_cp12_1890/)."')
        with open(self.path("data", "domy.py"), "w", encoding="utf-8") as f:
            f.write(domy)
        with open(self.path("data", "dokumenty.json"), "w", encoding="utf-8") as f:
            json.dump([{"img": "lhota_foto", "popis": "Chalupa, [zdroj](data:x)", "domy": ["12"]},
                       {"img": "lhota_skryta", "popis": "[x](javascript:1)", "skryt": True}], f, ensure_ascii=False)
        zaz = self.data("zaznamy")
        zaz[0]["shrnuti"] = "Domácnost Hauß[...](?), viz [čp. 12](/\\cizi.example/)."
        with open(self.path("data", "zaznamy.json"), "w", encoding="utf-8") as f:
            json.dump(zaz, f, ensure_ascii=False)
        web = self.data("web")
        web["uvod"] = {"foto_popis": "[x](vbscript:1)"}
        web["zajimavosti_na_uvodu"] = [{"nadpis": "Kaple", "text": "[kaple](/zajimavosti/#kaple)"},
                                      {"nadpis": "Mlýn", "text": "[mlýn](javascript:1)"}, "jen text"]
        with open(self.path("data", "web.json"), "w", encoding="utf-8") as f:
            json.dump(web, f, ensure_ascii=False)
        p = self.nastroj("kontrola.py")
        chyby = [r for r in p.stdout.splitlines() if r.startswith("CHYBA:") and "web ho ukáže jako text" in r]
        self.assertEqual(p.returncode, 1, p.stdout)
        kde = sorted(r.split(": ")[1] for r in chyby)
        self.assertEqual(kde, sorted(["dům 12 popis", "událost obce 1352 zdroj", "zápis lhota_scitani_cp12_1890 shrnuti",
                                      "dokument lhota_foto popis", "web.json uvod.foto_popis",
                                      "web.json zajimavosti_na_uvodu Mlýn"]), p.stdout)


if __name__ == "__main__":
    unittest.main()
