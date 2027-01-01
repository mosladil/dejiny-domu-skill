"""Podmínky portálů: co smí nástroj stáhnout a který obrázek smí do výstupu (tools/podminky.json).

Lidská verze s vysvětlením: reference/podminky.md. Jen veřejné zdroje, stav 3. 11. 2026, není to právní rada.

Použití (z kořene projektu):
  podminky.py <adresa | doména>   -> pravidla pro portál (stahování stránek, snímků, obrázky ve výstupu)
  podminky.py obrazky             -> výřezy ve vyrezy/, které podle podmínek potřebují souhlas archivu
Portál, který skill nezná, doplní projekt do data/podminky_projekt.json ({"portaly": {doména: položka}}, stejný tvar
jako tools/podminky.json); aktualizace nástrojů ho nepřepíše. U domény, kterou zná i tools/podminky.json, platí
přísnější z obou: projekt pravidlo archivu neuvolní, ale jeho přísnější zápis (i „vyjimky“ podle cesty) nezmizí, když
portál přidá nová verze skillu.
Nástroje to volají samy: slusne.py před každým požadavkem, vyrez.py, kontrola.py a export_web.py.
"""
import json, os, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # i při python3 -I tools/podminky.py
from platnost import tvar_odkazu  # noqa: E402
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

SOUBOR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "podminky.json")
PROJEKT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "podminky_projekt.json")
VOLNE = ("ano", "neresi")
_PRISNOST = {"ano": 0, "neresi": 0, "nekomercne": 1, "souhlas": 2, "ne": 3}   # vyrez: čím vyšší, tím přísnější
VYREZ = tuple(_PRISNOST)
_tabulka_skillu = None
_doplnky = None


def _klic(tabulka, host):
    """Klíč domény v tabulce i s www. a bez něj, jinak None."""
    for k in (host, host[4:] if host.startswith("www.") else "www." + host):
        if k in tabulka:
            return k
    return None


def _najdi(tabulka, host):
    """Položka pro doménu i s www. a bez něj, jinak None."""
    k = _klic(tabulka, host)
    return tabulka[k] if k else None


def _prisnejsi(p, projekt):
    """Položka p, v níž vyrez, dotazy a obrazky zpřísní zápis projektu tam, kde je přísnější; volnější ignoruje."""
    p = dict(p)
    if _PRISNOST[projekt["vyrez"]] > _PRISNOST.get(p.get("vyrez"), 0):
        p["vyrez"] = projekt["vyrez"]
    for k in ("dotazy", "obrazky"):
        if not projekt.get(k, True):
            p[k] = False
    return p


def _vyjimka(p, hledat):
    """Pole první výjimky položky p, která na adresu nebo text sedí, jinak {}."""
    for v in p.get("vyjimky", []):
        if v["obsahuje"].lower() in hledat:
            return {k: v[k] for k in v if k != "obsahuje"}
    return {}


def _podoby(p):
    """Položka p a její podoby podle jednotlivých výjimek."""
    return [p] + [{**p, **v} for v in p.get("vyjimky", [])]


def _zprisnuje(projekt, skill):
    """Je zápis projektu (nebo některá jeho výjimka) přísnější než skill?"""
    return skill != _prisnejsi(skill, projekt) or any(
        s != _prisnejsi(s, v) for v in _podoby(projekt)[1:] for s in _podoby(skill))


def chyba_polozky(x):
    if not isinstance(x, dict) or not x.get("nazev"):
        return "chybí 'nazev'"
    if x.get("vyrez") not in VYREZ:
        return f"'vyrez' musí být jedno z {', '.join(VYREZ)}"
    if not all(isinstance(x.get(k, True), bool) for k in ("dotazy", "obrazky")):
        return "'dotazy' a 'obrazky' musí být true nebo false"
    vyjimky = x.get("vyjimky", [])
    if not isinstance(vyjimky, list) or not all(
            isinstance(v, dict) and isinstance(v.get("obsahuje"), str) and v["obsahuje"] for v in vyjimky):
        return "'vyjimky' musí být seznam položek s textem 'obsahuje'"
    for v in vyjimky:
        if c := chyba_polozky({**x, **v, "vyjimky": []}):
            return f"výjimka „{v['obsahuje']}“: {c}"
    return None


def doplnky():
    """(platné, odmítnuté) z data/podminky_projekt.json: {doména: položka}, [(doména, důvod)]. Doménu, kterou skill zná,
    projekt jen zpřísní (položka skillu s přísnějšími poli projektu, klíč jako ve skillu): doplněk nesmí uvolnit
    pravidlo archivu (stahování nebo zveřejnění), ale jeho přísnější zápis nesmí zmizet s novou verzí skillu."""
    global _doplnky
    if _doplnky is None:
        try:
            with open(PROJEKT, encoding="utf-8-sig") as f:
                data = json.load(f).get("portaly", {})
        except FileNotFoundError:
            data = {}
        except (OSError, ValueError, AttributeError) as e:
            sys.exit(f"{PROJEKT} je poškozený ({e}). Oprav ho, nebo ho smaž, a pusť příkaz znovu.")
        platne, odmitnute = {}, []
        for host, x in data.items():
            host = host_z(host)
            klic = _klic(tabulka_skillu(), host)
            if c := chyba_polozky(x):
                odmitnute.append((host, c))
            elif not klic:
                platne[host] = x
            elif not _zprisnuje(x, tabulka_skillu()[klic]):
                odmitnute.append((host, "skill portál zná a jeho pravidlo je stejně přísné nebo přísnější"))
            else:
                p = platne.get(klic, tabulka_skillu()[klic])   # doména zapsaná s www. i bez něj: platí oba zápisy
                platne[klic] = dict(_prisnejsi(p, x), projekt=[*p.get("projekt", []), x])
        _doplnky = platne, odmitnute
    return _doplnky


def tabulka_skillu():
    global _tabulka_skillu
    if _tabulka_skillu is None:
        try:   # bez tabulky by nástroje tiše pustily stahování i zveřejnění, které archiv zakazuje
            with open(SOUBOR, encoding="utf-8") as f:
                _tabulka_skillu = json.load(f)["portaly"]
        except (OSError, ValueError, KeyError) as e:
            sys.exit(f"Tabulka podmínek archivů {SOUBOR} chybí nebo je poškozená ({e}). "
                     "Aktualizuj nástroje projektu (novy_projekt.py) a pusť příkaz znovu.")
    return _tabulka_skillu


def portaly():
    """Portály skillu a k nim doplňky projektu: nové domény a přísnější zápis u domén, které skill zná."""
    return {**tabulka_skillu(), **doplnky()[0]}


def host_z(adresa):
    a = (adresa or "").strip()
    if "://" not in a and "/" in a:
        a = "https://" + a
    return ((urllib.parse.urlsplit(a).hostname if "://" in a else a) or "").lower()   # /…, //…, https:// bez hostitele


def pravidlo(adresa, text=""):
    """Pravidlo pro adresu (nebo doménu); text = zdroj/název pro výjimky. None = portál v tabulce není."""
    host = host_z(adresa)
    p = _najdi(portaly(), host)
    if p is None:
        return None
    p = dict(p, host=host)
    hledat = f"{adresa} {text}".lower()
    p.update(_vyjimka(p, hledat))
    for x in p.get("projekt", []):   # výjimka skillu nesmí uvolnit přísnější zápis projektu ani jeho výjimku
        p = _prisnejsi(p, {**x, **_vyjimka(x, hledat)})
    return p


class Zakazano(SystemExit):   # SystemExit: nástroje chytají Exception, tohle neproklouzne do opakování
    pass


def zkontroluj_stahovani(adresa, co):
    """adresa = celá adresa nebo doména (výjimky podle cesty jen s celou adresou); co = 'dotaz' nebo 'obr'.
    Zakázaný portál → Zakazano s návodem, co dělat místo toho."""
    p = pravidlo(adresa)
    host = p["host"] if p else ""
    if not p:
        return
    smi = p.get("dotazy", True) if co == "dotaz" else p.get("obrazky", True)
    if smi:
        return
    druh = "stránky" if co == "dotaz" else "snímky"
    raise Zakazano(f"PODMÍNKY: {p['nazev']} ({host}) nástrojům nedovoluje stahovat {druh} – {p.get('proc', '')}.\n"
                   f"NEOBCHÁZEJ to jiným nástrojem, curl ani prohlížečem řízeným skriptem. Jak dál: {p.get('jinak') or 'reference/podminky.md'}\n"
                   f"Řekni to uživateli. Podrobnosti: reference/podminky.md")


_nactene = {}   # cesta → (podpis souboru, data): export posuzuje stovky obrázků nad týmiž daty


def _jload(root, name, default):
    """Data projektu z data/<name>; každý soubor se čte jen jednou, dokud se nezmění (podpis z os.stat)."""
    p = os.path.join(root, "data", name)
    try:
        st = os.stat(p)
        podpis = (st.st_mtime_ns, st.st_ctime_ns, st.st_size, st.st_ino)
        if p in _nactene and _nactene[p][0] == podpis:
            return _nactene[p][1]
        with open(p, encoding="utf-8-sig") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return default
    _nactene[p] = (podpis, data)
    return data


def zdroj_obrazku(root, klic):
    """(adresa, text, záznam) obrázku podle dat projektu, nebo (None, '', None)."""
    svazky = _jload(root, "svazky.json", {})
    for z in _jload(root, "zaznamy.json", []):
        if z.get("klic") == klic:
            s = svazky.get(z.get("svazek", ""), {})
            adresa = z.get("odkaz") or s.get("url") or s.get("portal") or ""
            return adresa or None, f"{s.get('svazek', '')} {z.get('nazev', '')}", z
    for m in _jload(root, "mapy.json", []):
        if m.get("img") == klic:
            return m.get("url") or None, f"{m.get('zdroj', '')} {m.get('nazev', '')}", m
    for d in _jload(root, "dokumenty.json", []):
        if d.get("img") == klic:
            return d.get("url") or d.get("odkaz") or None, f"{d.get('zdroj', '')} {d.get('popis', '')}", d
    return None, "", None


def posoud_obrazek(root, klic):
    """(stav, zpráva): stav 'ok' | 'pozor' (jen nevýdělečně / zdroj neznámý) | 'souhlas' (bez souhlasu nezveřejňovat)."""
    adresa, text, polozka = zdroj_obrazku(root, klic)
    adresa = (adresa or "").strip()
    if polozka is not None and polozka.get("souhlas"):
        return "ok", f"souhlas: {polozka['souhlas']}"
    if not adresa and polozka is not None:   # položka bez odkazu: vlastní fotka nebo materiál od uživatele
        return "ok", "bez odkazu na portál (vlastní materiál)"
    tvar = tvar_odkazu(adresa)   # jak adresu čte prohlížeč: /\… a /<tab>/… jsou //…, tedy cizí server
    if polozka is not None and tvar.startswith("/") and not tvar.startswith("//"):   # odkaz na stránku webu
        return "ok", "odkaz na stránku vlastního webu (vlastní materiál)"
    if not adresa:
        return "pozor", ("zdroj obrázku v datech nenajdu (odkaz v zaznamy.json, url v mapy.json nebo dokumenty.json) – "
                         "u obrázku z archivu ověř podmínky v reference/podminky.md")
    if tvar.startswith("//"):   # adresa bez schématu: posoudit portál, na který odkaz opravdu vede
        adresa = "https:" + tvar
    p = pravidlo(adresa, text)
    if not p:
        return "pozor", f"portál {host_z(adresa) or adresa[:60]} v tabulce podmínek není – ověř jeho podmínky, než obrázek zveřejníš"
    if p["vyrez"] in VOLNE:
        return "ok", f"{p['nazev']}: {p.get('proc', '')}"
    if p["vyrez"] == "nekomercne":
        return "pozor", f"{p['nazev']}: jen nevýdělečně – {p.get('proc', '')}"
    return "souhlas", (f"{p['nazev']}: obrázek bez souhlasu nezveřejňovat – {p.get('proc', '')}. "
                       f"Na neveřejný web (za heslem) může. Se souhlasem archivu ho zapiš k položce: pole „souhlas“ "
                       f"(kdo a kdy, např. „SOA Třeboň, e-mail 5. 11. 2026“) přes zapis.py.")


def main(a):
    if not a or a[0] in ("-h", "--help"):
        sys.exit(__doc__)
    if a[0] == "obrazky":
        root = os.getcwd()
        d = os.path.join(root, "vyrezy")
        nic = True
        for fn in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            if fn.endswith(".jpg"):
                stav, zprava = posoud_obrazek(root, fn[:-4])
                if stav != "ok":
                    nic = False
                    print(f"{fn[:-4]}: {zprava}")
        if nic:
            print("Všechny výřezy se podle podmínek smí zveřejnit.")
        return
    p = pravidlo(a[0], " ".join(a[1:]))
    if not p:
        print(f"{host_z(a[0])}: v tabulce podmínek není – podmínky ověř na webu portálu (reference/podminky.md).")
        return
    ano = lambda b: "ano" if b else "NE"
    print(f"{p['nazev']} ({p['host']})\n  nástroj smí stahovat stránky: {ano(p.get('dotazy', True))}, snímky: {ano(p.get('obrazky', True))}"
          f"\n  obrázek do výstupu: {p['vyrez']}\n  proč: {p.get('proc', '')}")
    if p.get("jinak"):
        print(f"  jak dál: {p['jinak']}")
    if "projekt" in p:
        print("  zpřísněno zápisem projektu (data/podminky_projekt.json)")


if __name__ == "__main__":
    main(sys.argv[1:])
