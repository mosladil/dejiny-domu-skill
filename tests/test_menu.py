"""Menu webu: rozbalovací skupiny fungují i bez JavaScriptu a na mobilu leží přes stránku na celou šířku."""
import os, re, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_nastroje import SKILL
SRC = os.path.join(SKILL, "template", "web", "src")


class Menu(unittest.TestCase):
    def setUp(self):
        with open(os.path.join(SRC, "layouts", "Base.astro"), encoding="utf-8") as f:
            self.base = f.read()
        with open(os.path.join(SRC, "styles", "global.css"), encoding="utf-8") as f:
            self.css = f.read()

    def test_skupiny(self):
        self.assertIn('name="menu"', self.base)
        for url in ("/pribehy/", "/zajimavosti/", "/novinky/", "/domy/", "/obec/", "/mapy/", "/mapa/", "/zapisy/", "/hledame/", "/denik/", "/hledat/"):
            self.assertIn(url, self.base)

    def test_mobil(self):
        # menu nesmí zvětšit hlavičku: odrolovaná stránka by se posunula a hlídač posunu by menu hned zavřel
        self.assertRegex(self.css, r"(?m)^  \.site-header nav \{ position: absolute; top: 100%; left: 0; right: 0;")
        self.assertNotRegex(self.css, r"nav-open \.site-header \{[^}]*overflow")   # oříznutá hlavička by menu schovala
        self.assertRegex(self.css, r"(?m)^  \.nav-group ul \{ position: static")


if __name__ == "__main__":
    unittest.main()
