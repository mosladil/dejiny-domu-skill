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


class Ohlaseni(unittest.TestCase):   # #113
    HOST = "images.soalitomerice.cz"

    def ohlas(self, dlazdic, stazeno=0):
        terminy = [time.time()] * stazeno
        with mock.patch.object(sz.slusne, "_terminy_rozpoctu", return_value=terminy), \
                mock.patch.dict(sz.slusne.ROZPOCET, {self.HOST: (150, 600)}):
            return sz.ohlas(self.HOST, dlazdic)

    def test_v_rozpoctu_jen_pocet(self):
        self.assertEqual(self.ohlas(140), "140 dlaždic")
        self.assertEqual(sz.ohlas("digi-images.ahmp.cz", 900), "900 dlaždic")   # web bez rozpočtu

    def test_nad_rozpocet_odhad_a_rada(self):
        self.assertIn("aspoň 10 min", self.ohlas(140, stazeno=20))
        text = self.ohlas(1000)   # 150 hned, pak 150 za každých 10 min
        self.assertIn("aspoň 60 min", text)
        self.assertIn("--oblast", text)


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
