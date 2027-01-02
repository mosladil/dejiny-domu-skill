"""Menu webu: rozbalovací skupiny fungují i bez JavaScriptu a na mobilu leží přes stránku na celou šířku."""
import hashlib, json, os, re, sys, unittest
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
    def menu(self, **zmeny):
        with open(self.path("data", "web.json"), encoding="utf-8") as f:
            cfg = json.load(f)
        cfg.update(nazev="Lhota čp. 7", **zmeny)
        with open(self.path("data", "web.json"), "w", encoding="utf-8") as f:
            json.dump(cfg, f)
        p = self.nastroj("export_web.py")
        return p, json.loads(self.text("web", "src", "data", "site.json"))["config"]["prepinac"] if p.returncode == 0 else None

    def test_soubory_jsou_stejne_jako_v_rodokmenu(self):
        h = hashlib.sha256()
        for cesta in ("tools/prepinac.py", "tools/pristup.py", "tools/kresba.py", "template/web/src/styles/prepinac.css", "template/web/pristup.sablona.js", "template/web/netlify/brana.sablona.js"):
            with open(os.path.join(SKILL, cesta), "rb") as f:
                h.update(f.read().replace(b"\r\n", b"\n"))
        self.assertEqual(h.hexdigest()[:16], "e3a96560ceac3a30", "změněnou podobu dej i do druhého skillu (rodokmen) a nový otisk do obou testů")

    def test_seznam_ve_web_json(self):
        tady, jinde = {"nazev": "Lhota čp. 7", "adresa": "https://lhota.example.cz"}, {"nazev": "Mlýn", "popis": "druhý dům", "adresa": "https://mlyn.example.cz"}
        _, m = self.menu(weby=[tady, jinde, {"nazev": "Ještě neběží"}], nazev_kratky="Lhota")
        self.assertEqual(re.findall('href="([^"]*)"', m["html"]), ["https://mlyn.example.cz"])
        self.assertIn("<small>Dějiny</small>", m["html"])
        self.assertIn('data-kratky="Lhota"', m["html"])
        self.assertNotIn("neběží", m["html"])
        self.assertEqual(self.menu(weby=[tady])[1]["html"], "")   # sám se sebou přepínač nemá smysl

    def test_seznam_ze_spolecneho_webu(self):
        os.makedirs(self.path("rodina", "data", "foto"))
        open(self.path("rodina", "data", "foto", "petr.jpg"), "wb").close()
        with open(self.path("rodina", "data", "rodina.json"), "w", encoding="utf-8") as f:
            json.dump({"nazev": "Naše rodina", "cloudflare": {"domena": "rodina.example.cz"}, "lide": [{"slug": "petr", "rodokmen": "a", "foto": "petr.jpg"}], "uvod": ["petr"],
                       "rodokmeny": [{"id": "a", "nazev": "Novákových", "adresa": "https://novakovi.example.cz"}], "domy": [{"nazev": "Dům u lesa", "adresa": "https://lhota.example.cz"}]}, f)
        _, m = self.menu(rodina={"slozka": self.path("rodina"), "adresa": "https://lhota.example.cz"}, nazev_kratky="Lhota", prihlaseni={"odpoved": "lipa"})
        self.assertEqual(re.findall('href="([^"]*)"', m["html"]), ["https://rodina.example.cz", "https://novakovi.example.cz"])
        self.assertIn("lesa</span></summary>", m["html"])   # v hlavičce je název ze společného seznamu
        self.assertTrue(os.path.exists(self.path("web", "public", "img", "prepinac", "petr.jpg")))
        _, otevreny = self.menu(rodina={"slozka": "rodina", "adresa": "https://lhota.example.cz"}, prihlaseni={"otevreny": True})
        self.assertNotIn("<img", otevreny["html"])   # na web bez přihlášení fotky žijících nepatří
        self.assertFalse(os.path.exists(self.path("web", "public", "img", "prepinac")))
        self.assertEqual(otevreny["otisk"], m["otisk"])

    def test_spatna_adresa_zastavi_export(self):
        p, _ = self.menu(weby=[{"nazev": "Mlýn", "adresa": "javascript:alert(1)"}])
        self.assertNotEqual(p.returncode, 0)
        self.assertIn("nejde použít", p.stdout + p.stderr)


if __name__ == "__main__":
    unittest.main()
