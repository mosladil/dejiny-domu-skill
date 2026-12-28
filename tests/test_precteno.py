"""Testy precteno.py, mapa_svazku.py a folio.py na vymyšleném projektu. Bez internetu."""
import json, os, shutil, subprocess, sys, tempfile, unittest

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "dejiny-domu", "tools")
DENIK = """| # | datum | zdroj | rozsah | hledáno | výsledek | citace |
|---|---|---|---|---|---|---|
| 1 | 1. 12. 2026 | Porta fontium, matriky Lhota 17 a Horní Lhota 02 | Lhota 17 snímky 25–40; Horní Lhota 02 snímek 74 | dům 9 | nic | – |
| 2 | 2. 12. 2026 | Velkostatek Lhota, K 12, hlavní kniha | snímky 130–134 | dům 9 | NALEZENO | – |
| 3 | 3. 12. 2026 | Kronika obce 1923–1956 | snímky 10–20 | dům 9 | nic | – |
"""
SVAZKY = {"pf_lhota-17": {"svazek": "Lhota 17, Matrika narozených", "url": "https://example.invalid/17"},
          "pf_k012": {"svazek": "Velkostatek Lhota, K 12 (Lhota 80), hlavní kniha", "url": ""},
          "pf_kronika-1923": {"svazek": "Pamětní kniha obce Lhoty 1923–1956", "url": ""}}


class ProjektTest(unittest.TestCase):
    def setUp(self):
        self.p = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.p)
        os.makedirs(os.path.join(self.p, "data"))
        shutil.copytree(TOOLS, os.path.join(self.p, "tools"), ignore=shutil.ignore_patterns("__pycache__"))
        for f, t in (("STAV.md", ""), ("research_log.md", DENIK), ("svazky.json", json.dumps(SVAZKY)),
                     ("prepisy.json", "{}"), ("zaznamy.json", json.dumps([
                         {"klic": "krest_x", "svazek": "pf_lhota-17", "snimek": 50, "datum": "1. 1. 1860", "nazev": "Křest"}]))):
            with open(os.path.join(self.p, "data", f), "w", encoding="utf-8") as fh:
                fh.write(t)

    def spust(self, nastroj, *a):
        r = subprocess.run([sys.executable, "-I", os.path.join(self.p, "tools", nastroj), *a],
                           capture_output=True, text=True, encoding="utf-8", cwd=self.p)
        return r.returncode, r.stdout + r.stderr

    def test_kniha_v_deniku_podle_jmena(self):
        for svazek, snimek, kod in (("pf_lhota-17", "30", 0), ("pf_lhota-17", "50", 0), ("pf_lhota-17", "90", 1),
                                    ("pf_lhota-17", "74", 1),   # 74 patří Horní Lhotě 02
                                    ("pf_k012", "131", 0), ("pf_k012", "80", 1),
                                    ("pf_kronika-1923", "15", 0), ("pf_kronika-1923", "60", 1),
                                    ("Horní Lhota 02", "74", 0), ("Horní Lhota 02", "30", 1)):
            with self.subTest(svazek=svazek, snimek=snimek):
                k, out = self.spust("precteno.py", svazek, snimek)
                self.assertEqual(k, kod, out)

    def test_mapa_svazku(self):
        for a in (("bod", "pf_lhota-17", "20", "1850", "--obec", "Lhota"), ("bod", "pf_lhota-17", "40", "1860", "--obec", "Lhota"),
                  ("proslo", "pf_lhota-17", "25-40", "dům 9", "--obec", "Lhota")):
            k, out = self.spust("mapa_svazku.py", *a)
            self.assertEqual(k, 0, out)
        k, out = self.spust("mapa_svazku.py", "kde", "pf_lhota-17", "1855", "--obec", "Lhota")
        self.assertIn("snímek 30", out)
        self.assertIn("dům 9", out)   # upozorní na už prošlý rozsah

    def test_folio(self):
        k, out = self.spust("folio.py", "10=1r", "30=21r", "11r")
        self.assertIn("snímek ≈ 20", out)
        self.assertNotEqual(self.spust("folio.py", "abc")[0], 0)

    def test_mimo_projekt_nezapisuje(self):
        r = subprocess.run([sys.executable, "-I", os.path.join(TOOLS, "mapa_svazku.py"), "bod", "x", "1", "1850"],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertIn("není složka projektu", r.stderr)


if __name__ == "__main__":
    unittest.main()
