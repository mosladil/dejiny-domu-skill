"""Přepínač webů v hlavičce: jeden seznam, jedna podoba. Tentýž soubor mají skilly rodokmen i dejiny-domu (a `styles/prepinac.css`).

Seznam je buď ve společném webu rodiny (`web.json → rodina`, čte se z jeho data/rodina.json i s fotkami), nebo přímo ve `web.json`."""
import hashlib, html, json, os, re, shutil

DRUHY = {"rodina": "Rodina", "rodokmen": "Rodokmen", "dum": "Dějiny"}   # malý nápis nad názvem webu v hlavičce
IKONY = {"rodina": "lide", "rodokmen": "lide", "dum": "dum"}   # když web nemá fotku
CARY = {"dum": '<path d="M3 11.500 12 4l9 7.500M5.500 9.700V20h13V9.700M10 20v-5.500h4V20M16 7V4.200"/>',
        "lide": '<circle cx="9" cy="8" r="3.200"/><path d="M3 19.500v-1a6 6 0 0 1 12 0v1M16 5a3.200 3.200 0 0 1 0 6M17.500 13.200a6 6 0 0 1 3.500 5.300v1"/>'}


def domena(adresa):
    """„https://Dum.example.cz/“ → „dum.example.cz“; špatná adresa → None."""
    m = re.fullmatch(r"(?:https?://)?([^/\s\"'<>?#@:]+\.[^/\s\"'<>?#@:]+)(:\d+)?(/[^\s\"'<>]*)?", str(adresa or "").strip(), re.I)
    return m[1].lower() if m else None


def _web(w, vychozi, kde):
    w = w if isinstance(w, dict) else {}
    nazev, adresa = str(w.get("nazev") or "").strip(), str(w.get("adresa") or "").strip()
    if not nazev:
        raise SystemExit(f"CHYBA: {kde}: každý web potřebuje nazev.")
    if adresa and not (re.match(r"https?://", adresa, re.I) and domena(adresa)):
        raise SystemExit(f"CHYBA: {kde}: adresa „{adresa}“ nejde použít – celá adresa webu, např. „https://dvorakovi.example.cz“.")
    return {"druh": w.get("druh") if w.get("druh") in DRUHY else vychozi, "nazev": nazev, "popis": str(w.get("popis") or "").strip(), "adresa": adresa,
            "tady": w.get("tady") is True, "foto": []}


def z_rodiny(slozka):
    """Seznam ze společného webu: on sám, rodokmeny s fotkou výchozí osoby a domy. `foto` = cesty k souborům."""
    slozka = os.path.abspath(os.path.expanduser(slozka))
    soubor = os.path.join(slozka, "data", "rodina.json")
    if not os.path.exists(soubor):
        raise SystemExit(f"CHYBA: přepínač webů: chybí {soubor}. Oprav složku v data/web.json → rodina.")
    with open(soubor, encoding="utf-8") as f:
        n = json.load(f)
    lide = n.get("lide") or []
    foto = lambda c: [p] if c and c.get("foto") and os.path.exists(p := os.path.join(slozka, "data", "foto", os.path.basename(c["foto"]))) else []
    d = (n.get("cloudflare") or {}).get("domena")
    out = [dict(_web(dict(n, adresa=f"https://{d}" if d else "", druh="rodina"), "rodina", soubor),
                foto=[p for s in (n.get("uvod") or [])[:2] for p in foto(next((c for c in lide if c.get("slug") == s), None))])]
    for r in n.get("rodokmeny") or []:
        kdo = next((c for c in lide if r.get("id") and c.get("rodokmen") == r["id"] and c.get("k", 1) == 1), None)
        out.append(dict(_web(dict(r, druh="rodokmen"), "rodokmen", soubor), foto=foto(kdo)))
    return out + [_web(dict(x, druh="dum"), "dum", soubor) for x in n.get("domy") or []]


def z_webu(cfg, klic, vychozi, vyrezy):
    """Seznam přímo ve web.json (weby mimo rodinu). Fotka = jméno souboru ve vyrezy/ bez .jpg, u společného webu dvě."""
    out = []
    for w in cfg.get(klic) or []:
        x = _web(w, vychozi, f"{klic} v data/web.json")
        for a in (w["avatar"] if isinstance(w.get("avatar"), list) else [w.get("avatar")])[:2]:
            a = str(a or "").strip().removesuffix(".jpg")
            cesta = os.path.join(vyrezy, a + ".jpg")
            if a and re.fullmatch(r"[\w-]+", a) and os.path.exists(cesta):
                x["foto"].append(cesta)
            elif a:
                print(f"POZOR: avatar „{a}“ v data/web.json: obrázek vyrezy/{a}.jpg není, v přepínači bude ikona.")
        out.append(x)
    return out


def oznac(weby, cfg, adresa, rodina):
    """Označí vlastní web (podle adresy, jinak podle názvu) a vynechá weby, které ještě nemají adresu. Kde by zbyl jen jeden, přepínač není."""
    moje, nazev = domena(adresa or (cfg.get("cloudflare") or {}).get("domena")), str(cfg.get("nazev") or "").strip()
    for shoda in (lambda w: w["tady"], lambda w: moje and domena(w["adresa"]) == moje, lambda w: w["nazev"] == nazev):
        if tady := next((w for w in weby if shoda(w)), None):
            for w in weby:
                w["tady"] = w is tady
            break
    else:
        if rodina:
            raise SystemExit("CHYBA: přepínač webů: tenhle web není v data/rodina.json společného webu. Přidej ho tam, nebo oprav adresu v data/web.json → rodina.")
        if weby:
            print("Přepínač webů: žádný web v seznamu není tenhle, proto v něm nebude označený.")
    for w in weby:
        if not w["adresa"] and not w["tady"]:
            print(f"Přepínač webů: „{w['nazev']}“ zatím nemá adresu, na webu není.")
    weby = [w for w in weby if w["adresa"] or w["tady"]]
    return weby if any(not w["tady"] for w in weby) else []


def otisk(weby):
    """Podle něj společný web pozná, kdo má ještě staré menu."""
    h = hashlib.sha256()
    for w in weby:
        h.update(json.dumps([w["druh"], w["nazev"], w["popis"], w["adresa"]], ensure_ascii=False).encode())
        for p in w["foto"]:
            with open(p, "rb") as f:
                h.update(f.read())
    with open(os.path.abspath(__file__), "rb") as f:   # i změna podoby menu
        h.update(f.read())
    return h.hexdigest()[:16]


def jmeno(nazev):
    """„Rodokmen Novákových“ → „Novákových“ (druh stojí nad názvem), předložka na konci řádku nezůstane."""
    return re.sub(r"(?i) ([aikosuvz]) ", " \\1\u00a0", re.sub(r"^(Rodokmeny?|Rodina|Rod)\s+(?=\S)", "", nazev))


def fotky(weby, public):
    """Fotky do <public>/img/prepinac/ (vždy znovu) a do seznamu jejich adresy."""
    cil = os.path.join(public, "img", "prepinac")
    shutil.rmtree(cil, ignore_errors=True)
    for w in weby:
        w["url"] = []
        for p in w["foto"]:
            os.makedirs(cil, exist_ok=True)
            shutil.copyfile(p, os.path.join(cil, os.path.basename(p)))
            w["url"].append("/img/prepinac/" + os.path.basename(p))


def menu(weby, kratky=""):
    """HTML přepínače: název tohoto webu, pod ním seznam. Styl je v prepinac.css."""
    if not weby:
        return ""
    e, h, pred = html.escape, "", None
    for w in weby:
        obr = "".join(f'<img src="{e(u)}" alt="">' for u in w["url"])
        obr = f'<span class="foto{" dva" if len(w["url"]) > 1 else ""}">{obr}</span>' if obr else f'<svg class="ikona" viewBox="0 0 24 24" aria-hidden="true">{CARY[IKONY[w["druh"]]]}</svg>'
        popis = f'<small>{e(w["popis"])}</small>' if w["popis"] else ""
        znacka = ('<span class="web" aria-current="true">', "</span>") if w["tady"] else (f'<a class="web" href="{e(w["adresa"])}">', "</a>")
        nova = pred is not None and w["druh"] != pred   # společný web, rodokmeny a domy dělí čára
        h += f'<li{" class=nova" if nova else ""}>{"<small class=skupina>Domy</small>" if nova and w["druh"] == "dum" else ""}{znacka[0]}{obr}<span>{e(jmeno(w["nazev"]))}{popis}</span>{znacka[1]}</li>'
        pred = w["druh"]
    tady = next((w for w in weby if w["tady"]), weby[0])
    nazev = e(jmeno(tady["nazev"]))
    if kratky:   # na mobilu
        nazev = f'<span class="nazev-webu" data-kratky="{e(kratky)}"><span>{nazev}</span></span>'
    return f'<details class="nav-group nav-weby" name="menu"><summary><span><small>{DRUHY[tady["druh"]]}</small>{nazev}</span></summary><ul>{h}</ul></details>'


def pro_web(cfg, klic, vychozi, vyrezy, public, portret="", prednost=False, kratky="", otevreny=False):
    """Vše pro hlavičku: html přepínače, adresa fotky u názvu webu a otisk seznamu. `portret` = fotka vlastního webu,
    když ji seznam nemá; s `prednost` i místo ní. Na web bez přihlášení (`otevreny`) fotky ze seznamu nepatří: bývají na nich žijící."""
    rodina = cfg.get("rodina") or {}
    rodina = rodina if isinstance(rodina, dict) else {"slozka": str(rodina)}
    # relativní složka platí od kořene projektu, ne od složky, ze které se export spouští
    weby = z_rodiny(os.path.join(os.path.dirname(vyrezy), os.path.expanduser(str(rodina.get("slozka") or "")))) if rodina else z_webu(cfg, klic, vychozi, vyrezy)
    znamka = otisk(weby) if rodina else ""
    weby = oznac(weby, cfg, rodina.get("adresa"), bool(rodina))
    if otevreny and any(w["foto"] for w in weby):
        print("Web bez přihlášení: v přepínači webů jsou místo fotek ikony.")
        for w in weby:
            w["foto"] = []
    vlastni = next((w for w in weby if w["tady"]), {"foto": []})
    if portret and (prednost or not vlastni["foto"]):
        vlastni["foto"] = [portret]
    fotky(weby or [vlastni], public)
    return {"html": menu(weby, "" if rodina else kratky), "foto": next(iter(vlastni.get("url", [])), ""), "otisk": znamka}
