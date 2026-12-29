"""README a docs/funkce/: odkazy, kotvy a obrázky existují a každá funkce je v přehledu i popsaná stejně. Nic nestahuje."""
import re
import unittest
import urllib.parse
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
README = REPO / "README.md"
FUNKCE = sorted((REPO / "docs" / "funkce").glob("*.md"))


def cti(p):
    return re.sub(r"```.*?```", "", p.read_text(encoding="utf-8"), flags=re.S)


def kotva(nadpis):   # jako GitHub: malá písmena, bez interpunkce, mezery na pomlčky
    return re.sub(r"[^\w\- ]", "", nadpis.strip().lower()).replace(" ", "-")


def kotvy(p):
    return {kotva(n) for n in re.findall(r"^#+ (.+)$", cti(p), re.M)}


def odkazy(p):
    """[(cíl, soubor, kotva)] místních odkazů a obrázků."""
    out = []
    for cil in re.findall(r"\]\(([^)\s]+)\)", cti(p)) + re.findall(r'<img src="([^"]+)"', cti(p)):
        if not re.match(r"https?:", cil):
            soubor, _, k = urllib.parse.unquote(cil).partition("#")
            out.append((cil, (p.parent / soubor).resolve() if soubor else p, k))
    return out


class Readme(unittest.TestCase):
    def test_odkazy_vedou_na_existujici_soubor_a_nadpis(self):
        for p in [README, *FUNKCE]:
            for cil, kam, k in odkazy(p):
                with self.subTest(soubor=p.name, cil=cil):
                    self.assertTrue(kam.exists(), "soubor neexistuje")
                    if k:
                        self.assertIn(k, kotvy(kam))

    def test_kazda_funkce_je_v_prehledu_a_rika_co_potrebuje(self):
        self.assertTrue(FUNKCE)
        prehled = {(kam, k) for _, kam, k in odkazy(README)}
        for p in FUNKCE:
            for oddil in re.split(r"^## ", cti(p), flags=re.M)[1:]:
                nazev = oddil.splitlines()[0]
                with self.subTest(soubor=p.name, funkce=nazev):
                    self.assertIn((p, kotva(nazev)), prehled, "chybí v přehledu v README")
                    self.assertIn("- **Potřebuje:**", oddil)

    def test_obrazky_forku_jsou_pouzite(self):
        pouzite = {kam for p in [README, *FUNKCE] for _, kam, _ in odkazy(p)}
        for o in (REPO / "docs").glob("fork_*"):
            self.assertIn(o, pouzite, f"{o.name} nikde není")


if __name__ == "__main__":
    unittest.main()
