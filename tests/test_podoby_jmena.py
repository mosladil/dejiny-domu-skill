"""Tabulka podob jména obce: export řádku i s citovaným zápisem."""
import ast, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_nastroje import SKILL


class PodobyJmena(unittest.TestCase):
    def test_radek(self):
        with open(os.path.join(SKILL, "tools", "export_web.py"), encoding="utf-8") as f:
            strom = ast.parse(f.read())
        fce = [x for x in strom.body if isinstance(x, ast.FunctionDef) and x.name in ("podoba_jmena", "cited")]
        ns = dict(STATUS={"doc": "doloženo pramenem"})
        exec(compile(ast.Module(fce, []), "podoby", "exec"), ns)
        r = ns["podoba_jmena"](dict(rok="1786", podoba="Lhotta", kde="matrika", st="doc", r=["a", "neni"]), {"a": 1})
        self.assertEqual((r["year"], r["form"], r["where"], r["status"], r["records"]),
                         ("1786", "Lhotta", "matrika", "doloženo pramenem", ["a"]))


if __name__ == "__main__":
    unittest.main()
