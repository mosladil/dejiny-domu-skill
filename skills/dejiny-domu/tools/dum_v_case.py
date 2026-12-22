"""Mapy domu v čase: každou mapu natočí a zvětší do stejného rámce kolem domu, aby šly na webu procházet po letech
(stránka Staré mapy → Dům v čase: posuvník přes všechny roky, sousední mapy se prolnou).

Použití (z kořene projektu):
  dum_v_case.py ramec --parcela "st. 12" [--sirka 160] [--px 1200] [--bbox x0,y0,x1,y1]
      rámec = čtverec <sirka> metrů kolem těžiště dnešní parcely domu (WFS ČÚZK, víc parcel středníkem). Okolí
      parcel hledá v obdélníku --bbox (S-JTSK), jinak v „vyrez“ první mapy v S-JTSK z data/mapy.json. Uloží
      pracovni/mapy_v_case.json (střed, šířka, obrys parcely v pixelech rámce) a vypíše příkaz pro web.json.
  dum_v_case.py mrizka <obrázek> [x0,y0,x1,y1] [--krok 50] [--zvetsit 2]
      obrázek (nebo jeho část v pixelech) s mřížkou a čísly pixelů do pracovni/mrizka_<jméno>.jpg. Z ní odečti
      body: stejný roh budovy, parcely nebo křižovatku cest na staré mapě i na mapě s pevnými souřadnicemi.
  dum_v_case.py zarovnej [klic …] [--ref klic]
      každou mapu s polem „zarovnani“ v data/mapy.json převede do rámce: vyrezy/cas_<klic>.jpg (web). Vypíše, o kolik
      metrů body nesedí, a uloží pracovni/cas_kontrola_<klic>.jpg (mapa napůl přes referenční mapu --ref, výchozí
      nejnovější mapa s „vyrez“) s obrysem parcely: prohlédni ho, než mapu pustíš na web.

Pole „zarovnani“ u mapy v data/mapy.json:
  {"cisty": "pracovni/mapy/otisk.jpg",      čistá mapa bez elipsy (stejný rozměr jako zdroje/<klic>.jpg);
                                             bez něj zdroje/<klic>.jpg
   "body": [[x, y, "mapa_ref", rx, ry], …]}  bod (x, y) v pixelech této mapy = bod (rx, ry) na mapě mapa_ref, která má
                                             „vyrez“ v S-JTSK; [x, y, "ramec", rx, ry] = bod na už zarovnané mapě
                                             (vyrezy/cas_*.jpg, nejpohodlnější); nebo [x, y, E, N] v metrech S-JTSK
  Mapa s „vyrez“ (ortofota.py, cuzk_archiv.py mapa) body nepotřebuje: stačí "zarovnani": {} (případně s "cisty").
Body: aspoň 3, lépe 4–6 rozházené kolem domu (ne v řadě). Ber místa, která se nemění: lomy hranic parcel (u katastrů
proti pozemkovému katastru), rohy starých stavení, křížení cest; u leteckých snímků rohy budov proti ortofotu
nejbližšího roku. Chyba do ~2 m je dobrá, přes ~5 m bod nejspíš nesedí (nástroj ho vypíše). Mapy, na kterých dům
není vidět (vojenská mapování, mapy Čech), nezarovnávej: zůstanou jen v seznamu map.
Proč: mapy se liší měřítkem, výřezem i natočením; vedle sebe ani přes sebe se nedají porovnat, změna domu se ztratí.
Potřebuje Pillow a ImageMagick.
"""
import json, math, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))   # -I nepřidá složku skriptu sama
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA, PRAC = os.path.join(ROOT, "data"), os.path.join(ROOT, "pracovni")
VYREZY, ZDROJE = os.path.join(ROOT, "vyrezy"), os.path.join(ROOT, "zdroje")
RAMEC = os.path.join(PRAC, "mapy_v_case.json")
POZADI = "#ece6da"   # mimo mapu: barva papíru webu, ať okraj neruší
CHYBA_M = 5.0


def magick():
    from shutil import which
    return ["magick"] if which("magick") else ["convert"]


def jload(cesta, vychozi=None):
    try:
        with open(cesta, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return vychozi


def volba(a, nazev, vychozi=None):
    if nazev in a:
        i = a.index(nazev)
        if i + 1 >= len(a):
            sys.exit(f"{nazev} potřebuje hodnotu")
        hodnota = a[i + 1]
        del a[i:i + 2]
        return hodnota
    return vychozi


def ramec_webu():
    """Rámec z data/web.json „mapy_v_case“, jinak z pracovni/mapy_v_case.json."""
    r = (jload(os.path.join(DATA, "web.json"), {}) or {}).get("mapy_v_case") or jload(RAMEC)
    if not r or not r.get("stred"):
        sys.exit("Chybí rámec: nejdřív dum_v_case.py ramec --parcela \"st. …\" a výsledek do data/web.json „mapy_v_case“.")
    return r


def svet_na_ramec(r):
    e, n = r["stred"]
    res = r["sirka_m"] / r["px"]
    return lambda E, N: ((E - (e - r["sirka_m"] / 2)) / res, ((n + r["sirka_m"] / 2) - N) / res)


def rozmer(cesta):
    from PIL import Image
    with Image.open(cesta) as im:
        return im.size


def pixel_na_svet(mapa, x, y):
    """Pixel mapy s „vyrez“ (S-JTSK, obrázek = celý obdélník) na metry."""
    x0, y0, x1, y1 = mapa["vyrez"]["bbox"]
    w, h = rozmer(os.path.join(ZDROJE if os.path.exists(os.path.join(ZDROJE, mapa["img"] + ".jpg")) else VYREZY,
                               mapa["img"] + ".jpg"))
    return x0 + x * (x1 - x0) / w, y1 - y * (y1 - y0) / h


def afinni(par):
    """Nejmenší čtverce: [(x, y, X, Y)] → (a, b, c, d, e, f), X = a x + b y + c, Y = d x + e y + f. Dva body = podobnost."""
    if len(par) == 2:
        (x1, y1, X1, Y1), (x2, y2, X2, Y2) = par
        dz = complex(x2 - x1, y2 - y1)
        if abs(dz) == 0:
            sys.exit("dva stejné body")
        k = complex(X2 - X1, Y2 - Y1) / dz
        t = complex(X1, Y1) - k * complex(x1, y1)
        return k.real, -k.imag, t.real, k.imag, k.real, t.imag
    if len(par) < 2:
        sys.exit("potřebuji aspoň 2 body (lépe 4)")
    # normální rovnice 3×3 pro obě souřadnice zvlášť
    s = [[0.0] * 3 for _ in range(3)]
    tx, ty = [0.0] * 3, [0.0] * 3
    for x, y, X, Y in par:
        v = (x, y, 1.0)
        for i in range(3):
            for j in range(3):
                s[i][j] += v[i] * v[j]
            tx[i] += v[i] * X
            ty[i] += v[i] * Y
    return (*resit(s, tx), *resit(s, ty))


def resit(m, b):
    m = [row[:] + [b[i]] for i, row in enumerate(m)]
    for i in range(3):
        p = max(range(i, 3), key=lambda r: abs(m[r][i]))
        if abs(m[p][i]) < 1e-12:
            sys.exit("body leží v jedné přímce – přidej bod mimo ni")
        m[i], m[p] = m[p], m[i]
        for r in range(3):
            if r != i:
                k = m[r][i] / m[i][i]
                m[r] = [a - k * c for a, c in zip(m[r], m[i])]
    return [m[i][3] / m[i][i] for i in range(3)]


def body_mapy(mapa, mapy):
    """[(x, y, E, N)] pro mapu: z „vyrez“ (rohy) nebo z „zarovnani.body“."""
    z = mapa.get("zarovnani") or {}
    if not z.get("body"):
        if not mapa.get("vyrez"):
            sys.exit(f"{mapa['img']}: chybí „zarovnani.body“ i „vyrez“")
        w, h = rozmer(zdroj_mapy(mapa))
        return [(x, y, *pixel_na_svet(mapa, x, y)) for x, y in ((0, 0), (w, 0), (0, h), (w, h))], True
    podle = {m.get("img"): m for m in mapy}
    vysledek = []
    for b in z["body"]:
        if len(b) == 4:
            vysledek.append((float(b[0]), float(b[1]), float(b[2]), float(b[3])))
        elif len(b) == 5 and b[2] == "ramec":   # bod odečtený na už zarovnané mapě (vyrezy/cas_*.jpg)
            r = ramec_webu()
            res = r["sirka_m"] / r["px"]
            vysledek.append((float(b[0]), float(b[1]), r["stred"][0] - r["sirka_m"] / 2 + float(b[3]) * res,
                             r["stred"][1] + r["sirka_m"] / 2 - float(b[4]) * res))
        elif len(b) == 5:
            ref = podle.get(b[2])
            if not ref or not ref.get("vyrez"):
                sys.exit(f"{mapa['img']}: referenční mapa {b[2]} chybí nebo nemá „vyrez“")
            vysledek.append((float(b[0]), float(b[1]), *pixel_na_svet(ref, float(b[3]), float(b[4]))))
        else:
            sys.exit(f"{mapa['img']}: bod {b} – čekám [x, y, E, N] nebo [x, y, \"mapa\", rx, ry]")
    return vysledek, False


def zdroj_mapy(mapa):
    z = (mapa.get("zarovnani") or {}).get("cisty")
    cesta = os.path.join(ROOT, z) if z else os.path.join(ZDROJE, mapa["img"] + ".jpg")
    if not os.path.exists(cesta):
        cesta = os.path.join(VYREZY, mapa["img"] + ".jpg")
    if not os.path.exists(cesta):
        sys.exit(f"{mapa['img']}: chybí obrázek {cesta}")
    return cesta


def zarovnej(mapa, mapy, r, ref_obr=None):
    body, presne = body_mapy(mapa, mapy)
    na = svet_na_ramec(r)
    par = [(x, y, *na(E, N)) for x, y, E, N in body]
    a, b, c, d, e, f = afinni(par)
    res = r["sirka_m"] / r["px"]
    chyby = [math.hypot(a * x + b * y + c - X, d * x + e * y + f - Y) * res for x, y, X, Y in par]
    meritko = res * math.sqrt(abs(a * e - b * d))
    uhel = math.degrees(math.atan2(d, a))
    vystup = os.path.join(VYREZY, "cas_" + mapa["img"] + ".jpg")
    os.makedirs(VYREZY, exist_ok=True)
    px = r["px"]
    subprocess.run(magick() + [zdroj_mapy(mapa), "-virtual-pixel", "background", "-background", POZADI,
                               "-define", f"distort:viewport={px}x{px}+0+0",
                               "-distort", "AffineProjection", f"{a},{d},{b},{e},{c},{f}",
                               "+repage", "-quality", "86", vystup], check=True)
    if not presne:
        print(f"{mapa['img']}: {len(par)} bodů, chyba " + ", ".join(f"{ch:.1f}" for ch in chyby)
              + f" m; měřítko mapy {meritko:.2f} m/px, natočení {uhel:.1f}°")
        for i, ch in enumerate(chyby):
            if ch > CHYBA_M:
                print(f"  POZOR: bod {i + 1} {mapa['zarovnani']['body'][i]} nesedí o {ch:.1f} m – ověř ho na mřížce")
    else:
        print(f"{mapa['img']}: podle souřadnic výřezu (měřítko {meritko:.2f} m/px)")
    kontrola(vystup, ref_obr, r, mapa["img"])
    return vystup


def kontrola(obr, ref, r, klic):
    from PIL import Image, ImageDraw
    with Image.open(obr) as im:
        im = im.convert("RGB")
        if ref and os.path.exists(ref) and os.path.abspath(ref) != os.path.abspath(obr):
            with Image.open(ref) as rf:
                im = Image.blend(rf.convert("RGB").resize(im.size), im, 0.55)
        kresli_obrys(ImageDraw.Draw(im), r)
        im.save(os.path.join(PRAC, f"cas_kontrola_{klic}.jpg"), quality=85)


def kresli_obrys(dr, r):
    for poly in r.get("obrys") or []:
        if len(poly) > 2:
            dr.line([tuple(p) for p in poly] + [tuple(poly[0])], fill=(220, 30, 30), width=3)


def cmd_ramec(a):
    import elipsa
    parcela = volba(a, "--parcela")
    sirka = float(volba(a, "--sirka", "160"))
    px = int(volba(a, "--px", "1200"))
    bbox = volba(a, "--bbox")
    if not parcela:
        sys.exit('chybí --parcela "st. …"')
    if bbox:
        bbox = [float(v) for v in bbox.split(",")]
    else:
        s = next((m for m in jload(os.path.join(DATA, "mapy.json"), []) if (m.get("vyrez") or {}).get("crs") == "EPSG:5514"), None)
        if not s:
            sys.exit("Žádná mapa s „vyrez“ v S-JTSK: zadej --bbox x0,y0,x1,y1 (metry S-JTSK kolem domu).")
        bbox = s["vyrez"]["bbox"]
    parcely = elipsa.parcely_kn(bbox)
    chtene = [p.strip() for p in parcela.split(";") if p.strip()]
    polygony = [poly[:-1] if len(poly) > 1 and poly[0] == poly[-1] else poly for jm, _ku, poly in parcely if jm in chtene]
    if not polygony:
        sys.exit(f"parcelu {parcela} v obdélníku {bbox} nenašel (označení jako v katastru: „st. 12“, „345/2“)")
    vse = [p for poly in polygony for p in poly]
    stred = [round(sum(p[0] for p in vse) / len(vse), 1), round(sum(p[1] for p in vse) / len(vse), 1)]
    r = dict(stred=stred, sirka_m=sirka, px=px, parcela=parcela)
    na = svet_na_ramec(r)
    r["obrys"] = [[[round(v, 1) for v in na(E, N)] for E, N in poly] for poly in polygony]
    os.makedirs(PRAC, exist_ok=True)
    with open(RAMEC, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False)
    print(json.dumps(r, ensure_ascii=False))
    print(f"\nUloženo do {os.path.relpath(RAMEC, ROOT)}. Na web: python3 -I tools/zapis.py web mapy_v_case "
          f"{os.path.relpath(RAMEC, ROOT)}")


def cmd_mrizka(a):
    from PIL import Image, ImageDraw
    import elipsa
    krok = int(volba(a, "--krok", "50"))
    zv = float(volba(a, "--zvetsit", "2"))
    if not a:
        sys.exit("chybí obrázek")
    cesta = a[0]
    with Image.open(cesta) as im:
        im = im.convert("RGB")
        x0, y0, x1, y1 = (0, 0, *im.size)
        if len(a) > 1:
            x0, y0, x1, y1 = (int(float(v)) for v in a[1].split(","))
        im = im.crop((x0, y0, x1, y1)).resize((int((x1 - x0) * zv), int((y1 - y0) * zv)))
    dr = ImageDraw.Draw(im)
    p = elipsa.pismo(max(11, int(12 * zv / 2 + 4)))
    for x in range((x0 // krok + 1) * krok, x1, krok):
        X = (x - x0) * zv
        dr.line([(X, 0), (X, im.size[1])], fill=(0, 160, 255) if x % (krok * 2) else (255, 0, 200), width=1)
        dr.text((X + 2, 2), str(x), fill=(255, 0, 200), font=p, stroke_width=2, stroke_fill="white")
    for y in range((y0 // krok + 1) * krok, y1, krok):
        Y = (y - y0) * zv
        dr.line([(0, Y), (im.size[0], Y)], fill=(0, 160, 255) if y % (krok * 2) else (255, 0, 200), width=1)
        dr.text((2, Y + 2), str(y), fill=(255, 0, 200), font=p, stroke_width=2, stroke_fill="white")
    os.makedirs(PRAC, exist_ok=True)
    jmeno = os.path.splitext(os.path.basename(cesta))[0]
    out = os.path.join(PRAC, f"mrizka_{jmeno}.jpg")
    im.save(out, quality=88)
    print(out)


def cmd_zarovnej(a):
    ref_klic = volba(a, "--ref")
    mapy = jload(os.path.join(DATA, "mapy.json"), [])
    r = ramec_webu()
    cile = [m for m in mapy if "zarovnani" in m and (not a or m.get("img") in a)]
    if not cile:
        sys.exit("Žádná mapa s polem „zarovnani“ (data/mapy.json)." if not a else f"nenašel jsem {a} s polem „zarovnani“")
    if not ref_klic:
        s = [m for m in mapy if "zarovnani" in m and m.get("vyrez")]
        ref_klic = max(s, key=lambda m: str(m.get("rok", "")))["img"] if s else None   # nejnovější
    ref = None
    m = next((m for m in mapy if m.get("img") == ref_klic and "zarovnani" in m), None) if ref_klic else None
    if m:
        ref = zarovnej(m, mapy, r)   # reference první, ať je kontrolní obrázek ostatních proti ní čerstvý
        cile = [c for c in cile if c is not m]
    for m in cile:
        zarovnej(m, mapy, r, ref)
    print(f"Hotovo: {len(cile)} map do vyrezy/cas_*.jpg; kontrolní obrázky pracovni/cas_kontrola_*.jpg (prohlédni je).")


def main(a):
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return
    prikaz, a = a[0], a[1:]
    {"ramec": cmd_ramec, "mrizka": cmd_mrizka, "zarovnej": cmd_zarovnej}.get(
        prikaz, lambda _: sys.exit(f"neznámý příkaz {prikaz}\n{__doc__}"))(a)


if __name__ == "__main__":
    main(sys.argv[1:])
