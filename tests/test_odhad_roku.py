"""Řazení dat bez letopočtu podle století (platnost.odhad_roku) – #111."""
import os, sys, unittest

TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "skills", "dejiny-domu", "tools")
sys.path.insert(0, TOOLS)
from platnost import odhad_roku  # noqa: E402


class OdhadRoku(unittest.TestCase):
    def test_stoleti_a_desetileti(self):
        for text, rok in (("18. století", 1750), ("17.–18. století", 1650), ("počátek 19. století", 1805),
                          ("1. pol. 19. stol.", 1825), ("polovina 19. století", 1850), ("druhá polovina 18. století", 1775),
                          ("před koncem 19. století", 1895), ("konec 16. – pol. 17. stol.", 1595),
                          ("přelom 18. a 19. století", 1800), ("asi 50. léta 20. stol.", 1955),
                          ("40.–60. léta 20. století", 1945), ("polovina 70. let 20. století", 1975)):
            self.assertEqual(odhad_roku(text), rok, text)

    def test_bez_stoleti_zustane_neznamy(self):
        for text in ("", None, "?", "80. léta", "dnes", "mladší doba bronzová"):
            self.assertIsNone(odhad_roku(text), text)


if __name__ == "__main__":
    unittest.main()
