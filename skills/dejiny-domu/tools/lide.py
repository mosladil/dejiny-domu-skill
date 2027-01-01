"""Jména a statistiky lidí z domu: čte data/lide.json a data/pocty.json a počítá podklady pro stránky /jmena/ a /statistiky/.

Použití (z kořene projektu):
  lide.py            -> souhrn (kolik dětí, matek, úmrtí…) a chyby v datech
  lide.py matky      -> matky, které v domě rodily, a jejich děti
Zapisuje se přes zapis.py lide <id> … / zapis.py pocty <id> … (tvar: reference/lide.md). Nic se nedomýšlí: počítá se
jen to, co je v datech, a údaj se stavem jiným než `doc` se vykáže zvlášť.
export_web.py volá pridej(), kontrola.py volá kontrola(). Bez souboru lide.json se na webu nic nezmění.

Stránky, graf a myšlenka vycházejí ze stránek Jména a Statistiky ve skillu rodokmen (sarsonj/rodokmen-skill, PR #237
a #243, MIT); počítání je jiné, protože dějiny domu nemají strom předků, ale lidi, kteří v domě žili.
"""
import datetime, json, os, re, sys
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MIN_LIDI = 10     # méně zaznamenaných lidí = stránky se nevytvoří
MIN_UDAJU = 5     # část stránky Statistiky s méně údaji se neukáže
MOZNA_ZIJE = 110  # kdo se narodil (nebo je doložen) později než před tolika lety a nemá úmrtí, může žít
MESICE = ["leden", "únor", "březen", "duben", "květen", "červen", "červenec", "srpen", "září", "říjen", "listopad", "prosinec"]
DNY = ["pondělí", "úterý", "středa", "čtvrtek", "pátek", "sobota", "neděle"]
VEK_UMRTI = [("do 1 roku", 0, 1), ("1–4 roky", 1, 5), ("5–14 let", 5, 15), ("15–39 let", 15, 40), ("40–59 let", 40, 60),
             ("60–79 let", 60, 80), ("80 a víc", 80, 200)]
ZVIRATA = ["skot", "ovce", "kozy", "prasata", "koně", "slepice", "ostatní drůbež", "úly"]
POLE = {"jmeno", "prijmeni", "rodne", "pohlavi", "rodina", "domy", "narozeni", "umrti", "svatby", "otec", "matka", "povolani",
        "odkud", "dolozen", "note", "r"}


def datum(text):
    """„15. 11. 1776“, „11/1776“, „1776“, „asi 1746“ → dict(y, m, d, presne) nebo None. Přesné = bez „asi/před/po/?“."""
    s = str(text or "").strip()
    m = re.search(r"(?:(\d{1,2})\.\s*)?(?:(\d{1,2})[./]\s*)?(\d{4})", s)
    if not m:
        return None
    d, mes = m.group(1), m.group(2)
    if d and not mes:
        d = None
    out = dict(y=int(m.group(3)), m=int(mes) if mes else None, d=int(d) if d else None,
               presne=not re.search(r"asi|kolem|před|po |snad|\?|≈", s[:m.start()] + s[m.end():]))
    try:
        datetime.date(out["y"], out["m"] or 1, out["d"] or 1)
    except ValueError:
        return None
    return out


def vek_z_textu(text):
    """„64 let“, „1 rok a 8 měsíců“, „14 týdnů“, „2 dny“, „hodinu“ → roky (float) nebo None."""
    s = str(text or "").lower()
    celkem, nalez = 0.0, False
    for vzor, delitel in ((r"(\d+)\s*(?:let|rok)", 1), (r"(\d+)\s*měs", 12), (r"(\d+)\s*týd", 52.18), (r"(\d+)\s*(?:dn|den)", 365.25)):
        for n in re.findall(vzor, s):
            celkem, nalez = celkem + int(n) / delitel, True
    return celkem if nalez else (0.0 if "hod" in s or "při porodu" in s else None)


def rozdil(a, b):
    """Roky od data a do data b; bez dne a měsíce jen rozdíl letopočtů."""
    if a["m"] and b["m"]:
        return (datetime.date(b["y"], b["m"], b["d"] or 15) - datetime.date(a["y"], a["m"], a["d"] or 15)).days / 365.25
    return float(b["y"] - a["y"])


def nacti(data_dir, nazev):
    path = os.path.join(data_dir, nazev + ".json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)


def udalost(p, co):
    return p.get(co) or {}


def narozen(p):
    return datum(udalost(p, "narozeni").get("datum"))


def zemrel(p):
    return datum(udalost(p, "umrti").get("datum"))


def vek_umrti(p):
    """Věk při úmrtí: z přesných dat, jinak jak ho uvádí zápis, jinak z přibližných roků."""
    n, u = narozen(p), zemrel(p)
    if n and u and n["presne"] and u["presne"] and n["m"] and u["m"]:
        return max(0.0, rozdil(n, u))
    v = vek_z_textu(udalost(p, "umrti").get("vek"))
    return v if v is not None else (max(0.0, rozdil(n, u)) if n and u else None)


def muze_zit(p, letos):
    if p.get("umrti"):
        return False
    n = narozen(p)
    roky = [n["y"]] if n else [d["y"] for d in (datum(x) for x in [dolozen(p), *(s.get("datum") for s in p.get("svatby", []))]) if d]
    return not roky or max(roky) > letos - MOZNA_ZIJE


def cele_jmeno(p):
    s = f"{p.get('jmeno') or '(beze jména)'} {p.get('prijmeni', '')}".strip()
    return s + (f", roz. {p['rodne']}" if p.get("rodne") else "")


# Starší, jinak psané, německé a latinské podoby téhož jména (stejný seznam má skill rodokmen v lib/jmena.js). Domácké podoby,
# které mohou patřit víc jménům (Mařena), se nesjednocují.
PODOBY = {
    "Jiří": ["Jiřík", "Jíra", "Georg", "Georgius"], "Matouš": ["Mathauš", "Matouž"], "Josef": ["Jozef", "Joseph"], "Tomáš": ["Thomáš", "Thomas"],
    "Jan": ["Johann", "Johannes", "Joannes"], "Vilém": ["Wilhelm"], "Šebestián": ["Sebastian", "Sebastián"], "Jindřich": ["Hendrich", "Heinrich"], "Fridrich": ["Friedrich"], "Fridricha": ["Friedricha"],
    "František": ["Franz"], "Václav": ["Wenzel"], "Pavel": ["Paul"], "Petr": ["Peter"], "Jakub": ["Jakob", "Jacob"], "Ondřej": ["Andreas"], "Vavřinec": ["Lorenz"],
    "Ludmila": ["Lidmila", "Lydmila", "Ludmilla"], "Magdalena": ["Magdaléna", "Majdalena", "Majdaléna", "Mandelena", "Mandalena"], "Marianna": ["Mariana", "Mariána"],
    "Kateřina": ["Kateřyna", "Katharina"], "Terezie": ["Terezia", "Teresie", "Theresia"], "Johana": ["Johanna"], "Juliana": ["Juliána", "Julianna"], "Rozálie": ["Rosalie", "Rozalie"],
    "Rozina": ["Rosina"], "Markéta": ["Margaretha", "Margarethe"], "Alžběta": ["Elisabeth"], "Barbora": ["Barbara"], "Marie": ["Maria"],
}
ZAKLAD = {x: z for z, podoby in PODOBY.items() for x in podoby}
SVETCI = {"Evangelista", "Křtitel", "Baptista", "Nepomuk", "Nepomucký", "Xaver", "Xaverský", "Paduánský", "Romana", "Boromejský"}   # druhé jméno jen upřesňuje světce


def krestni_jmena(p):
    """Jména, jak jsou psaná: „Marie Anna“ → [Marie, Anna], „Jan Evangelista“ → [Jan]."""
    j = re.sub(r"\([^)]*\)", " ", p.get("jmeno") or "").split()
    return [x for n, x in enumerate(j) if not n or x not in SVETCI]


def hlavni_jmeno(p):
    """První jméno v podobě, pod kterou se počítá („Lidmila“ → Ludmila); podle něj se pozná jméno po rodiči a po sourozenci."""
    j = krestni_jmena(p)
    return ZAKLAD.get(j[0], j[0]) if j else ""


def rok_cloveka(p):
    """Rok na ose: narození, jinak kdy byl v domě nebo kdy zemřel."""
    d = narozen(p) or datum(dolozen(p)) or zemrel(p) or next((x for s in p.get("svatby", []) if (x := datum(s.get("datum")))), None)
    return d["y"] if d else None


def kontrola(lide, pocty, domy, zapisy):
    """(chyby, upozornění) v lide.json a pocty.json. domy, zapisy = známé klíče domů a zápisů."""
    err, warn = [], []
    for i, p in lide.items():
        kde = f"lide.json {i}"
        if not isinstance(p, dict):
            err.append(f"{kde}: položka musí být objekt")
            continue
        if neznama := set(p) - POLE:
            err.append(f"{kde}: neznámé pole {', '.join(sorted(neznama))} (reference/lide.md)")
        if p.get("pohlavi") not in ("M", "Z", "?"):
            err.append(f"{kde}: pohlavi musí být M, Z nebo ? (neznámé)")
        for rodic, pohl in (("otec", "M"), ("matka", "Z")):
            if p.get(rodic) and p[rodic] not in lide:
                err.append(f"{kde}: {rodic} „{p[rodic]}“ v lide.json není")
            elif p.get(rodic) and lide[p[rodic]].get("pohlavi") != pohl:
                err.append(f"{kde}: {rodic} „{p[rodic]}“ nemá pohlavi {pohl}")
        udalosti = [("narozeni", udalost(p, "narozeni")), ("umrti", udalost(p, "umrti"))] + [("svatba", s) for s in p.get("svatby", [])]
        for co, u in udalosti:
            if u.get("datum") and not datum(u["datum"]):
                err.append(f"{kde}: {co}: datum „{u['datum']}“ nejde přečíst")
            if u.get("dum") and u["dum"] not in domy:
                err.append(f"{kde}: {co}: dům „{u['dum']}“ není v domy.py")
            if co == "svatba" and u.get("s") and u["s"] not in lide:
                err.append(f"{kde}: svatba: „{u['s']}“ v lide.json není (jméno cizího člověka patří do s_kym)")
        for s in p.get("svatby", []):
            if s.get("z_domu") and s["z_domu"] not in domy:
                err.append(f"{kde}: svatba: dům „{s['z_domu']}“ není v domy.py")
        for d in [*p.get("domy", []), *(p["dolozen"] if isinstance(p.get("dolozen"), dict) else [])]:
            if d not in domy:
                err.append(f"{kde}: dům „{d}“ není v domy.py")
        for r in p.get("r", []):
            if r not in zapisy:
                err.append(f"{kde}: zápis „{r}“ neexistuje")
        n, u = narozen(p), zemrel(p)
        if n and u and n["presne"] and u["presne"] and rozdil(n, u) < (0 if n["d"] and u["d"] else -0.1):   # bez dne se počítá 15.
            err.append(f"{kde}: úmrtí je před narozením")
        m = lide.get(p.get("matka"), {})
        if n and (mn := narozen(m)) and not 13 <= rozdil(mn, n) <= 55:
            warn.append(f"{kde}: matce by při porodu bylo {round(rozdil(mn, n))} let – ověř")
    for i, x in pocty.items():
        if not datum(x.get("rok")):
            err.append(f"pocty.json {i}: chybí rok")
        if x.get("dum") and x["dum"] not in domy:
            err.append(f"pocty.json {i}: dům „{x['dum']}“ není v domy.py")
        for r in x.get("r", []):
            if r not in zapisy:
                err.append(f"pocty.json {i}: zápis „{r}“ neexistuje")
        if cizi := set(x.get("zvirata", {})) - set(ZVIRATA):
            err.append(f"pocty.json {i}: neznámé zvíře {', '.join(sorted(cizi))} (znám: {', '.join(ZVIRATA)})")
    return err, warn


def dolozen(p, dum=None):
    """Kdy je člověk v domě doložený. `dolozen` je text, nebo {klíč domu: text} u toho, kdo žil ve více domech."""
    d = p.get("dolozen")
    if isinstance(d, dict):
        return str(d.get(dum) or "") if dum else ", ".join(str(x) for x in d.values() if x)
    return str(d or "")


def domy_cloveka(p):
    """Klíče domů, ke kterým člověk patří: `domy`, místa narození, úmrtí a svateb, `dolozen` po domech."""
    d = p.get("dolozen")
    return {x for x in [*p.get("domy", []), *(d if isinstance(d, dict) else []), udalost(p, "narozeni").get("dum"),
                        udalost(p, "umrti").get("dum"), *(s.get("dum") for s in p.get("svatby", []))] if x}


def jen_dum(lide, dum):
    """Lidé jednoho domu; události z jiného domu zůstanou (roky, věk), ale nepočítají se jako události v tomto domě."""
    out = {}
    for i, p in lide.items():
        if dum not in domy_cloveka(p):
            continue
        q = dict(p, domy=[dum], dolozen=dolozen(p, dum))
        for co in ("narozeni", "umrti"):
            if udalost(p, co).get("dum") not in (None, dum):
                q[co] = {k: v for k, v in p[co].items() if k != "dum"}
        q["svatby"] = [s for s in p.get("svatby", []) if (s.get("z_domu") or s.get("dum") or dum) == dum]
        out[i] = q
    return out


def _pohlavi(p):
    return {"M": 0, "Z": 1}.get(p.get("pohlavi"), 2)


def _radek(label, lidi):
    vals = [0, 0, 0]
    for _, p in lidi:
        vals[_pohlavi(p)] += 1
    return dict(label=label, vals=vals, kdo=[i for i, _ in lidi])


def _desetileti(lidi, rok):
    """Řádky po desetiletích od prvního do posledního, i prázdná (mezera v pramenech je taky údaj)."""
    if not lidi:
        return []
    po = {}
    for i, p in lidi:
        po.setdefault(rok(p) // 10 * 10, []).append((i, p))
    return [_radek(f"{d}–{d + 9}", po.get(d, [])) for d in range(min(po), max(po) + 1, 10)]


def _orez(radky):
    """Bez prázdných řádků na začátku a na konci (uvnitř zůstanou)."""
    plne = [i for i, x in enumerate(radky) if sum(x["vals"])]
    return radky[plne[0]:plne[-1] + 1] if plne else []


def _pocty(hodnoty):
    """{hodnota: [id]} → řádky od nejčastější."""
    return [dict(label=k, vals=[len(v)], kdo=v) for k, v in sorted(hodnoty.items(), key=lambda kv: (-len(kv[1]), kv[0]))]


def _prumer(a):
    return round(sum(a) / len(a), 1) if a else None


def spocti(lide, pocty, zijici=False, letos=None, dum=None):
    """Podklady obou stránek, nebo None, když je lidí málo. dum = klíč domu: jen lidé a události toho domu. zijici=True: počítat i ty, kdo mohou žít (soukromý web)."""
    letos = letos or datetime.date.today().year
    skryto = {i for i, p in lide.items() if not zijici and muze_zit(p, letos)}
    vse = L = {i: p for i, p in lide.items() if i not in skryto}
    if dum:
        L = jen_dum(vse, dum)
        skryto = {i for i in skryto if dum in domy_cloveka(lide[i])}
        pocty = {i: x for i, x in pocty.items() if x.get("dum") in (None, dum)}
    if len(L) < MIN_LIDI:
        return None
    nar = [(i, p) for i, p in L.items() if udalost(p, "narozeni").get("dum")]
    nar.sort(key=lambda x: (lambda d: (d["y"], d["m"] or 0, d["d"] or 0) if d else (9999, 0, 0))(narozen(x[1])))
    nar_doc = [x for x in nar if x[1]["narozeni"].get("st", "doc") == "doc"]
    umr = [(i, p) for i, p in L.items() if udalost(p, "umrti").get("dum")]
    svatby, kdo_svatba = {}, {}   # klíč (dvojice, rok) → svatba; pár se počítá jednou, i když svatbu mají zapsanou oba
    for i, p in L.items():
        for s in p.get("svatby", []):
            klic = frozenset((i, s.get("s") or i, str((datum(s.get("datum")) or {}).get("y"))))
            svatby.setdefault(klic, s)
            kdo_svatba.setdefault(klic, []).append(i)
    sv_mesice, sv_dny = [[] for _ in MESICE], [[] for _ in range(7)]
    for klic, s in svatby.items():
        d = datum(s.get("datum"))
        if d and d["presne"] and d["d"]:
            sv_mesice[d["m"] - 1].append(kdo_svatba[klic][0])
            sv_dny[datetime.date(d["y"], d["m"], d["d"]).weekday()].append(kdo_svatba[klic][0])
    rozdily = []   # věk muže − věk ženy, jen u párů, kde známe narození obou
    for klic, s in svatby.items():
        i, j = kdo_svatba[klic][0], s.get("s")
        a, b = (i, j) if L[i].get("pohlavi") == "M" else (j, i)
        if j in vse and {vse[a].get("pohlavi"), vse[b].get("pohlavi")} == {"M", "Z"} and (na := narozen(vse[a])) and (nb := narozen(vse[b])):
            rozdily.append((int(rozdil(na, nb)), i))

    # matky, které v domě rodily
    deti_matek = {}
    for i, p in nar:
        if p.get("matka") in L:
            deti_matek.setdefault(p["matka"], []).append((i, p))
    matky = []
    for m, deti in deti_matek.items():
        mn = narozen(L[m])
        veky = [rozdil(mn, narozen(p)) for _, p in deti if mn and narozen(p)]
        roky = [narozen(p)["y"] for _, p in deti if narozen(p)]
        matky.append(dict(id=m, deti=len(deti), kdo=[i for i, _ in deti], od=min(roky, default=None), do=max(roky, default=None),
                          vek_od=int(min(veky)) if veky else None, vek_do=int(max(veky)) if veky else None,
                          asi=bool(mn and not mn["presne"]),
                          zemrelo=sum(1 for _, p in deti if (v := vek_umrti(p)) is not None and v < 1)))
    matky.sort(key=lambda x: (-x["deti"], x["od"] or 9999))

    # kolik bylo rodičům, když se v domě narodilo dítě
    vek_rodicu = {"otec": [], "matka": []}
    for i, p in nar:
        for kdo, seznam in vek_rodicu.items():
            if (r := vse.get(p.get(kdo))) and (rn := narozen(r)) and narozen(p):
                seznam.append((rozdil(rn, narozen(p)), i))
    def rodice_ve_veku(a):
        k = [[i for v, i in s if a <= v < a + 5] for s in vek_rodicu.values()]
        return dict(label=f"{a}–{a + 4}", vals=[len(x) for x in k], kdo=list(dict.fromkeys(k[0] + k[1])))

    # osud dětí narozených v domě
    osud = {k: [] for k in ("do 1 roku", "1–14 let", "dospělost", "nevíme")}
    for i, p in nar:
        v = vek_umrti(p)
        dospel = (v is not None and v >= 15) or vse[i].get("svatby") or any(q.get("otec") == i or q.get("matka") == i for q in vse.values()) \
            or ((d := datum(dolozen(vse[i]))) and narozen(p) and d["y"] - narozen(p)["y"] >= 15)
        osud["dospělost" if dospel else "nevíme" if v is None else "do 1 roku" if v < 1 else "1–14 let"].append((i, p))

    veky_u = [(i, p, vek_umrti(p)) for i, p in umr if vek_umrti(p) is not None]
    dospeli = [(p, vek_umrti(p)) for p in L.values() if zemrel(p) and (vek_umrti(p) or 0) >= 15]
    nejdele = sorted(((int(v), i) for i, p in L.items() if zemrel(p) and (v := vek_umrti(p)) and v >= 15), key=lambda x: (-x[0], x[1]))[:3]
    pricina, povolani, odkud = {}, {}, {}
    for i, p in umr:
        if x := p["umrti"].get("pricina"):
            pricina.setdefault(x, []).append(i)
    for i, p in L.items():
        for x in p.get("povolani", []):
            povolani.setdefault(x, []).append(i)
        if p.get("odkud"):
            odkud.setdefault(p["odkud"], []).append(i)
    vek_svatby = []
    for i, p in L.items():
        for s in p.get("svatby", [])[:1]:   # první zapsaná svatba
            n, d = narozen(p), datum(s.get("datum"))
            if n and d:
                vek_svatby.append((int(rozdil(n, d)), i, p))

    def po_mesicich(lidi, co):
        po = [[] for _ in MESICE]
        for i, p in lidi:
            if (d := datum(p[co].get("datum"))) and d["m"]:
                po[d["m"] - 1].append((i, p))
        return [_radek(MESICE[k], x) for k, x in enumerate(po)] if sum(map(len, po)) >= MIN_UDAJU else []

    # jména: po rodičích a po starším sourozenci, který už nežil
    dedeni = dict(synove=0, po_otci=0, dcery=0, po_matce=0, po_sourozenci=[])
    for i, p in nar:
        j = hlavni_jmeno(p)
        rodic = {"M": "otec", "Z": "matka"}.get(p.get("pohlavi"))
        if j and rodic and p.get(rodic) in L and hlavni_jmeno(L[p[rodic]]):
            a, b = ("synove", "po_otci") if rodic == "otec" else ("dcery", "po_matce")
            dedeni[a] += 1
            dedeni[b] += hlavni_jmeno(L[p[rodic]]) == j
        for k, q in L.items():
            rodice = [x for x in ("otec", "matka") if p.get(x) and p.get(x) == q.get(x)]
            if j and k != i and rodice and q.get("pohlavi") == p.get("pohlavi") and hlavni_jmeno(q) == j and zemrel(q) and narozen(p) \
                    and rozdil(zemrel(q), narozen(p)) >= 0 and (narozen(q) or {"y": 0})["y"] <= narozen(p)["y"]:
                dedeni["po_sourozenci"].append(i)
                break

    nar_id = {i for i, _ in nar}
    jmena, podoby = {}, {}   # „Marie Anna“ je u obou jmen; jinak psané podoby jsou pohromadě
    for i, p in L.items():
        for n in dict.fromkeys(krestni_jmena(p)):
            k = (_pohlavi(p), ZAKLAD.get(n, n))
            if i not in jmena.setdefault(k, []):
                jmena[k].append(i)
            if n in ZAKLAD:
                podoby.setdefault(k, {}).setdefault(n, []).append(i)
    def rada(ids, pohl):
        """Nejdelší řada z otce na syna (z matky na dceru), kde jméno přecházelo, od nejstaršího; a kolik lidí ho má po rodiči."""
        rodic = {0: "otec", 1: "matka"}.get(pohl)
        po = {i: L[i].get(rodic) for i in ids if L[i].get(rodic) in ids}
        nej = []
        for i in ids:
            r = [i]
            while (x := po.get(r[0])) and x not in r:
                r.insert(0, x)
            nej = max(nej, r, key=len)
        return nej if len(nej) > 1 else [], len(po)
    def radky_jmen(pohl):
        out = []
        for (x, j), ids in jmena.items():
            if x == pohl:
                r, po = rada(ids, pohl)
                pod = podoby.get((x, j), {})
                if len(pod) == 1 and len(ids) == len(*pod.values()):   # všichni se píšou stejně: jméno zůstane jako v zápisech
                    j, pod = next(iter(pod)), {}
                out.append(dict(jmeno=j, pocet=len(ids), narozeno=sum(i in nar_id for i in ids), kdo=ids, rada=r, po_rodici=po,
                                podoby=[[n, len(k)] for n, k in sorted(pod.items(), key=lambda kv: -len(kv[1]))]))
        return sorted(out, key=lambda r: (-r["pocet"], r["jmeno"]))
    rodiny = {}
    for i, p in L.items():
        rodiny.setdefault(p.get("rodina") or "ostatní", []).append(i)
    def rod(i, co):
        """Rodina, ke které událost patří: dcera narozená v domě a provdaná do další rodiny se narodila v rodině rodičů."""
        rodice = [L[L[i][x]].get("rodina") for x in ("otec", "matka") if L[i].get(x) in L]
        return rodice[0] if co == "narozeni" and L[i].get("rodne") and rodice else L[i].get("rodina")

    def v_dome(ids):
        """Roky, kdy je rodina v domě doložená: narození a úmrtí v domě a `dolozen` (i rozsah „1848–1853“)."""
        out = []
        for i in ids:
            out += [int(y) for y in re.findall(r"\d{4}", dolozen(L[i]))]
            out += [d["y"] for co, d in (("narozeni", narozen(L[i])), ("umrti", zemrel(L[i])))
                    if d and udalost(L[i], co).get("dum") and rod(i, co) == L[i].get("rodina")]
        return (min(out), max(out)) if out else (9999, None)
    domy = sorted({d for p in L.values() for d in [*p.get("domy", []), udalost(p, "narozeni").get("dum"), udalost(p, "umrti").get("dum")] if d})
    M, Z = [v for p, v in dospeli if p["pohlavi"] == "M"], [v for p, v in dospeli if p["pohlavi"] == "Z"]
    radky_pocty = sorted((dict(x, id=i, rok=str(x["rok"])) for i, x in pocty.items()), key=lambda x: datum(x["rok"])["y"])
    return dict(
        osoby={i: dict(jmeno=cele_jmeno(p), pohlavi=p.get("pohlavi"), rodina=p.get("rodina") or "ostatní", r=p.get("r", []),
                       let=_roky(p), rok=rok_cloveka(p)) for i, p in L.items()},
        domy=domy, skryto=len(skryto), min=MIN_UDAJU,
        rodiny=[dict(nazev=k, kdo=v, od=v_dome(v)[0] if v_dome(v)[1] else None, do=v_dome(v)[1], narozeno=sum((rod(i, "narozeni") or "ostatní") == k for i in nar_id),
                     zemrelo=sum(bool(udalost(L[i], "umrti").get("dum")) for i in v))
                for k, v in sorted(rodiny.items(), key=lambda kv: (kv[0] == "ostatní", v_dome(kv[1])[0]))],
        jmena=dict(muzi=radky_jmen(0), zeny=radky_jmen(1), dedeni=dedeni),
        cisla=dict(lidi=len(L), narozeni=len(nar), dolozeno=len(nar_doc), chlapci=sum(p["pohlavi"] == "M" for _, p in nar),
                   divky=sum(p["pohlavi"] == "Z" for _, p in nar), matky=len(matky), umrti=len(umr), svatby=len(svatby), svatby_v_dome=sum(bool(s.get("dum")) for s in svatby.values()),
                   bez_matky=sum(p.get("matka") not in L for _, p in nar)),
        narozeni=dict(desetileti=_desetileti([x for x in nar if narozen(x[1])], lambda p: narozen(p)["y"]), mesice=po_mesicich(nar, "narozeni")),
        matky=matky,
        vek_rodicu=dict(radky=_orez([rodice_ve_veku(a) for a in range(10, 85, 5)]) if len(vek_rodicu["matka"]) >= MIN_UDAJU else [],
                        otcove=_prumer([v for v, _ in vek_rodicu["otec"]]), matky=_prumer([v for v, _ in vek_rodicu["matka"]])),
        osud=[_radek(k, v) for k, v in osud.items()],
        umrti=dict(desetileti=_desetileti([x for x in umr if zemrel(x[1])], lambda p: zemrel(p)["y"]), mesice=po_mesicich(umr, "umrti"),
                   vek=[_radek(n, [(i, p) for i, p, v in veky_u if a <= v < b]) for n, a, b in VEK_UMRTI], s_vekem=len(veky_u),
                   priciny=_pocty(pricina)),
        nejdele=[dict(id=i, vek=v) for v, i in nejdele],
        delka=dict(muzi=_prumer(M), zeny=_prumer(Z), n_muzi=len(M), n_zeny=len(Z)),
        svatby=dict(mesice=[dict(label=m, vals=[len(k)], kdo=k) for m, k in zip(MESICE, sv_mesice)], dny=[dict(label=d, vals=[len(k)], kdo=k) for d, k in zip(DNY, sv_dny)],
                    rozdily=[dict(vek=v, id=i) for v, i in rozdily],
                    vek=_orez([_radek(f"{a}–{a + 4} let", [(i, p) for v, i, p in vek_svatby if a <= v < a + 5]) for a in range(15, 80, 5)])
                    if len(vek_svatby) >= MIN_UDAJU else [],
                    muzi=_prumer([v for v, _, p in vek_svatby if p["pohlavi"] == "M"]), zeny=_prumer([v for v, _, p in vek_svatby if p["pohlavi"] == "Z"])),
        povolani=_pocty(povolani), odkud=_pocty(odkud), zvirata=ZVIRATA,
        domacnosti=[x for x in radky_pocty if x.get("dum")], obec=[x for x in radky_pocty if not x.get("dum")],
    )


def _roky(p):
    n, u = udalost(p, "narozeni").get("datum"), udalost(p, "umrti").get("datum")
    def rok(t):
        d = datum(t)
        return None if not d else str(d["y"]) if d["presne"] else f"asi {d['y']}"
    a, b = rok(n), rok(u)
    if a and b:
        return b if a.endswith(b) else f"{a}–{b}"
    return f"* {a}" if a else f"† {b}" if b else (f"v domě {dolozen(p)}" if dolozen(p) else "")


def slug_osoby(i):
    return i.replace("_", "-")


def _jmena_karty(n):
    """„Anna Nováková, roz. Dvořáková“ → (Anna, {Nováková, Dvořáková}); karta více lidí nebo „Děti …“ → None."""
    hlava, _, rodne = re.sub(r"\([^)]*\)", " ", n).partition(", roz.")
    slova = hlava.split()
    if len(slova) < 2 or " a " in hlava:
        return None
    return " ".join(slova[:-1]), {slova[-1], *rodne.split()}


def karty_osob(lide, karty, dum):
    """Karta obyvatele z domy.py → člověk z lide.json: {pořadí karty: id}. Rozhoduje pole `osoba`, jinak jméno a rok
    narození; když sedí víc lidí, rozhodnou společné zápisy. Nejednoznačné se nespojí (hlásí kontrola.py)."""
    kandidati = {i: p for i, p in lide.items() if dum in domy_cloveka(p)}
    out = {}
    for k, o in enumerate(karty):
        if o.get("osoba"):
            if o["osoba"] in lide:
                out[k] = o["osoba"]
            continue
        jm = _jmena_karty(o.get("n", ""))
        if not jm:
            continue
        m = re.match(r"\D*?(\d{4})", re.split(r"dolož|v domě", str(o.get("y", "")))[0])
        rok = int(m.group(1)) if m else None
        shoda = []
        for i, p in kandidati.items():
            n = narozen(p)
            if p.get("jmeno") == jm[0] and {p.get("prijmeni"), p.get("rodne")} & jm[1] and (not rok or not n or n["y"] == rok):
                shoda.append((len(set(p.get("r", [])) & set(o.get("r", []))), i))
        shoda.sort(reverse=True)
        if shoda and (len(shoda) == 1 or shoda[0][0] > shoda[1][0]):
            out[k] = shoda[0][1]
    for i in {i for i in out.values() if list(out.values()).count(i) > 1}:   # dvě karty na jednoho člověka: nevíme která
        out = {k: v for k, v in out.items() if v != i or karty[k].get("osoba")}
    return out


def osoby_na_web(lide):
    """Podklad pro stránky lidí /clovek/<slug>/: údaje z lide.json a rodina (jen lidé, kteří na webu jsou)."""
    def podle_veku(ids):
        return sorted(ids, key=lambda i: ((narozen(lide[i]) or {"y": 9999})["y"], (narozen(lide[i]) or {}).get("m") or 0, i))
    out = {}
    for i, p in lide.items():
        rodice = [p[x] for x in ("otec", "matka") if p.get(x) in lide]
        deti = [j for j, q in lide.items() if i in (q.get("otec"), q.get("matka"))]
        sourozenci = [j for j, q in lide.items() if j != i and any(q.get(x) and q.get(x) == p.get(x) for x in ("otec", "matka"))]
        manzele = {}   # svatba zapsaná u jednoho z manželů platí pro oba, rodiče společného dítěte bez svatby se neuvádějí jako manželé
        for kdo, s in [(s.get("s"), s) for s in p.get("svatby", [])] + [(j, s) for j, q in lide.items() for s in q.get("svatby", []) if s.get("s") == i]:
            klic = kdo or s.get("s_kym") or ""
            stary = manzele.get(klic, {})
            manzele[klic] = dict(id=kdo if kdo in lide else None, jmeno=s.get("s_kym", ""), datum=stary.get("datum") or str(s.get("datum") or ""))
        spolu = {j for d in deti for j in (lide[d].get("otec"), lide[d].get("matka")) if j in lide and j != i}
        out[i] = dict(slug=slug_osoby(i), jmeno=cele_jmeno(p), pohlavi=p.get("pohlavi"), let=_roky(p), rodina=p.get("rodina") or "",
                      narozeni={k: str(v) for k, v in udalost(p, "narozeni").items() if v}, umrti={k: str(v) for k, v in udalost(p, "umrti").items() if v},
                      povolani=p.get("povolani", []), odkud=p.get("odkud", ""), rodice=rodice, sourozenci=podle_veku(sourozenci),
                      manzele=list(manzele.values()), druzi_rodice=podle_veku(spolu - {m["id"] for m in manzele.values()}), deti=podle_veku(deti),
                      domy=sorted(domy_cloveka(p)), dolozen={d: dolozen(p, d) if isinstance(p.get("dolozen"), dict) else dolozen(p) for d in sorted(domy_cloveka(p))},
                      r=p.get("r", []), karty=[])
    return out


def pridej(site, data_dir, domy_py=None):
    """Doplní do site.json klíč `lide` a stránky do menu. Bez dat (nebo s málo lidmi) nechá site beze změny."""
    lide, cfg = nacti(data_dir, "lide"), site["config"]
    nast = cfg.get("lide") if isinstance(cfg.get("lide"), dict) else {}
    pocty, zijici = nacti(data_dir, "pocty"), nast.get("zijici") is True
    hlavni = str(cfg.get("hlavni_dum") or "")
    pd = nast.get("podle_domu")   # True = každý dům s dost lidmi; seznam čísel = jen tyhle domy
    domy = {str(d) for d in pd} if isinstance(pd, list) else {d for p in lide.values() for d in domy_cloveka(p)} if pd is True else set()
    # po domech: první je hlavní dům (adresa /statistiky/), další /statistiky/<slug>/; dům s málo lidmi stránku nemá
    po_domech = [(d, v) for d in sorted(domy, key=lambda d: (d != hlavni, d)) if (v := spocti(lide, pocty, zijici=zijici, dum=d))]
    vysledky = po_domech or [(None, v) for v in [spocti(lide, pocty, zijici=zijici)] if v]
    if not vysledky:
        return
    znama = {r["key"] for r in site["records"]}
    for n, (dum, v) in enumerate(vysledky):
        for o in v["osoby"].values():
            o["r"] = [r for r in o["r"] if r in znama]
        pozn = nast.get("poznamky") if not n else (nast.get("poznamky_domu") or {}).get(dum)
        v.update(dum=dum, poznamky={k: str(x) for k, x in (pozn or {}).items() if x})
        if n:
            v["obec"] = []   # čísla celé obce stačí jednou, u hlavního domu
    letos = datetime.date.today().year
    site["osoby"] = osoby_na_web({i: p for i, p in lide.items() if zijici or not muze_zit(p, letos)})
    for o in site["osoby"].values():
        o["r"] = [r for r in o["r"] if r in znama]
    for h in site["houses"].values():
        for k, i in karty_osob(lide, (domy_py or {}).get(h["key"], {}).get("obyvatele", []), h["key"]).items():
            if i in site["osoby"]:
                h["people"][k]["osoba"] = i
                site["osoby"][i]["karty"].append([h["slug"], k])
    site["lide"] = vysledky[0][1]
    if len(vysledky) > 1:
        site["lide_domy"] = [v for _, v in vysledky[1:]]
    menu = dict(cfg.get("menu") or {})
    navic = menu.get("navic") if isinstance(menu.get("navic"), list) else []
    uz = {x.get("url") for x in navic if isinstance(x, dict)}
    menu["navic"] = navic + [dict(url=u, nazev=n, skupina=2) for u, n in (("/jmena/", "Jména"), ("/statistiky/", "Statistiky")) if u not in uz]
    cfg["menu"] = menu


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        sys.exit(__doc__)
    data_dir = os.path.join(ROOT, "data")
    if not os.path.exists(os.path.join(data_dir, "STAV.md")):
        sys.exit(f"lide.py: {ROOT} není složka projektu (chybí data/STAV.md). Spusť projektovou kopii: python3 -I tools/lide.py")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from platnost import nacti_domy
    lide, pocty = nacti(data_dir, "lide"), nacti(data_dir, "pocty")
    zapisy = {z["klic"] for z in nacti(data_dir, "zaznamy") or []}
    ns, chyba = nacti_domy(os.path.join(data_dir, "domy.py"))
    if chyba:
        sys.exit(chyba)
    err, warn = kontrola(lide, pocty, ns.get("D", {}), zapisy)
    for e in err:
        print("CHYBA:", e)
    for w in warn:
        print("upozornění:", w)
    if err:
        sys.exit(1)
    s = spocti(lide, pocty, zijici=True)
    if not s:
        sys.exit(f"V data/lide.json je {len(lide)} lidí, stránky se ukážou od {MIN_LIDI}.")
    domy = sorted({d for p in lide.values() for d in domy_cloveka(p)})
    for d in domy if len(domy) > 1 else []:
        if v := spocti(lide, pocty, zijici=True, dum=d):
            c = v["cisla"]
            print(f"dům {d}: {c['lidi']} lidí, narozeno {c['narozeni']} ({c['dolozeno']} doloženo), zemřelo {c['umrti']}, svateb {c['svatby']}")
        else:
            print(f"dům {d}: méně než {MIN_LIDI} lidí, vlastní stránku nemá")
    if len(domy) > 1 and (bez := [i for i, p in lide.items() if not domy_cloveka(p)]):
        print("upozornění: bez domu (doplň pole domy):", ", ".join(bez))
    for k, d in ns.get("D", {}).items():   # bez spojení zůstane karta celá na stránce domu a stránka člověka je jen z lide.json
        karty = d.get("obyvatele", [])
        if bez := [o.get("n", "?") for i, o in enumerate(karty) if i not in karty_osob(lide, karty, k)]:
            print(f"dům {k}: karty bez člověka v lide.json (jméno nebo rok nesedí, jde doplnit pole osoba): {', '.join(bez)}")
    c = s["cisla"]
    print("celkem: " if len(domy) > 1 else "", end="")
    print(f"{c['lidi']} lidí; v domě narozeno {c['narozeni']} dětí ({c['dolozeno']} doloženo, {c['chlapci']} chlapců, {c['divky']} dívek), "
          f"rodilo {c['matky']} žen; zemřelo {c['umrti']}; svateb {c['svatby']}")
    if sys.argv[1:] == ["matky"]:
        for m in s["matky"]:
            print(f"  {s['osoby'][m['id']]['jmeno']}: {m['deti']} ({', '.join(s['osoby'][i]['jmeno'].split()[0] + ' ' + s['osoby'][i]['let'] for i in m['kdo'])})")


if __name__ == "__main__":
    main()
