"""Testy hroby.py (hřbitovní pasporty GisOnline.cz): která vrstva jsou hroby, ženské tvary příjmení. Bez internetu."""
import os, sys, unittest

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "dejiny-domu", "tools")
sys.path.insert(0, TOOLS)
import hroby  # noqa: E402


def vrstva(nazev, *sloupce, public=True):
    return {"id": 1, "title": nazev, "name": nazev, "public": public, "attributes": list(sloupce)}


TABULKA = {"name": "zemreli", "type": "children", "children": {"childId": 9332}}


class HrobyTest(unittest.TestCase):
    def test_dopravni_znacky_nejsou_hroby(self):
        projekt = {"layers": {"items": [
            vrstva("Svislé dopravní značení", {"name": "nosna_kons", "type": "string"}, TABULKA),
            vrstva("Ortofoto")]}}
        self.assertEqual(list(hroby.vrstvy_hrobu(projekt)), [])

    def test_vrstva_s_cislem_hrobu(self):
        projekt = {"layers": {"items": [vrstva("Hroby", {"name": "cislo_hrob", "type": "string"}, TABULKA)]}}
        self.assertEqual([v["title"] for v, _ in hroby.vrstvy_hrobu(projekt)], ["Hroby"])

    def test_kmen_prijmeni(self):
        self.assertEqual(hroby.kmen("Lisáková"), hroby.kmen("Lisák"))
        self.assertEqual(hroby.kmen("Novotná"), hroby.kmen("Novotný"))


if __name__ == "__main__":
    unittest.main()
