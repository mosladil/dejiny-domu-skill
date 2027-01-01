"""Dům v roce: kdo dům v kterém roce držel, kdo v něm žil a co se dělo. Podklad pro posuvník a pás držitelů na stránce domu.

Použití (z kořene projektu, jen čte):
  dum_v_roce.py <klíč domu> <rok>   -> co web k tomu roku ukáže (kontrola, jestli `dolozen` a roky držitelů sedí)
Nic se nedomýšlí: člověk je v domě od prvního do posledního dokladu (narození, svatba a úmrtí v domě, narození jeho dětí
v domě, `dolozen` z lide.json). Roky držitelů se čtou z polí `od` a `do` v domy.py, mezera mezi držiteli je „nevíme“.
Volá ho export_web.py. Návod: reference/web.md → Dům v roce.
"""
import datetime, os, re, sys
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lide as L  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DODNES = re.compile(r"dosud|dodnes|dnes|nyní|současn", re.I)
NEPRESNE = re.compile(r"asi|kolem|před|\bpo\b|nejpozd|nejdřív|nejspíš|dolož|snad|≈|\?|/", re.I)
OBEC_NEJDELE = 10   # událost obce, která trvá déle, nepatří ke konkrétnímu roku


def roky(text):
    return [int(y) for y in re.findall(r"(?<!\d)(1\d{3}|20\d{2})(?!\d)", str(text or ""))]


def useky(text):
    """„1856–1858“ → [(1856, 1858)], „1871 a 1875“ → [(1871, 1871), (1875, 1875)], „asi 1782“ → [(1782, 1782)]."""
    y = roky(text)
    if not y:
        return []
    if len(y) > 1 and re.search(r"\d\s*(?:a|,|;)\s", str(text)) and not re.search(r"mezi|až|[–-]", str(text)):
        return [(x, x) for x in y]
    return [(min(y), max(y))]


def drzitele(owners, letos):
    """Držitelé s roky pro pás: [{i, od, do, st, presne}], mezery mezi nimi jako {i: None, st: "unk"}.
    Bez `do` víme jen o roku `od` (konec nedomýšlet); „dosud“ = do letoška."""
    out = []
    for i, o in enumerate(owners):
        a, b = roky(o["since"]), roky(o["until"])
        if not a and not b:
            continue
        od = min(a or b)
        dosud = bool(DODNES.search(o["until"]))
        do = letos if dosud else max(b) if b else od
        out.append(dict(i=i, od=od, do=max(od, do), st=o["st"], presne=not (NEPRESNE.search(o["since"]) or NEPRESNE.search(o["until"])), **({"dosud": True} if dosud else {})))
    mezery, konec = [], None
    for x in sorted(out, key=lambda x: (x["od"], x["do"])):
        if konec is not None and x["od"] > konec + 1:
            mezery.append(dict(i=None, od=konec, do=x["od"], st="unk", presne=False))
        konec = max(konec or 0, x["do"])
    return sorted(out + mezery, key=lambda x: (x["od"], x["do"]))


def rody(pas, owners):
    """Po sobě jdoucí držitelé se stejným `rod` (jedna rodina, i po dceři) → [{nazev, od, do}]."""
    out = []
    for x in pas:
        r = owners[x["i"]].get("rod") if x["i"] is not None else ""
        if r and out and out[-1]["nazev"] == r:
            out[-1]["do"] = max(out[-1]["do"], x["do"])
        else:
            out.append(dict(nazev=r, od=x["od"], do=x["do"]))
        if x.get("dosud"):
            out[-1]["dosud"] = True
    return [r for r in out if r["nazev"]]


def obyvatele(lide, dum):
    """Lidé z lide.json s roky, kdy jsou v domě: [{id, od, do, nar, asi, narozen, zemrel, svatba}], nejstarší první."""
    v_dome = L.jen_dum(lide, dum)
    deti = {}
    for p in v_dome.values():
        n = L.narozen(p)
        if n and L.udalost(p, "narozeni").get("dum") == dum:
            for rodic in ("otec", "matka"):
                if p.get(rodic):
                    deti.setdefault(p[rodic], []).append(n["y"])
    out = []
    for i, p in v_dome.items():
        n, u = L.narozen(p), L.zemrel(p)
        narozen = n["y"] if n and L.udalost(p, "narozeni").get("dum") == dum else None
        zemrel = u["y"] if u and L.udalost(p, "umrti").get("dum") == dum else None
        svatby = [d["y"] for s in p.get("svatby", []) if s.get("dum") == dum and (d := L.datum(s.get("datum")))]
        body = roky(p.get("dolozen")) + deti.get(i, []) + svatby + [y for y in (narozen, zemrel) if y]
        if not body:
            continue
        od, do = min(body), max(body)
        if u:
            do = max(od, min(do, u["y"]))   # otec mohl umřít před narozením dítěte
        out.append(dict(id=i, od=od, do=do, nar=n["y"] if n else None, asi=bool(n and not n["presne"]),
                        narozen=narozen, zemrel=zemrel, svatba=svatby))
    return sorted(out, key=lambda x: (x["nar"] or x["od"], x["od"], x["id"]))


def spocti(dum, h, lide, pocty, obec, maps, letos=None):
    """Podklad pro jeden dům, nebo None, když jsou dohledaní méně než dva držitelé s rokem. h = dům ze site.json."""
    letos = letos or datetime.date.today().year
    pas = drzitele(h["owners"], letos)
    if sum(x["i"] is not None and x["st"] != "unk" for x in pas) < 2:
        return None
    lidi = obyvatele(lide, dum)
    sc = [dict(rok=L.datum(x["rok"])["y"], lidi=x.get("lidi"), zvirata=x.get("zvirata", {}))
          for x in pocty.values() if x.get("dum") == dum and L.datum(x.get("rok"))]
    cisla = [y for n in h["numbers"] for y in roky(n["when"])[:1]]
    od = min([x["od"] for x in pas] + [x["od"] for x in lidi] + cisla)
    do = max([x["do"] for x in pas] + [x["do"] for x in lidi])
    if od == do:
        return None

    def v_rozsahu(udalosti, nejdele=None):
        out = []
        for i, e in enumerate(udalosti):
            u = [(a, b) for a, b in useky(e["year"]) if b >= od and a <= do and (nejdele is None or b - a <= nejdele)]
            if u:
                out.append(dict(i=i, useky=u))
        return out
    return dict(od=od, do=do, pas=pas, rody=rody(pas, h["owners"]), lide=lidi, scitani=sorted(sc, key=lambda x: x["rok"]),
                udalosti=v_rozsahu(h["events"]), obec=v_rozsahu(obec, OBEC_NEJDELE),
                mapy=[dict(i=i, od=u[0][0], do=u[0][1]) for i, m in enumerate(maps) if m["aligned"] and (u := useky(m["year"]))])


def pridej(site, data_dir):
    """Do každého domu v site.json doplní `rok`. Mapy jen u hlavního domu: rámec Domu v čase je kolem něj."""
    lide, pocty = L.nacti(data_dir, "lide"), L.nacti(data_dir, "pocty")
    znami = site.get("osoby") or {}
    lide = {i: p for i, p in lide.items() if i in znami}   # kdo může žít a web ho nemá ukazovat, ve výpočtu není
    for slug, h in site["houses"].items():
        r = spocti(h["key"], h, lide, pocty, site["village"]["events"], site["maps"] if slug == site["mainHouse"] else [])
        if r:
            h["rok"] = r


def main():
    if len(sys.argv) != 3 or not sys.argv[2].isdigit():
        sys.exit(__doc__)
    import json
    path = os.path.join(ROOT, "web", "src", "data", "site.json")
    if not os.path.exists(path):
        sys.exit("dum_v_roce.py: chybí web/src/data/site.json – nejdřív v kořeni projektu: python3 -I tools/export_web.py")
    with open(path, encoding="utf-8") as f:
        site = json.load(f)
    h = next((h for h in site["houses"].values() if sys.argv[1] in (h["key"], h["slug"])), None)
    if not h or not h.get("rok"):
        sys.exit(f"dům {sys.argv[1]}: není v domy.py, nebo nemá aspoň dva držitele s rokem")
    y, r = int(sys.argv[2]), h["rok"]
    print(f"rozsah {r['od']}–{r['do']}")
    for x in r["pas"]:
        if x["od"] <= y <= x["do"]:
            o = h["owners"][x["i"]] if x["i"] is not None else None
            print("držitel:", f"{o['name']} ({o['since']} – {o['until'] or '?'})" if o else "nevíme")
    for x in r["lide"]:
        if x["od"] <= y <= x["do"]:
            print("v domě:", site["osoby"][x["id"]]["jmeno"], f"({x['od']}–{x['do']})")
    for x in r["udalosti"]:
        if any(a <= y <= b for a, b in x["useky"]):
            print("událost:", h["events"][x["i"]]["year"], h["events"][x["i"]]["text"][:90])


if __name__ == "__main__":
    main()
