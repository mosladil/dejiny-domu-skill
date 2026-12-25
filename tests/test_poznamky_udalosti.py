"""Poznámky událostí (note) jdou na web jen s web.json → poznamky_udalosti: true."""
import ast, os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_nastroje import SKILL


class PoznamkyUdalosti(unittest.TestCase):
    def test_jen_se_zapnutim(self):
        with open(os.path.join(SKILL, "tools", "export_web.py"), encoding="utf-8") as f:
            strom = ast.parse(f.read())
        fce = [x for x in strom.body if isinstance(x, ast.FunctionDef) and x.name == "event"]
        ns = dict(STATUS={}, vyhrady=lambda e: [], cited=lambda e, r: [])
        exec(compile(ast.Module(fce, []), "event", "exec"), ns)
        e = dict(rok="1850", text="Požár", st="doc", note="pracovní")
        self.assertEqual(ns["event"](e, {})["note"], "")
        self.assertEqual(ns["event"](e, {}, None)["note"], "")
        self.assertEqual(ns["event"](e, {}, True)["note"], "pracovní")


if __name__ == "__main__":
    unittest.main()
