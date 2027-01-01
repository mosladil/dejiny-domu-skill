"""Příběhy podle doby, karty zajímavostí, život na ose a kresby na webu. Smyšlené údaje, části v JS jen s programem node."""
import json, os, shutil, subprocess, sys, unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_nastroje import Projekt, SKILL  # noqa: E402

LIB = os.path.join(SKILL, "template", "web", "src", "lib")
KOD = """
import assert from 'node:assert';
import { pathToFileURL } from 'node:url';
const L = pathToFileURL(process.argv[1] + '/');
const { serad, oddily, sousedi } = await import(new URL('pribehy.js', L)), { rozeber, doSloupcu } = await import(new URL('zajimavosti.js', L)), { zivot, vek } = await import(new URL('zivot.js', L));
const p = (slug, obdobi) => ({ slug, obdobi });
const s = serad([p('c', '1838–dnes'), p('a', 'asi 1650'), p('bez', ''), p('b', '1650–1700'), p('d', '1850'), p('e', '1899'), p('f', '1950')]);
assert.deepStrictEqual(s.map((x) => x.slug), ['a', 'b', 'c', 'd', 'e', 'f', 'bez'], 'podle roku, při stejném roce pořadí z dat');
assert.deepStrictEqual(oddily(s).map(([n, l]) => [n, l.length]), [['Od roku 1600', 2], ['Od roku 1800', 4], ['Další příběhy', 1]], 'krátké století se spojí');
assert.deepStrictEqual(oddily(s.slice(0, 3)).map(([n]) => n), [''], 'pár příběhů se nedělí');
const roky = serad([1650, 1660, 1670, 1710, 1838, 1849, 1910, 1920, 1930, 2001].map((r) => p(String(r), String(r))));
assert.deepStrictEqual(oddily(roky).map(([n, l]) => [n, l.map((x) => x.rok)]), [['Od roku 1600', [1650, 1660, 1670]], ['Roky 1700–1899', [1710, 1838, 1849]], ['Od roku 1900', [1910, 1920, 1930, 2001]]], 'století se nerozdělí mezi dvě skupiny');
const t = (slug, obdobi, tema) => ({ slug, obdobi, tema });
const st = serad([t('navrat', '1668', 'Dům'), t('valky', '1914', 'Obec'), t('dum', '1838', 'Dům'), t('nic', '1500', ''), t('dvur', '1600', 'Dvory')], ['Obec', 'Dům']);
assert.deepStrictEqual(oddily(st).map(([n, l]) => [n, l.map((x) => x.slug)]), [['Obec', ['valky']], ['Dům', ['navrat', 'dum']], ['Dvory', ['dvur']], ['Další příběhy', ['nic']]], 'témata v pořadí z web.json, uvnitř podle poradi');
const { vedlejsi } = await import(new URL('osa.js', L)), ud = (n, hl = []) => Array.from({ length: n }, (_, i) => ({ i, hlavni: hl.includes(i) }));
assert.deepStrictEqual([vedlejsi(ud(15, [1])).size, vedlejsi(ud(16)).size, vedlejsi(ud(30, [2, 29])).size], [0, 6, 28], 'krátké století celé, bez značek prvních deset, jinak jen hlavní');
assert.deepStrictEqual([sousedi(s, 'a').pred, sousedi(s, 'a').dalsi.slug, sousedi(s, 'x'), sousedi([s[0]], 'a')], [undefined, 'b', null, null]);

const ref = (n) => `<sup><a href="#fn-${n}" id="r-${n}" data-footnote-ref>${n}</a></sup>`;
const html = `<h2 id="ves">Ves</h2><p>Úvod.</p><h3 id="zvon">Zvon</h3><p>Visel.${ref(1)} Spadl.${ref(2)}</p><h3 id="mlyn">Mlýn</h3><p>Mlel.</p><p class="group-more"><a href="/x/">Víc</a></p>
<h2 id="sama">Sama</h2><p>Text.</p><section data-footnotes class="footnotes"><ol><li id="fn-1"><p>Kronika <a href="#r-1" data-footnote-backref>↩</a></p></li><li id="fn-2"><p>Matrika</p></li></ol></section>`;
const { skupiny } = rozeber(html);
assert.deepStrictEqual(skupiny.map((g) => [g.nazev, g.uvod, g.karty.map((k) => k.nazev)]), [['Ves', '<p>Úvod.</p>', ['Zvon', 'Mlýn']], ['', '', ['Sama']]]);
assert.deepStrictEqual([skupiny[0].karty[0].html, skupiny[0].karty[0].prameny], ['<p>Visel. Spadl.</p>', ['Kronika', 'Matrika']]);
assert(skupiny[0].dalsi.includes('Víc') && !skupiny[0].karty[1].html.includes('Víc'));
const dz = rozeber('<h2 id="a">A</h2><p data-domy="obec"></p><p>Úvod</p><h3 id="b">B</h3><p>x <a href="/dum/7/">č</a></p><h3 id="c">C</h3><p data-domy="12 ev-3"></p><p>y</p><h2 id="d">D</h2><p><a href="/dum/9-puvodni/#rok=1800">a</a> <a href="/dum/9/">b</a> <a href="/dum/9/">c</a> <a href="/domy/">d</a></p>').skupiny;
assert.deepStrictEqual(dz.flatMap((g) => g.karty.map((k) => k.domy)), [['obec'], ['12', 'ev-3'], ['9-puvodni', '9']], 'značka u karty, pak u skupiny, pak odkazy');
assert(!JSON.stringify(dz).includes('data-domy'), 'značka se na webu neukáže');
const { rozdel } = await import(new URL('sloupce.js', L));
assert.deepStrictEqual(rozdel([500, 100, 100, 100], 2), [0, 1, 1, 1]);
assert.deepStrictEqual(doSloupcu(skupiny[0].karty).flat().map((x) => x.poradi).sort(), [0, 1], 'žádná karta se neztratí');

const lide = { o: { pohlavi: 'M', umrti: { datum: '1. 1. 1810' } }, d: { pohlavi: 'Z', narozeni: { datum: '5. 6. 1830' }, umrti: { datum: '1900' } } };
const o = { pohlavi: 'M', narozeni: { datum: '10. 5. 1800' }, umrti: { datum: '9. 5. 1860' }, rodice: ['o'], manzele: [{ jmeno: 'Eva', datum: '1829' }], deti: ['d'] };
assert.deepStrictEqual(zivot(o, lide).map((e) => [e.druh, e.vek.let, e.vek.presne]), [['narozeni', 0, true], ['umrti_otce', 9, true], ['svatba', 29, false], ['dcera', 30, true], ['umrti', 59, true]], 'dcera zemřela až po něm');
assert(zivot({ ...o, narozeni: { datum: '10. 5. 1800', st: 'prob' } }, lide).slice(1).every((e) => !e.vek.presne), 'nejisté narození = věk asi');
assert.strictEqual(vek('', '1850'), null);
"""


@unittest.skipUnless(shutil.which("node"), "bez programu node")
class Vypocty(unittest.TestCase):
    def test_pribehy_zajimavosti_zivot(self):
        p = subprocess.run(["node", "--input-type=module", "-e", KOD, LIB], capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(p.returncode, 0, p.stderr)


class Kresby(Projekt):
    def pribeh(self, kresba):
        with open(self.path("data", "pribeh_mlyn.md"), "w", encoding="utf-8") as f:
            f.write(f"---\ntitle: Mlýn\nobdobi: 1800\nkresba: {kresba}\nkresba_popis: Kolo. Volná kresba.\n---\n\nText.\n")
        return self.nastroj("export_web.py")

    def test_kresba_na_web_a_zase_pryc(self):
        os.makedirs(self.path("data", "ilustrace"), exist_ok=True)
        for n in ("kolo.svg", "jina.svg"):
            with open(self.path("data", "ilustrace", n), "w", encoding="utf-8") as f:
                f.write("<svg xmlns='http://www.w3.org/2000/svg'/>")
        cil = self.path("web", "public", "img", "ilustrace")
        self.assertEqual(self.pribeh("kolo.svg").returncode, 0)
        self.assertEqual(os.listdir(cil), ["kolo.svg"])   # nepoužitá kresba na web nejde
        self.assertEqual(self.pribeh("jina.svg").returncode, 0)
        self.assertEqual(os.listdir(cil), ["jina.svg"])

    def test_dvojtecka_v_hlavicce(self):
        with open(self.path("data", "pribeh_mlyn.md"), "w", encoding="utf-8") as f:
            f.write("---\ntitle: Mlýn: konec # jedné éry\nlead: 'Už v: uvozovkách'\nporadi: 2\nobdobi: 1800\n---\n\nText: beze změny.\n")
        self.assertEqual(self.nastroj("export_web.py").returncode, 0)
        t = self.text("web", "src", "generated", "pribehy", "mlyn.md")
        for r in ('title: "Mlýn: konec # jedné éry"', "lead: 'Už v: uvozovkách'", "poradi: 2", "Text: beze změny."):
            self.assertIn(r + "\n", t)

    def test_chybejici_a_spatny_nazev(self):
        p = self.pribeh("neni.svg")
        self.assertEqual(p.returncode, 0)
        self.assertIn("příběh bude bez ní", p.stdout)
        self.assertEqual(json.loads(self.text("web", "src", "data", "site.json"))["config"]["dalsiPribehy"][0]["kresba"], "")
        self.assertNotEqual(self.pribeh("../web.json").returncode, 0)


class DomyPribehu(Projekt):
    def domy(self, slug, hlavicka):
        with open(self.path("data", f"pribeh_{slug}.md"), "w", encoding="utf-8") as f:
            f.write(f"---\ntitle: Příběh\n{hlavicka}---\n\nText.\n")
        p = self.nastroj("export_web.py")
        self.assertEqual(p.returncode, 0, p.stdout + p.stderr)
        site = json.loads(self.text("web", "src", "data", "site.json"))
        return next(s["domy"] for s in site["config"]["dalsiPribehy"] if s["slug"] == slug), p.stdout

    def test_ke_kterym_domum_pribeh_patri(self):
        self.napln()
        klic = next(iter(json.loads((self.nastroj("export_web.py"), self.text("web", "src", "data", "site.json"))[1])["houses"]))
        self.assertEqual(self.domy("mlyn", "")[0], [])
        self.assertEqual(self.domy("obec", "")[0], ["obec"])
        self.assertEqual(self.domy(f"cp{klic}", "")[0], [klic])
        self.assertEqual(self.domy("rod", f"dum: {klic}\n")[0], [klic])
        domy, vypis = self.domy("rod", f"domy: [{klic}, obec, 999]\n")
        self.assertEqual(domy, [klic, "obec"])
        self.assertIn("dům „999“", vypis)

    def test_znacka_u_zajimavosti(self):
        with open(self.path("data", "zajimavosti.md"), "w", encoding="utf-8") as f:
            f.write("## Zvon\ndomy: ev. 3, obec\n\nVisel.\n\n## Mlýn\n\nV textu domy: nic.\n")
        self.assertEqual(self.nastroj("export_web.py").returncode, 0)
        t = self.text("web", "src", "generated", "zajimavosti.md")
        self.assertIn('<p data-domy="ev-3 obec"></p>', t)
        self.assertIn("V textu domy: nic.", t)
        self.assertNotIn("domy: ev. 3", t)


class PredLetopoctem(Projekt):
    def test_razeni(self):
        kod = "import sys; sys.path.insert(0, 'tools'); import export_web as e; print(sorted(['1351', 'asi 1000 př. n. l.', '5000 př. n. l.'], key=e.year_key))"
        p = subprocess.run([sys.executable, "-X", "utf8", "-c", kod], cwd=self.root, capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(p.stdout.strip(), "['5000 př. n. l.', 'asi 1000 př. n. l.', '1351']", p.stderr)


if __name__ == "__main__":
    unittest.main()
