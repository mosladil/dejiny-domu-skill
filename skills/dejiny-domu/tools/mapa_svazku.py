"""Mapa svazku: co už o knize víme (snímek → rok a obec, oddíly vsí, prohledané rozsahy) a odhad, kde hledat.

Znalosti z listování se jinak ztratí s koncem relace a další pátrání je zjišťuje znovu (zkušební snímky,
hledání oddílu vsi, znovu procházený rozsah s negativním výsledkem). Ukládá je do data/mapy_svazku.json.

Použití (z kořene projektu):
  mapa_svazku.py bod <svazek> <snímek> <rok[-měsíc]> [--obec <obec>] [--folio <folio>]
      zapíše, co je na snímku (rok, případně měsíc: 1844-12; u knih po vsích i obec)
  mapa_svazku.py oddil <svazek> <obec> <od>-<do> [--roky 1808-1834] [--zdroj "poznámka uživatelů"]
      oddíl knihy psané po vsích (snímky od–do); třeba z poznámky dobrovolníka v prohlížeči archivu
  mapa_svazku.py proslo <svazek> <od>-<do> "<co se hledalo>" [--obec <obec>] [--roky R] [--nalezeno]
      prohledaný rozsah snímků; bez --nalezeno = negativní výsledek, který se nemá procházet znovu
  mapa_svazku.py kde <svazek> <rok[-měsíc]> [--obec <obec>]
      odhad snímku: lineárně mezi nejbližšími body (u obce jen body a oddíl té obce); upozorní na už prohledané
  mapa_svazku.py ukaz [<svazek>]
      vše, co o svazku (o všech svazcích) víme
  mapa_svazku.py hledano <text>
      prohledané rozsahy a řádky deníku (data/research_log.md), které text obsahují (číslo knihy, obec, jméno)

<svazek> = klíč jako v data/svazky.json (pf_<kniha>, trebon_<id>, …); svazek tam být nemusí (kniha bez nálezu).
Zapisuj průběžně, hned jak na snímku přečteš rok – jeden příkaz, bez sítě. Výsledek kde je odhad: rok na snímku ověř.
"""
import json, os, re, sys

for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if not os.path.exists(os.path.join(ROOT, "data", "STAV.md")):
    sys.exit(f"{os.path.basename(__file__)}: {ROOT} není složka projektu (chybí data/STAV.md). "
             f"Spusť projektovou kopii z kořene projektu: python3 -I tools/{os.path.basename(__file__)} …")
SOUBOR = os.path.join(ROOT, "data", "mapy_svazku.json")
DENIK = os.path.join(ROOT, "data", "research_log.md")


def nacti():
    return json.load(open(SOUBOR, encoding="utf-8-sig")) if os.path.exists(SOUBOR) else {}


def uloz(data):
    data = {k: data[k] for k in sorted(data)}
    with open(SOUBOR, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
        f.write("\n")


def cas(text):
    """'1844' → 1844.5, '1844-12' → 1844.96 (střed měsíce)."""
    m = re.fullmatch(r"\s*(\d{3,4})(?:-(\d{1,2}))?\s*", str(text))
    if not m or (m.group(2) and not 1 <= int(m.group(2)) <= 12):
        raise ValueError(f"nerozumím roku „{text}“ – piš 1844 nebo 1844-12")
    return int(m.group(1)) + ((int(m.group(2)) - 0.5) / 12 if m.group(2) else 0.5)


def rozsah(text):
    m = re.fullmatch(r"\s*(\d+)\s*[-–]\s*(\d+)\s*", text)
    if not m or int(m.group(1)) > int(m.group(2)):
        raise ValueError(f"rozsah „{text}“ piš jako od-do, např. 215-221")
    return int(m.group(1)), int(m.group(2))


def volby(argv, nazvy, prepinace=()):
    """Vytáhne --volba hodnota a --prepinac z argv; vrátí (zbytek, slovník)."""
    zbytek, v, i = [], {}, 0
    while i < len(argv):
        a = argv[i]
        if a in prepinace:
            v[a[2:]] = True
        elif a in nazvy:
            if i + 1 >= len(argv):
                raise ValueError(f"{a} potřebuje hodnotu")
            v[a[2:]] = argv[i + 1]
            i += 1
        else:
            zbytek.append(a)
        i += 1
    return zbytek, v


def stejna_obec(a, b):
    return (a or "").strip().lower() == (b or "").strip().lower()


def odhad(sv, cil, obec=None):
    """(snímek, poznámka) nebo (None, důvod)."""
    body = [b for b in sv.get("body", []) if not obec or stejna_obec(b.get("obec"), obec)]
    oddil = next((o for o in sv.get("oddily", []) if obec and stejna_obec(o["obec"], obec)), None)
    if oddil:   # body mimo oddíl nepočítat
        body = [b for b in body if oddil["od"] <= b["sn"] <= oddil["do"]]
        if oddil.get("roky"):
            r0, r1 = rozsah(oddil["roky"])
            body = body + [{"sn": oddil["od"], "t": r0 + 0.0, "z": "začátek oddílu"},
                           {"sn": oddil["do"], "t": r1 + 1.0, "z": "konec oddílu"}]
    pary = sorted({(b["t"] if "t" in b else cas(b["rok"]), b["sn"]) for b in body})
    if not pary:
        if oddil:
            return None, f"oddíl {obec}: snímky {oddil['od']}–{oddil['do']} (bez roků) – projdi ho celý"
        return None, "o svazku zatím nic nevíme – otevři 2–3 snímky v různých částech knihy a zapiš je příkazem bod"
    if len(pary) == 1:
        return pary[0][1], "jen jeden známý bod – odhad je jen jeho snímek; přidej další bod"
    for (t0, s0), (t1, s1) in zip(pary, pary[1:]):
        if t0 <= cil <= t1:
            return (s0 if t1 == t0 else s0 + (s1 - s0) * (cil - t0) / (t1 - t0)), ""
    (t0, s0), (t1, s1) = pary[:2] if cil < pary[0][0] else pary[-2:]
    s = s0 + (s1 - s0) * (cil - t0) / (t1 - t0) if t1 != t0 else s0
    mez = f" (oddíl {oddil['od']}–{oddil['do']})" if oddil else ""
    if oddil:
        s = min(max(s, oddil["od"]), oddil["do"])
    return s, f"mimo známé body{mez} – prodlužuji krajní úsek, přidej bod blíž"


def vypis(klic, sv):
    print(f"== {klic}" + (f" – {sv['nazev']}" if sv.get("nazev") else ""))
    for o in sorted(sv.get("oddily", []), key=lambda o: o["od"]):
        print(f"  oddíl  sn. {o['od']}–{o['do']}  {o['obec']}" + (f"  ({o['roky']})" if o.get("roky") else "")
              + (f"  [{o['zdroj']}]" if o.get("zdroj") else ""))
    for b in sorted(sv.get("body", []), key=lambda b: b["sn"]):
        print(f"  bod    sn. {b['sn']}  = {b['rok']}" + (f"  {b['obec']}" if b.get("obec") else "")
              + (f"  fol. {b['folio']}" if b.get("folio") else ""))
    for p in sorted(sv.get("proslo", []), key=lambda p: p["od"]):
        print(f"  prošlo sn. {p['od']}–{p['do']}  {p.get('datum', '')}  {'NALEZENO' if p.get('nalezeno') else 'nenalezeno'}: "
              f"{p['co']}" + (f"  ({p['obec']})" if p.get("obec") else "") + (f"  roky {p['roky']}" if p.get("roky") else ""))


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        sys.exit(__doc__.strip())
    prikaz, argv = argv[0], argv[1:]
    data = nacti()
    try:
        if prikaz == "bod":
            argv, v = volby(argv, ("--obec", "--folio"))
            if len(argv) != 3:
                raise ValueError("bod <svazek> <snímek> <rok[-měsíc]> [--obec O] [--folio F]")
            cas(argv[2])
            sv = data.setdefault(argv[0], {})
            sn = int(argv[1])
            sv["body"] = [b for b in sv.get("body", []) if not (b["sn"] == sn and stejna_obec(b.get("obec"), v.get("obec")))]
            sv["body"].append({"sn": sn, "rok": argv[2], **{k: v[k] for k in ("obec", "folio") if k in v}})
            sv["body"].sort(key=lambda b: b["sn"])
            uloz(data)
            print(f"{argv[0]}: snímek {sn} = {argv[2]}" + (f" ({v['obec']})" if v.get("obec") else ""))
        elif prikaz == "oddil":
            argv, v = volby(argv, ("--roky", "--zdroj"))
            if len(argv) != 3:
                raise ValueError("oddil <svazek> <obec> <od>-<do> [--roky R] [--zdroj Z]")
            od, do = rozsah(argv[2])
            if v.get("roky"):
                rozsah(v["roky"])
            sv = data.setdefault(argv[0], {})
            sv["oddily"] = [o for o in sv.get("oddily", []) if not stejna_obec(o["obec"], argv[1])]
            sv["oddily"].append({"obec": argv[1], "od": od, "do": do, **{k: v[k] for k in ("roky", "zdroj") if k in v}})
            sv["oddily"].sort(key=lambda o: o["od"])
            uloz(data)
            print(f"{argv[0]}: oddíl {argv[1]} = snímky {od}–{do}")
        elif prikaz == "proslo":
            argv, v = volby(argv, ("--obec", "--roky", "--datum"), ("--nalezeno",))
            if len(argv) != 3:
                raise ValueError('proslo <svazek> <od>-<do> "<co se hledalo>" [--obec O] [--roky R] [--nalezeno]')
            od, do = rozsah(argv[1])
            import datetime
            sv = data.setdefault(argv[0], {})
            sv.setdefault("proslo", []).append({"od": od, "do": do, "co": argv[2],
                                                "datum": v.get("datum") or datetime.date.today().isoformat(),
                                                **{k: v[k] for k in ("obec", "roky") if k in v},
                                                **({"nalezeno": True} if v.get("nalezeno") else {})})
            uloz(data)
            print(f"{argv[0]}: prošlo sn. {od}–{do} – {argv[2]}")
        elif prikaz == "kde":
            argv, v = volby(argv, ("--obec",))
            if len(argv) != 2:
                raise ValueError("kde <svazek> <rok[-měsíc]> [--obec O]")
            sv = data.get(argv[0], {})
            cil = cas(argv[1])
            s, pozn = odhad(sv, cil, v.get("obec"))
            if s is not None:
                print(f"{argv[0]} {argv[1]}" + (f" ({v['obec']})" if v.get("obec") else "") + f": asi snímek {round(s)}"
                      + (f" – {pozn}" if pozn else "") + " (odhad, rok na snímku ověř)")
            else:
                print(f"{argv[0]}: {pozn}")
            for p in sv.get("proslo", []):
                if s is not None and p["od"] - 2 <= s <= p["do"] + 2:
                    print(f"  POZOR: sn. {p['od']}–{p['do']} už prošlo ({p.get('datum', '')}): {p['co']} – "
                          + ("nalezeno" if p.get("nalezeno") else "nic nenalezeno"))
        elif prikaz == "ukaz":
            klice = argv or sorted(data)
            for k in klice:
                if k not in data:
                    print(f"== {k}: zatím nic"); continue
                vypis(k, data[k])
        elif prikaz == "hledano":
            if len(argv) != 1:
                raise ValueError("hledano <text>")
            t = argv[0].lower()
            for k, sv in sorted(data.items()):
                for p in sv.get("proslo", []):
                    if t in k.lower() or t in json.dumps(p, ensure_ascii=False).lower():
                        print(f"{k}: sn. {p['od']}–{p['do']} {p.get('datum', '')} "
                              f"{'NALEZENO' if p.get('nalezeno') else 'nenalezeno'}: {p['co']}")
            if os.path.exists(DENIK):
                for radek in open(DENIK, encoding="utf-8-sig"):
                    if radek.startswith("|") and t in radek.lower():
                        bunky = [b.strip() for b in radek.strip().strip("|").split("|")]
                        if len(bunky) >= 6 and bunky[0].isdigit():
                            print(f"deník ř. {bunky[0]} ({bunky[1]}): {bunky[4][:160]}")
                            for vyskyt in re.finditer(re.escape(argv[0]), radek, re.I):
                                a, b = max(0, vyskyt.start() - 120), vyskyt.end() + 160
                                print("    …" + radek[a:b].replace("\n", " ") + "…")
                                break
        else:
            sys.exit(f"neznámý příkaz „{prikaz}“\n\n" + __doc__.strip())
    except ValueError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main(sys.argv[1:])
