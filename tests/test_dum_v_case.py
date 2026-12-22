"""Testy dum_v_case.py: afinní transformace z bodů (podobnost ze dvou, nejmenší čtverce ze tří a víc). Bez internetu."""
import os, sys, unittest

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "dejiny-domu", "tools")
sys.path.insert(0, TOOLS)
import dum_v_case  # noqa: E402


def pouzij(t, x, y):
    a, b, c, d, e, f = t
    return a * x + b * y + c, d * x + e * y + f


class AfinniTest(unittest.TestCase):

    def test_dva_body_podobnost(self):
        t = dum_v_case.afinni([(0, 0, 10, 10), (100, 0, 10, 210)])   # otočení o 90°, měřítko 2
        x, y = pouzij(t, 0, 50)
        self.assertAlmostEqual(x, -90, places=6)
        self.assertAlmostEqual(y, 10, places=6)

    def test_ctyri_body_presne(self):
        cil = lambda x, y: (1.5 * x - 0.2 * y + 7, 0.3 * x + 1.1 * y - 4)
        body = [(x, y, *cil(x, y)) for x, y in ((0, 0), (100, 0), (0, 80), (120, 90))]
        t = dum_v_case.afinni(body)
        for x, y in ((50, 50), (300, -20)):
            for a, b in zip(pouzij(t, x, y), cil(x, y)):
                self.assertAlmostEqual(a, b, places=6)

    def test_body_v_primce(self):
        with self.assertRaises(SystemExit):
            dum_v_case.afinni([(0, 0, 0, 0), (1, 1, 1, 1), (2, 2, 2, 2)])


class RamecTest(unittest.TestCase):

    def test_svet_na_ramec(self):
        na = dum_v_case.svet_na_ramec({"stred": [-1000.0, -2000.0], "sirka_m": 100, "px": 1000})
        self.assertEqual(na(-1050.0, -1950.0), (0.0, 0.0))     # levý horní roh = západ a sever
        self.assertEqual(na(-1000.0, -2000.0), (500.0, 500.0))


if __name__ == "__main__":
    unittest.main()
