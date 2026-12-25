"""Testy tools/dum_v_roce.py a stránek lidí (tools/lide.py): roky držitelů, obyvatelé v roce, spojení karet. Smyšlené údaje."""
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_nastroje import SKILL
from test_lide import RODINA
sys.path.insert(0, os.path.join(SKILL, "tools"))
import dum_v_roce as R  # noqa: E402
import lide  # noqa: E402


def d(since, until, st="doc", rod=""):
    return dict(since=since, until=until, st=st, rod=rod, name="x")


class DumVRoce(unittest.TestCase):
    def test_useky(self):
        self.assertEqual(R.useky("28. 5. 1839"), [(1839, 1839)])
        self.assertEqual(R.useky("1856–1858"), [(1856, 1858)])
        self.assertEqual(R.useky("1871 a 1875"), [(1871, 1871), (1875, 1875)])
        self.assertEqual(R.useky("mezi lety 1975 a 2000"), [(1975, 2000)])
        self.assertEqual(R.useky("březen a duben 1945"), [(1945, 1945)])
        self.assertEqual(R.useky("neznámo"), [])

    def test_drzitele(self):
        pas = R.drzitele([d("doložen 1839", ""), d("1840", "1851"), d("1860", "dosud"), d("?", "")], 2026)
        self.assertEqual([(x["i"], x["od"], x["do"]) for x in pas], [(0, 1839, 1839), (1, 1840, 1851), (None, 1851, 1860), (2, 1860, 2026)])
        self.assertEqual([x["presne"] for x in pas], [False, True, False, True])

    def test_rody(self):
        o = [d("1800", "1820", rod="Novákovi"), d("1820", "1850", rod="Novákovi"), d("1850", "1860"), d("1860", "1870", rod="Novákovi")]
        self.assertEqual([(r["od"], r["do"]) for r in R.rody(R.drzitele(o, 2026), o)], [(1800, 1850), (1860, 1870)])

    def test_obyvatele(self):
        L = {x["id"]: x for x in R.obyvatele(RODINA, "12")}
        self.assertEqual((L["anna"]["od"], L["anna"]["do"]), (1812, 1820))   # svatba a narození dětí v domě
        self.assertEqual((L["jan"]["od"], L["jan"]["do"], L["jan"]["zemrel"]), (1812, 1850, 1850))
        self.assertEqual((L["d3"]["od"], L["d3"]["do"], L["d3"]["narozen"]), (1816, 1820, 1816))
        self.assertNotIn("tomas", L)   # bez klíče domu k domu nepatří

    def test_malo_drzitelu(self):
        h = dict(owners=[d("1800", "1820")], events=[], numbers=[])
        self.assertIsNone(R.spocti("12", h, RODINA, {}, [], []))


class StrankyLidi(unittest.TestCase):
    def test_karty(self):
        karty = [dict(n="Anna Nováková, roz. Dvořáková", y="1790–?"), dict(n="Anna Nováková", y="1818, doložena 1840"),
                 dict(n="Jan a Marie Novákovi", y="1812"), dict(n="Pepa", osoba="d5"), dict(n="Marie Nováková", y="1799")]
        self.assertEqual(lide.karty_osob(RODINA, karty, "12"), {0: "anna", 1: "d4", 3: "d5"})

    def test_nejednoznacna_karta_se_nespoji(self):
        dva = {"a": dict(RODINA["d1"]), "b": dict(RODINA["d1"])}
        self.assertEqual(lide.karty_osob(dva, [dict(n="Jan Novák", y="1813")], "12"), {})

    def test_rodina(self):
        o = lide.osoby_na_web(RODINA)
        self.assertEqual(o["jan"]["deti"], ["d1", "d2", "d3", "d4", "d5"])
        self.assertEqual([m["id"] for m in o["anna"]["manzele"]], ["jan"])   # svatba zapsaná u obou je jedna
        self.assertEqual((o["d4"]["rodice"], o["d4"]["manzele"][0]["jmeno"]), (["jan", "anna"], "Josef Dvořák"))
        self.assertEqual(o["d1"]["sourozenci"], ["d2", "d3", "d4", "d5"])
        self.assertEqual(o["jan"]["druzi_rodice"], [])


if __name__ == "__main__":
    unittest.main()
