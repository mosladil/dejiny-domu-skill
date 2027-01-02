"""Kresby příběhů podle doby: oblečení, stavení a věci, které v roce děje ještě nebyly."""
import os, sys, unittest
import xml.dom.minidom as xml

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "dejiny-domu", "tools"))
import kresba

ROKY = (1690, 1760, 1840, 1890, 1930, 2020)


class Doba(unittest.TestCase):
    def test_kazda_doba_vypada_jinak(self):
        self.assertEqual(len({kresba.postava(0, 0, rok=r, zena=z) for r in ROKY for z in (False, True)}), 12)
        self.assertEqual(len({kresba.staveni(0, 0, rok=r) for r in ROKY[:5]}), 5)

    def test_dily_jsou_platne_svg(self):
        for nazev, dil in kresba.DILY.items():
            xml.parseString(kresba.scena(nazev, dil()))

    def test_ohlasi_co_do_doby_nepatri(self):
        self.assertEqual(kresba.nedobove(1690, kresba.postava(0, 0, rok=1690) + kresba.staveni(0, 0, rok=1700)), [])
        self.assertIn("vlak je až od roku 1839", kresba.nedobove(1760, kresba.vlak(0, 0)))
        self.assertIn("jiného roku", kresba.nedobove(1690, kresba.postava(0, 0, rok=1890))[0])
        self.assertIn("číslo domu", kresba.nedobove(1740, kresba.staveni(0, 0, rok=1740, cislo=7))[0])

    def test_starsi_dum_v_mladsim_deji_je_v_poradku(self):
        self.assertEqual(kresba.nedobove(1880, kresba.staveni(0, 0, rok=1700)), [])
        self.assertIn("mladší", kresba.nedobove(1700, kresba.staveni(0, 0, rok=1880))[0])


if __name__ == "__main__":
    unittest.main()
