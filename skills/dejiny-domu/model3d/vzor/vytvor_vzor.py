#!/usr/bin/env python3
"""Vyrobí ves.json s vymyšlenou vsí Vzorov. Slouží jako ukázka formátu a k testům, nic v ní není skutečné."""
import json, math, os, random
R = random.Random(1840); D, K = 400, 5; N = D // K + 1
RYB = [(-34, -9), (-12, -11), (-8, 2), (-20, 9), (-36, 5)]
hladky = lambda t: (lambda q: q * q * (3 - 2 * q))(min(max(t, 0), 1))
def vyska(x, y):
    h = 7 * math.sin((x + 60) / 120) + 9 * math.cos((y - 40) / 95) + .02 * x
    w = 1 - hladky((math.hypot(x / 1.6, y) - 30) / 60); h = h * (1 - w) + 6.5 * w                      # rovná náves
    h -= 2.2 * math.exp(-((y + 120 - 12 * math.sin(x / 45)) / 9) ** 2)                                  # koryto potoka
    return h - 1.3 * (1 - hladky((math.hypot((x + 22) / 1.3, y + 1) - 6) / 7))                          # rybník
z = lambda x, y: round(vyska(x, y), 2)
stavby, zahrady, stromy, ploty = [], [], [], []
def stavba(cp, material, druh, c, smer, L, W, **k):
    stavby.append(dict(id=len(stavby) + 1, cp=cp, jiste=cp != 11, material=material, druh=druh, dily=[dict(c=[round(c[0], 1), round(c[1], 1)], smer=smer, L=L, W=W, **k)]))
cp = 0
for s in (1, -1):                                                                                       # severní a jižní strana návsi
    for i in range(6):
        cp += 1; x = s * (-112 + i * 44); f = 27 if abs(x) < 80 else 14; zd = cp in (2, 5, 9); k = 180 if s > 0 else 0
        stavba(cp, "zdivo" if zd else "dřevo", "obytná", (x - 9 * s, s * (f + 8)), k, 15 if cp % 3 else 12, 6.6, dvur="vlevo")
        if cp % 4: stavba(cp, "dřevo", "stodola", (x + 1 * s, s * (f + 38)), 90, 15, 9)
        if cp % 3: stavba(cp, "zdivo" if cp == 5 else "dřevo", "hospodářská", (x + 9 * s, s * (f + 12)), k, 11, 5.2, dvur="vpravo")
        else: stavba(cp, "dřevo", "malá", (x + 8 * s, s * (f + 8)), k, 5, 4)
        a, b, c = x - 21, x + 21, s * (f + 92); zahrady.append(dict(druh="zahrada", p=[(a, s * (f + 45)), (b, s * (f + 45)), (b, c), (a, c)]))
        ploty.append([[q, s * (f + 1), z(q, s * (f + 1))] for q in (x - 2 * s, x + 1 * s, x + 4 * s)])
        for _ in range(9):
            q = (R.uniform(a + 4, b - 4), s * R.uniform(f + 50, f + 88))
            if all(math.dist(q, t[:2]) > 7 for t in stromy) and abs(q[1] + 120 - 12 * math.sin(q[0] / 45)) > 5: stromy.append([round(q[0], 1), round(q[1], 1), z(*q), round(R.uniform(.75, 1.1), 2), R.randrange(4)])
for x, y in ((26, 5), (34, -4), (43, 6)): stromy.append([x, y, z(x, y), 1.25, 2])
potok = [(x, round(-120 + 12 * math.sin(x / 45), 1)) for x in range(-200, 201, 8)]
for x, y in potok[2:-2:3]: stromy.append([x + 4, y + 5, z(x + 4, y + 5), .8, 4 + R.randrange(2)])
pole = [dict(druh="pole", p=[(x, 122), (x + 25, 122), (x + 25, 200), (x, 200)]) for x in range(-200, 200, 25)] + [dict(druh="pole", p=[(x, -200), (x + 40, -200), (x + 40, -142), (x, -142)]) for x in range(-200, 200, 40)]
ves = dict(druh="ves", p=[(-140, -58), (140, -58), (140, 58), (-140, 58)])
# dnešek: část domů stojí na starých místech, část je nová
dnes = []
def budova(c, L, W, cislo=None, podlazi=1): x, y = c; dnes.append(dict(id=len(dnes) + 1, cp=cislo, podlazi=podlazi, p=[(x - L / 2, y - W / 2), (x + L / 2, y - W / 2), (x + L / 2, y + W / 2), (x - L / 2, y + W / 2)]))
for b in stavby:
    d = b["dily"][0]; x, y = d["c"]
    if b["druh"] == "obytná" and b["cp"] not in (4, 10): budova((x, y), d["W"] + 1.5, d["L"] + 2, str(b["cp"]), 2 if b["cp"] % 5 == 0 else 1)
    elif b["druh"] == "stodola" and b["cp"] % 2: budova((x, y), d["L"], d["W"])
for i in range(7): budova((-150 + i * 26, 132 + 3 * (i % 2)), 11, 10, str(13 + i), 2)
V = dict(nazev="Vzorov kolem roku 1840 (vymyšlená ves)", uvod="Ukázka 3D modelu na vymyšlené vsi. Otáčejte tažením, přibližujte kolečkem nebo dvěma prsty. Klikněte na dům.", rok=1840, nase=5,
    pohledy=dict(ves=dict(nazev="Celá ves", c=[0, 5, 5], a=160, e=38, d=560, s=330), naves=dict(nazev="Náves", c=[0, 8, 6], a=165, e=26, d=190, s=120), dum=dict(nazev="Číslo 5", c=[52, 38, 7], a=205, e=25, d=95, s=60), misto=dict(nazev="Zaniklá chalupa", c=[150, -40, 6], a=170, e=30, d=140, s=80)),
    misto=dict(p=[152, -40, z(152, -40)], text="Tady podle vymyšlené knihy stála chalupa", tlacitko="Značka chalupy", pohled="misto"),
    domy={"5": dict(text="Hlavní dům ukázky. Sem patří jedna až dvě věty o domě."), "1": dict(jmeno="Vzorovi", text="Vymyšlený dvůr rodiny Vzorových."),
          "8": dict(jmeno="Příkladovi", text="Vymyšlený dvůr rodiny Příkladových.")},
    skupiny=dict(rod=dict(nazev="Dvory rodu", cp=[1, 8], text="Vymyšlené dvory, na kterých hospodařili předkové. Kliknutím na dům se ukáže, kdo to byl.")),
    vrstvy=dict(mapa=dict(nazev="Stará mapa", kresba="mapa", popis="Mapa nakreslená z dat ukázky. Ve skutečném projektu je tu výřez staré mapy."), dnes=dict(nazev="Dnes", budovy=True, popis="Šedé jsou dnešní budovy, čáry ukazují domy z roku 1840.")),
    vysvetleni=["Vzorov neexistuje. Ves, domy i čísla jsou vymyšlené, aby šlo model vyzkoušet bez archivních podkladů."],
    stavby=stavby, stromy=stromy, ploty=ploty, rybniky=[dict(p=RYB, h=round(vyska(-22, -1) + .75, 2))], potoky=[potok],
    cesty=[dict(p=[(-200, 0), (200, 0)], sirka=7), dict(p=[(0, 0), (6, 60), (0, 200)], sirka=5)], plochy=pole + zahrady + [ves], krizky=[[60, 12, z(60, 12)]], dnes=dnes,
    teren=dict(n=N, krok=K, sirka=D, cm=[round(100 * vyska(-D / 2 + i * K, D / 2 - j * K)) for j in range(N) for i in range(N)]))
radek = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ves.json")
open(f, "w", encoding="utf-8").write("{\n" + ",\n".join(f'"{k}":' + ("[\n" + ",\n".join(map(radek, v)) + "\n]" if isinstance(v, list) and k != "vysvetleni" else radek(v)) for k, v in V.items()) + "\n}\n")
print(len(stavby), "staveb,", len(stromy), "stromů,", len(dnes), "dnešních budov")
