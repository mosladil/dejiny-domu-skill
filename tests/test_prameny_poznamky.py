"""export_web.prameny_do_poznamek: pramen → poznámka pod čarou, věc k prohlédnutí (kresba, fotka, mapa) zůstane odkazem."""
import ast, os, re, unittest

# export_web.py se při importu hned ptá na složku projektu, proto jen ty dvě definice ze zdrojáku.
ZDROJ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "dejiny-domu", "tools", "export_web.py")
_strom = ast.parse(open(ZDROJ, encoding="utf-8").read())
_uzly = [n for n in _strom.body if (isinstance(n, ast.FunctionDef) and n.name == "prameny_do_poznamek")
         or (isinstance(n, ast.Assign) and any(getattr(t, "id", "") in ("ODKAZ_NA_PRAMEN", "K_PROHLEDNUTI") for t in n.targets))]
_ns = {"re": re}
exec(compile(ast.Module(body=_uzly, type_ignores=[]), ZDROJ, "exec"), _ns)
f = _ns["prameny_do_poznamek"]


class PramenyDoPoznamek(unittest.TestCase):
    def test_odkaz_za_vetou(self):
        out = f("Ves vyhořela. [Noviny](/zdroj/pozar/) Pak ji obnovili. [Kniha](https://ndk.cz/x)\n")
        self.assertIn("Ves vyhořela.[^pramen-1] Pak ji obnovili.[^pramen-2]", out)
        self.assertIn("[^pramen-1]: [Noviny](/zdroj/pozar/)", out)
        self.assertIn("[^pramen-2]: [Kniha](https://ndk.cz/x)", out)

    def test_vic_pramenu_za_sebou_bez_oddelovace(self):
        out = f("Text. [A](/zdroj/a/) · [B](/zdroj/b/)\n")
        self.assertIn("Text.[^pramen-1][^pramen-2]", out)

    def test_doklad_uprostred_vety_je_cislo_za_slovem_nebo_teckou(self):
        out = f("Letci [shodili bomby](/zdroj/a/) u vsi a přišel [rozkaz](/zdroj/b/). Pak klid.\n",
                [{"klic": "a", "nazev": "Kronika [opis] – bomby", "druh": "L"}])
        self.assertIn("Letci shodili bomby[^pramen-1] u vsi a přišel rozkaz.[^pramen-2] Pak klid.", out)
        self.assertIn("[^pramen-1]: [Kronika \\[opis\\] – bomby](/zdroj/a/)", out)
        self.assertIn("[^pramen-2]: [Rozkaz](/zdroj/b/)", out)

    def test_odkaz_v_zavorce(self):
        out = f("Koupil grunt ([zápis](/zdroj/a/)). Vaněk ([kniha](https://ndk.cz/x)) tu byl ([dům](/dum/1/)).\n")
        self.assertIn("Koupil grunt.[^pramen-1] Vaněk[^pramen-2] tu byl ([dům](/dum/1/)).", out)

    def test_veci_k_prohlednuti_cizi_web_a_stranky_webu_zustanou(self):
        md = ("Zachytil ji na [kresbě](/zdroj/a/) a [mapě](/zdroj/b/), ukazuje [fotografie](https://x.cz/y) i [dům čp. 3](/dum/3/). "
              "[Celý příběh →](/pribehy/obec/)\n")
        self.assertEqual(f(md, [{"klic": "a", "nazev": "Alois Terš: Lniště, kresba 1939", "druh": "J"},
                                {"klic": "b", "nazev": "Císařský otisk", "druh": "M"}]), md)

    def test_odkaz_na_zacatku_vety_neni_pramen_predchozi(self):
        md = "Ves je malá. [Mapa z roku 1827](/zdroj/a/) ukazuje náves.\n"
        self.assertEqual(f(md), md)

    def test_odkaz_na_zacatku_vety_a_za_odkazem_zustane(self):
        # slova odkazu, který patří do věty, se z textu nesmí ztratit
        for md, ma in (("Kovář Jan. [Zemřel](/zdroj/a/) v roce 1804.\n", "Kovář Jan. Zemřel[^pramen-1] v roce 1804."),
                       ("Tady se [narodila](/zdroj/a/) [Marie](https://x.cz/m/), dcera kováře.\n",
                        "Tady se narodila[^pramen-1] [Marie](https://x.cz/m/), dcera kováře."),
                       ("Tady se [narodila](/zdroj/a/) [Marie](/zdroj/b/), dcera kováře.\n",
                        "Tady se narodila[^pramen-1] Marie,[^pramen-2] dcera kováře."),
                       ("Odešel. [Nezbylo nic](/zdroj/a/). Pak přišel jiný.\n", "Odešel. Nezbylo nic.[^pramen-1] Pak přišel jiný.")):
            self.assertIn(ma, f(md))

    def test_poznamky_nadpisy_a_obrazky_se_nemeni(self):
        md = "---\ntitle: X\n---\n# Nadpis [A](/zdroj/a/)\nText.[^1]\n\n[^1]: [Mapa](/zdroj/m/)\n![obr](https://x/y.jpg)\n"
        self.assertEqual(f(md), md)


if __name__ == "__main__":
    unittest.main()
