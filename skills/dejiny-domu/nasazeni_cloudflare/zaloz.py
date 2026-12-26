"""Připraví v projektu složku nasazeni/ pro Cloudflare Workers (web za heslem na vlastní doméně).

python3 -I SKILL_DIR/nasazeni_cloudflare/zaloz.py <složka projektu> <doména> [jméno workeru]

Doména musí být v účtu Cloudflare, ke kterému je přihlášený wrangler. Nic nenasazuje, jen vytvoří soubory a doplní
.gitignore. Existující soubory nepřepíše.
"""
import os
import re
import shutil
import sys

TADY = os.path.dirname(os.path.abspath(__file__))
IGNOR = ["nasazeni/public/", "nasazeni/brana.js", "nasazeni/.wrangler/"]


def main():
    a = sys.argv[1:]
    if len(a) not in (2, 3) or a[0].startswith("-"):
        sys.exit(__doc__)
    dst, domena = os.path.abspath(os.path.expanduser(a[0])), a[1].lower()
    jmeno = a[2] if len(a) == 3 else re.sub(r"[^a-z0-9]+", "-", domena).strip("-")
    if not os.path.exists(os.path.join(dst, "data", "STAV.md")):
        sys.exit(f"{dst} není složka projektu (chybí data/STAV.md).")
    if not re.fullmatch(r"([a-z0-9-]+\.)+[a-z]{2,}", domena) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,62}", jmeno):
        sys.exit("Doména nebo jméno workeru má špatný tvar (doména jako dum.example.cz, jméno jen a–z, 0–9 a pomlčka).")
    out = os.path.join(dst, "nasazeni")
    os.makedirs(out, exist_ok=True)
    for src, cil in (("brana.sablona.js",) * 2, ("nasadit.sh",) * 2, ("wrangler.sablona.jsonc", "wrangler.jsonc")):
        cesta = os.path.join(out, cil)
        if os.path.lexists(cesta):
            print("už existuje, nechávám:", cesta)
            continue
        shutil.copy2(os.path.join(TADY, src), cesta)
        if cil == "wrangler.jsonc":
            with open(cesta, encoding="utf-8") as f:
                text = f.read()
            with open(cesta, "w", encoding="utf-8") as f:
                f.write(text.replace("{{DOMENA}}", domena).replace("{{JMENO}}", jmeno))
    gi = os.path.join(dst, ".gitignore")
    stary = ""
    if os.path.exists(gi):
        with open(gi, encoding="utf-8") as f:
            stary = f.read()
    chybi = [r for r in IGNOR if r not in stary.splitlines()]
    if chybi:
        with open(gi, "a", encoding="utf-8") as f:
            f.write(("" if not stary or stary.endswith("\n") else "\n") + "\n# nasazení na Cloudflare – generuje nasazeni/nasadit.sh\n" + "\n".join(chybi) + "\n")
    print(f"Připraveno: {out} ({domena}, worker {jmeno}). Heslo patří do data/web.json (prihlaseni.odpoved), pak nasazeni/nasadit.sh.")


if __name__ == "__main__":
    main()
