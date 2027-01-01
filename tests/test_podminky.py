"""Testy podmínek portálů (podminky.py, podminky.json): zákaz stahování v slusne.py a posouzení obrázků. Bez internetu."""
import json, os, shutil, sys, tempfile, unittest

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "dejiny-domu", "tools")
sys.path.insert(0, TOOLS)
import podminky, slusne  # noqa: E402


class PodminkyTest(unittest.TestCase):

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        os.environ["SLUSNE_DIR"] = os.path.join(self.tmp, "slusne")
        os.makedirs(os.path.join(self.tmp, "data"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def data(self, name, obsah):
        with open(os.path.join(self.tmp, "data", name), "w", encoding="utf-8") as f:
            json.dump(obsah, f, ensure_ascii=False)

    def test_json_je_platny(self):
        p = podminky.portaly()
        self.assertIn("digi.ceskearchivy.cz", p)
        for host, x in p.items():
            self.assertIn(x["vyrez"], podminky.VYREZ, host)
            self.assertIsInstance(x["dotazy"], bool, host)
            self.assertIsInstance(x["obrazky"], bool, host)

    def test_zakazany_portal_zastavi_slusne(self):
        with self.assertRaises(podminky.Zakazano) as e:
            slusne.pockej("digi.ceskearchivy.cz", "dotaz")
        self.assertIn("PODMÍNKY", str(e.exception))

    def test_za_opava_skriptum_nic(self):   # od 11/2026 obrázkový server skriptům 503, prohlížeči ne
        for host in ("digi.archives.cz", "images.archives.cz"):
            for co in ("dotaz", "obr"):
                with self.assertRaises(podminky.Zakazano):
                    slusne.pockej(host, co)

    def test_soa_praha_hledani_ano_snimky_ne(self):   # 11/2026 archiv omezil nástroje, stránka snímku /d/ ani /a/ ne
        slusne.pockej("https://ebadatelna.soapraha.cz/pages/MatrikaPage/matrikaId/1", "dotaz")   # neskončí
        for url, co in (("https://ebadatelna.soapraha.cz/d/1/2", "dotaz"), ("https://ebadatelna.soapraha.cz/a/1/2", "dotaz"),
                        ("https://ebadatelna.soapraha.cz/scan/1.jpg", "obr")):
            with self.assertRaises(podminky.Zakazano):
                slusne.pockej(url, co)

    def test_mza_dotazy_ano_snimky_ne(self):
        slusne.pockej("www.mza.cz", "dotaz")   # neskončí
        with self.assertRaises(podminky.Zakazano):
            slusne.pockej("www.mza.cz", "obr")

    def test_stranka_knihy_mza_neni_snimek(self):
        self.assertEqual(slusne.druh("/actapublica/matrika/detail/3090?image=2160-00010.jp2"), "dotaz")
        self.assertEqual(slusne.druh("/x/snimek.jpg"), "obr")
        self.assertEqual(slusne.druh("/fcgi-bin/iipsrv.fcgi?IIIF=a.jp2/full/full/0/default.jpg"), "obr")

    def test_archive_org_stahovat_ano_zverejnit_se_souhlasem(self):   # podmínky 31. 12. 2014, robots.txt 25. 11. 2026
        for host in ("archive.org", "https://www.archive.org/details/x"):
            slusne.pockej(host, "dotaz")   # neskončí
            slusne.pockej(host, "obr")
            self.assertEqual(podminky.pravidlo(host)["vyrez"], "souhlas")

    def test_neznamy_portal_projde(self):
        slusne.pockej("example.org", "dotaz")

    def test_vyjimka_podle_textu(self):
        self.assertEqual(podminky.pravidlo("https://ags.cuzk.gov.cz/archiv/")["vyrez"], "ano")
        self.assertEqual(podminky.pravidlo("https://ags.cuzk.gov.cz/archiv/", "Indikační skica")["vyrez"], "souhlas")

    def test_digitalniknihovna_knihovna_podle_cesty(self):   # #76: klient MZK ukazuje i Krameria jiných knihoven
        self.assertEqual(podminky.pravidlo("https://www.digitalniknihovna.cz/mzk/uuid/uuid:1")["nazev"], "Kramerius MZK")
        jina = podminky.pravidlo("https://www.digitalniknihovna.cz/kkkv/view/uuid:1")
        self.assertNotEqual(jina["nazev"], "Kramerius MZK")
        self.assertEqual((jina["obrazky"], jina["vyrez"]), (False, "souhlas"))

    def test_posouzeni_obrazku(self):
        self.data("svazky.json", {})
        self.data("zaznamy.json", [
            {"klic": "a", "svazek": "s", "odkaz": "https://www.mza.cz/actapublica/matrika/detail/1"},
            {"klic": "b", "svazek": "s", "odkaz": "https://www.mza.cz/actapublica/matrika/detail/1", "souhlas": "MZA, 1. 1. 2027"},
            {"klic": "c", "svazek": "s", "odkaz": "https://aron.vychodoceskearchivy.cz/apu/1"}])
        self.data("dokumenty.json", [{"img": "foto"}])
        self.assertEqual(podminky.posoud_obrazek(self.tmp, "a")[0], "souhlas")
        self.assertEqual(podminky.posoud_obrazek(self.tmp, "b")[0], "ok")
        self.assertEqual(podminky.posoud_obrazek(self.tmp, "c")[0], "ok")
        self.assertEqual(podminky.posoud_obrazek(self.tmp, "foto")[0], "ok")   # vlastní fotka bez odkazu
        self.assertEqual(podminky.posoud_obrazek(self.tmp, "nic")[0], "pozor")

    def test_data_cte_kazdy_soubor_jednou(self):   # export posuzuje stovky obrázků nad týmiž daty
        self.data("svazky.json", {})
        self.data("zaznamy.json", [{"klic": "a", "svazek": "s", "odkaz": "https://www.mza.cz/actapublica/matrika/detail/1"}])
        self.data("mapy.json", [])
        self.data("dokumenty.json", [])
        puvodni, volani = podminky.json.load, []
        podminky.json.load = lambda f: volani.append(f.name) or puvodni(f)
        try:
            for _ in range(50):
                podminky.posoud_obrazek(self.tmp, "nic")
        finally:
            podminky.json.load = puvodni
        self.assertEqual(len(volani), 4)

    def test_data_po_zmene_souboru_cte_znovu(self):
        self.data("svazky.json", {})
        self.data("zaznamy.json", [{"klic": "a", "svazek": "s", "odkaz": "https://www.mza.cz/actapublica/matrika/detail/1"}])
        self.assertEqual(podminky.posoud_obrazek(self.tmp, "a")[0], "souhlas")
        p = os.path.join(self.tmp, "data", "zaznamy.json")
        pred = os.path.getsize(p)
        self.data("zaznamy.json", [{"klic": "b", "svazek": "s", "odkaz": "https://www.mza.cz/actapublica/matrika/detail/1"}])
        self.assertEqual(os.path.getsize(p), pred)   # stejná délka: změnu pozná jen podle času a inode
        st = os.stat(p)
        os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns + 10**9))
        self.assertEqual(podminky.posoud_obrazek(self.tmp, "a")[0], "pozor")   # zápis „a“ už v datech není

    def test_odkaz_bez_hostitele(self):   # #25: odkaz na stránku vlastního webu shodil export i kontrolu
        for adresa in ("/obec/", "//", "//obec/", "https://", " /zdroj/x/ "):
            self.assertEqual(podminky.host_z(adresa), "", adresa)
            self.assertIsNone(podminky.pravidlo(adresa), adresa)
        self.data("svazky.json", {})
        self.data("zaznamy.json", [])
        self.data("dokumenty.json", [{"img": "web", "url": "/obec/"}, {"img": "cdn", "url": "//obec/"},
                                          {"img": "mezera", "url": " /obec/"}])
        self.assertEqual(podminky.posoud_obrazek(self.tmp, "web"), ("ok", "odkaz na stránku vlastního webu (vlastní materiál)"))
        self.assertEqual(podminky.posoud_obrazek(self.tmp, "cdn")[0], "pozor")   # //… vede na cizí server
        self.assertEqual(podminky.posoud_obrazek(self.tmp, "mezera")[0], "ok")

    def test_lomitko_zpet_neni_vlastni_web(self):   # #62: prohlížeč čte /\… a /<tab>/… jako //…, cizí server
        self.data("svazky.json", {})
        self.data("zaznamy.json", [])
        self.data("dokumenty.json", [{"img": "zpet", "url": "/\\cizi.example/f.jpg"}, {"img": "tab", "url": "/\t/cizi.example/f.jpg"}])
        for klic in ("zpet", "tab"):
            stav, zprava = podminky.posoud_obrazek(self.tmp, klic)
            self.assertEqual(stav, "pozor", klic)
            self.assertIn("portál cizi.example v tabulce", zprava, klic)   # host, na který odkaz opravdu vede

    def doplnek(self, portaly):
        self.data("podminky_projekt.json", {"portaly": portaly})
        self.addCleanup(setattr, podminky, "PROJEKT", podminky.PROJEKT)
        self.addCleanup(setattr, podminky, "_doplnky", None)
        podminky.PROJEKT, podminky._doplnky = os.path.join(self.tmp, "data", "podminky_projekt.json"), None

    def test_doplnek_projektu_plati_pro_neznamy_portal(self):
        self.doplnek({"archiv.example": {"nazev": "Smyšlený archiv", "dotazy": False, "obrazky": False, "vyrez": "neresi"}})
        self.assertEqual(podminky.pravidlo("https://www.archiv.example/details/x")["nazev"], "Smyšlený archiv")
        with self.assertRaises(podminky.Zakazano):
            slusne.pockej("archiv.example", "dotaz")

    def test_doplnek_neuvolni_pravidlo_skillu(self):   # projekt nesmí povolit, co archiv zakazuje
        self.doplnek({"www.digi.ceskearchivy.cz": {"nazev": "x", "dotazy": True, "obrazky": True, "vyrez": "ano"},
                      "spatny.cz": {"nazev": "y", "vyrez": "mozna"}})
        self.assertEqual(podminky.pravidlo("digi.ceskearchivy.cz")["vyrez"], "souhlas")
        self.assertIsNone(podminky.pravidlo("spatny.cz"))
        self.assertEqual([h for h, _ in podminky.doplnky()[1]], ["www.digi.ceskearchivy.cz", "spatny.cz"])

    def skill_zna(self, polozka):   # smyšlený portál v tabulce skillu, jako by ho přidala nová verze
        self.addCleanup(setattr, podminky, "_tabulka_skillu", None)
        podminky._tabulka_skillu = {"mapy.archiv.example": polozka}

    def test_prisnejsi_doplnek_plati_i_u_portalu_skillu(self):   # #97: nová verze skillu nesmí zápis projektu uvolnit
        self.skill_zna({"nazev": "Skill", "dotazy": True, "obrazky": True, "vyrez": "ano",
                        "vyjimky": [{"obsahuje": "/volne/", "vyrez": "neresi"}]})
        self.doplnek({"www.mapy.archiv.example": {"nazev": "Projekt", "obrazky": False, "vyrez": "souhlas"}})
        p = podminky.pravidlo("https://mapy.archiv.example/x")
        self.assertEqual((p["nazev"], p["vyrez"], p["dotazy"], p["obrazky"]), ("Skill", "souhlas", True, False))
        self.assertEqual(podminky.pravidlo("https://mapy.archiv.example/volne/x")["vyrez"], "souhlas")   # výjimka skillu taky ne
        self.assertEqual(podminky.doplnky()[1], [])

    def test_volnejsi_doplnek_u_portalu_skillu_se_nepouzije(self):
        self.skill_zna({"nazev": "Skill", "dotazy": False, "obrazky": True, "vyrez": "souhlas"})
        self.doplnek({"mapy.archiv.example": {"nazev": "Projekt", "dotazy": True, "vyrez": "ano"}})
        p = podminky.pravidlo("mapy.archiv.example")
        self.assertEqual((p["vyrez"], p["dotazy"], p["obrazky"]), ("souhlas", False, True))
        self.assertEqual([h for h, _ in podminky.doplnky()[1]], ["mapy.archiv.example"])

    def test_prisnejsi_vyjimka_projektu_plati_i_u_portalu_skillu(self):   # #131: nahoře stejné, přísnější jen výjimka
        self.skill_zna({"nazev": "Skill", "vyrez": "ano"})
        self.doplnek({"mapy.archiv.example": {"nazev": "Projekt", "vyrez": "ano",
                                              "vyjimky": [{"obsahuje": "/Sbirka-X/", "vyrez": "souhlas"}]}})
        self.assertEqual(podminky.pravidlo("https://mapy.archiv.example/sbirka-x/1")["vyrez"], "souhlas")
        self.assertEqual(podminky.pravidlo("https://mapy.archiv.example/jine/1")["vyrez"], "ano")
        self.assertEqual(podminky.doplnky()[1], [])

    def test_volnejsi_vyjimka_projektu_skill_neuvolni(self):
        self.skill_zna({"nazev": "Skill", "vyrez": "souhlas"})
        self.doplnek({"mapy.archiv.example": {"nazev": "Projekt", "vyrez": "souhlas",
                                              "vyjimky": [{"obsahuje": "/volne/", "vyrez": "ano"}]}})
        self.assertEqual(podminky.pravidlo("https://mapy.archiv.example/volne/1")["vyrez"], "souhlas")
        self.assertEqual([h for h, _ in podminky.doplnky()[1]], ["mapy.archiv.example"])

    def test_www_i_bez_nej_plati_prisnejsi(self):
        self.skill_zna({"nazev": "Skill", "vyrez": "ano"})
        prisny, mirny = {"nazev": "A", "vyrez": "ne"}, {"nazev": "B", "vyrez": "souhlas"}
        for zapis in ({"www.mapy.archiv.example": prisny, "mapy.archiv.example": mirny},
                      {"www.mapy.archiv.example": mirny, "mapy.archiv.example": prisny}):
            self.doplnek(zapis)
            self.assertEqual(podminky.pravidlo("mapy.archiv.example")["vyrez"], "ne")

    def test_vadna_vyjimka_projektu_se_ohlasi(self):
        for vyjimky in ({"obsahuje": "/x/"}, [{"vyrez": "ne"}], [{"obsahuje": "/x/", "vyrez": "mozna"}]):
            self.doplnek({"archiv.example": {"nazev": "x", "vyrez": "ano", "vyjimky": vyjimky}})
            self.assertEqual([h for h, _ in podminky.doplnky()[1]], ["archiv.example"], vyjimky)

    def test_odkaz_z_arolsen_ma_pravidlo(self):   # nástroj vypisuje odkaz na web, ne na server s daty
        import arolsen
        self.assertEqual(podminky.pravidlo(arolsen.odkaz(1))["vyrez"], "souhlas")
        self.assertEqual(podminky.pravidlo(arolsen.SERVER)["vyrez"], "souhlas")


if __name__ == "__main__":
    unittest.main()
