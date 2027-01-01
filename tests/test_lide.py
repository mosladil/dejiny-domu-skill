"""Testy tools/lide.py: počítání jmen a statistik z data/lide.json (smyšlení lidé z Horní Lhoty), export a kontrola."""
import json, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_nastroje import DOMY, Projekt, SKILL
sys.path.insert(0, os.path.join(SKILL, "tools"))
import lide  # noqa: E402


def o(jmeno, pohlavi, nar=None, umr=None, vek=None, **k):
    p = dict(jmeno=jmeno, prijmeni="Novák" if pohlavi == "M" else "Nováková", pohlavi=pohlavi, rodina="Novákovi", **k)
    if nar:
        p["narozeni"] = dict(datum=nar, dum="12", st="doc")
    if umr:
        p["umrti"] = dict(datum=umr, dum="12", **({"vek": vek} if vek else {}))
    return p


RODINA = {
    "jan": o("Jan", "M", umr="3. 2. 1850", vek="60 let", povolani=["tkadlec"], svatby=[dict(datum="1812", s="anna", dum="12")]),
    "anna": dict(o("Anna", "Z"), rodne="Dvořáková", narozeni=dict(datum="1790"), svatby=[dict(datum="1812", s="jan", dum="12")]),
    "d1": o("Jan", "M", "5. 1. 1813", "20. 1. 1813", otec="jan", matka="anna"),
    "d2": o("Jan Evangelista", "M", "1. 6. 1814", otec="jan", matka="anna"),
    "d3": o("Marie", "Z", "2. 6. 1816", "1. 1. 1820", otec="jan", matka="anna"),
    "d4": o("Anna", "Z", "3. 6. 1818", otec="jan", matka="anna", svatby=[dict(datum="3. 6. 1840", s_kym="Josef Dvořák")]),
    "d5": o("Josef", "M", "9. 10. 1820", otec="jan", matka="anna"),
    "d6": o("Barbora", "Z", "1841", matka="d4"),
    "tomas": o("Tomáš", "M", dolozen="1880"),
    "ema": o("Ema", "Z", dolozen="1890"),
}


class Pocty(unittest.TestCase):
    def test_datum(self):
        self.assertEqual(lide.datum("15. 11. 1776"), dict(y=1776, m=11, d=15, presne=True))
        self.assertEqual(lide.datum("11/1776")["m"], 11)
        self.assertFalse(lide.datum("asi 1746")["presne"])
        self.assertIsNone(lide.datum("31. 2. 1800"))
        self.assertIsNone(lide.datum("neznámo"))

    def test_vek_z_textu(self):
        self.assertEqual(lide.vek_z_textu("64 let"), 64)
        self.assertAlmostEqual(lide.vek_z_textu("1 rok a 6 měsíců"), 1.5)
        self.assertLess(lide.vek_z_textu("14 týdnů"), 0.3)
        self.assertEqual(lide.vek_z_textu("1 hodina"), 0)
        self.assertIsNone(lide.vek_z_textu(None))

    def test_souhrn(self):
        s = lide.spocti(RODINA, {}, letos=2026)
        c = s["cisla"]
        self.assertEqual((c["lidi"], c["narozeni"], c["chlapci"], c["divky"], c["matky"], c["umrti"]), (10, 6, 3, 3, 2, 3))
        self.assertEqual((c["svatby"], c["svatby_v_dome"]), (2, 1))   # svatba zapsaná u obou manželů je jedna
        anna = s["matky"][0]
        self.assertEqual((anna["id"], anna["deti"], anna["vek_od"], anna["vek_do"], anna["zemrelo"]), ("anna", 5, 23, 30, 1))
        osud = {r["label"]: sum(r["vals"]) for r in s["osud"]}
        self.assertEqual(osud, {"do 1 roku": 1, "1–14 let": 1, "dospělost": 1, "nevíme": 3})

    def test_jmena(self):
        j = lide.spocti(RODINA, {}, letos=2026)["jmena"]
        self.assertEqual(j["muzi"][0], dict(jmeno="Jan", pocet=3, narozeno=2, kdo=["jan", "d1", "d2"], rada=["jan", "d1"], po_rodici=2, podoby=[]))
        self.assertEqual(j["dedeni"], dict(synove=3, po_otci=2, dcery=3, po_matce=1, po_sourozenci=["d2"]))

    def test_dvojite_jmeno_a_starsi_podoby(self):
        lidi = dict(RODINA, d7=o("Marie Anna", "Z", "1. 2. 1822", matka="anna", otec="jan"), lida=o("Lidmila", "Z", "1850"), lida2=o("Ludmila", "Z", "1852"))
        j = {x["jmeno"]: x for x in lide.spocti(lidi, {}, letos=2026)["jmena"]["zeny"]}
        self.assertEqual((j["Marie"]["pocet"], j["Anna"]["pocet"]), (2, 3))   # Marie Anna je u obou
        self.assertEqual((j["Anna"]["po_rodici"], j["Anna"]["rada"]), (2, ["anna", "d4"]))
        self.assertEqual((j["Ludmila"]["pocet"], j["Ludmila"]["podoby"]), (2, [["Lidmila", 1]]))

    def test_jedina_podoba_zustane_jako_v_zapisu(self):
        j = lide.spocti(dict(RODINA, m=o("Mariana", "Z", "1850")), {}, letos=2026)["jmena"]["zeny"]
        self.assertEqual([(x["jmeno"], x["podoby"]) for x in j if x["jmeno"].startswith("Marian")], [("Mariana", [])])

    def test_svatby_vek_rodicu_a_nejdelsi_zivot(self):
        s = lide.spocti(RODINA, {}, letos=2026)
        self.assertEqual([m["label"] for m in s["svatby"]["mesice"] if m["vals"] != [0]], ["červen"])   # jen svatba s přesným datem
        self.assertEqual([d["label"] for d in s["svatby"]["dny"] if d["vals"] != [0]], ["středa"])
        self.assertEqual(s["svatby"]["rozdily"], [])   # narození Jana neznáme
        self.assertTrue(23 < s["vek_rodicu"]["matky"] < 30)
        self.assertIsNone(s["vek_rodicu"]["otcove"])
        self.assertEqual(sum(r["vals"][1] for r in s["vek_rodicu"]["radky"]), 6)
        self.assertEqual(s["nejdele"], [dict(id="jan", vek=60)])

    def test_desetileti_i_prazdna(self):
        r = lide.spocti(RODINA, {}, letos=2026)["narozeni"]["desetileti"]
        self.assertEqual([x["label"] for x in r], ["1810–1819", "1820–1829", "1830–1839", "1840–1849"])
        self.assertEqual(r[2]["vals"], [0, 0, 0])

    def test_kdo_muze_zit_se_nepocita(self):
        s = dict(RODINA, zivy=o("Petr", "M", "1980"))
        self.assertNotIn("zivy", lide.spocti(s, {}, letos=2026)["osoby"])
        self.assertEqual(lide.spocti(s, {}, letos=2026)["skryto"], 1)
        self.assertIn("zivy", lide.spocti(s, {}, zijici=True, letos=2026)["osoby"])

    def test_provdana_dcera_se_narodila_u_rodicu(self):
        s = dict(RODINA, d4=dict(RODINA["d4"], rodina="Dvořákovi", rodne="Nováková", dolozen="1841–1845"))
        r = {x["nazev"]: x for x in lide.spocti(s, {}, letos=2026)["rodiny"]}
        self.assertEqual((r["Novákovi"]["narozeno"], r["Dvořákovi"]["narozeno"]), (6, 0))
        self.assertEqual((r["Dvořákovi"]["od"], r["Dvořákovi"]["do"]), (1841, 1845))

    def test_po_domech(self):
        """Dům se přestěhoval i s číslem: Anna žila v obou, Marie zemřela až v novém."""
        s = {k: dict(p, domy=["12"]) for k, p in RODINA.items()}
        s["anna"] = dict(s["anna"], domy=["12", "12-nove"], dolozen={"12": "1812–1820", "12-nove": "1841"},
                         svatby=[dict(datum="1812", s="jan", dum="12")])
        s["d3"] = dict(s["d3"], umrti=dict(datum="1. 1. 1820", dum="12-nove"))
        s["d4"] = dict(s["d4"], domy=["12"], svatby=[dict(datum="3. 6. 1840", s_kym="Josef Dvořák", z_domu="12-nove")])
        stary, novy = lide.spocti(s, {}, letos=2026, dum="12"), lide.jen_dum(s, "12-nove")
        self.assertEqual((stary["cisla"]["narozeni"], stary["cisla"]["umrti"], stary["cisla"]["svatby"]), (6, 2, 1))
        self.assertEqual({r["label"]: sum(r["vals"]) for r in stary["osud"]}["dospělost"], 1)   # svatba z jiného domu pořád dokládá dospělost
        self.assertEqual(sorted(novy), ["anna", "d3"])
        self.assertEqual((novy["anna"]["dolozen"], novy["anna"]["svatby"]), ("1841", []))
        self.assertNotIn("dum", novy["d3"]["narozeni"])
        self.assertEqual(lide.kontrola(s, {}, {"12", "12-nove"}, set()), ([], []))

    def test_malo_lidi(self):
        self.assertIsNone(lide.spocti({"jan": RODINA["jan"]}, {}))

    def test_kontrola(self):
        spatne = {"a": dict(jmeno="A", pohlavi="F", matka="x", r=["neni"], narozeni=dict(datum="1800", dum="99")),
                  "b": dict(jmeno="B", pohlavi="M", narozeni=dict(datum="1800"), umrti=dict(datum="1790"), barva=1)}
        err = "\n".join(lide.kontrola(spatne, {"p": dict(rok="1880", zvirata={"velbloud": 1})}, {"12"}, set())[0])
        for text in ("pohlavi", "matka „x“", "zápis „neni“", "dům „99“", "úmrtí je před", "barva", "velbloud"):
            self.assertIn(text, err)
        self.assertEqual(lide.kontrola(RODINA, {}, {"12"}, set()), ([], []))


class NaWebu(Projekt):
    def pis(self, nazev, data):
        with open(self.path("data", nazev), "w", encoding="utf-8") as f:
            f.write(data if isinstance(data, str) else json.dumps(data, ensure_ascii=False))

    def site(self):
        p = self.nastroj("export_web.py")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        return json.loads(self.text("web", "src", "data", "site.json"))

    def test_bez_dat_se_nic_nezmeni(self):
        self.pis("domy.py", DOMY.replace(', r=["lhota_scitani_cp12_1890"]', ""))
        s = self.site()
        self.assertNotIn("lide", s)
        self.assertNotIn("navic", s["config"].get("menu") or {})

    def test_s_daty_pribudou_stranky(self):
        self.pis("domy.py", DOMY.replace(', r=["lhota_scitani_cp12_1890"]', ""))
        self.pis("lide.json", RODINA)
        self.pis("web.json", {"nazev": "x", "lide": {"poznamky": {"matky": "Obě Anny."}}})
        s = self.site()
        self.assertEqual([x["url"] for x in s["config"]["menu"]["navic"]], ["/jmena/", "/statistiky/"])
        self.assertEqual(s["lide"]["poznamky"], {"matky": "Obě Anny."})
        self.assertIn("6 dětí", self.nastroj("lide.py").stdout)

    def test_podle_domu_ma_kazdy_dum_vlastni_stranky(self):
        self.pis("domy.py", DOMY.replace(', r=["lhota_scitani_cp12_1890"]', ""))
        druhy = {f"x{k}": json.loads(json.dumps(p).replace('"dum": "12"', '"dum": "7"').replace('"jan"', '"xjan"').replace('"anna"', '"xanna"').replace('"d4"', '"xd4"'))
                 for k, p in RODINA.items()}
        vsichni = {**{k: dict(p, domy=["12"]) for k, p in RODINA.items()}, **{k: dict(p, domy=["7"]) for k, p in druhy.items()}}
        self.pis("lide.json", vsichni)
        self.pis("web.json", {"nazev": "x", "hlavni_dum": "12", "lide": {"podle_domu": True, "poznamky": {"matky": "A"}, "poznamky_domu": {"7": {"matky": "B"}}}})
        s = self.site()
        self.assertEqual((s["lide"]["dum"], s["lide"]["cisla"]["narozeni"], s["lide"]["poznamky"]), ("12", 6, {"matky": "A"}))
        self.assertEqual([(v["dum"], v["cisla"]["narozeni"], v["poznamky"]) for v in s["lide_domy"]], [("7", 6, {"matky": "B"})])

        self.pis("web.json", {"nazev": "x", "hlavni_dum": "12", "lide": {"podle_domu": ["12"]}})
        s = self.site()   # jen vybrané domy
        self.assertEqual((s["lide"]["dum"], s["lide"]["cisla"]["narozeni"], s.get("lide_domy") or []), ("12", 6, []))

    def test_zapis_a_kontrola(self):
        self.pis("domy.py", DOMY.replace(', r=["lhota_scitani_cp12_1890"]', ""))
        p = self.nastroj("zapis.py", "lide", "jan", "-", vstup=json.dumps({"jmeno": "Jan", "pohlavi": "X"}))
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn("pohlavi musí být", self.nastroj("kontrola.py").stdout)


if __name__ == "__main__":
    unittest.main()
