"""Testy arolsen.py (Arolsen Archives): hledání, filtry, výpis, stažení karty, souhlas. Bez internetu."""
import contextlib, io, os, sys, tempfile, unittest
from unittest import mock

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "dejiny-domu", "tools")
sys.path.insert(0, TOOLS)
import arolsen, souhlas  # noqa: E402

NOWAK = {"ObjId": 101, "LastName": "NOWAK", "FirstName": "Josef", "MaidenName": "", "Dob": "03/05/1923", "PlaceBirth": "Praha",
         "PrisonerNumber": "103258", "Nationality": "Czech", "Signature": "1.1.6.7 - Dachau", "Father": "Jan",
         "Date_of_decease": "12/31/1944", "Last_residence_town": "Horní Lhota"}
PRAZDNY = {"ObjId": 2, "LastName": None, "FirstName": None, "Dob": "", "Signature": "x"}


def spust(funkce, *args, odpovedi=None):
    """Spustí funkci s podvrženým API; vrátí (stdout, stderr, volání API)."""
    volani, out, err = [], io.StringIO(), io.StringIO()

    def post(metoda, **data):
        volani.append((metoda, data))
        return (odpovedi or {}).get(metoda, True)
    with mock.patch.object(arolsen, "post", post), contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        funkce(*args)
    return out.getvalue(), err.getvalue(), volani


class Hledani(unittest.TestCase):
    def hledej(self, zaznamy, filtry=None, nejvic=40, podrobne=False):
        return spust(arolsen.cmd_hledat, "Novak Josef", filtry or {}, nejvic, 0, podrobne,
                     odpovedi={"GetCount": "2", "GetPersonList": zaznamy})

    def test_vypis(self):
        out, _, volani = self.hledej([NOWAK, PRAZDNY])
        prvni, druhy = out.splitlines()
        self.assertIn("| 5. 3. 1923 | Praha | 103258 |", prvni)
        self.assertTrue(prvni.endswith("/en/document/101"))
        self.assertTrue(druhy.startswith("2 | - | - |"))
        self.assertEqual([m for m, _ in volani], ["BuildQueryGlobalForAngular", "GetCount", "GetPersonList"])

    def test_podrobne(self):
        self.assertIn("otec: Jan; úmrtí: 31. 12. 1944; obec: Horní Lhota", self.hledej([NOWAK], podrobne=True)[0])

    def test_filtr(self):
        volani = dict(self.hledej([NOWAK], {"misto_narozeni": "Praha"})[2])
        self.assertEqual(volani["BuildGridFilter"]["filter"]["Filters"],
                         [{"Field": "PlaceBirth", "Operator": "contains", "Value": "Praha"}])
        self.assertTrue(volani["GetCount"]["useFilter"])

    def test_nic_a_moc(self):
        self.assertIn("Nic nenalezeno", self.hledej([])[1])
        self.assertIn("zobrazeno 1", self.hledej([NOWAK, PRAZDNY], nejvic=1)[1])


class Karta(unittest.TestCase):
    def test_strany(self):
        obrazky = [{"image": rf"https:\\{arolsen.SERVER}\img\{i}.jpg", "title": "karta"} for i in (1, 2)]
        with tempfile.TemporaryDirectory() as d, mock.patch.object(arolsen, "stahni", str.encode):
            spust(arolsen.cmd_karta, 101, os.path.join(d, "k.jpg"), odpovedi={"GetFileByObj": obrazky})
            self.assertEqual(sorted(os.listdir(d)), ["k.jpg", "k_2.jpg"])
            with open(os.path.join(d, "k_2.jpg"), "rb") as f:
                self.assertEqual(f.read().decode(), f"https://{arolsen.SERVER}/img/2.jpg")

    def test_cizi_server(self):
        with self.assertRaises(SystemExit):
            arolsen.adresa_obrazku({"image": "https://example.com/1.jpg"})


class Souhlas(unittest.TestCase):
    def test_bez_souhlasu_skonci(self):
        with tempfile.TemporaryDirectory() as d, mock.patch.dict(os.environ, {"SOUHLAS_STAV": d}), \
                contextlib.redirect_stderr(io.StringIO()), self.assertRaises(SystemExit) as e:
            arolsen.main(["hledat", "Novak"])
        self.assertEqual(e.exception.code, souhlas.KOD)


if __name__ == "__main__":
    unittest.main()
