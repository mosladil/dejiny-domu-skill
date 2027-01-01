"""Úrovně Zoomify v soal_zoomify.py: zmenšení na dlaždice bez sítě."""
import os, sys, time, unittest, urllib.error
from unittest import mock

TOOLS = os.path.join(os.path.dirname(__file__), "..", "skills", "dejiny-domu", "tools")
sys.path.insert(0, TOOLS)
import soal_zoomify as sz  # noqa: E402


class Urovne(unittest.TestCase):
    def test_matrika_od_nahledu_po_plne(self):
        # dvojstrana matriky 4542 × 2128 px: nejmenší úroveň je jedna dlaždice 142 × 67
        dims = sz.urovne(4542, 2128, 256)
        self.assertEqual(dims[0], (142, 67))
        self.assertEqual(dims[-1], (4542, 2128))
        self.assertEqual(dims[sz.uroven(dims, 3)], (568, 266))

    def test_zmenseni_vetsi_nez_kniha_da_nejmensi_nahled(self):
        dims = sz.urovne(4542, 2128, 256)
        self.assertEqual(sz.uroven(dims, 5), 0)
        self.assertEqual(sz.uroven(dims, 9), 0)   # dřív záporný index = plné rozlišení se špatnými dlaždicemi

    def test_zmenseni_nula_je_plne_rozliseni(self):
        dims = sz.urovne(4542, 2128, 256)
        self.assertEqual(sz.uroven(dims, 0), len(dims) - 1)


class Chyby(unittest.TestCase):
    def test_404_se_neopakuje(self):
        chyba = urllib.error.HTTPError("https://x/ImageProperties.xml", 404, "Not Found", {}, None)
        with mock.patch.object(sz.urllib.request, "urlopen", side_effect=chyba) as urlopen, \
                mock.patch.object(sz.time, "sleep"):
            with self.assertRaises(urllib.error.HTTPError):
                sz.get("https://x/ImageProperties.xml")
        self.assertEqual(urlopen.call_count, 1)

    def test_po_chybe_dalsi_dlazdice_nezacne(self):
        zkousene = []

        def dlazdice(n):
            zkousene.append(n)
            time.sleep(0.01)   # okamžitě hotové dlaždice by vlákno stihlo všechny dřív, než se zbytek zruší
            raise ValueError(n)
        with self.assertRaises(ValueError):
            sz.stahni_dlazdice(dlazdice, range(500), vlaken=1)
        self.assertLess(len(zkousene), 500)


if __name__ == "__main__":
    unittest.main()
