"""Hledání podle názvu a skok na místo výskytu (web/src/lib/hledani.js, nalez.js). Smyšlené údaje, jen s programem node."""
import os, shutil, subprocess, unittest

LIB = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "dejiny-domu", "template", "web", "src", "lib")
KOD = """
import assert from 'node:assert';
import { pathToFileURL } from 'node:url';
const L = pathToFileURL(process.argv[1] + '/');
const { hledej, platiNalez, slova } = await import(new URL('hledani.js', L)), { kotvaNalezu, najdiNalez } = await import(new URL('nalez.js', L));
const seznam = [{ t: 'lide', n: 'Jan Vzorný', r: '1801–1870', k: 'kovář' }, { t: 'lide', n: 'Anna Vzorná', r: '1920–1990' },
  { t: 'mista', n: 'Lhota čp. 7 – Kovárna' }, { t: 'pribehy', n: 'Kovář z Lhoty' }];
const jmena = (q) => hledej(seznam, q).map((x) => x.n);
assert.deepStrictEqual(jmena('jan vzo'), ['Jan Vzorný']);
assert.deepStrictEqual(jmena('vzorny').sort(), ['Anna Vzorná', 'Jan Vzorný']);
assert.deepStrictEqual(jmena('kovar 1801'), ['Jan Vzorný']);
assert.deepStrictEqual(jmena('lhota 7'), ['Lhota čp. 7 – Kovárna']);
assert.deepStrictEqual(jmena('  '), []);
assert(platiNalez('Lhotě', 'Lhota') && !platiNalez('tu', 'Turkyně'));
const stranka = slova('Eva z Lhoty. Kovář Petr měl dceru. Maminka Eva přišla na svět v zimě. U Evy v Lhotě.');
const kotva = kotvaNalezu([{ text: 'měl dceru. Maminka ' }, { text: 'Eva', nalez: true }, { text: ' přišla na svět' }], 'eva');
const n = najdiNalez(kotva, stranka);
assert.deepStrictEqual([n.poradi, n.vse], [[8, 0], [0, 8]]);
assert.strictEqual(najdiNalez('#osa', stranka), null);
"""


@unittest.skipUnless(shutil.which("node"), "bez programu node")
class Hledani(unittest.TestCase):
    def test_hledani_a_skok(self):
        p = subprocess.run(["node", "--input-type=module", "-e", KOD, LIB], capture_output=True, text=True, encoding="utf-8", timeout=60)
        self.assertEqual(p.returncode, 0, p.stderr)


if __name__ == "__main__":
    unittest.main()
