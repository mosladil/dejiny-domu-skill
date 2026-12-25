"""Dnes před lety: události s přesným dnem pro blok na úvodu webu. Volá ho export_web.py, sám nic nespouští.

Bere události domů a obce s celým datem („5. 8. 1857“), doložené nebo z literatury, a narození a úmrtí v domě z lide.json.
Narozené, kdo mohou žít, vynechá vždy. Pravděpodobné události vynechá: na úvodu není místo na výhrady. Vypnutí:
web.json → "vyroci": false. Návod: reference/web.md → Dnes před lety.
"""
import datetime, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lide as L  # noqa: E402

DEN = re.compile(r"(\d{1,2})\. (\d{1,2})\. (\d{4})")
DETI = 15   # úmrtí dětí úvod nepřipomíná, jsou na stránce člověka
MIN = 20   # s méně událostmi by blok většinu roku nic neukázal


def den(text):
    m = DEN.fullmatch(str(text or "").strip())
    try:
        return datetime.date(int(m[3]), int(m[2]), int(m[1])) if m else None
    except ValueError:
        return None


def spocti(site, lide, letos=None):
    letos = letos or datetime.date.today().year
    out = []

    def pridej_den(d, text, url, kde):
        out.append(dict(d=d.day, m=d.month, rok=d.year, text=text, url=url, kde=kde))
    cisla = [h["cp"] for h in site["houses"].values()]
    for slug, h in site["houses"].items():
        # dva domy se stejným číslem (číslo se přestěhovalo): rozliší je jméno domu
        dum = f"číslo {h['cp']}" + (f" ({h['name']})" if cisla.count(h["cp"]) > 1 and h.get("name") else "")
        r = h.get("rok") or {}
        adresa = lambda y: f"/dum/{slug}/" + (f"#rok={y}" if r and r["od"] <= y <= r["do"] else "")   # noqa: E731
        dny = set()
        for e in h["events"]:
            if e["st"] in ("doc", "lit") and (d := den(e["year"])):
                dny.add(d)
                pridej_den(d, e["text"], adresa(d.year), "dum")
        for i, o in (site.get("osoby") or {}).items():
            p = lide.get(i, {})
            for co, slovo in (("narozeni", ("se narodil", "se narodila", "se narodilo")), ("umrti", ("zemřel", "zemřela", "zemřelo"))):
                u = L.udalost(p, co)
                d = den(u.get("datum"))
                if not d or d in dny or u.get("dum") != h["key"] or u.get("st", "doc") != "doc" or not p.get("jmeno") or (co == "narozeni" and L.muze_zit(p, letos)):
                    continue
                if co == "umrti" and (vek := L.vek_umrti(p)) is not None and vek < DETI:
                    continue
                sloveso = slovo[{"M": 0, "Z": 1}.get(p.get("pohlavi"), 2)]
                pridej_den(d, f"V domě {dum} {sloveso} {o['jmeno']}.", f"/clovek/{o['slug']}/", "dum")
    for e in site["village"]["events"]:
        if e["st"] in ("doc", "lit") and (d := den(e["year"])):
            pridej_den(d, e["text"], "/obec/", "obec")
    return sorted(out, key=lambda x: (x["m"], x["d"], x["kde"], x["rok"]))


def pridej(site, data_dir):
    if site["config"].get("vyroci") is False:
        return
    v = spocti(site, L.nacti(data_dir, "lide"))
    if len(v) >= MIN:
        site["vyroci"] = v
