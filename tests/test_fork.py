"""Testy odchylek forku od původního skillu; ve vlastním souboru, ať se slučování s upstreamem nepotká."""
import json, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_nastroje import DOMY, Projekt, SKILL
sys.path.insert(0, os.path.join(SKILL, "tools"))
import podminky, slusne  # noqa: E402

PF = "https://www.portafontium.eu/register/soap-pn/horni-lhota-1"


class PortaFontium(unittest.TestCase):
    def test_nastroj_smi_ale_pomalu(self):
        podminky.zkontroluj_stahovani(PF, "dotaz")
        podminky.zkontroluj_stahovani(PF, "obr")
        self.assertEqual(slusne.LIMITY["www.portafontium.eu"], (10.0, 10.0))

    def test_zverejneni_obrazku_dal_jen_se_souhlasem(self):
        self.assertEqual(podminky.pravidlo(PF)["vyrez"], "souhlas")


class Export(Projekt):
    def test_neznamy_drzitel_se_nepocita(self):
        domy = DOMY.replace(', r=["lhota_scitani_cp12_1890"]', "").replace('drzitele=[', 'drzitele=[dict(od="?", do="1786", n="zatím nevíme", st="unk"), ')
        with open(self.path("data", "domy.py"), "w", encoding="utf-8") as f:
            f.write(domy)
        p = self.nastroj("export_web.py")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        site = json.loads(self.text("web", "src", "data", "site.json"))
        self.assertEqual((site["stats"]["owners"], len(site["houses"]["12"]["owners"])), (3, 4))


if __name__ == "__main__":
    unittest.main()
