"""Sestaví stránku s 3D modelem vsi z dat.  python3 -I sestav.py <složka s ves.json> <výstupní složka> [--web]
Vyžaduje jen Python. Výstup se otevře dvojklikem na index.html, nebo se celý zkopíruje na web.
--web: výstup je web/public/model projektu. Místo index.html zapíše stranka.json a stránku /model/ vykreslí web sám
s vlastní hlavičkou a menu (web/src/pages/model/). Starý index.html ve složce smaže, jinak by se obě stránky přely."""
import base64, html, json, os, shutil, sys

VYSVETLENI = ["Z mapy jsou půdorysy domů, materiál (zdivo, nebo dřevo), cesty, voda, pole a zahrady.",
              "Domyšlené jsou výšky domů, střechy, okna, dveře, komíny, ploty, stromy a barvy polí. Otazník znamená nejisté číslo domu."]

def kontrola(V):
    """Vrátí seznam chyb v datech, ať se nehledají až v prohlížeči."""
    ch = [f"chybí {k}" for k in ("nazev", "rok", "nase", "pohledy", "teren", "stavby") if k not in V]
    if ch: return ch
    t = V["teren"]
    if len(t["cm"]) != t["n"] ** 2: ch.append(f"teren.cm má {len(t['cm'])} hodnot, má jich být {t['n']} × {t['n']}")
    if abs((t["n"] - 1) * t["krok"] - t["sirka"]) > .01: ch.append("teren: (n - 1) × krok se nerovná sirka")
    if not isinstance(V.get("prevyseni", 1), (int, float)) or not 1 <= V.get("prevyseni", 1) <= 5: ch.append("prevyseni má být číslo od 1 do 5")
    ids = [b["id"] for b in V["stavby"]]
    if len(ids) != len(set(ids)): ch.append("stavby: opakuje se id")
    for b in V["stavby"]:
        if b["druh"] not in ("obytná", "stodola", "hospodářská", "malá"): ch.append(f"stavba {b['id']}: neznámý druh {b['druh']}")
        if b.get("krytina") not in (None, "došky", "tašky"): ch.append(f"stavba {b['id']}: neznámá krytina {b['krytina']}")
        if b["material"] not in ("zdivo", "dřevo", "neuvedeno"): ch.append(f"stavba {b['id']}: neznámý materiál {b['material']}")
        for d in b["dily"]:
            if "smer" not in d and "u" not in d: ch.append(f"stavba {b['id']}: chybí smer")
            if max(map(abs, d["c"])) > t["sirka"] / 2: ch.append(f"stavba {b['id']}: leží mimo model")
    cisla = {str(b["cp"]) for b in V["stavby"]}
    for k in V.get("domy") or {}:
        if str(k) not in cisla: ch.append(f"domy: číslo {k} mezi stavbami není")
    for k, q in (V.get("skupiny") or {}).items():
        if not q.get("nazev") or not q.get("cp"): ch.append(f"skupina {k}: chybí nazev nebo cp")
        for c in q.get("cp") or []:
            if str(c) not in cisla: ch.append(f"skupina {k}: číslo {c} mezi stavbami není")
    if V["nase"] not in {b["cp"] for b in V["stavby"]}: ch.append(f"hlavní dům {V['nase']} mezi stavbami není")
    return ch

def vyska_slovy(V):
    """Věta o zvýrazněných kopcích. Přidá se vždy, když model výšky zvětšuje: host by je jinak bral jako skutečné."""
    f = V.get("prevyseni", 1)
    if f == 1: return []
    m, cm = f"{f:g}".replace(".", ","), V["teren"]["cm"]
    return [f"Aby byly svahy vidět, jsou kopce v modelu {m}× vyšší než ve skutečnosti. Mezi nejnižším a nejvyšším místem je doopravdy "
            f"asi {round((max(cm) - min(cm)) / 100)} m. Domy a stromy zvětšené nejsou."]

def main():
    arg = [a for a in sys.argv[1:] if a != "--web"]; web = len(arg) < len(sys.argv) - 1
    if len(arg) != 2: sys.exit(__doc__)
    zde, src, out = os.path.dirname(os.path.abspath(__file__)), *map(os.path.abspath, arg)
    V = json.load(open(os.path.join(src, "ves.json"), encoding="utf-8"))
    ch = kontrola(V)
    if ch: sys.exit("Chyby v ves.json:\n  " + "\n  ".join(ch))
    os.makedirs(out, exist_ok=True)
    url = lambda f: f"data:image/{'png' if f.endswith('.png') else 'jpeg'};base64," + base64.b64encode(open(os.path.join(src, f), "rb").read()).decode()
    zapis = lambda f, t: open(os.path.join(out, f), "w", encoding="utf-8").write(t)
    js = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    if V.get("zeme"): V["zeme"] = url(V["zeme"])
    for k, q in (V.get("vrstvy") or {}).items():
        if q.get("obrazek"):
            q["soubor"] = f"vrstva_{k}.js"; zapis(q["soubor"], f"(window.VES_VRSTVY??={{}})[{js(k)}]={js(url(q.pop('obrazek')))};\n")
    e = html.escape; z = V.get("zpet")
    uvod, texty = V.get("uvod", "Otáčejte tažením, přibližujte kolečkem nebo dvěma prsty. Klikněte na dům."), V.get("vysvetleni", VYSVETLENI) + vyska_slovy(V)
    pole = dict(nazev=e(V["nazev"]), uvod=e(uvod),
                zpet=f'<p class="zpet"><a href="{e(z["url"])}">← {e(z["text"])}</a></p>' if z else "",
                vysvetleni="\n".join(f"<p>{e(t)}</p>" for t in texty))
    stranka = os.path.join(out, "index.html" if not web else "stranka.json")
    if web:
        if os.path.exists(os.path.join(out, "index.html")): os.remove(os.path.join(out, "index.html"))
        zapis("stranka.json", json.dumps(dict(nazev=V["nazev"], uvod=uvod, vysvetleni=texty, cisla=sorted({str(b["cp"]) for b in V["stavby"]})), ensure_ascii=False, indent=1) + "\n")
    else:
        h = open(os.path.join(zde, "index.html"), encoding="utf-8").read()
        for k, v in pole.items(): h = h.replace("{{" + k + "}}", v)
        zapis("index.html", h)
    zapis("ves_data.js", "window.VES=" + js(V) + ";\n")
    for f in ("prohlizec.js", "three_LICENSE.txt"): shutil.copy(os.path.join(zde, "dist", f), out)
    print(f"{V['nazev']}: {len(V['stavby'])} staveb, {stranka}")

if __name__ == "__main__": main()
