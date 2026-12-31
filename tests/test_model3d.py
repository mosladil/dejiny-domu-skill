"""3D model vsi (skills/dejiny-domu/model3d): ukázka jde sestavit a chybná data se odmítnou. Bez sítě a bez prohlížeče."""
import json, os, subprocess, sys, tempfile, unittest

M = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "dejiny-domu", "model3d")


def sestav(src, out):
    return subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(M, "sestav.py"), src, out],
                          capture_output=True, text=True, encoding="utf-8")


class Model3d(unittest.TestCase):
    def test_vzor_jde_sestavit(self):
        with tempfile.TemporaryDirectory() as d:
            p = sestav(os.path.join(M, "vzor"), d)
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertLessEqual({"index.html", "prohlizec.js", "ves_data.js", "three_LICENSE.txt"}, set(os.listdir(d)))
            with open(os.path.join(d, "index.html"), encoding="utf-8") as f:
                self.assertNotIn("{{", f.read())

    def test_na_web_da_podklad_stranky_a_rekne_zvetseni(self):
        with open(os.path.join(M, "vzor", "ves.json"), encoding="utf-8") as f:
            ves = json.load(f)
        ves.update(prevyseni=2.5, vysvetleni=["Podle mapy."])
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "ves.json"), "w", encoding="utf-8") as f:
                json.dump(ves, f)
            out = os.path.join(d, "out")
            os.makedirs(out)
            open(os.path.join(out, "index.html"), "w").close()   # dřívější samostatná stránka
            p = subprocess.run([sys.executable, "-I", "-X", "utf8", os.path.join(M, "sestav.py"), d, out, "--web"],
                               capture_output=True, text=True, encoding="utf-8")
            self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
            self.assertNotIn("index.html", os.listdir(out))
            with open(os.path.join(out, "stranka.json"), encoding="utf-8") as f:
                s = json.load(f)
            self.assertEqual((s["nazev"], s["vysvetleni"][0]), (ves["nazev"], "Podle mapy."))
            self.assertIn("2,5× vyšší než ve skutečnosti", s["vysvetleni"][1])
            self.assertIn(str(ves["nase"]), s["cisla"])

    def test_chybna_data_odmitne(self):
        with open(os.path.join(M, "vzor", "ves.json"), encoding="utf-8") as f:
            ves = json.load(f)
        ves["stavby"][0]["material"] = "sláma"
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "ves.json"), "w", encoding="utf-8") as f:
                json.dump(ves, f)
            p = sestav(d, os.path.join(d, "out"))
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("neznámý materiál", p.stderr)

    def test_skupina_s_neznamym_cislem(self):
        with open(os.path.join(M, "vzor", "ves.json"), encoding="utf-8") as f:
            ves = json.load(f)
        ves["skupiny"] = {"rod": {"nazev": "Dvory rodu", "cp": [1, 999]}}
        with tempfile.TemporaryDirectory() as d:
            with open(os.path.join(d, "ves.json"), "w", encoding="utf-8") as f:
                json.dump(ves, f)
            p = sestav(d, os.path.join(d, "out"))
            self.assertNotEqual(p.returncode, 0)
            self.assertIn("číslo 999", p.stderr)


if __name__ == "__main__":
    unittest.main()
