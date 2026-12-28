"""Hledání v edici Berní ruly 1654 (a generálním rejstříku) v Krameriu NK ČR – úsporně, jen úryvky.

Svazky jsou v Krameriu „private“ (DNNT): obrázky stránek bez přihlášení nejdou, ale fulltext se dá prohledat
a vyhledávání vrací krátké úryvky kolem nálezu (stejné jako ve webovém rozhraní). Nástroj nic neobchází –
bere jen úryvky z vyhledávání, ukládá je do mezipaměti (pracovni/br/cache) a vypisuje zhuštěně.

Použití (z kořene projektu):
  bernirula.py svazky                                  -> svazky Berní ruly v Krameriu (zkratka | stran | název)
  bernirula.py hledej '<výraz>' [svazek] [n]           -> stránky s nálezem: svazek s.<strana> | úryvek
        výraz = dotaz Solr nad OCR: slovo, "fráze", zástupné znaky (Novák*), podobnost (Nowak~1), AND/OR
        svazek = zkratka (BR24, BR25, BR28, GR …) nebo uuid kořene; bez něj všechny svazky
  bernirula.py kontext <svazek> <strana> '<výraz>'     -> víc úryvků z jedné stránky (do 5 × 300 znaků)
  bernirula.py obec "<Obec>" [filtr]                  -> všichni hospodáři vsi z generálního rejstříku (okna kolem názvu)
  bernirula.py davka <soubor> [svazek]                 -> dávka: řádky „štítek | výraz“ (# = komentář);
                                                          vypíše jen štítky s nálezem, stránky sloučí
Výstup: «nález» = zvýrazněné slovo. Strana = číslo tištěné strany edice (pole details).
Opakovaný dotaz jde z mezipaměti (bez sítě).
"""
import hashlib, json, os, re, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import slusne; slusne.instaluj()   # společný limit rychlosti (slusne.py)
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

API = "https://kramerius5.nkp.cz/search/api/v5.0/search"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "pracovni", "br", "cache")
SVAZKY = {  # zkratka: (uuid kořene, popis)
    "GR":   ("uuid:ed965480-9fd9-11e5-a7d7-005056827e52", "Generální rejstřík (2003) – jména a obce všech svazků, i soupis 1651"),
    "BR24": ("uuid:10794aa0-0407-11ed-bd12-005056827e51", "Sv. 24, díl II. Kraj Plzeňský (2002)"),
    "BR25": ("uuid:215992c0-a284-11e6-9325-005056827e52", "Sv. 25, díl III. Kraj Plzeňský (2003) – rejstříky"),
    "BR28": ("uuid:0b4b7220-4520-11e2-b246-005056827e52", "Sv. 28, díl II. Kraj Prácheňský (1954)"),
    "BRa":  ("uuid:3a570930-a328-11e5-8c9e-001018b5eb5c", "Berní rula (bez čísla, 884 s.)"),
    "BRb":  ("uuid:8fd73d90-08c9-11ed-8cc5-005056827e51", "Berní rula (bez čísla, 528 s.)"),
}
ZKR = {v[0]: k for k, v in SVAZKY.items()}


def dotaz(params):
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.sha1(json.dumps(params, sort_keys=True).encode()).hexdigest()[:16]
    fn = os.path.join(CACHE, key + ".json")
    if os.path.exists(fn):
        with open(fn, encoding="utf-8") as f:
            return json.load(f)
    u = API + "?" + urllib.parse.urlencode(params)
    d = json.load(urllib.request.urlopen(u, timeout=90))
    with open(fn, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False)
    return d


def root(sv):
    if not sv:
        return 'root_title:"Berní rula"'
    pid = SVAZKY[sv][0] if sv in SVAZKY else sv
    return 'root_pid:"%s"' % pid


def cist(s):
    s = re.sub(r"\s+", " ", s.replace("﻿", "")).strip()
    return s.replace("<em>", "«").replace("</em>", "»")


def strana(det):
    det = det[0] if isinstance(det, list) and det else str(det or "")
    return re.split(r"[\s\xa0#]", det.strip())[0]


def hledej(vyraz, sv=None, n=40, frag=160, snip=2, extra=None):
    q = "text_ocr:(%s) AND %s AND fedora.model:page" % (vyraz, root(sv))
    if extra:
        q += " AND " + extra
    p = {"q": q, "fl": "PID,root_pid,details", "rows": n, "wt": "json", "hl": "true", "hl.fl": "text_ocr",
         "hl.fragsize": frag, "hl.snippets": snip, "sort": "root_pid asc"}
    d = dotaz(p)
    hl = d.get("highlighting", {})
    out = []
    for x in d["response"]["docs"]:
        frs = [cist(h) for h in hl.get(x["PID"], {}).get("text_ocr", [])]
        out.append((ZKR.get(x["root_pid"], x["root_pid"][5:13]), strana(x.get("details")), x["PID"], frs))
    out.sort(key=lambda t: (t[0], int(t[1]) if t[1].isdigit() else 0))
    return d["response"]["numFound"], out


def main(a):
    if not a or a[0] in ("-h", "--help"):
        sys.exit(__doc__)
    if not os.path.exists(os.path.join(ROOT, "data", "STAV.md")):
        sys.exit(f"{os.path.basename(__file__)}: {ROOT} není složka projektu (chybí data/STAV.md). "
                 f"Spusť projektovou kopii z kořene projektu: python3 -I tools/{os.path.basename(__file__)} …")
    c = a[0]
    if c == "svazky":
        for k, (pid, popis) in SVAZKY.items():
            print(k, "|", popis, "|", pid)
    elif c == "hledej":
        sv = a[2] if len(a) > 2 else None
        n = int(a[3]) if len(a) > 3 else 40
        tot, out = hledej(a[1], sv, n)
        print("nalezeno stran:", tot, "" if tot <= len(out) else "(vypsáno %d)" % len(out))
        for zk, s, pid, frs in out:
            print("%s s.%s | %s" % (zk, s, " … ".join(frs)))
    elif c == "kontext":
        sv, s, vyraz = a[1], a[2], a[3]
        tot, out = hledej(vyraz, sv, 10, frag=120, snip=int(a[4]) if len(a) > 4 else 5, extra='details:%s*' % s)
        for zk, st, pid, frs in out:
            if st == s:
                print("%s s.%s (%s)" % (zk, st, pid))
                for f in frs:
                    print("  ·", f)
    elif c == "davka":
        sv = a[2] if len(a) > 2 else None
        for line in open(a[1], encoding="utf-8"):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            stit, _, vyraz = line.partition("|")
            tot, out = hledej(vyraz.strip(), sv, 25)
            if not tot:
                continue
            print("## %s  (%d stran)" % (stit.strip(), tot))
            for zk, s, pid, frs in out:
                print("  %s s.%s | %s" % (zk, s, " … ".join(frs)[:330]))
    elif c == "obec":
        # všichni hospodáři vsi z generálního rejstříku jedním dotazem: okno kolem názvu obce v každém úryvku
        ves = a[1]
        filtr = a[2] if len(a) > 2 else ""      # např. „Pl II 417“ nebo panství – jen okna, která ho obsahují
        tot, out = hledej(ves, "GR", 80, frag=120, snip=15)
        seen = set()
        for zk, s, pid, frs in out:
            for f in frs:
                for m in re.finditer("«[^»]+»", f):
                    w = f[max(0, m.start() - 45):m.end() + 55].replace("«", "").replace("»", "")
                    if filtr and filtr.lower() not in w.lower():
                        continue
                    if w not in seen:
                        seen.add(w)
                        print("s.%s | %s" % (s, w))
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
