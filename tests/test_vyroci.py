"""Testy tools/vyroci.py. Smyšlené údaje."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_nastroje import SKILL
from test_lide import RODINA
sys.path.insert(0, os.path.join(SKILL, "tools"))
import lide, vyroci  # noqa: E402


def e(year, text, st="doc"):
    return dict(year=year, text=text, st=st)


class Vyroci(unittest.TestCase):
    def test_spocti(self):
        site = dict(osoby=lide.osoby_na_web(RODINA), village=dict(events=[e("5. 8. 1857", "Hoří mlýn."), e("srpen 1857", "x"), e("31. 2. 1800", "x")]),
                    houses={"12": dict(key="12", cp="12", rok=dict(od=1800, do=1900), events=[
                        e("5. 1. 1813", "Rodí se Jan."), e("1. 1. 1799", "Stavba."), e("2. 2. 1820", "Snad.", "prob")])})
        v = {(x["d"], x["m"], x["rok"]): x for x in vyroci.spocti(site, RODINA, letos=2026)}
        self.assertEqual(v[(5, 1, 1813)]["text"], "Rodí se Jan.")   # událost má přednost před narozením z lide.json
        self.assertEqual(v[(5, 1, 1813)]["url"], "/dum/12/#rok=1813")
        self.assertEqual(v[(1, 1, 1799)]["url"], "/dum/12/")   # mimo rozsah posuvníku
        self.assertEqual(v[(2, 6, 1816)]["text"], "V domě číslo 12 se narodila Marie Nováková.")
        self.assertEqual(v[(3, 2, 1850)]["text"], "V domě číslo 12 zemřel Jan Novák.")
        self.assertNotIn((1, 1, 1820), v)   # úmrtí tříletého dítěte
        self.assertEqual(v[(5, 8, 1857)]["kde"], "obec")
        self.assertNotIn((2, 2, 1820), v)

    def test_kdo_muze_zit_tu_neni(self):
        L = {"a": dict(jmeno="A", prijmeni="B", pohlavi="Z", narozeni=dict(datum="1. 2. 2000", dum="12"))}
        site = dict(osoby=lide.osoby_na_web(L), village=dict(events=[]), houses={"12": dict(key="12", cp="12", events=[])})
        self.assertEqual(vyroci.spocti(site, L, letos=2026), [])

    def test_dva_domy_se_stejnym_cislem(self):
        h = lambda key, name: dict(key=key, cp="12", name=name, events=[])   # noqa: E731
        site = dict(osoby=lide.osoby_na_web(RODINA), village=dict(events=[]), houses={"12": h("12", "Kovárna"), "12-stary": h("12-stary", "")})
        self.assertIn("V domě číslo 12 (Kovárna) zemřel Jan Novák.", [x["text"] for x in vyroci.spocti(site, RODINA, letos=2026)])


if __name__ == "__main__":
    unittest.main()
