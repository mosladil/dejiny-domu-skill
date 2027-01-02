"""Kontrola konzistence dat projektu. Spouštějte po každé větší změně a před stavbou webu.

Použití: kontrola.py
Vypíše CHYBY (rozbijí web nebo jsou věcně špatně) a UPOZORNĚNÍ (něco chybí, doplnit).
Návratový kód 1, pokud jsou chyby.
"""
import datetime, os, re, sys
for _s in (sys.stdout, sys.stderr):   # UTF-8 výstup i na Windows bez -X utf8 (cp1250 neumí třeba „→“)
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if not os.path.exists(os.path.join(ROOT, "data", "STAV.md")):   # spuštěno ze složky skillu: data projektu tam nejsou, zápis by šel do skillu
    sys.exit(f"{os.path.basename(__file__)}: {ROOT} není složka projektu (chybí data/STAV.md). "
             f"Spusť projektovou kopii z kořene projektu: python3 -I tools/{os.path.basename(__file__)} …")
DATA = os.path.join(ROOT, "data")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from platnost import bez_brany, chyba_adresy_menu, chyba_odkazu, chyba_odpovedi, chyby_odkazu_v_textu, chyby_vyhrad, chyba_polohy, chyba_vyrezu, chyby_adres_domu, chyby_cisel_domu, cislo_domu, nemozna_data, obracene_rozpeti, obraceny_interval, otevreny_web, pristup_nerozhodnuty, proc_neprolinat, skupiny_map  # noqa: E402
import pristup  # noqa: E402
from platnost import nacti_domy, nacti_json, odhad_roku  # noqa: E402
STAVY = ("doc", "lit", "prob", "fam", "unk")
DRUHY = set("NOZISGKMCLJ")


def jload(name, default):
    data, chyba = nacti_json(os.path.join(DATA, name), default)
    if chyba:
        sys.exit(chyba)
    return data


def bez_komentaru(text):
    """Bez poznámek <!-- … -->, které export na web nedá."""
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def telo_pribehu(text):
    """Text příběhu bez frontmatteru a komentářů."""
    return re.sub(r"\A---\n.*?\n---\n", "", bez_komentaru(text), flags=re.S)


# Stopy práce, které čtenáři webu nic neřeknou: cesty projektu, skripty a soubory dat, poznámka „na web ne…“.
PRACOVNI_STOPA = re.compile(r"(?<![\w/.])(?:pracovni|zdroje|vyrezy|tools|data)/|~/|/home/|\b[\w-]+\.(?:py|json)\b|\bna web ne\w*", re.I)


def pracovni_stopy(text):
    """Pracovní poznámky v textu, který jde na web (mimo <!-- … --> a mimo webové adresy)."""
    text = re.sub(r"https?://\S+", "", bez_komentaru(text))
    return sorted({m.group(0) for m in PRACOVNI_STOPA.finditer(text)})


def poznamky_domu(D):
    """(kde, note) všech poznámek domů, držitelů, obyvatel a událostí – na webu se zobrazují."""
    for cp, d in D.items():
        yield f"domy.py dům {cp}", d.get("note", "")
        for pole in ("drzitele", "obyvatele", "udalosti"):
            for x in d.get(pole, []):
                yield f"domy.py dům {cp} {pole} {x.get('n') or x.get('rok') or ''}".rstrip(), x.get("note", "")


def chyby_poznamek(text):
    """Poznámky pod čarou bez protějšku: odkaz [^x] bez textu poznámky (PDF ho vynechá, web ukáže „[^x]“),
    text poznámky, na který nic neodkazuje, a dvakrát definovaná poznámka."""
    text = telo_pribehu(text)
    definice = re.findall(r"^\[\^([^\]]+)\]:", text, flags=re.M)
    odkazy = set(re.findall(r"\[\^([^\]]+)\](?!:)", text))
    return ([f"odkaz [^{x}] nemá text poznámky" for x in sorted(odkazy - set(definice))]
            + [f"na poznámku [^{x}] nic neodkazuje" for x in sorted(set(definice) - odkazy)]
            + [f"poznámka [^{x}] je definovaná víckrát" for x in sorted({x for x in definice if definice.count(x) > 1})])


MESICE = r"(?:ledna|února|března|dubna|května|června|července|srpna|září|října|listopadu|prosince)"
PRESNE_DATUM = re.compile(rf"\b\d{{1,2}}\.\s?(?:\d{{1,2}}\.|{MESICE})\s?\d{{4}}\b")


def odstavce_s_daty(text, nejvys=2):
    """Odstavce čteného textu s víc přesnými daty (den, měsíc, rok), než snese vyprávění (reference/texty.md →
    Příběh a fakta). Poznámky pod čarou, nadpisy a tabulky se nepočítají."""
    odstavce = (o.strip() for o in re.split(r"\n\s*\n", telo_pribehu(text)))
    return [o for o in odstavce if o and o[0] not in "#|[" and len(PRESNE_DATUM.findall(o)) > nejvys]


def odstavce_bez_dokladu(text):
    """Odstavce příběhu s letopočtem bez poznámky pod čarou i bez odkazu na zápis (reference/pribehy.md)."""
    odstavce = (o.strip() for o in re.split(r"\n\s*\n", telo_pribehu(text)))
    return [o for o in odstavce if o and o[0] not in "#|>!"
            and re.search(r"\b1\d{3}\b", o) and "[^" not in o and "/zdroj/" not in o]


ROZCESTNIK = re.compile(r"^#+\s*((?:kde|co) číst dál|čt(?:ěte|i) (?:dál|také)|další čtení|další příběhy|související příběhy)\b", re.I | re.M)


def main():
    if sys.argv[1:2] in (["-h"], ["--help"]):
        sys.exit(__doc__)
    err, warn = [], []
    try:
        ns, chyba = nacti_domy(os.path.join(DATA, "domy.py"))
    except OSError as e:
        sys.exit(f"CHYBA: data/domy.py nejde načíst: {e}")
    if chyba:
        sys.exit(chyba)
    OBEC, D = ns.get("OBEC", {}), ns.get("D", {})
    zaz = jload("zaznamy.json", [])
    svazky, prep, hl = jload("svazky.json", {}), jload("prepisy.json", {}), jload("zvyrazneni.json", {})
    keys = [z.get("klic") for z in zaz]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:
        err.append(f"zápisy se stejným klíčem: {sorted(dup)}")
    for k, p in prep.items():
        if not isinstance(p, dict) or set(p) - {"orig", "cs"}:
            err.append(f"přepis {k}: povolené klíče jsou jen 'orig' a 'cs' (reference/data.md), je tam {sorted(p) if isinstance(p, dict) else p!r}")
    keys = set(keys)
    cited = set()

    def polozka(kde, x, nazev_pole="text"):
        st = x.get("st", "unk")
        if st not in STAVY:
            err.append(f"{kde}: neznámý stav '{st}' (povolené: {', '.join(STAVY)})")
        for r in x.get("r", []):
            cited.add(r)
            if r not in keys:
                err.append(f"{kde} cituje neexistující zápis '{r}'")
        chyby, upozorneni = chyby_vyhrad(x)
        err.extend(f"{kde}: {c}" for c in chyby)
        warn.extend(f"{kde}: {u}" for u in upozorneni)
        if st == "doc" and not x.get("r"):
            warn.append(f"{kde} ({str(x.get(nazev_pole, ''))[:50]}) je 'doc', ale necituje žádný zápis")
        if st == "lit" and not (x.get("zdroj") or x.get("note") or x.get("r")):
            warn.append(f"{kde} ({str(x.get(nazev_pole, ''))[:50]}) je 'lit' – doplň 'zdroj' (kniha, strana)")

    if not OBEC.get("nazev"):
        warn.append("domy.py: OBEC nemá název")
    if c := chyba_polohy(OBEC):
        err.append(f"OBEC: {c}")
    err += chyby_adres_domu(D)
    c, u = chyby_cisel_domu(D)
    err += c
    warn += u

    def data_v(kde, *hodnoty):
        for h in hodnoty:
            for dt in nemozna_data(h):
                err.append(f"{kde}: datum {dt} v kalendáři není (oprav podle pramenu)")
    for p in OBEC.get("podoby_jmena", []):
        polozka(f"podoba jména {p.get('rok')}", p, "podoba")
    for i, e in enumerate(ns.get("OBEC_UDALOSTI", [])):
        if not re.search(r"\d{4}", str(e.get("rok", ""))) and odhad_roku(e.get("rok")) is None:
            warn.append(f"událost obce č. {i + 1}: rok bez letopočtu i století – na webu se zařadí na konec")
        polozka(f"událost obce {e.get('rok')}", e)
        data_v(f"událost obce {e.get('rok')}", e.get("rok"), e.get("text"))
    for cp, d in D.items():
        if not isinstance(cp, str):
            err.append(f"dům {cp!r}: klíč domu piš jako text (\"30\"), ne číslo")
        if d.get("st", "unk") not in STAVY:
            err.append(f"dům {cp}: neznámý stav '{d.get('st')}'")
        for e in d.get("udalosti", []):
            polozka(f"dům {cp}, událost {e.get('rok')}", e)
            data_v(f"dům {cp}, událost {e.get('rok')}", e.get("rok"), e.get("text"))
        for o in d.get("drzitele", []):
            polozka(f"dům {cp}, držitel {o.get('n')}", o, "n")
            data_v(f"dům {cp}, držitel {o.get('n')}", o.get("od"), o.get("do"), o.get("jak"))
            if not (o.get("od") or o.get("do")):
                warn.append(f"dům {cp}, držitel {o.get('n')}: chybí 'od' i 'do'")
            elif obraceny_interval(o.get("od"), o.get("do")):
                err.append(f"dům {cp}, držitel {o.get('n')}: 'od' {o['od']} je po 'do' {o['do']} (prohozené?)")
        for o in d.get("obyvatele", []):
            polozka(f"dům {cp}, obyvatel {o.get('n')}", o, "n")
            data_v(f"dům {cp}, obyvatel {o.get('n')}", o.get("y"), *o.get("f", []))
            if o.get("osoba") and o["osoba"] not in jload("lide.json", {}):
                err.append(f"dům {cp}, obyvatel {o.get('n')}: osoba „{o['osoba']}“ v lide.json není")
            if obracene_rozpeti(o.get("y")):
                err.append(f"dům {cp}, obyvatel {o.get('n')}: roky {o['y']} jsou pozpátku")
        if d.get("lat") is None and d.get("lon") is None:
            warn.append(f"dům {cp}: nemá polohu (tools/mista.py hledej \"{d.get('cast') or 'Obec'} {cislo_domu(cp, d)}\" nebo z mapy, zapiš lat/lon)")
        elif c := chyba_polohy(d):
            err.append(f"dům {cp}: {c}")

    for z in zaz:
        k = z.get("klic", "?")
        for f in ("klic", "druh", "datum", "nazev", "shrnuti"):
            if not z.get(f):
                err.append(f"zápis {k}: chybí pole '{f}'")
        if z.get("druh") and z["druh"] not in DRUHY:
            err.append(f"zápis {k}: neznámý druh '{z['druh']}' (povolené: {', '.join(sorted(DRUHY))})")
        if c := chyba_odkazu(z.get("odkaz")):
            err.append(f"zápis {k}: {c}")
        elif re.search(r"\s", str(z.get("odkaz", "")).strip()):   # „…/detail/3888 (snímek 166)“: odkaz pak nikam nevede
            err.append(f"zápis {k}: odkaz obsahuje mezeru – jen adresa, číslo snímku patří do pole 'snimek'")
        data_v(f"zápis {k}", z.get("datum"))
        if z.get("svazek") and z["svazek"] not in svazky:
            err.append(f"zápis {k}: svazek '{z['svazek']}' není v data/svazky.json")
        sv = svazky.get(z.get("svazek", ""), {})
        if not z.get("odkaz") and not sv.get("url") and not sv.get("soukrome") and z.get("druh") != "L":
            warn.append(f"zápis {k}: chybí odkaz na snímek (pole 'odkaz')")
        if z.get("svazek") and not z.get("snimek"):
            warn.append(f"zápis {k}: chybí číslo snímku (pole 'snimek') – bez něj se zápis ve svazku znovu nenajde")
        if z.get("bez_obrazku"):   # záměrně bez obrázku (DNNT: stahovat zakázáno) – výřez ani rámeček nechybí
            pass
        elif not os.path.exists(os.path.join(ROOT, "vyrezy", k + ".jpg")):
            warn.append(f"zápis {k}: chybí výřez vyrezy/{k}.jpg (záměrně bez obrázku: pole 'bez_obrazku' s důvodem)")
        elif k not in hl and z.get("druh") != "M":   # mapa: čtené místo ukazuje popis, rámeček je volitelný
            warn.append(f"zápis {k}: chybí rámeček (tools/ramecek.py)")
        if k not in prep and z.get("druh") != "M":   # mapa: stačí 'shrnuti', přepis a překlad nejsou nutné
            warn.append(f"zápis {k}: chybí přepis a překlad v data/prepisy.json")
        if k not in cited:
            warn.append(f"zápis {k}: necituje ho žádný dům ani událost obce (doplnit do 'r')")

    podle_url = {}
    for k, sv in svazky.items():
        for pole in ("url", "licence_url"):   # obojí jde na web jako odkaz (zápis: portál, licence)
            if c := chyba_odkazu(sv.get(pole)):
                err.append(f"svazek {k}: {pole}: {c}")
        if re.search(r"\d{3,}|[0-9a-f]{8}-", sv.get("url") or ""):   # odkaz na konkrétní knihu, ne úvod portálu
            podle_url.setdefault(sv["url"].rstrip("/"), []).append(k)
    for url, ks in podle_url.items():
        if len(ks) > 1:   # snímky z jiné knihy, než byla otevřená, dostanou její odkaz
            warn.append(f"svazky {', '.join(ks)} mají stejný odkaz {url} – je to opravdu jedna kniha?")
    mapy = jload("mapy.json", [])
    for m in mapy:
        if c := chyba_odkazu(m.get("url")):
            err.append(f"mapa {m.get('img')}: {c}")
        if c := chyba_vyrezu(m.get("vyrez")):
            err.append(f"mapa {m.get('img')}: {c}")
        if not os.path.exists(os.path.join(ROOT, "vyrezy", m.get("img", "") + ".jpg")):
            err.append(f"mapa {m.get('img')}: chybí obrázek vyrezy/{m.get('img')}.jpg (tools/vyrez.py)")
        if not m.get("zdroj"):
            warn.append(f"mapa {m.get('img')}: chybí 'zdroj' (odkud mapa je – kvůli autorským právům)")
    for g, ms in skupiny_map([m for m in mapy if not chyba_vyrezu(m.get("vyrez"))]).items():
        if duvod := proc_neprolinat(ms, os.path.join(ROOT, "vyrezy")):
            warn.append(f"mapy skupiny {g}: web je ukáže vedle sebe, ne prolnuté – {duvod} (reference/data.md)")
    for d in jload("dokumenty.json", []):
        for c in d.get("domy", []):
            if str(c) not in D:
                err.append(f"dokument {d.get('img')}: dům '{c}' není v domy.py")
        if "verejne" in d and not isinstance(d["verejne"], bool):
            err.append(f"dokument {d.get('img')}: verejne = {d['verejne']!r} – má být true nebo false "
                       f"(na web bez přihlášení teď nepůjde)")
        for pole in ("url", "licence_url"):
            if not d.get("skryt") and (c := chyba_odkazu(d.get(pole))):
                err.append(f"dokument {d.get('img')}: {pole}: {c}")
    for name, e in jload("mista.json", {}).items():
        if e.get("lat") is None and e.get("lon") is None:
            warn.append(f"místo {name}: nemá souřadnice (spusťte tools/mista.py)")
        elif c := chyba_polohy(e):
            err.append(f"místo {name}: {c}")
        if c := chyba_odkazu(e.get("odkaz")):
            err.append(f"místo {name}: {c}")

    cfg = jload("web.json", {})
    if c := chyba_odpovedi(cfg.get("prihlaseni")) or pristup.chyba_google(cfg.get("prihlaseni")):
        err.append(f"web.json: {c}")
    elif (login := cfg.get("prihlaseni") or {}).get("otevreny") and login.get("hosting"):
        err.append("web.json: prihlaseni má otevreny i hosting – web je buď otevřený, nebo za heslem hostingu")
    elif pristup_nerozhodnuty(login):
        warn.append("web.json: není nastavená odpověď na přihlašovací otázku – nasazení webu skončí chybou")
    brana = os.path.join(ROOT, "nasazeni", "brana.sablona.js")
    if (cfg.get("prihlaseni") or {}).get("google") and os.path.exists(brana):
        with open(brana, encoding="utf-8") as f:
            if "{{PRISTUP}}" not in f.read():
                err.append("nasazeni/brana.sablona.js neumí přihlášení účtem Google – zkopíruj ze skillu novou (nasazeni_cloudflare/) i s nasadit.sh")
    if cfg.get("hlavni_dum") and str(cfg["hlavni_dum"]) not in D:
        err.append(f"web.json: hlavni_dum '{cfg['hlavni_dum']}' není v domy.py")
    menu = cfg.get("menu") or {}
    navic = menu.get("navic", []) if isinstance(menu, dict) else []
    if not isinstance(menu, dict):
        err.append("web.json: menu musí být objekt, např. {\"navic\": [...]}")
    elif not isinstance(navic, list):
        err.append("web.json: menu.navic musí být seznam položek {url, nazev, skupina}")
        navic = []
    for p in navic:
        if not isinstance(p, dict):
            err.append(f"web.json: menu.navic {p!r}: položka musí být objekt {{url, nazev, skupina}}")
            continue
        if not str(p.get("nazev") or "").strip():
            err.append(f"web.json: menu.navic {p.get('url')}: chybí nazev")
        if isinstance(p.get("skupina"), bool) or p.get("skupina") not in (1, 2, 3, 4):   # True == 1 v Pythonu, ne v JS
            err.append(f"web.json: menu.navic {p.get('url')}: skupina musí být 1, 2, 3 nebo 4 (je {p.get('skupina')!r})")
        if c := chyba_adresy_menu(p.get("url")):
            err.append(f"web.json: menu.navic {p.get('nazev')}: {c}")
    pojmy = cfg.get("pojmy") if isinstance(cfg.get("pojmy"), dict) else {}
    vyplnene = [k for k in ("misto", "misto_2") if str(pojmy.get(k) or "").strip()]
    if len(vyplnene) == 1:   # šablona by chybějící tvar vzala z „obec“ / „obce“ a míchala by je („Enkláva“, ale „Dějiny obce“)
        chybi = "misto_2" if vyplnene == ["misto"] else "misto"
        warn.append(f"web.json: pojmy.{vyplnene[0]} je vyplněné, pojmy.{chybi} ne – web bude míchat tvary; vyplň oba")

    # Odkazy [text](adresa) v krátkých textech, které šablona umí ukázat jako odkaz (lib/data.js → odkazyVTextu).
    # Adresu mimo pravidlo web nechá doslova jako text.
    uvod = cfg.get("uvod") if isinstance(cfg.get("uvod"), dict) else {}
    karty = cfg.get("zajimavosti_na_uvodu") if isinstance(cfg.get("zajimavosti_na_uvodu"), list) else []
    kratke = [("OBEC popis", OBEC.get("popis"))]
    kratke += [(f"událost obce {e.get('rok')} {pole}", e.get(pole)) for e in ns.get("OBEC_UDALOSTI", []) for pole in ("text", "zdroj")]
    for cp, d in D.items():
        kratke.append((f"dům {cp} popis", d.get("popis")))
        kratke += [(f"dům {cp}, událost {e.get('rok')} {pole}", e.get(pole)) for e in d.get("udalosti", []) for pole in ("text", "zdroj")]
    kratke += [(f"zápis {z.get('klic', '?')} shrnuti", z.get("shrnuti")) for z in zaz]
    kratke += [(f"dokument {d.get('img')} popis", d.get("popis")) for d in jload("dokumenty.json", []) if not d.get("skryt")]
    kratke += [("web.json uvod.foto_popis", uvod.get("foto_popis"))]
    kratke += [(f"web.json zajimavosti_na_uvodu {k.get('nadpis')}", k.get("text")) for k in karty if isinstance(k, dict)]
    for kde, text in kratke:
        err.extend(f"{kde}: {c} – web ho ukáže jako text" for c in chyby_odkazu_v_textu(text))

    # Obyvatelé posledních ~100 let jsou možná žijící nebo jejich děti ano – soukromí (reference/soukromi.md).
    rok = re.compile(r"\b(1[89]\d\d|20\d\d)\b")
    dnes = datetime.date.today().year
    hranice = dnes - 100

    def rok_faktu(fakta, znak):
        return next((int(m.group(1)) for x in fakta if x.strip().startswith(znak) and (m := rok.search(x))), None)

    for cp, d in D.items():
        for o in d.get("obyvatele", []):
            fakta = o.get("f", [])
            narozen, zemrel = rok_faktu(fakta, "*"), rok_faktu(fakta, "†")
            if narozen is None and zemrel is not None and zemrel <= dnes - 30:
                continue   # zemřel(a), úmrtní zápis je po 30 letech veřejný (reference/matriky.md); y bez „*“ nemusí být narození
            roky = [narozen] if narozen else [int(y) for y in rok.findall(o.get("y", "") + " " + " ".join(fakta))]
            if roky and min(roky) >= hranice and fakta:
                warn.append(f"SOUKROMÍ (dům {cp}, {o.get('n')}): narozen(a) po {hranice} a má podrobnosti – "
                            f"žijící lidé jen se souhlasem (reference/soukromi.md)")

    pribehy = [fn for fn in sorted(os.listdir(DATA)) if re.fullmatch(r"pribeh(_[a-z0-9-]+)?\.md", fn)]
    for fn in pribehy:
        text = open(os.path.join(DATA, fn), encoding="utf-8-sig").read()
        err.extend(f"{fn}: {c}" for c in chyby_poznamek(text))
        if bez := odstavce_bez_dokladu(text):
            warn.append(f"{fn}: {len(bez)} odstavců s letopočtem bez poznámky pod čarou nebo odkazu na zápis "
                        f"(„{bez[0][:60]}…“) – doplň doklad, nebo napiš jako domněnku (reference/pribehy.md)")
        if m := ROZCESTNIK.search(telo_pribehu(text)):
            warn.append(f"{fn}: oddíl „{m[1]}“ – příběh čtenáře neodvádí jinam, další nabídne web sám (reference/pribehy.md)")
    texty_webu = [(fn, open(os.path.join(DATA, fn), encoding="utf-8-sig").read())
                  for fn in pribehy + ["research_log.md", "archivni_dotazy.md", "zajimavosti.md", "novinky.md"]
                  if os.path.exists(os.path.join(DATA, fn))]
    for kde, text in texty_webu:
        if kde in ("research_log.md", "archivni_dotazy.md"):
            continue
        if husta := odstavce_s_daty(text):
            warn.append(f"{kde}: {len(husta)} odstavců s víc než dvěma přesnými daty („{husta[0][:60]}…“) – čte se to jako "
                        f"tabulka; ve vyprávění roční doba, věk nebo odstup, přesné datum patří do faktů (reference/texty.md)")
    for kde, text in texty_webu + list(poznamky_domu(D)):
        if stopy := pracovni_stopy(str(text or "")):
            warn.append(f"{kde}: pracovní poznámka na webu ({', '.join(stopy[:3])}) – čtenáři nepomůže; přepiš ji, nebo dej "
                        f"do <!-- … --> (v domy.py do komentáře #), reference/data.md")
    if not pribehy:
        hlavni = D.get(str(cfg.get("hlavni_dum", "")), {})
        if len(hlavni.get("drzitele", [])) >= 4:
            warn.append("hlavní dům má už 4+ držitele – je čas napsat příběh domu "
                        "(data/pribeh.md, reference/pribehy.md); koncept nejdřív ukaž uživateli v chatu")

    import lide   # jména a statistiky (reference/lide.md)
    e2, w2 = lide.kontrola(jload("lide.json", {}), jload("pocty.json", {}), D, keys)
    err += e2
    warn += w2

    # podmínky archivů: obrázky, které se bez souhlasu nesmí zveřejnit (tools/podminky.py, reference/podminky.md)
    import podminky
    platne, odmitnute = podminky.doplnky()
    for host, duvod in odmitnute:
        warn.append(f"data/podminky_projekt.json: {host} se nepoužije – {duvod}")
    root = os.path.dirname(DATA)
    otevreny = otevreny_web(cfg.get("prihlaseni"))
    vd = os.path.join(root, "vyrezy")
    bez_souhlasu = {}   # zpráva (archiv a důvod) → obrázky; po archivech, ať stovky snímků z jednoho archivu nejsou stovky řádků
    for fn in sorted(os.listdir(vd)) if os.path.isdir(vd) else []:
        if not fn.endswith(".jpg"):
            continue
        stav, zprava = podminky.posoud_obrazek(root, fn[:-4])
        if stav == "souhlas":
            bez_souhlasu.setdefault(zprava, []).append(fn[:-4])
        elif stav == "pozor" and "nevýdělečně" in zprava:
            warn.append(f"PODMÍNKY ({fn[:-4]}): {zprava}")
    if bez_brany(cfg.get("prihlaseni")):
        nerozhodnute = [str(d.get("img")) for d in jload("dokumenty.json", []) if "verejne" not in d and not d.get("skryt")]
        if nerozhodnute:
            warn.append(f"Web bez přihlášení: {len(nerozhodnute)} fotek bez verejne ({', '.join(nerozhodnute[:5])}"
                        f"{', …' if len(nerozhodnute) > 5 else ''}) – jsou na webu; u každé rozhodni verejne: true, "
                        f"nebo false (reference/data.md)")
    for zprava, klice in bez_souhlasu.items():
        warn.append(f"PODMÍNKY ({len(klice)} obrázků: {', '.join(klice[:5])}{', …' if len(klice) > 5 else ''}): {zprava}"
                    + (" Na otevřeném webu je u nich jen přepis a odkaz." if otevreny else " Až web otevřeš, bude u nich jen přepis a odkaz."))

    log = os.path.join(DATA, "research_log.md")
    rows = sum(1 for l in open(log, encoding="utf-8-sig") if re.match(r"^\| \d+ \|", l)) if os.path.exists(log) else 0
    print(f"{len(D)} domů, {len(ns.get('OBEC_UDALOSTI', []))} událostí obce, {len(zaz)} zápisů, {len(svazky)} svazků, {rows} řádků deníku")
    if platne:   # ať uživatel ví, že pravidla těchto portálů nejsou ze skillu, ale doplnil je projekt
        print(f"Podmínky doplněné v projektu (data/podminky_projekt.json, u portálu skillu platí přísnější z obou): "
              f"{', '.join(sorted(platne))}")
    for e in err:
        print("CHYBA:", e)
    for w in warn:
        print("upozornění:", w)
    if not err and not warn:
        print("Vše v pořádku.")
    sys.exit(1 if err else 0)


if __name__ == "__main__":
    main()
