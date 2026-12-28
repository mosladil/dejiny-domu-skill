"""Testy bernirula.py (Berní rula v Krameriu NK): výpis obce, filtr, mezipaměť. Vymyšlená data, bez internetu."""
import contextlib, io, json, os, shutil, sys, tempfile, unittest
from unittest import mock

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "dejiny-domu", "tools")
sys.path.insert(0, TOOLS)
import bernirula  # noqa: E402

ODPOVED = {"response": {"numFound": 2, "docs": [
    {"PID": "uuid:b", "root_pid": bernirula.SVAZKY["GR"][0], "details": ["120 ##"]},
    {"PID": "uuid:a", "root_pid": bernirula.SVAZKY["GR"][0], "details": ["15 ##"]}]},
    "highlighting": {"uuid:a": {"text_ocr": ["sedlák Vomáčka Jan Xx I 10 <em>Lhota</em> Horní\nPanství"]},
                     "uuid:b": {"text_ocr": ["chalupník Kudrna Vít Xx II 99 <em>Lhota</em> Dolní"]}}}


class BerniRulaTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.tmp)
        self.dotazy = []
        os.makedirs(os.path.join(self.tmp, "data"))
        open(os.path.join(self.tmp, "data", "STAV.md"), "w").close()
        for co, cim in (("CACHE", os.path.join(self.tmp, "cache")), ("ROOT", self.tmp)):
            p = mock.patch.object(bernirula, co, cim); p.start(); self.addCleanup(p.stop)
        p = mock.patch.object(bernirula.urllib.request, "urlopen", self.server); p.start(); self.addCleanup(p.stop)

    def server(self, url, timeout=None):
        self.dotazy.append(url)
        return io.StringIO(json.dumps(ODPOVED))

    def vystup(self, *a):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            bernirula.main(list(a))
        return out.getvalue()

    def test_obec_podle_stran(self):
        radky = self.vystup("obec", "Lhota").splitlines()
        self.assertEqual([r.split(" |")[0] for r in radky], ["s.15", "s.120"])
        self.assertIn("Vomáčka Jan Xx I 10 Lhota Horní", radky[0])

    def test_filtr_a_mezipamet(self):
        self.vystup("obec", "Lhota")
        out = self.vystup("obec", "Lhota", "xx ii 99")
        self.assertIn("Kudrna", out)
        self.assertNotIn("Vomáčka", out)
        self.assertEqual(len(self.dotazy), 1)   # podruhé z disku

    def test_hledej_oznaci_nalez(self):
        out = self.vystup("hledej", "Lhota", "GR")
        self.assertIn("nalezeno stran: 2", out)
        self.assertIn("GR s.15 | ", out)
        self.assertIn("«Lhota»", out)


if __name__ == "__main__":
    unittest.main()
