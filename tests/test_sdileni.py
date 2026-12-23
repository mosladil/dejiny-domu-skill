"""Testy sdileni.py bez sítě: knihy z adres, odhad snímku, body a zápisy z dat projektu, fronta, souhlas.
Převzato ze skillu rodokmen (sarsonj/rodokmen-skill#185); navíc body sčítání a pozemkových knih a souhlas „jen mapa“."""
import contextlib, io, json, os, shutil, sys, tempfile, unittest

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "dejiny-domu", "tools")
sys.path.insert(0, TOOLS)
import sdileni  # noqa: E402

PF = "https://www.portafontium.eu/register/soap-pn/kozlany-22"


class SdileniTest(unittest.TestCase):

    def setUp(self):
        self.puvodni = os.getcwd()
        self.projekt = tempfile.mkdtemp(prefix="sdileni_test_")
        os.makedirs(os.path.join(self.projekt, "data"))
        self.cesty = {k: getattr(sdileni, k) for k in ("ROOT", "DATA", "NASTAVENI", "FRONTA", "NAVRH", "KLIC_SCHRANKY", "index_knihy")}
        sdileni.ROOT = self.projekt
        sdileni.DATA = os.path.join(self.projekt, "data")
        sdileni.NASTAVENI = os.path.join(sdileni.DATA, "sdileni.json")
        sdileni.FRONTA = os.path.join(self.projekt, "pracovni", "sdileni", "body.jsonl")
        sdileni.NAVRH = os.path.join(self.projekt, "pracovni", "sdileni")
        sdileni.KLIC_SCHRANKY = os.path.join(self.projekt, "config", "sdileni_klic")   # ne do ~/.config
        self.index({})   # bez sítě
        d = sdileni.DATA
        json.dump({"pf_k22": {"url": PF, "svazek": "Kožlany 22, Matrika zemřelých"},
                   "aron_x": {"url": "https://aron.vychodoceskearchivy.cz/apu/x"}}, open(f"{d}/svazky.json", "w"))
        json.dump([{"klic": "stary", "svazek": "pf_k22", "snimek": 74, "druh": "Z", "datum": "17. 1. 1918"},
                   {"klic": "mlady", "svazek": "pf_k22", "snimek": 140, "druh": "Z", "datum": "3. 2. 1960"},
                   {"klic": "aron", "svazek": "aron_x", "snimek": 5, "druh": "N", "datum": "1. 1. 1800"},
                   {"klic": "scitani", "svazek": "pf_k22", "snimek": 9, "druh": "S", "datum": "1880"}],
                  open(f"{d}/zaznamy.json", "w"))
        json.dump({"stary": {"orig": "…"}, "mlady": {"orig": "…"}, "scitani": {"orig": "…"}}, open(f"{d}/prepisy.json", "w"))

    def tearDown(self):
        for k, v in self.cesty.items():
            setattr(sdileni, k, v)
        sdileni.slozky_indexu.cache_clear()
        os.chdir(self.puvodni)
        shutil.rmtree(self.projekt, ignore_errors=True)

    def index(self, knihy):
        """Podstrčí seznam knih indexu: {(archiv, složka): url}."""
        sdileni.index_knihy = lambda: {f"{a}/{s}": {"archiv": a, "kniha": s, "url": url} for (a, s), url in knihy.items()}
        sdileni.slozky_indexu.cache_clear()

    def test_kniha_z_url(self):
        self.assertEqual(sdileni.kniha_z_url(PF), ("soa-plzen", "portafontium", "kozlany-22"))
        self.assertEqual(sdileni.kniha_z_url("https://ebadatelna.soapraha.cz/pages/MatrikaPage/matrikaId/4888"),
                         ("soa-praha", "soapraha", "4888"))
        self.assertEqual(sdileni.kniha_z_url("https://ebadatelna.soapraha.cz/d/11973/15")[2], "11973")
        self.assertEqual(sdileni.kniha_z_url("https://katalog.ahmp.cz/pragapublica/permalink?xid=144286C6CCB648968F0C7879316827D0"),
                         ("ahmp", "ahmp", "144286C6CCB648968F0C7879316827D0"))
        self.assertEqual(sdileni.kniha_indexu(("ahmp", "ahmp", "144286C6CCB648968F0C7879316827D0")), "144286c6")   # index: 8 znaků
        self.assertEqual(sdileni.kniha_indexu(("za-opava", "zaopava", "be8ab328-f13c-102f-8255-0050568c0263")), "be8ab328")
        self.assertEqual(sdileni.kniha_indexu(("soa-zamrsk", "vca", "002dab6e-b678-4d6c-951d-88b48a88a844")), "002dab6e")
        self.assertEqual(sdileni.kniha_indexu(("soa-trebon", "soatrebon", "10374")), "10374")
        self.assertIsNone(sdileni.kniha_z_url("https://aron.vychodoceskearchivy.cz/apu/abc"))
        self.assertIsNone(sdileni.kniha_z_url("https://www.mza.cz/actapublica/"))

    def test_kniha_z_url_dalsi_archivy(self):
        # archivy, které sběrná schránka mapy přijímá od mapa-matrik#121; index matrik z nich má všechny kromě Litoměřic (mapa-matrik#163)
        for url, cekam in [
            ("https://digi.ceskearchivy.cz/127297", ("soa-trebon", "soatrebon", "127297")),
            ("https://digi.ceskearchivy.cz/DA?lang=cs&id=123456&page=65", ("soa-trebon", "soatrebon", "123456")),
            ("https://www.mza.cz/actapublica/matrika/detail/3877", ("mza-brno", "mza", "3877")),
            ("https://digi.archives.cz/da/permalink?xid=30C10FB1ABF54A70AC9B3E54E52E3FD9", ("za-opava", "zaopava", "30c10fb1-abf5-4a70-ac9b-3e54e52e3fd9")),
            ("https://digi.archives.cz/da/permalink?xid=be930f8c-f13c-102f-8255-0050568c0263",   # mapa má xid s pomlčkami
             ("za-opava", "zaopava", "be930f8c-f13c-102f-8255-0050568c0263")),
            ("https://digi.archives.cz/da/permalink/be8ab328-f13c-102f-8255-0050568c0263",   # permalink, který dává badatelna
             ("za-opava", "zaopava", "be8ab328-f13c-102f-8255-0050568c0263")),
            ("https://digi.archives.cz/da/vysledekDetail/30C10FB1ABF54A70AC9B3E54E52E3FD9", ("za-opava", "zaopava", "30c10fb1-abf5-4a70-ac9b-3e54e52e3fd9")),
            ("https://digi.archives.cz/da/permalink?xid=29e3f91ac933f2f4:-2641c770:149084a24a7:-7faf&actualDetailTab=attachmentsImg",
             ("za-opava", "zaopava", "29e3f91ac933f2f4:-2641c770:149084a24a7:-7faf")),
            ("https://digi.archives.cz/da/entityDetail/be88112c-f13c-102f-8255-0050568c0263", ("za-opava", "zaopava", "be88112c-f13c-102f-8255-0050568c0263")),
            ("https://digi.archives.cz/da/permalink?xid=29e3f91ac933f2f4%3A-2641c770%3A149084a24a7%3A-7faf",
             ("za-opava", "zaopava", "29e3f91ac933f2f4:-2641c770:149084a24a7:-7faf")),
            ("https://digi.soalitomerice.cz/da/permalink?xid=6e4224c5253a499fa16337279f1a0daf", None),   # jen podle signatury svazku
            ("https://aron.vychodoceskearchivy.cz/apu/1b2c3d4e-0000-4a5b-8c9d-0123456789ab",
             ("soa-zamrsk", "vca", "1b2c3d4e-0000-4a5b-8c9d-0123456789ab")),
            ("https://katalog.ahmp.cz/pragapublica/permalink?xid=168D806EE15440A2BA47401D7F3EAA53&scan=1", ("ahmp", "ahmp", "168D806EE15440A2BA47401D7F3EAA53")),
            ("https://digi.ahmp.cz/pragapublica/permalink/168D806EE15440A2BA47401D7F3EAA53/ebb6aac847754e21b6d49b68b20ee5f7",   # nový katalog 11/2026
             ("ahmp", "ahmp", "168D806EE15440A2BA47401D7F3EAA53")),
        ]:
            self.assertEqual(sdileni.kniha_z_url(url), cekam, url)
        # index má knihy Zámrsku a Opavy pod prvními 8 znaky xid, MZA a Třeboň pod číslem z adresy
        self.assertEqual(sdileni.kniha_indexu(("soa-zamrsk", "vca", "1b2c3d4e-0000-4a5b-8c9d-0123456789ab")), "1b2c3d4e")
        self.assertEqual(sdileni.kniha_indexu(("mza-brno", "mza", "3877")), "3877")

    def test_kniha_indexu_podle_adresy(self):
        opava = sdileni.kniha_z_url("https://digi.archives.cz/da/permalink?xid=30c10fb1abf54a70ac9b3e54e52e3fd9")
        starsi = sdileni.kniha_z_url("https://digi.archives.cz/da/permalink?xid=29e3f91ac933f2f4:2c7af293:146ec53500c:-7ed6")
        # kniha, kterou index nemá: jméno podle id, minus počitadla zůstává
        self.assertEqual((sdileni.kniha_indexu(opava), sdileni.kniha_indexu(starsi)), ("30c10fb1", "146ec53500c--7ed6"))
        # kniha, kterou index má pod signaturou, i když ji jeho url píše v jiném tvaru
        self.index({("zaopava", "ol-i-1"): "https://digi.archives.cz/da/permalink/30c10fb1-abf5-4a70-ac9b-3e54e52e3fd9",
                    ("zaopava", "ch-iii-15"): "https://digi.archives.cz/da/permalink?xid=29e3f91ac933f2f4:2c7af293:146ec53500c:-7ed6",
                    ("zayt", "x"): ""})
        self.assertEqual((sdileni.kniha_indexu(opava), sdileni.kniha_indexu(starsi)), ("ol-i-1", "ch-iii-15"))
        # dvě složky se stejnou adresou: kniha, ne její oddíl
        self.index({("portafontium", "kozlany-22"): PF, ("portafontium", "kozlany-22-zo"): PF})
        self.assertEqual(sdileni.kniha_indexu(sdileni.kniha_z_url(PF)), "kozlany-22")

    def test_trvaly_odkaz(self):
        zaklad = "https://digi.archives.cz/da/"
        for url, cekam in [
            (zaklad + "vysledekDetail/7909cb12e291431a8ebe6b978debbfb3", zaklad + "permalink/7909cb12e291431a8ebe6b978debbfb3"),
            (zaklad + "vysledekDetail/29e3f91ac933f2f4:2c7af293:146ec53500c:-7ed6?x=1",
             zaklad + "permalink?xid=29e3f91ac933f2f4:2c7af293:146ec53500c:-7ed6"),
            (PF, PF), (None, None),
        ]:
            self.assertEqual(sdileni.trvaly_odkaz(url), cekam)

    def test_starsi_id_schrankou_ne(self):
        # schránka by kvůli dvojtečkám v id odmítla celou dávku; bod zůstane k odeslání pod účtem GitHub
        url = "https://digi.archives.cz/da/permalink?xid=29e3f91ac933f2f4:2c7af293:146ec53500c:-7ed6"
        json.dump({"op": {"url": url, "svazek": "Lhota 1, N 1800–1810"}}, open(f"{sdileni.DATA}/svazky.json", "w"))
        body = [{"svazek": "op", "scan": 4, "type": "N", "year": 1801}]
        self.assertEqual(sdileni.odeslat_schrankou({}, body, lambda b: b["svazek"], False), ([], []))
        self.assertEqual(sdileni.soubor_mapy(sdileni.kniha_z_url(url)), "29e3f91ac933f2f4_2c7af293_146ec53500c_-7ed6.json")

    def test_rozsah_knihy(self):
        self.assertEqual(sdileni.rozsah_knihy("Beroun 52, N 1900–1905"), {"N": "1900–1905"})
        self.assertEqual(sdileni.rozsah_knihy("Matrika N, O, Z Rynárec 1757–1849, kniha 2"),
                         {"N": "1757–1849", "O": "1757–1849", "Z": "1757–1849"})
        self.assertEqual(sdileni.rozsah_knihy("Matrika narozených Rynárec 1842-1857, kniha 6"), {"N": "1842–1857"})
        self.assertEqual(sdileni.rozsah_knihy("Dolní Kounice, narození a oddaní 1676–1758, zemřelí 1686–1758"), {})  # dva rozsahy
        self.assertEqual(sdileni.rozsah_knihy("127 1840-1881"), {})                  # druh neznámý
        self.assertEqual(sdileni.rozsah_knihy("Kožlany 22, Matrika zemřelých"), {})  # bez let

    def test_podpis_knihy(self):
        # schránka z podpisu odvodí farnost (ořízne číslo na konci), proto „Farnost číslo“
        for popis, cekam in [
            ("Beroun 52, N 1900–1905", "Beroun 52"),
            ("Matrika Trhové Sviny 9, N 1846-1859", "Trhové Sviny 9"),
            ("Trhové Sviny 21 1874-1911", "Trhové Sviny 21"),
            ("Matrika narozených Rynárec 1842–1857, kniha 6 (Pavlov a další obce)", "Rynárec 6"),
            ("Matrika N, O, Z Rynárec 1757–1849, kniha 2 (celá farnost)", "Rynárec 2"),
            ("Matrika N 1805–1837 Svatoslav (Radoškov sn. 57–95)", "Svatoslav"),
            ("Matrika O 1841–1896 Dolní Loučky", "Dolní Loučky"),
            ("Neslovice, narození 1784–1855 (kniha 1413), oddíl Hlína snímky 88–136", "Neslovice 1413"),
        ]:
            self.assertEqual(sdileni.podpis_knihy(popis), cekam, popis)

    def test_schranka_posle_rozsah_knihy(self):
        json.dump({"eb": {"url": "https://ebadatelna.soapraha.cz/d/14161/", "svazek": "Beroun 52, N 1900–1905", "snimku": 408},
                   "tr": {"url": "https://digi.ceskearchivy.cz/127297", "svazek": "Rynárec 7, N 1857–1872"}},
                  open(f"{sdileni.DATA}/svazky.json", "w"))
        poslano = []

        class Odpoved:
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def read(self): return b'{"mapa": null, "index": null}'
        puvodni = sdileni.urllib.request.urlopen, sdileni.brzda
        sdileni.urllib.request.urlopen = lambda req, timeout: poslano.append(json.loads(req.data)) or Odpoved()
        sdileni.brzda = lambda url: None
        try:
            body = [{"svazek": "eb", "scan": 40, "type": "N", "year": 1902}, {"svazek": "tr", "scan": 9, "type": "N", "year": 1860}]
            b, _ = sdileni.odeslat_schrankou(sdileni.nastaveni(), body, lambda x: x["svazek"], False)
        finally:
            sdileni.urllib.request.urlopen, sdileni.brzda = puvodni
        self.assertEqual(b, ["eb", "tr"])
        eb, tr = poslano[0]["body"]
        self.assertEqual(eb["records"], {"N": "1900–1905"})          # Beroun 52 pak mapa najde i pro rok 1904
        self.assertEqual((tr["archive"], tr["portal_id"], tr["url"], tr["signature"]),
                         ("soa-trebon", "127297", "https://digi.ceskearchivy.cz/127297", "Rynárec 7"))
        self.assertEqual(poslano[0]["nastroj"], "dejiny-domu/sdileni.py")
        self.assertRegex(poslano[0]["klic"], r"^[A-Za-z0-9_-]{32,128}$")   # pseudonym přispěvatele (schranka/README.md)
        self.assertEqual(sdileni.klic_schranky(), poslano[0]["klic"])      # klíč se vytvoří jednou

    def test_zapisy_jen_z_archivu_indexu(self):
        json.dump({"tr": {"url": "https://digi.ceskearchivy.cz/127297", "svazek": "Rynárec 2, N, O, Z 1757–1849"},
                   "lt": {"url": "https://digi.soalitomerice.cz/da/permalink?xid=6e4224c5253a499fa16337279f1a0daf", "svazek": "N 1790–1810", "signatura": "162/5", "farnost": "Horní Lhota"}},
                  open(f"{sdileni.DATA}/svazky.json", "w"))
        json.dump([{"klic": "t1", "svazek": "tr", "snimek": 12, "druh": "N", "datum": "1. 1. 1800"},
                   {"klic": "l1", "svazek": "lt", "snimek": 7, "druh": "N", "datum": "2. 2. 1800"}], open(f"{sdileni.DATA}/zaznamy.json", "w"))
        json.dump({"t1": {"orig": "…"}, "l1": {"orig": "…"}}, open(f"{sdileni.DATA}/prepisy.json", "w"))
        b, z, mimo, _ = sdileni.nove()
        # bod do mapy z obou, zápis do indexu jen z Třeboně (Litoměřice index nemá)
        self.assertEqual(([x["svazek"] for x in b], [x["klic"] for x in z], mimo), (["tr", "lt"], ["t1"], set()))

    def test_kniha_litomeric_podle_signatury(self):
        uvod = "https://digi.soalitomerice.cz/digitalnibadatelna/"
        obrazek = "https://images.soalitomerice.cz/x/dao/images/1/6e4224c5-253a-499f-a163-37279f1a0daf.jpg"
        archiv = "SOA Litoměřice, Sbírka matrik, Farní úřad Horní Lhota"
        for s, cekam in [
            ({"url": uvod, "archiv": archiv, "svazek": "Narození 1784–1801, sign. 162/2, inv. 90; Lhota snímky 60–70"}, "162-2"),
            ({"url": obrazek, "signatura": "L11/14", "farnost": "Horní Lhota"}, "L11-14"),
            ({"url": uvod + "entityDetail/1", "archiv": archiv, "signatura": "L20/C"}, "L20-C"),
            ({"url": uvod, "archiv": archiv, "svazek": "Urbář 1673 (inv. 378/a)"}, None),         # bez signatury
            ({"url": uvod, "svazek": "Narození 1784–1801, sign. 162/2"}, None),                    # bez farnosti
            ({"url": PF, "signatura": "162/2", "farnost": "Horní Lhota"}, "kozlany-22"),           # jiný archiv podle adresy
        ]:
            k = sdileni.kniha_ze_svazku(s)
            self.assertEqual(k and k[2], cekam, s)
        self.assertIsNone(sdileni.kniha_ze_svazku(None))
        s = {"url": obrazek, "archiv": archiv, "svazek": "Narození 1784–1801, sign. 162/2, Lhota, Dolní Lhota"}
        self.assertEqual(sdileni.podpis_a_farnost(sdileni.kniha_ze_svazku(s), s), ("162/2", "Horní Lhota"))
        for url, cekam in [(obrazek, uvod), (uvod + "vysledekDetail/1:2:3:-4", uvod), (uvod + "entityDetail/1", uvod + "entityDetail/1")]:
            self.assertEqual(sdileni.trvaly_odkaz(url), cekam)

    def test_prehled_litomerice_bez_signatury(self):
        uvod = "https://digi.soalitomerice.cz/digitalnibadatelna/"
        json.dump({"lt": {"url": uvod, "svazek": "Narození 1784–1801"}, "urbar": {"url": uvod, "svazek": "Urbář 1673"}},
                  open(f"{sdileni.DATA}/svazky.json", "w"))
        json.dump([{"klic": "a", "svazek": "lt", "snimek": 7, "druh": "N", "datum": "1800"},
                   {"klic": "b", "svazek": "urbar", "snimek": 7, "druh": "G", "datum": "1673"}], open(f"{sdileni.DATA}/zaznamy.json", "w"))
        vystup = io.StringIO()
        with contextlib.redirect_stdout(vystup):
            sdileni.prehled()
        radky = vystup.getvalue().splitlines()
        self.assertTrue(any("chybí signatura" in r and r.endswith(": lt") for r in radky), radky)
        self.assertTrue(any("nepodporujeme: urbar)" in r for r in radky), radky)

    def test_cislo_domu(self):
        self.assertEqual(sdileni.cislo_domu("Sčítání lidu 1900, Lniště čp. 17 – hospodář a bratři"), "17")
        self.assertEqual(sdileni.cislo_domu("Sčítání lidu 1921, Horní Lhota č. 4, byt 1"), "4")
        self.assertEqual(sdileni.cislo_domu("Pozemková kniha – statek Nro 7 přebírá zeť"), "7")
        self.assertEqual(sdileni.cislo_domu("Sčítání 1921, sběrný arch domu Dlouhá 12, čp. 183"), "183")
        self.assertIsNone(sdileni.cislo_domu("Sčítání lidu 1869, Horní Lhota čp. 19 (pravděpodobně)"))   # nejisté ne
        self.assertIsNone(sdileni.cislo_domu("Domek č. 3 a dvůr č. 2"))                                # dva domy ne
        self.assertIsNone(sdileni.cislo_domu("Sčítání lidu 1857 – tabulka cizích"))

    def test_body_scitani_a_pozemkove_knihy(self):
        TR = "https://digi.ceskearchivy.cz/"
        json.dump({"s90": {"url": TR + "637797", "svazek": "Sčítání lidu 1890, Horní Lhota"},
                   "pk": {"url": TR + "720806", "svazek": "Pozemková kniha rychty 1780–1850"},
                   "pf": {"url": PF, "svazek": "Sčítání lidu 1921, Kožlany"}}, open(f"{sdileni.DATA}/svazky.json", "w"))
        json.dump([{"klic": "a", "svazek": "s90", "snimek": 46, "druh": "S", "datum": "1890", "nazev": "Sčítání lidu 1890, Horní Lhota čp. 20, 2. list"},
                   {"klic": "b", "svazek": "s90", "snimek": 45, "druh": "S", "datum": "1890", "nazev": "Sčítání lidu 1890, Horní Lhota čp. 20"},
                   {"klic": "c", "svazek": "pk", "snimek": 169, "druh": "G", "datum": "1801", "nazev": "Statek Nro 7 přebírá zeť"},
                   {"klic": "d", "svazek": "pf", "snimek": 3, "druh": "S", "datum": "1921", "nazev": "Sčítání lidu 1921, Kožlany čp. 1"}],
                  open(f"{sdileni.DATA}/zaznamy.json", "w"))
        b = sorted(sdileni.nove()[0], key=lambda x: x["scan"])
        self.assertEqual(b, [{"svazek": "s90", "scan": 45, "house": "20", "kind": "census", "year": 1890},   # první snímek domu
                             {"svazek": "pk", "scan": 169, "house": "7", "kind": "land_book"}])            # sčítání Porta fontium ne
        with self.assertRaises(SystemExit):
            sdileni.bod("s90", "50", "cp=21")                                                              # číslo domu jen s druhem knihy

        d = tempfile.mkdtemp(prefix="sdileni_mapa_")
        os.makedirs(os.path.join(d, "data", "soa-trebon"))
        puvodni = sdileni.klon, sdileni.commit, sdileni.pr
        sdileni.klon = lambda repo: (d, "v", "tester")
        sdileni.commit = sdileni.pr = lambda *a: "pr"
        try:
            sdileni.odeslat_mapu(b, lambda x: f"{x['svazek']}:{x['scan']}")
        finally:
            sdileni.klon, sdileni.commit, sdileni.pr = puvodni
        vol = json.load(open(os.path.join(d, "data", "soa-trebon", "637797.json"), encoding="utf-8"))
        shutil.rmtree(d, ignore_errors=True)
        self.assertEqual((vol["kind"], vol["years"], "records" in vol), ("census", "1890", False))
        self.assertEqual([(p["scan"], p["house"]) for p in vol["points"]], [(45, "20")])

    def test_schranka_bez_scitani(self):
        sdileni.souhlas("mapa")
        sdileni.kanal("schranka")
        os.makedirs(os.path.dirname(sdileni.FRONTA), exist_ok=True)
        with open(sdileni.FRONTA, "w", encoding="utf-8") as f:
            f.write(json.dumps({"svazek": "pf_k22", "scan": 3, "house": "5", "kind": "census"}) + "\n")
            f.write(json.dumps({"svazek": "pf_k22", "scan": 4, "year": 1900, "type": "Z"}) + "\n")
        poslano = []
        puvodni = sdileni.odeslat_schrankou
        sdileni.odeslat_schrankou = lambda n, body, klic, se_zapisy: poslano.extend(body) or ([klic(b) for b in body if not b.get("kind")], [])
        try:
            sdileni.odeslat()
        finally:
            sdileni.odeslat_schrankou = puvodni
        zbyle = [json.loads(l) for l in open(sdileni.FRONTA, encoding="utf-8")]
        self.assertEqual([x.get("house") for x in zbyle], ["5"])     # bod s číslem domu zůstane, schránka ho neumí
        self.assertTrue(any(x.get("house") for x in poslano))        # odeslat_schrankou ho dostane a sama vynechá

    def test_odhad(self):
        body = [{"scan": 10, "year": 1800}, {"scan": 30, "year": 1810}, {"scan": 40, "year": 1812, "year_to": 1813}]
        self.assertEqual(sdileni.odhad(body, 1805), (20, "odhad mezi sn. 10 (1800) a 30 (1810)"))
        self.assertEqual(sdileni.odhad(body, 1813)[0], 40)
        self.assertIsNone(sdileni.odhad(body, 1700))
        self.assertEqual(sdileni.slug("Nová Ves u Plzně"), "nova-ves-u-plzne")

    def test_body_a_zapisy(self):
        b, z, mimo, klic = sdileni.nove()
        self.assertEqual({x["year"] for x in b}, {1918, 1960})       # sčítání (S) do mapy jako druh zápisu nejde
        self.assertEqual([x["klic"] for x in z], ["stary"])          # do indexu jen zápis starší lhůty, bez sčítání
        self.assertEqual(mimo, {"aron_x"})
        sdileni.bod("pf_k22", "3", "rok=1900", "druh=Z", "rejstrik=A–C")
        b2, _, _, _ = sdileni.nove()
        self.assertTrue(any(x.get("type") == "iZ" and x.get("letters") == "A–C" for x in b2))
        n = sdileni.nastaveni()
        n["odeslano"]["body"] = [klic(x) for x in b2]
        n["odeslano"]["zapisy"] = ["stary"]
        self.assertEqual(sdileni.nove(n)[:2], ([], []))              # odeslané se znovu nenabízí

    def test_souhlas_jen_mapa(self):
        with self.assertRaises(SystemExit):
            sdileni.odeslat()                                        # bez souhlasu nic
        sdileni.souhlas("mapa")
        self.assertEqual(sdileni.nastaveni()["souhlas"], "mapa")
        with self.assertRaises(SystemExit) as e:
            sdileni.odeslat("index")
        self.assertIn("jen pro mapu", str(e.exception))

    def test_kanal_schranka(self):
        sdileni.souhlas("mapa")
        sdileni.kanal("schranka")
        volano = []
        puvodni = sdileni.odeslat_schrankou, sdileni.ma_github
        sdileni.odeslat_schrankou = lambda n, body, klic, se_zapisy: volano.append((len(body), se_zapisy)) or ([], [])
        sdileni.ma_github = lambda: True                             # i s přihlášeným gh jde přes schránku
        try:
            sdileni.odeslat()
        finally:
            sdileni.odeslat_schrankou, sdileni.ma_github = puvodni
        self.assertEqual(volano, [(2, False)])                       # dva body, žádné zápisy do indexu


    def test_obec_z_domy(self):
        with open(f"{sdileni.DATA}/domy.py", "w", encoding="utf-8") as f:
            f.write('OBEC = dict(nazev="Horní Lhota", obec="Horní Lhota, okres Pelhřimov (k. ú. Horní Lhota u Kamenice)")\n')
        self.assertEqual(sdileni.obec_z_domy(), ("Horní Lhota", "Pelhřimov"))

    def test_knihy_obce(self):
        json.dump([{"klic": "a", "svazek": "tr", "nazev": "Křest Josefa, Horní Lhota čp. 12, 1850"}],
                  open(f"{sdileni.DATA}/zaznamy.json", "w"))
        sv = {"tr": {"svazek": "Matrika narozených Kamenice 1842–1857, kniha 6"},           # obec jen v zápisu
              "ka": {"svazek": "Matrika N Kamenice 1842–1857 (Horní Lhota a další obce)"},
              "pc": {"svazek": "Matrika N Pacov 1842–1857"}}                                  # kniha jiné farnosti
        self.assertEqual(sdileni.knihy_obce({"nazev": "Horní Lhota", "kod": 12345}, sv), {"tr", "ka"})
        self.assertEqual(sdileni.knihy_obce(None, sv), set())

    def test_schranka_posle_farnost_a_obec(self):
        json.dump({"tr": {"url": "https://digi.ceskearchivy.cz/127297", "svazek": "Matrika narozených Rynárec 1842–1857, kniha 6 (Horní Lhota)"},
                   "pc": {"url": "https://digi.ceskearchivy.cz/127298", "svazek": "Matrika N Pacov 1842–1857, kniha 3"}},
                  open(f"{sdileni.DATA}/svazky.json", "w"))
        n = sdileni.nastaveni()
        n["obec"] = {"nazev": "Horní Lhota", "kod": 12345}
        poslano = []

        class Odpoved:
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def read(self): return b'{"mapa": null, "index": null}'
        puvodni = sdileni.urllib.request.urlopen, sdileni.brzda
        sdileni.urllib.request.urlopen = lambda req, timeout: poslano.append(json.loads(req.data)) or Odpoved()
        sdileni.brzda = lambda url: None
        try:
            body = [{"svazek": "tr", "scan": 9, "type": "N", "year": 1850}, {"svazek": "pc", "scan": 4, "type": "N", "year": 1850}]
            sdileni.odeslat_schrankou(n, body, lambda x: x["svazek"], False)
        finally:
            sdileni.urllib.request.urlopen, sdileni.brzda = puvodni
        tr, pc = poslano[0]["body"]
        self.assertEqual((tr["signature"], tr["parish"], tr["places"], tr["place_codes"]),
                         ("Rynárec 6", "Rynárec", ["Horní Lhota"], {"Horní Lhota": 12345}))
        self.assertEqual(pc["parish"], "Pacov")
        self.assertNotIn("places", pc)                               # obec domu jen ke knize, která ji jmenuje

    def test_odeslat_znovu(self):
        sdileni.souhlas("mapa")
        sdileni.kanal("schranka")
        b, _, _, klic = sdileni.nove()
        n = sdileni.nastaveni()
        n["odeslano"]["body"] = [klic(x) for x in b] * 2
        sdileni.uloz_nastaveni(n)
        self.assertEqual(len(sdileni.nastaveni()["odeslano"]["body"]), len(b))   # bez dvojitých klíčů
        self.assertEqual(sdileni.nove()[0], [])
        self.assertEqual(len(sdileni.nove(znovu=True)[0]), len(b))   # --znovu pošle i odeslané

    def test_davky_po_knihach(self):
        polozky = [(f"m:k{i % 20}", "body", {}, i) for i in range(40)] + [("i:x", "zapisy", {}, "z")]
        davky = sdileni.davky(polozky)
        self.assertEqual([len({p[0] for p in d}) for d in davky], [15, 6])   # nejvýš 15 knih na požadavek
        self.assertEqual(sum(len(d) for d in davky), 41)
        self.assertEqual({p[0] for p in davky[0]} & {p[0] for p in davky[1]}, set())   # kniha jen v jedné dávce

    def test_schranka_chyba_v_druhe_davce(self):
        sdileni.souhlas("mapa")
        sdileni.kanal("schranka")
        sv = {f"t{i}": {"url": f"https://digi.ceskearchivy.cz/{1000 + i}", "svazek": f"Lhota {i}, N 1800–1810"} for i in range(20)}
        json.dump(sv, open(f"{sdileni.DATA}/svazky.json", "w"))
        json.dump([{"klic": f"z{i}", "svazek": f"t{i}", "snimek": 5, "druh": "N", "datum": "1. 1. 1805"} for i in range(20)],
                  open(f"{sdileni.DATA}/zaznamy.json", "w"))
        pozadavky = []

        class Odpoved:
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def read(self): return b'{"mapa": "pr"}'

        def urlopen(req, timeout):
            pozadavky.append(json.loads(req.data))
            if len(pozadavky) == 2:
                raise sdileni.urllib.error.HTTPError(req.full_url, 429, "limit", {}, None)
            return Odpoved()
        puvodni = sdileni.urllib.request.urlopen, sdileni.brzda, sdileni.obec_domu
        sdileni.urllib.request.urlopen, sdileni.brzda, sdileni.obec_domu = urlopen, lambda url: None, lambda n: None
        try:
            with self.assertRaises(SystemExit):
                sdileni.odeslat()
        finally:
            sdileni.urllib.request.urlopen, sdileni.brzda, sdileni.obec_domu = puvodni
        self.assertEqual([len(p["body"]) for p in pozadavky], [15, 5])
        self.assertEqual(len(sdileni.nastaveni()["odeslano"]["body"]), 15)   # první dávka prošla, znovu nepůjde
        self.assertEqual(len(sdileni.nove()[0]), 5)

    def test_navrh_text_a_vynechat(self):
        sdileni.souhlas("ano")
        sdileni.navrh()
        cesta = os.path.join(sdileni.NAVRH, "zapisy.jsonl")
        z = json.loads(open(cesta, encoding="utf-8").readline())
        self.assertEqual((z["klic"], z["text"], z["vynechat"]), ("stary", "", ""))
        z.update(datum="1918-01-17", osoby="zemřelý: Jan", jistota="vysoká")
        open(cesta, "w", encoding="utf-8").write(json.dumps(z) + "\n")
        os.environ["SDILENI_MODEL"] = "claude-opus-5-5/high"
        try:
            with self.assertRaises(SystemExit) as e:
                sdileni.pripravene_zapisy(sdileni.nastaveni())
            self.assertIn("text", str(e.exception))                  # index chce u čtení modelem doslovný text
            z["vynechat"] = "souhrn více pohřbů"
            open(cesta, "w", encoding="utf-8").write(json.dumps(z) + "\n")
            n = sdileni.nastaveni()
            self.assertEqual(sdileni.pripravene_zapisy(n)[0], [])
        finally:
            del os.environ["SDILENI_MODEL"]
        self.assertEqual(n["neposilat"], ["stary"])
        self.assertEqual(sdileni.nove(n)[1], [])                     # vynechaný se znovu nenabídne
        n = sdileni.nastaveni()
        n["odeslano"]["zapisy"] = ["stary"]
        self.assertEqual([x["klic"] for x in sdileni.nove(n, znovu_zapisy=True)[1]], ["stary"])   # navrh --znovu

    def test_zapis_do_indexu_s_textem(self):
        json.dump({"tr": {"url": "https://digi.ceskearchivy.cz/127297", "svazek": 'Rynárec 2 "N" 1757\\1849'}},
                  open(f"{sdileni.DATA}/svazky.json", "w"))
        d = tempfile.mkdtemp(prefix="sdileni_index_")
        kd = os.path.join(d, "knihy", "soatrebon", "127297")
        os.makedirs(kd)
        hlav = "\t".join(sdileni.HLAVICKA_INDEXU[:-1])
        open(os.path.join(kd, "precteno.tsv"), "w", encoding="utf-8").write(hlav + "\n1\t1800\tN\t\tdítě: Jan\t\tvysoká\tX\n")
        z = {"archiv": "soatrebon", "kniha": "127297", "snimek": "5", "datum": "1805-01-01", "typ": "N", "obec": "Lhota 3",
             "osoby": "dítě: Anna", "ostatni": "", "jistota": "vysoká", "text": "Anna|filia"}
        zmenene = sdileni.zapis_do_indexu(d, [z, dict(z)], "claude-opus-5-5/high")
        radky = open(os.path.join(kd, "precteno.tsv"), encoding="utf-8").read().splitlines()
        shutil.rmtree(d, ignore_errors=True)
        self.assertEqual(radky[0], hlav + "\ttext")                  # první zápis s textem prodlouží hlavičku
        self.assertEqual(radky[2].split("\t")[-1], "Anna|filia")
        self.assertEqual(len(radky), 3)                              # stejný zápis podruhé ne
        self.assertEqual(zmenene, {"knihy/soatrebon/127297/precteno.tsv", "knihy/soatrebon/127297/kniha.yaml"})

    def test_kniha_yaml_uvozovky(self):
        json.dump({"tr": {"url": "https://digi.ceskearchivy.cz/127297", "svazek": 'Rynárec "N" 1757\\1849'}},
                  open(f"{sdileni.DATA}/svazky.json", "w"))
        d = tempfile.mkdtemp(prefix="sdileni_index_")
        z = {"archiv": "soatrebon", "kniha": "127297", "snimek": "5", "datum": "1805", "typ": "N", "obec": "", "osoby": "dítě: A",
             "ostatni": "", "jistota": "vysoká", "text": "A"}
        sdileni.zapis_do_indexu(d, [z], "m/high")
        radky = open(os.path.join(d, "knihy", "soatrebon", "127297", "kniha.yaml"), encoding="utf-8").read().splitlines()
        shutil.rmtree(d, ignore_errors=True)
        nazev = next(r for r in radky if r.startswith("nazev: "))[7:]
        self.assertEqual(json.loads(nazev), 'Rynárec "N" 1757\\1849')   # řetězec JSON = platný řetězec YAML

if __name__ == "__main__":
    unittest.main()
