"""Komunitní sdílení přečteného: Mapa matrik (kde co v knize je) a index matrik (co v zápisu stojí). Viz reference/sdileni.md.
Převzato ze skillu rodokmen (ondrnovy, sarsonj/rodokmen-skill#185, MIT) a upraveno pro dějiny domu.

Použití (z kořene projektu `python3 -I tools/sdileni.py …`):
  sdileni.py najdi <obec> [rok] [N|O|Z]   -> knihy z Mapy matrik s odhadem snímku a kolik zápisů z knihy už je v indexu
  sdileni.py kniha <klíč svazku | url>     -> orientační body knihy z mapy a zápisy z knihy, které už někdo přečetl
  sdileni.py bod <klíč svazku> <snímek> [rok=1785] [rok_do=1787] [druh=N] [strana=fol. 12] [ves=Lhota] [rejstrik=A–C] [cp=74]
                                         -> orientační bod do fronty (rok, ves, začátek rejstříku, u sčítání a pozemkové
                                            knihy číslo domu na snímku, který čteš)
  sdileni.py prehled                     -> co je nového k nasdílení, souhlas uživatele (data/sdileni.json)
  sdileni.py souhlas <ano|mapa|ne> [jméno] -> rozhodnutí uživatele: ano = mapa i index (jméno nebo přezdívka v indexu;
                                            bez něj anonymně), mapa = jen orientační body bez jmen, ne = nic
  sdileni.py obec <část obce> [okres]    -> obec domu s kódem RÚIAN pro mapu (knihy pak najde i podle obce); bez zadání
                                            se vezme z OBEC v data/domy.py, je-li v RÚIAN jednoznačná
  sdileni.py kanal <gh|schranka>         -> jak odesílat: gh = pod účtem GitHub (výchozí, je-li přihlášený),
                                            schranka = vždy anonymně přes sběrnou schránku (účet nebude vidět)
  sdileni.py navrh [--znovu]             -> pracovni/sdileni/: body pro mapu a zápisy pro index (osoby, text a další doplní
                                            Claude); --znovu nabídne i odeslané zápisy (kontrola indexu je odmítla)
  sdileni.py odeslat [mapa|index] [--znovu] -> pull request do mapy a/nebo indexu; s účtem GitHub (gh) pod ním,
                                            bez něj přes sběrnou schránku Mapy matrik (po dávkách
                                            nejvýš 15 knih); jen se souhlasem;
                                            --znovu pošle i odeslané body (mapa doplní knihám rozsah let a obce)

Čtení jde přes brzdu (tools/slusne.py) a ukládá se na den do ~/.cache/dejiny_domu_sdileni/. Ven jde jen to, co uživatel
schválí: orientační body (bez jmen) a přepisy zápisů starších zákonných lhůt (narození 100 let, sňatky a úmrtí 75 let),
bez výřezů, fotek a závěrů o domě a lidech. Podporované archivy: mapa SOA Plzeň, Praha, Zámrsk, Třeboň, Litoměřice,
ZA Opava, MZA a AHMP; index všechny kromě Litoměřic. Do mapy jdou i body ze sčítání lidu a pozemkových knih (snímek ->
číslo domu), zatím jen s účtem GitHub (schránka druh knihy neumí). Ostatní nástroj vynechá a řekne to.
"""
import collections, datetime, functools, json, os, re, secrets, shutil, subprocess, sys, tempfile, time, unicodedata, urllib.error, urllib.parse, urllib.request
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import slusne  # noqa: E402 – brzda (tools/slusne.py)

MAPA = "https://ondrnovy.github.io/mapa-matrik/v1"
INDEX = "https://pe-pan.github.io/matriky-index"
REPO_MAPA, REPO_INDEX = "ondrnovy/mapa-matrik", "pe-pan/matriky-index"
SCHRANKA = os.environ.get("SDILENI_SCHRANKA", "https://mapa-matrik-schranka.schranka.workers.dev")   # sběrná schránka (bez účtu GitHub)
# Klíč přispěvatele pro schránku: jeden na uživatele (ne na projekt), mimo projekt, protože ho nikdo nesmí vidět;
# schránka z něj spočítá pseudonym, podle kterého index rozliší přispěvatele a ověřené slučuje sám (schranka/README.md).
KLIC_SCHRANKY = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~/.config"), "dejiny-domu", "sdileni_klic")
CACHE = os.path.join(os.environ.get("LOCALAPPDATA") or os.path.expanduser("~/.cache"), "dejiny_domu_sdileni")
DEN = 24 * 3600
LHUTA = {"N": 100, "O": 75, "Z": 75}   # lhůty indexu matrik (jeho kontrola.py); úmrtí přísněji než archivy (30 let)
DRUHY = tuple(LHUTA)   # matriční zápisy: bod s druhem a rokem, do indexu přepis
DALSI_KNIHY = {"S": "census", "G": "land_book"}   # sčítání a pozemková kniha: v mapě kniha s kind a bod snímek -> číslo domu
ROOT = os.getcwd()
DATA = os.path.join(ROOT, "data")
NASTAVENI = os.path.join(DATA, "sdileni.json")
FRONTA = os.path.join(ROOT, "pracovni", "sdileni", "body.jsonl")
NAVRH = os.path.join(ROOT, "pracovni", "sdileni")


# ---------- síť (přes brzdu) a mezipaměť ----------

def stahni(url, max_stari=DEN):
    """Text z url; uloží se na den. Bez sítě vrátí starší uloženou kopii, jinak None (404 = None)."""
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, re.sub(r"[^A-Za-z0-9._-]+", "_", url.split("://", 1)[-1])[-180:])
    if os.path.exists(path) and time.time() - os.path.getmtime(path) < max_stari:
        return open(path, encoding="utf-8").read()
    try:
        brzda(url)
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": slusne.UA}), timeout=60) as r:
            text = r.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        print(f"sdileni: {url} odpověděl {e.code}", file=sys.stderr)
        return open(path, encoding="utf-8").read() if os.path.exists(path) else None
    except OSError as e:
        print(f"sdileni: {url} neodpovídá ({e})", file=sys.stderr)
        return open(path, encoding="utf-8").read() if os.path.exists(path) else None
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    return text


def brzda(url):
    """Počkej podle tools/slusne.py (rozestupy, blokace, podmínky portálů)."""
    slusne.pockej(slusne.host_z(url), "dotaz", adresa=url)


def json_z(url):
    t = stahni(url)
    return json.loads(t) if t else None


def norm(text):
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower()


def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", norm(text)).strip("-")


# ---------- kniha v projektu -> mapa a index ----------

# Archivy mapy (tabulka ARCHIVY_MAPY sběrné schránky): portál a adresy svazku -> id knihy. Archiv indexu jen u těch,
# které index matrik přes schránku přijímá (ARCHIVY_INDEXU schránky). Kniha AHMP, Zámrsku a Opavy je v mapě pod celým id
# z adresy (uuid, u části Opavy starší id s dvojtečkami), v indexu viz kniha_indexu.
UUID = r"[0-9a-fA-F]{8}-?(?:[0-9a-fA-F]{4}-?){3}[0-9a-fA-F]{12}"
STARSI_ID = r"[0-9a-fA-F]+(?::-?[0-9a-fA-F]+){3}"   # 29e3f91ac933f2f4:-2641c770:149084a24a7:-7faf
Archiv = collections.namedtuple("Archiv", "portal index vzory")
ARCHIVY = {k: Archiv(*v) for k, v in {
    "soa-plzen": ("portafontium", "portafontium", (r"portafontium\.eu/register/soap-pn/([a-z0-9-]+)",
                                                   r"portafontium\.eu/iipimage/\d+/([a-z0-9-]+)_\d")),
    "soa-praha": ("ebadatelna", "soapraha", (r"ebadatelna\.soapraha\.cz/(?:d/|pages/MatrikaPage/matrikaId/)(\d+)",)),
    "soa-zamrsk": ("aron", "vca", (r"aron\.vychodoceskearchivy\.cz/apu/([0-9a-fA-F]{8}(?:-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12})",)),
    "soa-trebon": ("digi-ceskearchivy", "soatrebon", (r"digi\.ceskearchivy\.cz/(\d+)(?:[/?#]|$)", r"digi\.ceskearchivy\.cz/DA\?.*?\bid=(\d+)")),
    "soa-litomerice": ("digi-soalitomerice", None, ()),   # z adresy knihu poznat nejde, viz kniha_litomeric
    "za-opava": ("digi-archives", "zaopava", (rf"digi\.archives\.cz/.*?(?:[?&]xid=|/(?:permalink|vysledekDetail|entityDetail)/)({UUID}|{STARSI_ID})",)),
    "mza-brno": ("actapublica", "mza", (r"mza\.cz/actapublica/matrika/detail/(\d+)",)),
    "ahmp": ("pragapublica", "ahmp", (r"ahmp\.cz/.*?(?:xid=|permalink/)([0-9a-fA-F]{32})",)),
}.items()}

KNIHA_INDEXU_8 = {"ahmp", "soa-zamrsk", "za-opava"}


def kniha_z_url(url):
    """(archiv mapy, archiv indexu nebo None, kniha v mapě) z adresy svazku; None pro archivy, které zatím nepodporujeme."""
    url = urllib.parse.unquote(url or "")   # starší id bývá v adrese s %3A místo dvojteček
    for kod, archiv in ARCHIVY.items():
        for vzor in archiv.vzory:
            if m := re.search(vzor, url):
                return kod, archiv.index, m.group(1).upper() if kod == "ahmp" else uuid_s_pomlckami(m.group(1).lower())
    return None


LITOMERICE = "soa-litomerice"
BADATELNA_LITOMERICE = "https://digi.soalitomerice.cz/digitalnibadatelna/"
SIGNATURA = r"L?\d+/(?:\d+[a-z]?|[A-Z])"   # 162/2, L11/14, L20/C


def z_litomeric(s):
    return bool(re.match(r"https?://(?:digi|images)\.soalitomerice\.cz/", s.get("url") or ""))


def signatura_litomeric(s):
    """Signatura matriky z pole `signatura`, jinak z popisu („…, sign. 162/2, inv. …“); None, když v nich není."""
    m = (re.fullmatch(rf"\s*({SIGNATURA})\s*", s.get("signatura") or "")
         or re.search(rf"\bsign(?:\.|atura)\s*({SIGNATURA})(?![\w/])", s.get("svazek") or ""))
    return m.group(1) if m else None


def farnost_litomeric(s):
    """Farnost z pole `farnost`, jinak z původce knihy („Farní úřad Horní Lhota“) v údajích svazku; None, když v nich není.
    Z popisu knihy ji podpis_knihy nepozná: bývají v něm všechny vsi farnosti."""
    if s.get("farnost"):
        return s["farnost"].strip()
    for pole in ("archiv", "portal", "svazek", "popis"):
        if m := re.search(r"\b[Ff]arní úřad\s+([^,;()]+)", s.get(pole) or ""):
            return m.group(1).strip()
    return None


def kniha_litomeric(s):
    """Mapa vede litoměřické matriky pod signaturou s pomlčkou (162/2 -> 162-2), v adrese svazku ale signatura není.
    Bez signatury nebo farnosti None: bod by založil druhou nebo špatně pojmenovanou knihu."""
    signatura = signatura_litomeric(s)
    if not (signatura and farnost_litomeric(s)):
        return None
    return LITOMERICE, ARCHIVY[LITOMERICE].index, signatura.replace("/", "-")


def kniha_ze_svazku(s):
    """Jako kniha_z_url, ale ze svazku v data/svazky.json (None = svazek neznáme)."""
    s = s or {}
    return kniha_litomeric(s) if z_litomeric(s) else kniha_z_url(s.get("url"))


def kniha_indexu(k):
    """Složka knihy v indexu matrik z (archiv mapy, archiv indexu, kniha v mapě). Kniha, kterou index už má, se hledá podle
    adresy: starší složky se jmenují podle signatury a druhá složka by zápisy jedné knihy rozdělila. Nová kniha se jmenuje
    podle id (FORMAT.md indexu, Kniha podle id v adrese): prvních 8 znaků uuid, u staršího id poslední dvě části."""
    if slozka := slozky_indexu().get(k):
        return slozka
    if ma_starsi_id(k):
        return "-".join(k[2].split(":")[-2:])   # minus počitadla zůstává: …:-7ce0 a …:7ce0 jsou různé knihy
    return k[2][:8].lower() if k[0] in KNIHA_INDEXU_8 else k[2]


def ma_starsi_id(k):
    return ":" in k[2]


def jen_pres_github(b, k):
    """Bod, který schránka zatím neumí: sčítání a pozemkové knihy (kind, years) a starší id s dvojtečkami, kvůli
    kterému by odmítla celou dávku."""
    return bool(b.get("kind")) or ma_starsi_id(k)


def soubor_mapy(k):
    """Název souboru knihy v mapě: id z adresy, dvojtečky staršího id nahrazené podtržítkem."""
    return k[2].replace(":", "_") + ".json"


def trvaly_odkaz(url):
    """Adresa knihy, která se otevře i v nové relaci: vysledekDetail badatelny ZA Opava funguje jen v té, kde vznikl,
    a kontrola indexu ho odmítá. U Litoměřic totéž a místo adresy obrázku (schránka ji odmítne) úvod badatelny."""
    if re.match(r"https?://(?:images\.soalitomerice\.cz/|digi\.soalitomerice\.cz/.*vysledekDetail)", url or ""):
        return BADATELNA_LITOMERICE
    m = re.search(rf"digi\.archives\.cz/da/vysledekDetail/({UUID}|{STARSI_ID})", urllib.parse.unquote(url or ""))
    if not m:
        return url
    return f"https://digi.archives.cz/da/permalink{'?xid=' if ':' in m.group(1) else '/'}{m.group(1)}"


def uuid_s_pomlckami(kniha):
    """Xid digitální badatelny (Opava) je v adresách s pomlčkami i bez; mapa má knihy pod tvarem s nimi."""
    if re.fullmatch(r"[0-9a-f]{32}", kniha):
        return "-".join((kniha[:8], kniha[8:12], kniha[12:16], kniha[16:20], kniha[20:]))
    return kniha


def podpis_a_farnost(k, s):
    """(signature, parish) knihy pro mapu."""
    if k[0] == LITOMERICE:
        return signatura_litomeric(s), farnost_litomeric(s)
    podpis = (podpis_knihy(s.get("svazek")) or k[2])[:120]
    return podpis, farnost_z_podpisu(podpis)


def farnost_z_podpisu(podpis):
    return re.sub(r"\s+\d+\w*$", "", podpis) or podpis


def podpis_knihy(popis):
    """Podpis knihy pro mapu ve tvaru „Farnost číslo“: schránka z něj odvodí farnost (ořízne číslo na konci).
    Popis svazku bývá „Beroun 52, N 1900–1905“ i „Matrika narozených Rynárec 1842–1857, kniha 6 (Pavlov …)“."""
    popis = re.sub(r"^Matrika\s+(?=[A-ZÁČĎÉĚÍŇÓŘŠŤÚŮÝŽ]\w)", "", popis or "")
    bez_let = re.sub(r"\s*(?<!\d)1[5-9]\d\d(?:\s*[–-]\s*\d{4})?(?!\d)", " ", popis)
    hlava = bez_let.split(",")[0].strip()
    if re.fullmatch(r"[^\d,()]+ \d+[a-zA-Z]?", hlava):
        return hlava
    cislo = re.search(r"\bkniha (\d+)\b", popis)
    text = re.sub(r"\([^)]*\)|\b(?:sn|s)\.\s*[\d–-]+|\boddíl\b.*|\bkniha \d+\b", " ", bez_let)
    slova = [w for w in re.split(r"[\s,]+", text) if w and not re.fullmatch(
        r"(?i)matrik[ay]|[noz]|a|narozen\w*|oddan\w*|zemřel\w*|sňat\w*|úmrt\w*|rejstřík\w*|index\w*", w)]
    farnost = " ".join(w for w in slova if w[0].isupper())
    if not farnost:
        return hlava
    return f"{farnost} {cislo.group(1)}" if cislo else farnost


def rozsah_knihy(popis):
    """Rozsah let knihy z popisu svazku („Beroun 52, N 1900–1905“ -> {"N": "1900–1905"}) pro records v mapě.
    Jen jednoznačný popis: jeden rozsah let a aspoň jeden druh (N, O, Z nebo slovy); jinak {}."""
    popis = popis or ""
    druhy = set(re.findall(r"(?<![\w.])([NOZ])(?![\w.])", popis))
    for druh, slovo in (("N", r"naroz"), ("O", r"odda|sňat"), ("Z", r"zemř|úmrt")):
        if re.search(slovo, popis, re.I):
            druhy.add(druh)
    roky = re.findall(r"(?<!\d)(1[5-9]\d\d)\s*[–-]\s*(1[5-9]\d\d|20\d\d)(?!\d)", popis)
    if not druhy or len(roky) != 1 or int(roky[0][0]) > int(roky[0][1]) or int(roky[0][1]) > datetime.date.today().year:
        return {}
    return {d: f"{roky[0][0]}–{roky[0][1]}" for d in sorted(druhy)}


def svazky():
    p = os.path.join(DATA, "svazky.json")
    return json.load(open(p, encoding="utf-8")) if os.path.exists(p) else {}


def kniha_svazku(klic_nebo_url):
    if "://" in klic_nebo_url:
        return kniha_z_url(klic_nebo_url), None
    s = svazky().get(klic_nebo_url)
    if not s:
        sys.exit(f"Svazek {klic_nebo_url} v data/svazky.json není.")
    return kniha_ze_svazku(s), s


def index_knihy():
    return {k["id"]: k for k in (json_z(f"{INDEX}/data/knihy.json") or [])}


@functools.lru_cache(maxsize=None)
def slozky_indexu():
    """Kniha z adresy (kniha_z_url) -> její složka v indexu. Mají-li stejnou adresu dvě složky (kniha a její oddíl
    „horazdovice-05-zo“), platí ta s kratším názvem."""
    knihy = sorted(index_knihy().values(), key=lambda b: len(b["kniha"]), reverse=True)
    return {k: b["kniha"] for b in knihy if (k := kniha_z_url(b.get("url")))}


def precteno_knihy(archiv, kniha):
    t = stahni(f"{INDEX}/knihy/{archiv}/{kniha}/precteno.tsv")
    if not t:
        return []
    radky = [r.split("\t") for r in t.splitlines() if r.strip()]
    return [dict(zip(radky[0], r)) for r in radky[1:]]


# ---------- čtení ----------

def odhad(body, rok):
    body = [b for b in body if b.get("year")]
    presne = [b for b in body if b["year"] <= rok <= b.get("year_to", b["year"])]
    if presne:
        return min(b["scan"] for b in presne), "přímo z bodu"
    pred = [b for b in body if b["year"] <= rok]
    po = [b for b in body if b.get("year_to", b["year"]) >= rok]
    if pred and po:
        a = max(pred, key=lambda b: (b["year"], b["scan"]))
        b = min(po, key=lambda b: (b["year"], b["scan"]))
        if a["year"] != b["year"]:
            return round(a["scan"] + (rok - a["year"]) * (b["scan"] - a["scan"]) / (b["year"] - a["year"])), \
                f"odhad mezi sn. {a['scan']} ({a['year']}) a {b['scan']} ({b['year']})"
    return None


def pokryva(ref, rok, druh):
    for k, rozsah in (ref.get("records") or {}).items():
        if druh and k != druh:
            continue
        roky = [int(r) for r in re.findall(r"\d{4}", rozsah)]
        if not rok or (roky and min(roky) <= rok <= max(roky)):
            return True
    return False


def najdi(obec, rok=None, druh=None):
    refs = json_z(f"{MAPA}/obce/{slug(obec)}.json")
    if refs is None:
        print(f"Mapa matrik obec „{obec}“ nezná (zatím). Najdi knihu obvyklou cestou a po přečtení zapiš body "
              f"(sdileni.py bod) – příště už ji mapa ukáže.")
        return 0
    idx = index_knihy()
    nic = True
    for ref in refs:
        if not pokryva(ref, rok, druh):
            continue
        nic = False
        rec = ", ".join(f"{k} {v}" for k, v in (ref.get("records") or {}).items())
        print(f"\n{ref['signature']} ({ref['archive']}/{ref['portal_id']}) – {rec}; uspořádání {ref.get('order', '?')}, "
              f"bodů v mapě {ref.get('points', 0)}")
        vol = json_z(f"{MAPA}/{ref['path']}") or {}
        body = [b for b in vol.get("points") or [] if not druh or b.get("type") in (druh, None)]
        if vol.get("order", "").startswith("by_village"):
            vlastni = [b for b in body if norm(b.get("place") or "") == norm(obec)]
            body = vlastni or []
            if not vlastni:
                print(f"  kniha je po vsích a oddíl {obec} v mapě zatím není – hledej podle sekcí a poznámek knihy")
        if rok and (o := odhad(body, rok)):
            print(f"  → začni na sn. {o[0]} ({o[1]})")
        for n in vol.get("notes") or []:
            print(f"  pozn.: {n}")
        archiv_idx = ARCHIVY[ref["archive"]].index if ref["archive"] in ARCHIVY else None
        k = archiv_idx and idx.get(f"{archiv_idx}/{kniha_indexu((ref['archive'], archiv_idx, ref['portal_id']))}")
        if k:
            print(f"  v indexu matrik: {k.get('precteno', '?')} přečtených zápisů{', OCR ' + str(k['ocr_stran']) + ' stran' if k.get('ocr_stran') else ''} "
                  f"(sdileni.py kniha {vol.get('url') or ref['portal_id']})")
    if nic:
        print(f"Pro {obec} {rok or ''} {druh or ''} mapa žádnou knihu nemá.")
    return 0


def kniha(klic_nebo_url):
    k, s = kniha_svazku(klic_nebo_url)
    if not k:
        print("Tenhle archiv zatím sdílení nepodporuje (reference/sdileni.md).")
        return 0
    archiv_mapy, archiv_idx, _ = k
    if archiv_mapy and (vol := json_z(f"{MAPA}/svazky/{archiv_mapy}/{soubor_mapy(k)}")):
        print(f"Mapa matrik: {vol['signature']}, uspořádání {vol.get('order', '?')}")
        for b in sorted(vol.get("points") or [], key=lambda b: b["scan"]):
            co = " ".join(str(x) for x in (b.get("type"), b.get("year"), b.get("place"), b.get("page") and f"str. {b['page']}",
                                            b.get("letters") and f"rejstřík {b['letters']}", b.get("note")) if x)
            print(f"  sn. {b['scan']}: {co}")
    else:
        print("Mapa matrik knihu zatím nemá.")
    if not archiv_idx:
        print("Index matrik tenhle archiv zatím nemá.")
        return 0
    radky = precteno_knihy(archiv_idx, kniha_indexu(k))
    print(f"Index matrik: {len(radky)} přečtených zápisů" + (":" if radky else " – po přečtení je nasdílej (sdileni.py prehled)."))
    for r in radky:
        print(f"  sn. {r.get('snimek')}: {r.get('typ')} {r.get('datum')} {r.get('obec')} – {r.get('osoby')}")
    return 0


# ---------- fronta, souhlas, návrh ----------

def nastaveni():
    if os.path.exists(NASTAVENI):
        return json.load(open(NASTAVENI, encoding="utf-8"))
    return {"souhlas": None, "jmeno": "", "odeslano": {"body": [], "zapisy": []}}


def uloz_nastaveni(n):
    for k, v in n.get("odeslano", {}).items():   # po odeslat --znovu bez dvojitých klíčů
        n["odeslano"][k] = list(dict.fromkeys(v))
    with open(NASTAVENI, "w", encoding="utf-8") as f:
        json.dump(n, f, ensure_ascii=False, indent=1)
        f.write("\n")


# ---------- obec domu (places a place_codes knihy v mapě) ----------

RUIAN = "https://ags.cuzk.gov.cz/arcgis/rest/services/RUIAN/Prohlizeci_sluzba_nad_daty_RUIAN/MapServer"


def ruian_q(vrstva, where, pole):
    q = urllib.parse.urlencode({"where": where, "outFields": pole, "returnGeometry": "false", "f": "json"})
    t = stahni(f"{RUIAN}/{vrstva}/query?{q}")
    return [f["attributes"] for f in (json.loads(t).get("features", []) if t else [])]


def casti_obce(nazev):
    """Části obcí RÚIAN toho jména s obcí a okresem: [{"kod", "nazev", "obec", "okres"}]."""
    casti = ruian_q(11, "nazev='{}'".format(nazev.replace("'", "''")), "kod,nazev,obec")
    if not casti:
        return []
    obce = {o["kod"]: o for o in ruian_q(12, f"kod IN ({','.join(str(c['obec']) for c in casti)})", "kod,nazev,okres")}
    okresy = {o["kod"]: o["nazev"] for o in ruian_q(15, f"kod IN ({','.join(str(o['okres']) for o in obce.values())})", "kod,nazev")} if obce else {}
    return [{"kod": c["kod"], "nazev": c["nazev"], "obec": obce.get(c["obec"], {}).get("nazev", ""),
             "okres": okresy.get(obce.get(c["obec"], {}).get("okres"), "")} for c in casti]


def vyber_cast(nazev, okres=""):
    """(část obce, kandidáti): jednoznačná část obce toho jména (v okrese, je-li zadán), jinak None a kandidáti."""
    kandidati = casti_obce(nazev)
    v_okrese = [c for c in kandidati if not okres or norm(c["okres"]) == norm(okres)]
    return (v_okrese[0] if len(v_okrese) == 1 else None), kandidati


def obec_z_domy():
    """(část obce, okres) z OBEC v data/domy.py: nazev a okres z pole obec („Horní Lhota, okres Pelhřimov (k. ú. …)“)."""
    p = os.path.join(DATA, "domy.py")
    if not os.path.exists(p):
        return "", ""
    ns = {}
    try:
        exec(open(p, encoding="utf-8-sig").read(), ns)
    except Exception:
        return "", ""
    o = ns.get("OBEC") or {}
    okres = re.search(r"okres\s+([^,()]+?)\s*(?:[,()]|$)", o.get("obec") or "")
    return (o.get("nazev") or "").strip(), okres.group(1).strip() if okres else ""


def obec_domu(n):
    """{"nazev", "kod"} obce domu pro mapu: z data/sdileni.json, jinak z domy.py, je-li v RÚIAN jednoznačná (uloží se)."""
    if n.get("obec"):
        return n["obec"]
    nazev, okres = obec_z_domy()
    if not nazev:
        return None
    cast, kandidati = vyber_cast(nazev, okres)
    if not cast:
        print(f"Obec domu „{nazev}“ RÚIAN {'nezná' if not kandidati else 'nemá jednoznačnou'} – knihy pošlu bez obce. "
              f"Zadej ji: sdileni.py obec <část obce> [okres]", file=sys.stderr)
        return None
    n["obec"] = {"nazev": cast["nazev"], "kod": cast["kod"]}
    return n["obec"]


def obec(nazev, okres=""):
    cast, kandidati = vyber_cast(nazev, okres)
    if not cast:
        print(f"Část obce „{nazev}“{f' v okrese {okres}' if okres else ''} RÚIAN jednoznačně nezná. Kandidáti:")
        for c in kandidati:
            print(f"  {c['kod']}\t{c['nazev']}\tobec {c['obec']}\tokres {c['okres']}")
        return 1
    n = nastaveni()
    n["obec"] = {"nazev": cast["nazev"], "kod": cast["kod"]}
    uloz_nastaveni(n)
    print(f"Obec domu: {cast['nazev']} (kód části obce {cast['kod']}, obec {cast['obec']}, okres {cast['okres']})")
    return 0


def knihy_obce(ob, sv):
    """Klíče svazků, ke kterým patří obec domu: jmenuje ji popis svazku nebo zápis z té knihy (kniha čtená kvůli
    jiné farnosti, třeba místo narození předka, obec domu nedostane). Město po částech („Horní Lhota-Zámek“) i bez části."""
    if not ob:
        return set()
    vzor = re.compile("|".join(rf"(?<![a-z]){re.escape(j)}(?![a-z])" for j in {norm(ob["nazev"]), norm(ob["nazev"].split("-")[0])}))
    p = os.path.join(DATA, "zaznamy.json")
    texty = [(k, s.get("svazek") or "") for k, s in sv.items()]
    texty += [(z.get("svazek"), f"{z.get('nazev', '')} {z.get('shrnuti', '')}") for z in (json.load(open(p, encoding="utf-8")) if os.path.exists(p) else [])]
    return {k for k, t in texty if vzor.search(norm(t))}


def bod(klic, snimek, *pole):
    zn = {"rok": "year", "rok_do": "year_to", "druh": "type", "strana": "page", "ves": "place", "rejstrik": "letters",
          "mesice": "months", "pozn": "note", "cp": "house", "kniha": "kind"}
    b = {"svazek": klic, "scan": int(snimek)}
    for p in pole:
        k, _, v = p.partition("=")
        if k not in zn:
            sys.exit(f"Neznámé pole {k} (zná: {', '.join(zn)}).")
        b[zn[k]] = int(v) if k in ("rok", "rok_do") else v
    if ("house" in b) != (b.get("kind") in DALSI_KNIHY.values()):
        sys.exit(f"Číslo domu (cp=) jen s druhem knihy kniha={'|'.join(DALSI_KNIHY.values())} a naopak.")
    if "letters" in b and "type" in b and not b["type"].startswith("i"):
        b["type"] = "i" + b["type"]
    os.makedirs(os.path.dirname(FRONTA), exist_ok=True)
    with open(FRONTA, "a", encoding="utf-8") as f:
        f.write(json.dumps(b, ensure_ascii=False) + "\n")
    print(f"bod zapsán ({sum(1 for _ in open(FRONTA, encoding='utf-8'))} ve frontě)")
    return 0


CISLO_DOMU = re.compile(r"(?<![\w.])(?:č\.\s*p\.|čp\.|č\.|Nro?\.?|Nr\.)\s*(\d{1,4}[a-z]?)(?![\w])")


def cislo_domu(nazev):
    """Číslo domu z názvu zápisu („Sčítání lidu 1900, Lniště čp. 17 – …“), jen jednoznačné a jisté; jinak None."""
    if re.search(r"pravděpodob|nejist|\?", nazev or ""):
        return None
    cisla = set(CISLO_DOMU.findall(nazev or ""))
    return cisla.pop() if len(cisla) == 1 else None


def body_dalsich_knih(zaznamy, sv):
    """Body sčítání a pozemkových knih: první snímek každého domu v knize (arch domácnosti = jeden bod, FORMAT mapy).
    Sčítání Porta fontium vynechá – archiv ho má rozdělené po domech, mapa by nic nepřidala."""
    prvni = {}
    for z in zaznamy:
        k = kniha_ze_svazku(sv.get(z.get("svazek")))
        cp = cislo_domu(z.get("nazev"))
        if not (k and k[0] and z.get("druh") in DALSI_KNIHY and cp and str(z.get("snimek", "")).isdigit()):
            continue
        if (z["druh"] == "S" and k[0] == "soa-plzen") or k[0] == LITOMERICE:   # signatura Litoměřic je id jen u matrik
            continue
        b = {"svazek": z["svazek"], "scan": int(z["snimek"]), "house": cp, "kind": DALSI_KNIHY[z["druh"]]}
        if z["druh"] == "S" and (rok := rok_z(z.get("datum"))):
            b["year"] = rok
        if (z["svazek"], cp) not in prvni or b["scan"] < prvni[(z["svazek"], cp)]["scan"]:
            prvni[(z["svazek"], cp)] = b
    return list(prvni.values())


def rok_z(datum):
    roky = re.findall(r"(?<!\d)(1[0-9]{3})(?!\d)", datum or "")
    return int(roky[-1]) if roky else None


def nove(n=None, znovu=False, znovu_zapisy=False):
    """Body (z fronty i ze zápisů) a zápisy, které ještě neodešly; znovu = body i odeslané (doplní rozsah a obce knih),
    znovu_zapisy = i odeslané zápisy (kontrola indexu je odmítla). Zápisy vyřazené z indexu (neposilat) nikdy."""
    n = n or nastaveni()
    sv = svazky()
    zaznamy = json.load(open(os.path.join(DATA, "zaznamy.json"), encoding="utf-8")) if os.path.exists(os.path.join(DATA, "zaznamy.json")) else []
    prepisy = json.load(open(os.path.join(DATA, "prepisy.json"), encoding="utf-8")) if os.path.exists(os.path.join(DATA, "prepisy.json")) else {}
    body, zapisy, mimo = [], [], set()
    for z in zaznamy:
        k = kniha_ze_svazku(sv.get(z.get("svazek")))
        if not k:
            mimo.add(z.get("svazek"))
            continue
        rok = rok_z(z.get("datum"))
        if z.get("druh") not in DRUHY or not str(z.get("snimek", "")).isdigit():
            continue   # jen matriky a snímek jako číslo („35–36“, „A03B“ do mapy nejde)
        if k[0] and rok and z.get("snimek"):
            body.append({"svazek": z["svazek"], "scan": int(z["snimek"]), "type": z.get("druh"), "year": rok})
        if k[1] and z["klic"] in prepisy and rok and rok <= datetime.date.today().year - LHUTA.get(z.get("druh"), 100):
            zapisy.append(z)
    body += body_dalsich_knih(zaznamy, sv)
    if os.path.exists(FRONTA):
        body += [json.loads(l) for l in open(FRONTA, encoding="utf-8") if l.strip()]
    klic = lambda b: f"{b['svazek']}:{b['scan']}:{b.get('type')}:{b.get('year')}:{b.get('place')}:{b.get('letters')}" + \
        (f":{b['house']}" if b.get("house") else "")   # bez čísla domu stejný klíč jako dřív (odeslané se znovu neposílají)
    hotove = set() if znovu else set(n["odeslano"]["body"])
    body = list({klic(b): b for b in body if klic(b) not in hotove}.values())
    vynechat = set(n.get("neposilat", [])) | (set() if znovu_zapisy else set(n["odeslano"]["zapisy"]))
    zapisy = [z for z in zapisy if z["klic"] not in vynechat]
    return body, zapisy, mimo, klic


def matricni_svazky():
    """Klíče svazků, ze kterých je v data/zaznamy.json matriční zápis."""
    p = os.path.join(DATA, "zaznamy.json")
    return {z.get("svazek") for z in (json.load(open(p, encoding="utf-8")) if os.path.exists(p) else []) if z.get("druh") in DRUHY}


def prehled():
    n = nastaveni()
    body, zapisy, mimo, _ = nove(n)
    do_indexu = "" if n.get("souhlas") == "mapa" else f", {len(zapisy)} zápisů do indexu matrik"
    print(f"K nasdílení: {len(body)} orientačních bodů do Mapy matrik{do_indexu}.")
    sv = svazky()
    knihy = [(b, kniha_ze_svazku(sv.get(b["svazek"]))) for b in body]
    if (cekaji := sum(1 for b, k in knihy if k and jen_pres_github(b, k))) and (n.get("kanal") == "schranka" or not ma_github()):
        print(f"  z toho {cekaji} bodů jen s účtem GitHub (sběrná schránka zatím neumí sčítání, pozemkové knihy a knihy "
              f"ZA Opava se starším id)")
    if doplnit := {x for x in mimo if z_litomeric(sv.get(x) or {}) and x in matricni_svazky()}:
        print(f"  matriky SOA Litoměřice, kterým v data/svazky.json chybí signatura nebo farnost (doplň pole `signatura` "
              f"a `farnost`, mapa je vede podle nich): {', '.join(sorted(doplnit))}")
    if mimo := mimo - doplnit:
        print(f"  (svazky z archivů, které zatím nepodporujeme: {', '.join(sorted(x for x in mimo if x))})")
    stav = {None: "NEROZHODNUTO – zeptej se uživatele jednou (reference/sdileni.md → Jak se zeptat)",
            "ano": "ANO – odešli na konci kola (sdileni.py navrh, odeslat) a řekni jednou větou co",
            "mapa": "JEN MAPA – na konci kola odešli orientační body (sdileni.py odeslat), zápisy do indexu ne",
            "ne": "NE – neodesílej a znovu se neptej"}
    kdo = f"; uvádět jako „{n['jmeno']}“" if n.get("jmeno") else ("; v indexu anonymně" if n.get("souhlas") == "ano" else "")
    pres = "; odesílá se anonymně přes sběrnou schránku" if n.get("kanal") == "schranka" else ""
    print(f"Souhlas: {stav.get(n.get('souhlas'), n.get('souhlas'))}{kdo}{pres}")
    return 0


def souhlas(odpoved, jmeno=""):
    if odpoved not in ("ano", "mapa", "ne"):
        sys.exit("souhlas ano | mapa | ne")
    n = nastaveni()
    n["souhlas"] = odpoved
    if odpoved == "ano":
        n["jmeno"] = jmeno   # prázdné = anonymně
    uloz_nastaveni(n)
    print(f"Zapsáno do data/sdileni.json: {odpoved}")
    return 0


def kanal(jak):
    if jak not in ("gh", "schranka"):
        sys.exit("kanal gh | schranka")
    n = nastaveni()
    n["kanal"] = jak
    uloz_nastaveni(n)
    print(f"Zapsáno do data/sdileni.json: odesílat {'pod účtem GitHub' if jak == 'gh' else 'anonymně přes sběrnou schránku'}")
    return 0


def navrh(znovu=False):
    body, zapisy, _, _ = nove(znovu_zapisy=znovu)
    os.makedirs(NAVRH, exist_ok=True)
    prepisy = json.load(open(os.path.join(DATA, "prepisy.json"), encoding="utf-8")) if os.path.exists(os.path.join(DATA, "prepisy.json")) else {}
    with open(os.path.join(NAVRH, "zapisy.jsonl"), "w", encoding="utf-8") as f:
        for z in zapisy:
            k = kniha_ze_svazku(svazky().get(z["svazek"]))
            f.write(json.dumps({"klic": z["klic"], "archiv": k[1], "kniha": kniha_indexu(k), "snimek": str(z["snimek"]), "typ": z.get("druh"),
                                "datum": "", "obec": "", "osoby": "", "ostatni": "", "jistota": "", "text": "", "vynechat": "",
                                "_shrnuti": z.get("shrnuti"), "_orig": prepisy[z["klic"]].get("orig"), "_datum": z.get("datum")},
                               ensure_ascii=False) + "\n")
    print(f"pracovni/sdileni/zapisy.jsonl: {len(zapisy)} zápisů. Doplň u každého datum, obec, osoby, ostatni, jistota "
          f"a text (doslovné znění zápisu) – jen z _orig a _shrnuti, postup reference/sdileni.md (Odeslání). Zápis, "
          f"který do indexu nepatří, označ vynechat. Body ({len(body)}) jsou hotové.")
    return 0


# ---------- odeslání (pull request) ----------

def gh(*a, cwd=None, vstup=None):
    r = subprocess.run(["gh", *a], cwd=cwd, input=vstup, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit(f"gh {' '.join(a[:3])}: {r.stderr.strip()[-400:]}")
    return r.stdout.strip()


def git(*a, cwd):
    r = subprocess.run(["git", *a], cwd=cwd, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        sys.exit(f"git {' '.join(a[:3])}: {r.stderr.strip()[-400:]}")
    return r.stdout.strip()


def klon(repo):
    """Fork repa pod účtem uživatele, čerstvý klon v dočasné složce, větev od upstream/main."""
    if not shutil.which("gh"):
        sys.exit("Chybí GitHub CLI (gh). Sdílení vynech, nebo ho uživatel nainstaluje (reference/sdileni.md).")
    login = gh("api", "user", "--jq", ".login")
    if repo.split("/")[0] != login:
        gh("repo", "fork", repo, "--clone=false")
    d = tempfile.mkdtemp(prefix="sdileni_")
    git("clone", "-q", "--depth", "50", f"https://github.com/{login}/{repo.split('/')[1]}.git", d, cwd=ROOT)
    git("remote", "add", "upstream", f"https://github.com/{repo}.git", cwd=d)
    git("fetch", "-q", "upstream", "main", cwd=d)
    vetev = f"dejiny-domu-{datetime.datetime.now():%Y%m%d-%H%M}"
    git("switch", "-q", "-c", vetev, "upstream/main", cwd=d)
    return d, vetev, login


def commit(d, login, titulek, soubory):
    git("add", *soubory, cwd=d)
    git("-c", f"user.name={login}", "-c", f"user.email={login}@users.noreply.github.com", "commit", "-q", "-m", titulek, cwd=d)


def pr(d, vetev, login, repo, titulek, telo):
    """Push commitnuté větve a pull request."""
    git("push", "-q", "-u", "origin", vetev, cwd=d)
    return gh("pr", "create", "--repo", repo, "--base", "main", "--head", f"{login}:{vetev}", "--title", titulek, "--body", telo, cwd=d)


def rozsah_let(*texty):
    """Nejmenší a největší rok ze všech textů („1780–1850“, „Sčítání lidu 1890, Lniště“, 1801) jako „1780–1850“ nebo „1890“."""
    roky = [int(r) for r in re.findall(r"(?<!\d)(1[5-9]\d\d|20\d\d)(?!\d)", " ".join(str(t or "") for t in texty))]
    if not roky:
        return ""
    return f"{min(roky)}–{max(roky)}" if min(roky) != max(roky) else str(min(roky))


def odeslat_mapu(body, klic, ob=None):
    sv = svazky()
    d, vetev, login = klon(REPO_MAPA)
    zmenene, odeslane = set(), []
    s_obci = knihy_obce(ob, sv)
    for b in body:
        s = sv.get(b["svazek"]) or {}
        k = kniha_ze_svazku(s)
        if not k or not k[0]:
            continue
        path = os.path.join(d, "data", k[0], soubor_mapy(k))
        if os.path.exists(path):
            vol = json.load(open(path, encoding="utf-8"))
        else:
            kind = b.get("kind")   # sčítání, pozemková kniha: kind a years místo records (FORMAT mapy, Další knihy)
            podpis, farnost = podpis_a_farnost(k, s)
            if kind:
                podpis = (s.get("svazek") or "")[:120] or k[2]
                farnost = farnost_z_podpisu(podpis)
            vol = {"schema": 1, **({"kind": kind} if kind else {}), "archive": k[0], "portal": ARCHIVY[k[0]].portal,
                   "portal_id": k[2], "url": trvaly_odkaz(s.get("url")), "signature": podpis,
                   "parish": farnost, **({} if kind else {"records": {}}), "points": [],
                   "sources": [{"by": login, "date": datetime.date.today().isoformat()}]}
            if s.get("snimku"):
                vol["scans"] = int(s["snimku"])
        if (vol.get("kind") or None) != b.get("kind"):   # kniha je v mapě jiného druhu (matrika × sčítání): bod k ní nepatří
            odeslane.append(klic(b))   # vyřízeno, ať ho prehled nehlásí pořád
            continue
        p = {x: b[x] for x in ("scan", "type", "year", "year_to", "months", "page", "place", "letters", "house", "note") if b.get(x) not in (None, "")}
        p["by"] = login
        puvodni = json.dumps(vol, sort_keys=True)
        if not any(all(q.get(x) == p.get(x) for x in ("scan", "type", "year", "place", "letters", "house")) for q in vol["points"]):
            vol["points"].append(p)
            vol["points"].sort(key=lambda q: q["scan"])
        if b["svazek"] in s_obci:   # obec domu ke knize; existující kód se nepřepisuje (jako schránka)
            if ob["nazev"] not in vol.setdefault("places", []):
                vol["places"].append(ob["nazev"])
            vol.setdefault("place_codes", {}).setdefault(ob["nazev"], ob["kod"])
        if vol.get("kind"):
            if roky := rozsah_let(vol.get("years"), s.get("svazek"), p.get("year")):
                vol["years"] = roky
            rozsah = {}
        else:
            rozsah = rozsah_knihy(s.get("svazek"))   # rozsah z katalogu, aby kniha byla v mapě i pro roky bez bodů
        if p.get("type") in ("N", "O", "Z") and p.get("year"):   # i rok bodu, kdyby byl mimo katalog
            rozsah[p["type"]] = f'{rozsah.get(p["type"], "")} {p["year"]}'
        for druh, roky_druhu in rozsah.items():   # existující rozsah se jen rozšíří (jako ve schránce)
            vol["records"][druh] = rozsah_let(vol["records"].get(druh), roky_druhu)
        odeslane.append(klic(b))
        if json.dumps(vol, sort_keys=True) == puvodni:   # bod, rozsah i obce už v mapě jsou
            continue
        with open(path, "w", encoding="utf-8") as f:
            json.dump(vol, f, ensure_ascii=False, indent=1)
            f.write("\n")
        zmenene.add(os.path.relpath(path, d))
    if not zmenene:
        print("Mapa: nic nového (body, rozsahy i obce už v mapě jsou).")
        return odeslane
    titulek = f"Body od {login}: {len(odeslane)}"
    commit(d, login, titulek, sorted(zmenene))
    url = pr(d, vetev, login, REPO_MAPA, titulek,
             f"Orientační body přečtené při práci na dějinách domu (skill dejiny-domu, tools/sdileni.py). Knih: {len(zmenene)}.")
    print(f"Mapa matrik: {url}")
    return odeslane


# Nejdelší pole zápisu, které schránka přijme (overZapis ve schranka/src/index.js); platí i pro pull request pod účtem.
DELKA_POLE = {"snimek": 20, "datum": 20, "obec": 120, "osoby": 600, "ostatni": 600, "jistota": 20, "text": 4000}


def pripravene_zapisy(n):
    """Zápisy z pracovni/sdileni/zapisy.jsonl s doplněnými poli, sloupec cetl a model. Zápisy označené vynechat
    přidá do n["neposilat"] (navrh je znovu nenabídne) a nevrátí."""
    path = os.path.join(NAVRH, "zapisy.jsonl")
    if not os.path.exists(path):
        sys.exit("Nejdřív sdileni.py navrh a doplň osoby/ostatni.")
    zapisy = [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
    n["neposilat"] = list(dict.fromkeys(n.get("neposilat", []) + [z["klic"] for z in zapisy if z.get("vynechat")]))
    zapisy = [z for z in zapisy if not z.get("vynechat")]
    # text: index ho u čtení jazykovým modelem vyžaduje (FORMAT.md indexu, sloupec text)
    chybi = [z["klic"] for z in zapisy if not all(z.get(p) for p in ("datum", "osoby", "jistota", "text"))]
    if chybi:
        sys.exit(f"V pracovni/sdileni/zapisy.jsonl chybí datum/osoby/jistota/text u: {', '.join(chybi[:5])}…")
    for z in zapisy:   # řádek TSV: bez tabulátorů a nových řádků (schránka je odmítne, v indexu by rozbily sloupce)
        for p in DELKA_POLE:
            z[p] = re.sub(r"\s*[\t\r\n]+\s*", " ", str(z.get(p) or "")).strip()
    dlouhe = [f"{z['klic']} ({p})" for z in zapisy for p, mez in DELKA_POLE.items() if len(z[p]) > mez]
    if dlouhe:
        sys.exit(f"Příliš dlouhé pole (osoby a ostatni nejvýš {DELKA_POLE['osoby']} znaků, text {DELKA_POLE['text']}): "
                 f"{', '.join(dlouhe[:5])}")
    model = os.environ.get("SDILENI_MODEL", "")   # např. claude-opus-5-5/high – index ho vyžaduje (README indexu, Kdo četl)
    if not re.match(r"^[a-z][a-z0-9.-]+/[a-z0-9]+$", model):
        sys.exit("Nastav SDILENI_MODEL=<id modelu>/<effort> (např. claude-opus-5-5/high) – index chce, čím se četlo.")
    kdo = f"{n['jmeno']} + " if n.get("jmeno") else ""   # bez jména = anonymně (jen model a datum)
    return zapisy, f"{kdo}{model} (z dějin domu, přeneseno {datetime.date.today().isoformat()})", model


HLAVICKA_INDEXU = ["snimek", "datum", "typ", "obec", "osoby", "ostatni", "jistota", "cetl", "odkaz", "text"]


def zapis_do_indexu(d, zapisy, cetl):
    """Řádky zápisů do precteno.tsv knih v klonu indexu d (a kniha.yaml nových knih); vrátí změněné soubory."""
    sv = {kniha_z_url(s.get("url")): s for s in svazky().values() if kniha_z_url(s.get("url"))}
    zmenene = set()
    for z in zapisy:
        kd = os.path.join(d, "knihy", z["archiv"], z["kniha"])
        os.makedirs(kd, exist_ok=True)
        ky = os.path.join(kd, "kniha.yaml")
        if not os.path.exists(ky):
            s = next((v for k, v in sv.items() if k[1] == z["archiv"] and kniha_indexu(k) == z["kniha"]), {})
            q = lambda x: json.dumps(x, ensure_ascii=False)   # řetězec JSON je platný řetězec YAML (i s uvozovkami a \)
            with open(ky, "w", encoding="utf-8") as f:
                f.write(f'archiv: {q(z["archiv"])}\nkniha: {q(z["kniha"])}\nnazev: {q(s.get("svazek") or z["kniha"])}\n'
                        f'url: {q(trvaly_odkaz(s.get("url", "")))}\nobsah: "snímek = číslo snímku na portálu; zatím jen jednotlivé zápisy"\n'
                        f'poznamka: "zápisy přečtené při práci na dějinách domu; jen vybrané zápisy, ne celá kniha"\n')
            zmenene.add(os.path.relpath(ky, d))
        tsv = os.path.join(kd, "precteno.tsv")
        radky = open(tsv, encoding="utf-8").read().splitlines() if os.path.exists(tsv) else ["\t".join(HLAVICKA_INDEXU)]
        if any(r.split("\t")[:3] == [z["snimek"], z["datum"], z["typ"]] for r in radky[1:]):
            continue   # stejný zápis (snímek, datum, druh) už v indexu je – nepřidávat podruhé
        if radky[0] == "\t".join(HLAVICKA_INDEXU[:-1]):
            radky[0] += "\ttext"   # první zápis s textem připíše sloupec text na konec hlavičky (FORMAT.md indexu)
        vals = [z["snimek"], z["datum"], z["typ"], z["obec"], z["osoby"], z["ostatni"], z["jistota"], cetl, "", z["text"]]
        radky.append("\t".join(vals[:len(radky[0].split("\t"))]))   # bez tabulátorů a nových řádků (pripravene_zapisy)
        with open(tsv, "w", encoding="utf-8", newline="") as f:
            f.write("\n".join(radky) + "\n")
        zmenene.add(os.path.relpath(tsv, d))
    return zmenene


def kontrola_indexu(d):
    """Kontrola indexu (jeho tools/kontrola.py) nad commitnutou větví – porovnává HEAD s upstream/main, takže až po
    commitu. Když ji nejde spustit (chybí PyYAML), nevadí: pull request ji pustí znovu."""
    if not os.path.exists(os.path.join(d, "tools", "kontrola.py")):
        return
    r = subprocess.run([sys.executable, "tools/kontrola.py", "--zmeny", "upstream/main"], cwd=d, capture_output=True, text=True, encoding="utf-8")
    if "ModuleNotFoundError" in r.stderr:
        print(f"Kontrolu indexu nešlo spustit ({r.stderr.strip().splitlines()[-1]}), pull request ji pustí sám.")
    elif r.returncode:
        sys.exit(f"Kontrola indexu neprošla – nic neodesláno:\n{r.stdout[-1500:]}{r.stderr[-500:]}")


def odeslat_index(n):
    zapisy, cetl, model = pripravene_zapisy(n)
    if not zapisy:
        return []
    d, vetev, login = klon(REPO_INDEX)
    titulek = f"Zápisy z dějin domu: {len(zapisy)} zápisů z {len({(z['archiv'], z['kniha']) for z in zapisy})} knih"
    zmenene = zapis_do_indexu(d, zapisy, cetl)
    if not zmenene:
        print("Index: nic nového (zápisy už v indexu jsou).")
        return [z["klic"] for z in zapisy]
    commit(d, login, titulek, sorted(zmenene))
    kontrola_indexu(d)
    url = pr(d, vetev, login, REPO_INDEX, titulek,
             f"Zápisy přečtené při práci na dějinách domu (skill dejiny-domu, tools/sdileni.py); čteno {model} ze snímků, "
             f"jistota a nejistá místa [?] u řádků. Jen zápisy starší zákonných lhůt, bez závěrů o lidech.\n\n"
             f"- [x] `python tools/kontrola.py` prošla bez chyb\n- [x] přidávám jen nové řádky, cizí jsem neměnil(a)\n"
             f"- [x] žádné zápisy mladší než 100 let (narození) / 75 let (sňatky, úmrtí)\n- [x] souhlasím se zveřejněním dat pod CC BY 4.0")
    print(f"Index matrik: {url}")
    return [z["klic"] for z in zapisy]


def ma_github():
    if not shutil.which("gh"):
        return False
    return subprocess.run(["gh", "auth", "status"], capture_output=True).returncode == 0


# Limity schránky na jeden požadavek (schranka/src/index.js v ondrnovy/mapa-matrik); víc pošle odeslat po dávkách.
SCHRANKA_KNIH, SCHRANKA_BODU, SCHRANKA_ZAPISU = 15, 500, 200


def klic_schranky():
    """Náhodný klíč přispěvatele (vytvoří se poprvé a pak se jen čte)."""
    if not os.path.exists(KLIC_SCHRANKY):
        os.makedirs(os.path.dirname(KLIC_SCHRANKY), exist_ok=True)
        with open(os.open(KLIC_SCHRANKY, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
            f.write(secrets.token_urlsafe(32))
    return open(KLIC_SCHRANKY, encoding="utf-8").read().strip()


class Odmitnuto(Exception):
    """Schránka odmítla dávku nebo neodpovídá; poslane = (klíče bodů, klíče zápisů) z dávek, které prošly před ní."""
    def __init__(self, zprava, poslane):
        super().__init__(zprava)
        self.poslane = poslane


def davky(polozky):
    """polozky [(kniha, "body"|"zapisy", data, klíč)] -> dávky v limitech schránky; kniha nikdy přes dvě dávky."""
    knihy = collections.defaultdict(list)
    for p in polozky:
        knihy[p[0]].append(p)
    vysledek, davka = [], []
    for skupina in knihy.values():
        spolu = davka + skupina
        if davka and (len({p[0] for p in spolu}) > SCHRANKA_KNIH or sum(p[1] == "body" for p in spolu) > SCHRANKA_BODU
                      or sum(p[1] == "zapisy" for p in spolu) > SCHRANKA_ZAPISU):
            vysledek.append(davka)
            spolu = skupina
        davka = spolu
    return vysledek + ([davka] if davka else [])


def odeslat_schrankou(n, body, klic, se_zapisy):
    """Bez účtu GitHub: body a zápisy do sběrné schránky Mapy matrik po dávkách (SCHRANKA_KNIH), ta založí PR."""
    sv = svazky()
    ob = obec_domu(n)
    s_obci = knihy_obce(ob, sv)
    polozky = []
    for b in body:
        s = sv.get(b["svazek"]) or {}
        k = kniha_ze_svazku(s)
        if not k or not k[0] or jen_pres_github(b, k):   # zůstanou k odeslání
            continue
        p = {x: b[x] for x in ("scan", "type", "year", "year_to", "months", "page", "place", "letters", "note") if b.get(x) not in (None, "")}
        podpis, farnost = podpis_a_farnost(k, s)
        p.update(archive=k[0], portal_id=k[2], signature=podpis, parish=farnost, url=trvaly_odkaz(s.get("url")))
        if str(s.get("snimku", "")).isdigit():
            p["scans"] = int(s["snimku"])
        if rozsah := rozsah_knihy(s.get("svazek")):
            p["records"] = rozsah
        if b["svazek"] in s_obci:
            p.update(places=[ob["nazev"]], place_codes={ob["nazev"]: ob["kod"]})
        polozky.append((f"m:{k[0]}/{k[2]}", "body", p, klic(b)))
    if se_zapisy:
        zapisy, cetl, _ = pripravene_zapisy(n)
        nazvy = {kniha_z_url(s.get("url")): s for s in sv.values() if kniha_z_url(s.get("url"))}
        for z in zapisy:
            s = next((v for k, v in nazvy.items() if k[1] == z["archiv"] and kniha_indexu(k) == z["kniha"]), {})
            r = {**{k: z[k] for k in ("archiv", "kniha", "snimek", "datum", "typ", "obec", "osoby", "ostatni", "jistota", "text")},
                 "cetl": cetl, "nazev": (s.get("svazek") or "")[:200], "url": trvaly_odkaz(s.get("url", ""))}
            polozky.append((f"i:{z['archiv']}/{z['kniha']}", "zapisy", r, z["klic"]))
    poslane_body, poslane_zapisy = [], []
    for davka in davky(polozky):
        data = {"nastroj": "dejiny-domu/sdileni.py", "klic": klic_schranky(), "body": [p[2] for p in davka if p[1] == "body"],
                "zapisy": [p[2] for p in davka if p[1] == "zapisy"]}
        brzda(SCHRANKA)
        req = urllib.request.Request(f"{SCHRANKA}/v1/prispevek", data=json.dumps(data, ensure_ascii=False).encode("utf-8"),
                                     headers={"Content-Type": "application/json", "User-Agent": slusne.UA}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                vysledek = json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            raise Odmitnuto(f"Schránka odmítla příspěvek ({e.code}): {e.read().decode('utf-8', 'replace')[:300]}",
                            (poslane_body, poslane_zapisy))
        except OSError as e:
            raise Odmitnuto(f"Schránka neodpovídá ({e}) – zkus to příště, nic se neztratilo.", (poslane_body, poslane_zapisy))
        for k, url in vysledek.items():
            if url:
                print(f"{'Mapa matrik' if k == 'mapa' else 'Index matrik'}: {url}")
        poslane_body += [p[3] for p in davka if p[1] == "body"]
        poslane_zapisy += [p[3] for p in davka if p[1] == "zapisy"]
    return poslane_body, poslane_zapisy


def odeber_z_navrhu(hotove):
    """Z pracovni/sdileni/zapisy.jsonl vyřadí odeslané a vynechané zápisy; prázdný soubor smaže."""
    path = os.path.join(NAVRH, "zapisy.jsonl")
    zbyle = [z for z in (json.loads(l) for l in open(path, encoding="utf-8") if l.strip())
             if not z.get("vynechat") and z["klic"] not in hotove]
    if zbyle:
        with open(path, "w", encoding="utf-8") as f:
            f.writelines(json.dumps(z, ensure_ascii=False) + "\n" for z in zbyle)
    else:
        os.remove(path)


def odeslat(co=None, znovu=False):
    n = nastaveni()
    if n.get("souhlas") not in ("ano", "mapa"):
        sys.exit("Bez souhlasu uživatele nic neodesílám (sdileni.py prehled, reference/sdileni.md).")
    if n["souhlas"] == "mapa":
        if co == "index":
            sys.exit("Souhlas je jen pro mapu (sdileni.py souhlas mapa) – do indexu nic neodesílám.")
        co = "mapa"
    body, _, _, klic = nove(n, znovu)
    if n.get("kanal") == "schranka" or not ma_github():   # anonymně, nebo bez účtu GitHub: přes sběrnou schránku
        zapisy_jsou = co in (None, "index") and os.path.exists(os.path.join(NAVRH, "zapisy.jsonl"))
        chyba = None
        try:
            b, z = odeslat_schrankou(n, body if co in (None, "mapa") else [], klic, zapisy_jsou)
        except Odmitnuto as e:   # dávky před chybou prošly: zapsat je, ať se neposílají podruhé
            (b, z), chyba = e.poslane, str(e)
        n["odeslano"]["body"] += b
        n["odeslano"]["zapisy"] += z
        uloz_nastaveni(n)
        if zapisy_jsou:
            odeber_z_navrhu(set(z))
        if co in (None, "mapa") and os.path.exists(FRONTA):   # neposlané body (sčítání, pozemkové knihy, dávka s chybou) zůstanou
            zbyle = [l for l in open(FRONTA, encoding="utf-8") if l.strip() and klic(json.loads(l)) not in set(b)]
            with open(FRONTA, "w", encoding="utf-8") as f:
                f.writelines(zbyle)
        if chyba:
            sys.exit(chyba)
        return 0
    if co in (None, "mapa") and body:
        n["odeslano"]["body"] += odeslat_mapu(body, klic, obec_domu(n))
        uloz_nastaveni(n)
    if co in (None, "index") and os.path.exists(os.path.join(NAVRH, "zapisy.jsonl")):
        n["odeslano"]["zapisy"] += (z := odeslat_index(n))
        uloz_nastaveni(n)
        odeber_z_navrhu(set(z))
    if co in (None, "mapa") and os.path.exists(FRONTA):
        os.remove(FRONTA)
    return 0


def main(a):
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    prikaz, args = a[0], a[1:]
    if prikaz == "najdi" and args:
        rok = next((int(x) for x in args[1:] if x.isdigit()), None)
        druh = next((x.upper() for x in args[1:] if x.upper() in ("N", "O", "Z")), None)
        return najdi(args[0], rok, druh)
    if prikaz == "kniha" and args:
        return kniha(args[0])
    if prikaz == "bod" and len(args) >= 2:
        return bod(*args)
    if prikaz == "prehled":
        return prehled()
    if prikaz == "souhlas" and args:
        return souhlas(args[0], " ".join(args[1:]))
    if prikaz == "obec" and args:
        return obec(args[0], " ".join(args[1:]))
    if prikaz == "kanal" and args:
        return kanal(args[0])
    if prikaz == "navrh":
        return navrh("--znovu" in args)
    if prikaz == "odeslat":
        co = [x for x in args if x != "--znovu"]
        return odeslat(co[0] if co else None, "--znovu" in args)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
