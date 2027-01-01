"""Menu webu: rozbalovací skupiny fungují i bez JavaScriptu a na mobilu leží přes stránku na celou šířku."""
import json, os, re, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_nastroje import Projekt, SKILL
SRC = os.path.join(SKILL, "template", "web", "src")


class Menu(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(SRC, "layouts", "Base.astro"), encoding="utf-8") as f:
            self.base = f.read()
        with open(os.path.join(SRC, "styles", "hlavicka.css"), encoding="utf-8") as f:
            self.css = f.read()

    def test_skupiny(self):
        self.assertIn('name="menu"', self.base)
        for url in ("/pribehy/", "/zajimavosti/", "/novinky/", "/domy/", "/obec/", "/mapy/", "/mapa/", "/zapisy/", "/hledame/", "/denik/", "/hledat/"):
            self.assertIn(url, self.base)

    def test_mobil(self):
        # menu nesmí zvětšit hlavičku: odrolovaná stránka by se posunula a hlídač posunu by menu hned zavřel
        self.assertRegex(self.css, r"(?m)^  \.site-header nav \{[^}]*position: absolute; top: 100%; left: 0; right: 0;")
        self.assertNotRegex(self.css, r"nav-open \.site-header \{[^}]*overflow")   # oříznutá hlavička by menu schovala
        self.assertRegex(self.css, r"(?m)^  \.nav-group ul \{ position: static")

    def test_ikony(self):
        with open(os.path.join(SRC, "lib", "ikony.js"), encoding="utf-8") as f:
            jsou = set(re.findall(r"(?m)^  (\w+): '", f.read()))
        pouzite = set(re.findall(r"'/[a-z]+/': '(\w+)'", self.base))
        for koren, _, soubory in os.walk(SRC):
            for s in soubory:
                if s.endswith(".astro"):
                    with open(os.path.join(koren, s), encoding="utf-8") as f:
                        pouzite |= set(re.findall(r"""(?:ikona: '|jmeno=")(\w+)""", f.read()))
        self.assertTrue(pouzite)
        self.assertEqual(pouzite - jsou, set())


class PrepinacWebu(Projekt):
    def weby(self, seznam):
        cesta = self.path("data", "web.json")
        with open(cesta, encoding="utf-8") as f:
            cfg = json.load(f)
        cfg.update(nazev="Lhota čp. 7", weby=seznam)
        with open(cesta, "w", encoding="utf-8") as f:
            json.dump(cfg, f)
        p = self.nastroj("export_web.py")
        return p, json.loads(self.text("web", "src", "data", "site.json"))["config"]["weby"] if p.returncode == 0 else None

    def test_vlastni_web_se_pozna_podle_nazvu(self):
        tady, jinde = {"nazev": "Lhota čp. 7", "adresa": "https://lhota.example.cz"}, {"nazev": "Mlýn", "popis": "druhý dům", "adresa": "https://mlyn.example.cz"}
        _, w = self.weby([tady, jinde, {"nazev": "Ještě neběží"}])
        self.assertEqual([(x["nazev"], x["adresa"], x["tady"]) for x in w], [("Lhota čp. 7", "/", True), ("Mlýn", "https://mlyn.example.cz", False)])
        self.assertEqual(self.weby([tady])[1], [])   # sám se sebou přepínač nemá smysl

    def test_znak_s_cislem_domu(self):
        _, w = self.weby([{"nazev": "Lhota čp. 7", "znak": "7"}, {"nazev": "Mlýn", "adresa": "https://mlyn.example.cz"}])
        self.assertEqual([x["znak"] for x in w], ["7", ""])
        self.assertEqual(json.loads(self.text("web", "src", "data", "site.json"))["config"]["znak"], "7")
        p, _ = self.weby([{"nazev": "Lhota čp. 7", "znak": "<b>"}])
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("znak", p.stdout + p.stderr)

    def test_spatna_adresa_zastavi_export(self):
        p, _ = self.weby([{"nazev": "Mlýn", "adresa": "javascript:alert(1)"}])
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("nejde použít", p.stdout + p.stderr)


if __name__ == "__main__":
    unittest.main()
