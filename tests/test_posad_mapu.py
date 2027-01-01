"""posad_mapu.py: najde známý posun nakreslené mapy. Smyšlené parcely, bez sítě."""
import importlib.util, io, json, os, sys, tempfile, unittest
from contextlib import redirect_stdout

TOOLS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "skills", "dejiny-domu", "tools")
MA = all(importlib.util.find_spec(m) for m in ("cv2", "numpy"))


@unittest.skipUnless(MA, "bez opencv a numpy")
class Posad(unittest.TestCase):
    def test_najde_posun(self):
        import cv2, numpy as np
        sys.path.insert(0, TOOLS)
        import posad_mapu
        kde = os.getcwd()
        self.addCleanup(os.chdir, kde)
        with tempfile.TemporaryDirectory() as d:
            os.chdir(d)
            for s in ("data", "vyrezy", "pracovni"):
                os.mkdir(s)
            # rámec 160 m = 1600 px, střed [0, 0]; parcely nepravidelně, ať posun není dvojznačný
            x, y = [-70, -41, -6, 22, 63], [-66, -30, 11, 38, 71]
            parcely = [[(a, c), (b, c + 3), (b, e), (a, e - 2)] for a, b in zip(x, x[1:]) for c, e in zip(y, y[1:])]
            im = np.full((1600, 1600, 3), 235, np.uint8)
            for q in parcely:   # mapa nakreslená o 3 m vpravo a 2 m dolů
                cv2.polylines(im, [np.int32([((e + 3) * 10 + 800, (2 - n) * 10 + 800) for e, n in q])], True, (20, 20, 20), 5)
            cv2.imwrite("vyrezy/cas_m.jpg", im)
            with open("data/web.json", "w", encoding="utf-8") as f:
                json.dump({"mapy_v_case": {"px": 1600, "sirka_m": 160, "stred": [0, 0]}}, f)
            puvodni = posad_mapu.elipsa.parcely_kn
            self.addCleanup(setattr, posad_mapu.elipsa, "parcely_kn", puvodni)
            posad_mapu.elipsa.parcely_kn = lambda bbox: [("1", "", q) for q in parcely]
            out = io.StringIO()
            with redirect_stdout(out):
                posad_mapu.main(["m"])
            stred = json.loads(out.getvalue().split("px: ")[1])[0]
            self.assertTrue(os.path.exists("pracovni/posad_m.jpg"))
            os.chdir(kde)
        self.assertAlmostEqual(stred[2] - stred[0], 30, delta=3)
        self.assertAlmostEqual(stred[3] - stred[1], 20, delta=3)


if __name__ == "__main__":
    unittest.main()
