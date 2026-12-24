"""Vězni, nuceně nasazení a vysídlení za nacismu podle jména (Arolsen Archives, online archiv).

Přes 30 milionů záznamů o osobách: kartotéky táborů (Dachau, Mauthausen, Buchenwald, Flossenbürg, Terezín…), seznamy
transportů, Gestapo, nucené práce, poválečné DP. Hodí se k obyvatelům domu z let 1930–1945 a ke jménům z pomníku padlých.

Před prvním použitím potvrdí podmínky vstupu do archivu UŽIVATEL sám (citlivé údaje):
  python3 -I tools/arolsen.py souhlas     v běžném terminálu v kořeni projektu (`!` v Claude Code nemá vstup, nejde); Claude ho nespouští
Použití (z kořene projektu):
  arolsen.py hledat "Příjmení Jméno [rok narození]" [filtry] [--max 40] [--od 0] [--podrobne]
      id | příjmení | jméno | rodné | narozen | místo narození | č. vězně | národnost | část archivu | odkaz
      Všechna slova musí být v záznamu, najde i podobné tvary (Novák, Nowak). Server dává po 1000 záznamech, další --od 1000.
      --podrobne přidá rodiče, povolání, místo věznění, úmrtí a poslední bydliště, pokud je záznam má.
      Filtry: --misto-narozeni Prag (obsahuje)   --rodne Nováková (obsahuje)   --cislo 103258 (číslo vězně)
      Místo narození je v záznamech jak ho úřad zapsal, často německy nebo zkomoleně (Prag, Slavice místo Slavče), a u mnoha chybí.
  arolsen.py karta <id> pracovni/<soubor>.jpg
      stáhne obrázky dokumentu ke čtení (další strany _2, _3…); bývá to celá složka i přes deset stran.
Shoda jména není ztotožnění: ověř datum a místo narození na kartě a v rodině. Prázdný výsledek neznamená, že člověk
vězněn nebo nasazen nebyl (část kartoték chybí nebo není přepsaná).
Do výstupu jen přepis, citace a odkaz, obrázek ne (kopie archiv nedovoluje předávat dál). Citace: „<název dokumentu>,
<číslo části>/<id dokumentu>/ITS Digital Archive, Arolsen Archives“. Zveřejnění na webu chce archiv oznámit.
HTTP 503 tu bývá výpadek celého portálu: nástroj skončí a web zablokuje, nezkoušej to dokola ani v prohlížeči.

Převzato a upraveno z rodokmen-plus (licence MIT, © srameko):
  https://github.com/srameko/rodokmen-skill/blob/c3b62ec84c108db000a1a9bfa1eaa32c755d5d99/skills/rodokmen/tools/arolsen.py
"""
import argparse, http.cookiejar, json, os, re, sys, urllib.parse, urllib.request, uuid
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I nepřidá složku skriptu sama
import slusne; slusne.instaluj()   # noqa: E402 – společný limit rychlosti k webům archivů (slusne.py)
import souhlas  # noqa: E402 – souhlas uživatele s podmínkami vstupu do archivu

SERVER = "collections-server.arolsen-archives.org"
API = f"https://{SERVER}/ITS-WS.asmx/"
WEB = "https://collections.arolsen-archives.org/"
PO_KOLIKA = 1000   # tolik záznamů vrací server na jeden dotaz
SOUHLAS_KLIC, SOUHLAS_PORTAL, SOUHLAS_PRIKAZ = "arolsen", "Arolsen Archives (online archiv)", "tools/arolsen.py souhlas"
SOUHLAS_URL = "https://arolsen-archives.org/en/materials/terms-of-use/ (ochrana údajů: https://aroa.to/data-processing-rules)"
SOUHLAS_ZNENI = ("Welcome to the Online Archive of the Arolsen Archives! Our Data Protection Rules and Terms of Use were established by the "
                 "International Commission as the governing body of the Arolsen Archives and do not correspond to German or other national "
                 "archival law. Please note that this portal on persons persecuted by the National Socialists includes sensitive personal data "
                 "on identified or identifiable persons. As a user of this portal, you are obliged to observe applicable data protection law "
                 "and to respect the legitimate concerns of third parties or victims. The Arolsen Archives cannot be held responsible for "
                 "third-party publications that appear as a result of the use made of the collections. Some of the documents held by the "
                 "Arolsen Archives are copies. Other archives hold the originals and the rights of use. Before publishing documents from our "
                 "archives, please always take note of our Terms of Use and, if necessary, obtain the rights from third parties.\n\n"
                 "Declaration of consent: I hereby declare my consent to using sensitive personal data in accordance with applicable national "
                 "laws and provisions. I am aware that any violation of these laws and/or provisions may result in criminal charges.")
SLOUPCE = ("LastName", "FirstName", "MaidenName", "Dob", "PlaceBirth", "PrisonerNumber", "Nationality", "Signature")
PODROBNE = {"Father": "otec", "Mother": "matka", "Religion": "vyznání", "Occupaton": "povolání",   # Occupaton: překlep je v API
            "Place_of_incarceration": "místo věznění", "Date_of_decease": "úmrtí", "Last_residence": "poslední bydliště",
            "Last_residence_town": "obec", "Last_residence_part_of_town": "část obce", "Last_residence_street": "ulice",
            "Last_residence_house_number": "číslo domu", "Last_residence_district": "okres"}
FILTRY = {"misto_narozeni": ("PlaceBirth", "contains"), "rodne": ("MaidenName", "contains"), "cislo": ("PrisonerNumber", "eq")}
_op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))   # server drží dotaz v relaci
_op.addheaders = [("User-Agent", slusne.UA)]


def post(metoda, **data):
    """Dotaz, kterým web sám čte (vyhledání, seznam, odkazy na obrázky); nic na serveru nemění."""
    req = urllib.request.Request(API + metoda, data=json.dumps(data).encode(),
                                 headers={"Content-Type": "application/json; charset=utf-8", "Origin": WEB.rstrip("/"), "Referer": WEB})
    try:
        with _op.open(req, timeout=60) as r:
            return json.load(r)["d"]
    except (OSError, ValueError, KeyError) as e:   # i HTML chybová stránka nebo JSON bez „d“
        sys.exit(f"Arolsen neodpověděl správně ({type(e).__name__}: {str(e)[:100]}). Zkus to později, nebo hledej na {WEB}")


def datum(s):
    """Portál píše měsíc/den/rok: 03/05/1923 → 5. 3. 1923."""
    m = re.fullmatch(r"(\d\d)/(\d\d)/(\d{4})", s or "")
    return f"{int(m[2])}. {int(m[1])}. {m[3]}" if m else (s or "")


def odkaz(objid):
    return f"{WEB}en/document/{objid}"


def radek(zaznam):
    pole = [datum(zaznam.get(k)) or "-" for k in SLOUPCE]
    return " | ".join([str(zaznam["ObjId"]), *pole, odkaz(zaznam["ObjId"])])


def podrobnosti(zaznam):
    return "; ".join(f"{popis}: {datum(zaznam[k])}" for k, popis in PODROBNE.items() if zaznam.get(k))


def cmd_hledat(dotaz, filtry, nejvic, od, podrobne):
    spolecne = {"uniqueId": uuid.uuid4().hex[:20], "lang": "en"}
    post("BuildQueryGlobalForAngular", **spolecne, archiveIds=[], strSearch=dotaz, synSearch=True)
    if filtry:
        podminky = [{"Field": FILTRY[k][0], "Operator": FILTRY[k][1], "Value": v} for k, v in filtry.items()]
        post("BuildGridFilter", **spolecne, type="person", filter={"Operator": "and", "Field": "", "Filters": podminky, "Value": ""})
    celkem = post("GetCount", **spolecne, searchType="person", useFilter=bool(filtry))
    zaznamy = post("GetPersonList", **spolecne, rowNum=od, orderBy="LastName", orderType="asc")
    for z in zaznamy[:nejvic]:
        print(radek(z))
        if podrobne and (navic := podrobnosti(z)):
            print("    " + navic)
    if not zaznamy:
        print("Nic nenalezeno. Zkus jiný pravopis (Nowak), jen příjmení, hledání bez roku a filtrů, místo narození německy (Prag)."
              if not od else "Za tímto posunem už nic není.", file=sys.stderr)
    elif len(zaznamy) > nejvic or len(zaznamy) == PO_KOLIKA:
        print(f"… celkem {celkem}, zobrazeno {min(nejvic, len(zaznamy))} od {od}. Zužuj jménem, rokem nebo filtrem, "
              f"víc ukáže --max, další tisícovku --od {od + PO_KOLIKA}.", file=sys.stderr)


def adresa_obrazku(polozka):
    """Adresa obrázku z odpovědi (server ji píše se zpětnými lomítky); jiný server než Arolsen nepustí."""
    url = (polozka.get("image") or "").replace("\\", "/")
    url = re.sub(r"^(https?:)/+", r"\1//", url)
    if urllib.parse.urlsplit(url).hostname != SERVER:
        sys.exit(f"Neočekávaná adresa obrázku: {url[:80]}")
    return url


def stahni(url):
    try:
        with _op.open(urllib.request.Request(url, headers={"Referer": WEB}), timeout=30) as r:
            if (r.headers.get("Content-Type") or "").startswith("image/"):
                return r.read()
            duvod = f"místo obrázku přišlo {r.headers.get('Content-Type')}"
    except OSError as e:
        duvod = f"{type(e).__name__}: {str(e)[:100]}"
    sys.exit(f"Obrázek nejde stáhnout ({duvod}). Karta není celá, zkus to později nebo otevři odkaz v prohlížeči.")


def cmd_karta(objid, cil):
    obrazky = post("GetFileByObj", objId=objid, lang="en")
    if not obrazky:
        sys.exit("K záznamu není obrázek (jen údaj v kartotéce).")
    zaklad, pripona = os.path.splitext(cil)
    os.makedirs(os.path.dirname(os.path.abspath(cil)), exist_ok=True)
    for i, o in enumerate(obrazky, 1):
        soubor = cil if i == 1 else f"{zaklad}_{i}{pripona}"
        data = stahni(adresa_obrazku(o))
        with open(soubor, "wb") as f:
            f.write(data)
        print(f"{soubor} | {i}/{len(obrazky)} | {o.get('title', '')} | {odkaz(objid)}", flush=True)


def kladne(text):
    if not re.fullmatch(r"[1-9]\d*", text):
        raise argparse.ArgumentTypeError("chce kladné číslo")
    return int(text)


def main(a):
    ap = argparse.ArgumentParser(prog="arolsen.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    prikazy = ap.add_subparsers(dest="prikaz", required=True)
    prikazy.add_parser("souhlas")
    h = prikazy.add_parser("hledat")
    h.add_argument("dotaz")
    for f in FILTRY:
        h.add_argument("--" + f.replace("_", "-"))
    h.add_argument("--max", type=kladne, default=40)
    h.add_argument("--od", type=int, default=0)
    h.add_argument("--podrobne", action="store_true")
    k = prikazy.add_parser("karta")
    k.add_argument("id", type=kladne)
    k.add_argument("cil")
    v = ap.parse_args(a)
    if v.prikaz == "souhlas":
        souhlas.potvrd(SOUHLAS_KLIC, SOUHLAS_PORTAL, SOUHLAS_ZNENI, SOUHLAS_URL, SOUHLAS_PRIKAZ)
        return
    souhlas.vyzaduj(SOUHLAS_KLIC, SOUHLAS_PORTAL, SOUHLAS_ZNENI, SOUHLAS_PRIKAZ)
    if v.prikaz == "hledat":
        cmd_hledat(v.dotaz, {f: getattr(v, f) for f in FILTRY if getattr(v, f)}, v.max, v.od, v.podrobne)
    else:
        cmd_karta(v.id, v.cil)


if __name__ == "__main__":
    main(sys.argv[1:])
