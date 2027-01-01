#!/usr/bin/env python3
"""Kresby k příběhům: jeden styl (teplé barvy, tmavý obrys, formát 900 × 360) a hotové díly, ze kterých se scéna složí.

  python3 -I tools/kresba.py dily [soubor.svg]       přehled všech dílů s názvy (výchozí pracovni/kresba_dily.svg)
  python3 -I tools/kresba.py srovnani [soubor.svg]   všechny kresby projektu vedle sebe (pracovni/kresba_srovnani.svg)

Kresby projektu piš do data/kresby.py a spouštěj z kořene projektu, uloží se do data/ilustrace/:
  import sys; sys.path.insert(0, "tools")
  from kresba import *
  uloz("mlynar.svg", scena("Pytel mouky, za ním mlýn", slunce(820, 60) + kopec(196) + kopec(228, POLE) + mlyn(560, 262, .8)
       + voda(268) + kopec(318, POLE, 8) + pytel(240, 338), nebe="den"))
Pravidla obrazu jsou v reference/pribehy.md → Kresba příběhu. Rozvržení vyber v KOMPOZICE a zapiš: scena(…, kompozice="krajina").
Díly se kreslí v pořadí zápisu (první je vzadu). x, y = střed dole, tedy místo, kde věc stojí; s = velikost.
Chybí-li díl, nakresli ho v data/kresby.py jako funkci, která vrátí SVG. Obrys a tloušťku čáry dědí ze scény.
"""
import colorsys, math, os, re, sys

INK, RED, GOLD, BLUE, WHITE, PAPER = "#33261b", "#b2352b", "#e3ab2f", "#24578c", "#f2efe8", "#f5ecda"
WOOD, DARKWOOD, STONE, IRON = "#a9713f", "#7b5233", "#cdbfa6", "#59636b"
LOUKA, POLE, LES, HORY, CESTA, NOC, STRNISTE = "#a9b86c", "#8fa35a", "#6f8a4f", "#93a8a0", "#e3d0a3", "#24405f", "#b5a06a"
SIRKA, VYSKA = 900, 360
# Pozadí všech kreseb: jen těchto šest tónů, jinou barvu scena() převede na nejbližší. Výrazná má být jedna věc, ne obloha.
NEBE = {"pisek": "#f0e3ca", "den": "#d8e2e0", "podvecer": "#ebd2bd", "louka": "#dfe2cb", "stena": "#dccdb8", "noc": "#43526c"}


KOMPOZICE = {   # rozvržení obrazu; sousední příběhy mají mít různé
    "predmet": "velký předmět vpředu, za ním malý děj",
    "krajina": "široký pohled bez předmětu vpředu, děj a lidé jsou hlavní",
    "lide": "postavy přes většinu výšky (postava s = 2.4 až 3.2)",
    "detail": "jedna věc přes celý obraz na jednoduchém pozadí, klidně oříznutá",
    "shora": "pohled shora na stůl: deska() a věci rozložené po ní",
    "rez": "dům v řezu, v každé místnosti se něco děje: rez_domu()",
    "silueta": "tmavé obrysy proti světlé obloze: silueta(); výjimečně, jedna na dvacet kreseb",
    "pruceli": "jedna stavba nebo řada domů zepředu přes celou šířku: ulice()",
}


def _rgb(b):
    b = b[1:] if len(b) == 7 else "".join(c * 2 for c in b[1:])
    return [int(b[i:i + 2], 16) for i in (0, 2, 4)]


def ztlum(barva):
    """Všechny barvy scény o kus klidnější a teplejší, ať kresby drží pohromadě."""
    if barva.lower() == INK:
        return barva
    h, l, s = colorsys.rgb_to_hls(*(c / 255 for c in _rgb(barva)))
    return "#" + "".join(f"{round(c * 255 * .93 + p * .07):02x}" for c, p in zip(colorsys.hls_to_rgb(h, l, s * .78), _rgb(PAPER)))


def scena(popis, *dily, nebe="pisek", kompozice="predmet"):
    """Celý obrázek. popis = krátká věta, kterou přečte čtečka; nebe = klíč z NEBE; kompozice = klíč z KOMPOZICE."""
    if nebe not in NEBE:
        r, g, b = _rgb(nebe)
        nebe = "noc" if b > r + 25 and max(r, g, b) < 180 else "stena" if max(r, g, b) < 150 else min((k for k in NEBE if k != "noc"), key=lambda k: sum((x - y) ** 2 for x, y in zip(_rgb(NEBE[k]), (r, g, b))))
    telo = re.sub(r"#[0-9a-fA-F]{6}\b|#[0-9a-fA-F]{3}\b", lambda m: ztlum(m[0]), "".join(dily))
    if kompozice not in KOMPOZICE:
        raise SystemExit(f"kompozice {kompozice!r} není, vyber: {', '.join(KOMPOZICE)}")
    popis = popis.replace("&", "&amp;").replace("<", "&lt;")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIRKA} {VYSKA}" role="img" data-kompozice="{kompozice}"><title>{popis}</title>'
            f'<defs><clipPath id="r"><rect width="{SIRKA}" height="{VYSKA}" rx="14"/></clipPath></defs>'
            f'<g clip-path="url(#r)" stroke="{INK}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round">'
            f'<rect width="{SIRKA}" height="{VYSKA}" fill="{NEBE[nebe]}" stroke="none"/>{telo}</g></svg>')


def uloz(nazev, svg):
    if not re.fullmatch(r"[a-z0-9-]+\.svg", nazev):
        raise SystemExit(f"{nazev}: název souboru jen malá písmena bez diakritiky, číslice a pomlčky, přípona .svg")
    os.makedirs(os.path.join("data", "ilustrace"), exist_ok=True)
    cesta = os.path.join("data", "ilustrace", nazev)
    with open(cesta, "w", encoding="utf-8", newline="\n") as f:
        f.write(svg + "\n")
    print("Uloženo", cesta)


def dil(x, y, s, telo, zrcadlo=False):
    """Posune a zvětší díl nakreslený kolem bodu 0,0 (střed dole); čára zůstane stejně silná."""
    return f'<g transform="translate({x},{y}) scale({-s if zrcadlo else s},{s})" stroke-width="{2.6 / s:.2f}">{telo}</g>'


# ---- krajina a obloha ----
def slunce(x, y, r=32, barva=GOLD):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{barva}" stroke="none" opacity=".88"/>'


def mrak(x, y, s=1, barva="#fff"):
    return dil(x, y, s, f'<path d="M-35,12C-57,12 -57,-14 -35,-12C-31,-36 5,-38 11,-18C35,-26 49,8 25,12Z" fill="{barva}"/>')


def dest(x, y):
    return f'<path d="M{x},{y}l-10,24M{x + 26},{y + 8}l-10,24M{x + 52},{y}l-10,24" stroke="{BLUE}" fill="none"/>'


def hvezdy(*body):
    return "".join(f'<circle cx="{x}" cy="{y}" r="2.4" fill="#fff" stroke="none"/>' for x, y in body)


def kopec(y, barva=LOUKA, vlna=26):
    """Pás země přes celou šířku; y = kde zhruba začíná."""
    return f'<path d="M-10,{y + vlna // 2}C160,{y - vlna} 340,{y + vlna} 520,{y}S780,{y - vlna} 910,{y + 6}V370H-10Z" fill="{barva}"/>'


def hory(y, barva=HORY):
    return f'<path d="M-10,{y}C60,{y - 90} 130,{y - 100} 200,{y - 50}C260,{y - 120} 340,{y - 90} 400,{y - 34}C520,{y - 90} 640,{y - 20} 760,{y - 60}S880,{y - 20} 910,{y}V370H-10Z" fill="{barva}"/>'


def voda(y, barva=BLUE):
    """Řeka nebo rybník přes celou šířku dole."""
    vlnky = "".join(f"M{x},{y + d}q12,-9 24,0t24,0" for x, d in ((70, 34), (250, 50), (430, 32), (610, 48), (770, 30)))
    return f'<path d="M-10,{y + 6}C160,{y - 14} 340,{y + 16} 520,{y}S780,{y - 8} 910,{y + 6}V370H-10Z" fill="{barva}"/><path d="{vlnky}" fill="none" stroke="{WHITE}" stroke-width="2.2"/>'


def cesta(x1, y1, x2=None, barva=CESTA):
    """Cesta od dolního okraje (x2) k bodu x1, y1, směrem dál se zužuje."""
    x2 = x1 - 200 if x2 is None else x2
    m = (y1 + 370) / 2
    return (f'<path d="M{x1 - 7},{y1}C{x1 - 10},{m} {x2 + 40},{m - 10} {x2 - 60},370H{x2 + 60}'
            f'C{x2 + 130},{m + 6} {x1 + 24},{m + 14} {x1 + 7},{y1}Z" fill="{barva}" stroke-width="2"/>')


def strom(x, y, s=1, barva=LES):
    return dil(x, y, s, f'<path d="M-6,0L-4,-44H5L7,0Z" fill="{DARKWOOD}"/><path d="M0,-38C-38,-32 -44,-70 -22,-80C-24,-110 20,-116 24,-88C48,-80 42,-36 0,-38Z" fill="{barva}"/>')


def smrk(x, y, s=1, barva="#5f7f4a"):
    return dil(x, y, s, f'<path d="M-4,0V-14H4V0Z" fill="{DARKWOOD}"/><path d="M0,-92L-14,-62H-7L-22,-36H-12L-28,-12H28L12,-36H22L7,-62H14Z" fill="{barva}"/>')


def klas(x, y, s=1):
    zrna = "".join(f'<path d="M0,{-70 - i * 16}q-20,-4 -18,-22q16,4 18,22ZM0,{-70 - i * 16}q20,-4 18,-22q-16,4 -18,22Z" fill="{GOLD}"/>' for i in range(4))
    return dil(x, y, s, f'<path d="M0,0V-140" fill="none" stroke="{DARKWOOD}" stroke-width="4"/>{zrna}<path d="M0,-134q-9,-14 0,-28q9,14 0,28Z" fill="{GOLD}"/>')


def plot(x, y, n=7):
    laty = "".join(f'<path d="M{x + i * 19},{y}V{y - 22}l5,-6l5,6V{y}Z" fill="#c9a37a" stroke-width="1.8"/>' for i in range(n))
    return laty + f'<path d="M{x - 4},{y - 13}H{x + n * 19 - 4}" stroke-width="3"/>'


# ---- stavby ----
def okno(x, y, w=20, h=26, sklo=BLUE):
    return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{sklo}"/>'
            f'<path d="M{x + w / 2},{y}V{y + h}M{x},{y + h / 2}H{x + w}" stroke="{WHITE}" stroke-width="2"/>')


def dum(x, y, s=1, strecha=RED, zed=WHITE, sklo=BLUE):
    """Zděný dům s komínem."""
    return dil(x, y, s, f'<path d="M34,-112V-136H52V-104Z" fill="#a4583f"/><path d="M-80,0V-72H80V0Z" fill="{zed}"/><path d="M-94,-70L-58,-122H58L94,-70Z" fill="{strecha}"/>'
               f'{okno(-62, -50, sklo=sklo)}{okno(-26, -50, sklo=sklo)}{okno(46, -50, sklo=sklo)}<path d="M8,0V-46H34V0Z" fill="{DARKWOOD}"/>')


def chalupa(x, y, s=1, strecha=DARKWOOD, sklo=PAPER):
    """Roubená chalupa pod doškem."""
    tramy = "".join(f"M-70,{-14 - i * 14}H70" for i in range(3))
    return dil(x, y, s, f'<path d="M-70,0V-58H70V0Z" fill="{WOOD}"/><path d="{tramy}" stroke-width="1.6"/><path d="M-86,-56L-54,-116H54L86,-56Z" fill="{strecha}"/>'
               f'{okno(-52, -42, 24, 20, sklo)}<path d="M12,0V-44H38V0Z" fill="{INK}"/>')


def kostel(x, y, s=1, strecha=RED):
    return dil(x, y, s, f'<path d="M-20,0V-62H70V0Z" fill="{WHITE}"/><path d="M-20,-62L-4,-94H58L80,-60Z" fill="{strecha}"/><path d="M8,-14V-38a8,8 0 0 1 16,0V-14ZM38,-14V-38a8,8 0 0 1 16,0V-14Z" fill="{BLUE}"/>'
               f'<path d="M-62,0V-104H-20V0Z" fill="{WHITE}"/><path d="M-68,-102C-62,-124 -54,-128 -41,-150C-28,-128 -20,-124 -14,-102Z" fill="{strecha}"/><path d="M-41,-150V-174M-49,-166H-33" stroke-width="3"/>'
               f'<path d="M-48,-66V-80a7,7 0 0 1 14,0V-66Z" fill="{BLUE}"/><path d="M-50,0V-22a9,9 0 0 1 18,0V0Z" fill="{DARKWOOD}"/>')


def zamek(x, y, s=1, strecha=RED, sklo=BLUE):
    okna = "".join(okno(a, b, 16, 22, sklo) for a in (-130, -98, -66, 50, 82, 114) for b in (-88, -42))
    return dil(x, y, s, f'<path d="M-146,0V-102H146V0Z" fill="{WHITE}"/><path d="M-160,-100L-132,-142H132L160,-100Z" fill="{strecha}"/><path d="M-34,0V-124H34V0Z" fill="{STONE}"/>'
               f'<path d="M-44,-122L0,-164L44,-122Z" fill="{strecha}"/><path d="M-12,-164V-184H12V-164M-16,-184L0,-202L16,-184Z" fill="{GOLD}"/>{okna}{okno(-22, -96, 16, 24, sklo)}{okno(6, -96, 16, 24, sklo)}<path d="M-16,0V-34a16,16 0 0 1 32,0V0Z" fill="{INK}"/>')


def kolo(x, y, r=48):
    """Mlýnské kolo nebo kolo vozu; x, y = střed."""
    p = "".join(f"M{x},{y}L{x + r * math.cos(a):.1f},{y + r * math.sin(a):.1f}" for a in (i * math.pi / 4 for i in range(8)))
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{INK}" stroke-width="{r * .2 + 5:.1f}"/><circle cx="{x}" cy="{y}" r="{r}" fill="none" stroke="{DARKWOOD}" stroke-width="{r * .2:.1f}"/>'
            f'<path d="{p}" stroke="{DARKWOOD}" stroke-width="{max(2.4, r * .1):.1f}"/><circle cx="{x}" cy="{y}" r="{r * .15:.1f}" fill="{INK}"/>')


def mlyn(x, y, s=1, kol=2, strecha=RED):
    """Mlýn s koly po pravé straně."""
    kola = "".join(kolo(158 + i * 104, -8, 46) for i in range(kol))
    return dil(x, y, s, f'<path d="M104,-90H{170 + (kol - 1) * 104}V-78H104Z" fill="{DARKWOOD}"/>{kola}<path d="M-110,0V-98H106V0Z" fill="{WHITE}"/><path d="M-128,-96L-84,-166H80L124,-96Z" fill="{strecha}"/>'
               f'{okno(-84, -72)}{okno(-40, -72)}{okno(60, -72)}<path d="M4,0V-60H42V0Z" fill="{INK}"/>')


def tovarna(x, y, s=1):
    return dil(x, y, s, f'<path d="M52,-60L58,-160H78L84,-60Z" fill="#a4583f"/><path d="M68,-166C60,-190 96,-186 98,-206C128,-214 142,-186 118,-180C104,-176 84,-182 74,-166Z" fill="#a69a8c"/>'
               f'<path d="M-96,0V-66L-56,-92V-66L-16,-92V-66L24,-92V-66H96V0Z" fill="#a4583f"/>{okno(-80, -46, 28, 24)}{okno(-36, -46, 28, 24)}<path d="M30,0V-44H66V0Z" fill="{INK}"/>')


# ---- doprava ----
def vlak(x, y, s=1, vagonu=2):
    def vuz(a):
        return f'<path d="M{a - 78},-14V-62H{a}V-14Z" fill="{RED}"/><path d="M{a - 52},-14V-54H{a - 26}V-14Z" fill="{DARKWOOD}"/><path d="M{a},-20H{a + 12}" stroke-width="4"/><g fill="{INK}"><circle cx="{a - 60}" cy="-8" r="8"/><circle cx="{a - 18}" cy="-8" r="8"/></g>'
    vagony = "".join(vuz(-62 - i * 90) for i in range(vagonu))
    return dil(x, y, s, f'{vagony}<path d="M-50,-14V-84H-8V-52H54V-14Z" fill="{BLUE}"/><path d="M-56,-84H-2V-92H-56Z" fill="{INK}"/>{okno(-40, -74, 22, 20, PAPER)}<path d="M28,-52L24,-86H50L46,-52Z" fill="{INK}"/>'
               f'<path d="M36,-92C28,-116 62,-112 58,-134C92,-146 104,-112 80,-108C64,-104 50,-108 42,-92Z" fill="#a69a8c"/><path d="M54,-14L70,-2H50Z" fill="{RED}"/><g fill="{INK}"><circle cx="-34" cy="-11" r="12"/><circle cx="4" cy="-8" r="9"/><circle cx="34" cy="-8" r="9"/></g>')


def koleje(y):
    return f'<path d="M-10,{y}H910" stroke-width="4"/>'


def parnik(x, y, s=1):
    komin = "".join(f'<path d="M{a},-74L{a + 4},-124H{a + 28}L{a + 26},-74Z" fill="{RED}"/><path d="M{a + 4},-114L{a + 4},-124H{a + 28}L{a + 27},-114Z" fill="{INK}"/>' for a in (-40, 14))
    okenka = "".join(f'<circle cx="{-88 + i * 22}" cy="-46" r="4.5" fill="{BLUE}"/>' for i in range(9))
    return dil(x, y, s, f'{komin}<path d="M-104,-34V-58H104V-34Z" fill="{WHITE}"/><path d="M-76,-58V-76H76V-58Z" fill="{WHITE}"/>{okenka}<path d="M-150,-36H160L136,20H-122C-138,10 -146,-14 -150,-36Z" fill="{INK}"/><path d="M-140,-12H150" stroke="{RED}" stroke-width="6"/>'
               f'<path d="M-108,-58V-140M112,-58V-140M-108,-140L-26,-124M112,-140L42,-124" fill="none"/><path d="M112,-140L138,-133L112,-125Z" fill="{GOLD}"/>')


def vuz(x, y, s=1):
    """Selský vůz se snopy."""
    return dil(x, y, s, f'<path d="M-60,-56C-54,-88 -20,-92 0,-80C24,-94 56,-84 62,-56Z" fill="{GOLD}"/><path d="M-70,-30L-78,-58H78L70,-30Z" fill="{WOOD}"/><path d="M70,-34L118,-30" stroke-width="5"/>{kolo(-42, -20, 18)}{kolo(42, -20, 18)}')


# ---- celá rozvržení ----
def silueta(*dily, barva="#2a2430"):
    """Díly jako tmavý obrys; světla (lucerna, okna, měsíc) nakresli zvlášť až po ní."""
    t = re.sub(r'(fill|stroke)="(?!none)[^"]*"', rf'\1="{barva}"', "".join(dily))
    return f'<g fill="{barva}" stroke="{barva}">{t}</g>'


def deska(barva=WOOD, prkna=4):
    """Deska stolu shora přes celý obraz."""
    h = VYSKA / prkna
    cary = "".join(f"M-10,{h * i:.0f}H910" for i in range(1, prkna))
    leta = "".join(f"M{120 + (i * 260) % 640},{h * i + h * .45:.0f}q60,-9 130,0t120,2" for i in range(prkna))
    return f'<rect x="-10" y="-10" width="930" height="380" fill="{barva}"/><path d="{cary}"/><path d="{leta}" fill="none" stroke-width="1.6" opacity=".45"/>'


def rez_domu(x, y, w, h, *mistnosti, strecha=RED, zed="#e9dcc3"):
    """Dům v řezu, x, y = levý dolní roh. mistnosti: (podíl šířky, barva stěny, díly…); díly kolem x = 0 (střed místnosti), podlaha y = 0."""
    out = f'<path d="M{x - 26},{y - h}L{x + w / 2},{y - h - w * .2:.0f}L{x + w + 26},{y - h}Z" fill="{strecha}"/><rect x="{x - 9}" y="{y - h}" width="{w + 18}" height="{h + 9}" fill="{zed}"/>'
    a = x
    for podil, barva, *dily in mistnosti:
        s = w * podil
        out += (f'<svg x="{a + 4:.1f}" y="{y - h + 9}" width="{s - 8:.1f}" height="{h - 9}" viewBox="{-s / 2 + 4:.1f} {-h + 9} {s - 8:.1f} {h - 9}">'
                f'<rect x="{-s / 2:.1f}" y="{-h}" width="{s:.1f}" height="{h}" fill="{barva}" stroke="none"/>{"".join(dily)}</svg>'
                f'<rect x="{a + 4:.1f}" y="{y - h + 9}" width="{s - 8:.1f}" height="{h - 9}" fill="none"/>')
        a += s
    return out


def ulice(y, *domy):
    """Řada domů zepředu bez mezer: (šířka, výška, zeď, střecha); první začíná u levého okraje."""
    out, x = "", -20
    for w, h, zed, strecha in domy:
        n = max(1, round((w - 20) / 46))
        r = (w - n * 24) / (n + 1)
        okna = "".join(okno(x + r + i * (24 + r), y - h + 24 + p * 62, 24, 34) for i in range(n) for p in range(int((h - 30) // 62)) if p * 62 + 62 < h - 40 or i != n // 2)
        out += (f'<rect x="{x}" y="{y - h}" width="{w}" height="{h}" fill="{zed}"/><path d="M{x - 6},{y - h}L{x + w / 2},{y - h - w * .42:.0f}L{x + w + 6},{y - h}Z" fill="{strecha}"/>{okna}'
                f'<path d="M{x + w / 2 - 14},{y}v-46a14,14 0 0 1 28,0v46Z" fill="{DARKWOOD}"/>')
        x += w
    return out


# ---- lidé, zvířata a věci ----
def postava(x, y, s=1, saty=BLUE, klobouk=True, zena=False):
    """Malá postava bez rysů: nikdy ne podoba skutečného člověka."""
    if zena:
        return dil(x, y, s, f'<path d="M-24,0L-10,-52H10L24,0Z" fill="{saty}"/><path d="M-10,-48H10V-28H-10Z" fill="{WHITE}"/><circle cy="-62" r="11" fill="#e8c39e"/><path d="M-13,-58C-15,-80 15,-80 13,-58L8,-68H-8Z" fill="{RED}"/>')
    kl = f'<path d="M-17,-70H17V-66H-17ZM-9,-70V-82H9V-70Z" fill="{INK}"/>' if klobouk else f'<path d="M-11,-64C-11,-78 11,-78 11,-64Z" fill="{DARKWOOD}"/>'
    return dil(x, y, s, f'<path d="M-10,0V-24H-1V0ZM1,0V-24H10V0Z" fill="{INK}"/><path d="M-14,-20L-12,-52H12L14,-20Z" fill="{saty}"/><path d="M-12,-48L-21,-26M12,-48L21,-26" stroke-width="5"/><circle cy="-62" r="10" fill="#e8c39e"/>{kl}')


def krava(x, y, s=1, barva="#a5673f", zrcadlo=False):
    return dil(x, y, s, f'<path d="M-44,0V-30H-34V0ZM-22,0V-30H-12V0ZM24,0V-30H34V0ZM42,0V-30H52V0Z" fill="{barva}"/><path d="M-54,-28C-58,-66 -44,-70 -20,-68H44C60,-68 62,-40 56,-26C20,-18 -30,-18 -54,-28Z" fill="{barva}"/>'
               f'<path d="M58,-60C70,-52 68,-32 72,-20" fill="none" stroke-width="3"/><path d="M-50,-66L-62,-76L-88,-62L-92,-46L-76,-42L-52,-48Z" fill="{barva}"/><path d="M-66,-76C-74,-82 -76,-90 -72,-96M-56,-74C-54,-84 -48,-90 -42,-92" fill="none" stroke-width="4"/><circle cx="-72" cy="-60" r="2.5" fill="{INK}"/>', zrcadlo)


def ovce(x, y, s=1):
    return dil(x, y, s, f'<path d="M-12,0V-14M-2,0V-14M10,0V-14M18,0V-14" stroke-width="4"/><path d="M-20,-14C-32,-22 -22,-40 -10,-36C-2,-46 14,-44 16,-36C32,-38 34,-16 20,-14Z" fill="{WHITE}"/><ellipse cx="-24" cy="-30" rx="9" ry="7" fill="{INK}"/>')


def kniha(x, y, s=1):
    """Otevřená kniha (matrika, gruntovní kniha, kronika)."""
    radky = "".join(f"M-94,{-78 + i * 15}q12,-6 24,0t24,0t24,-2M20,{-80 + i * 15}q12,-6 24,0t24,0t24,2" for i in range(4))
    return dil(x, y, s, f'<path d="M-118,-6L-110,-108C-70,-120 -30,-114 0,-96C30,-114 70,-120 110,-108L118,-6C74,-18 30,-12 0,6C-30,-12 -74,-18 -118,-6Z" fill="{DARKWOOD}"/>'
               f'<path d="M0,-90C-30,-108 -68,-112 -102,-102L-108,-18C-70,-26 -30,-20 0,-4C30,-20 70,-26 108,-18L102,-102C68,-112 30,-108 0,-90ZM0,-90V-4" fill="{PAPER}"/><path d="{radky}" fill="none" stroke-width="1.6"/>')


def kovadlina(x, y, s=1):
    return dil(x, y, s, f'<path d="M-34,0L-28,-50H28L34,0Z" fill="{WOOD}"/><path d="M-30,-16H30" stroke-width="4"/><path d="M-46,-100H54V-84C36,-82 26,-76 22,-68L30,-58V-50H-26V-58L-16,-68C-20,-78 -30,-82 -46,-84C-66,-82 -84,-86 -96,-94C-80,-100 -64,-100 -46,-100Z" fill="{IRON}"/>'
               f'<path d="M-20,-108L-34,-124M4,-108V-128M28,-108L42,-124" stroke="{GOLD}" stroke-width="4"/>')


def kufr(x, y, s=1):
    return dil(x, y, s, f'<path d="M-9,-36V-46H9V-36" fill="none" stroke-width="4"/><path d="M-28,0V-36H28V0Z" fill="{WOOD}"/><path d="M-16,0V-36M16,0V-36" stroke-width="4" stroke="{DARKWOOD}"/>')


# ---- velké předměty do popředí (x, y = střed dole; výška kolem 280, silnější obrys) ----
def velky(x, y, s, telo, zrcadlo=False):
    return f'<g transform="translate({x},{y}) scale({-s if zrcadlo else s},{s})" stroke-width="{4 / s:.2f}">{telo}</g>'


def zare(x, y, r=180):
    """Světlo kolem lucerny, svíčky nebo ohně; kresli před předmětem."""
    return f'<g stroke="none" fill="{GOLD}"><circle cx="{x}" cy="{y}" r="{r}" opacity=".13"/><circle cx="{x}" cy="{y}" r="{r * .68:.0f}" opacity=".2"/></g>'


def snih(*body):
    return "".join(f'<circle cx="{x}" cy="{y}" r="3.4" fill="#fff" stroke="none"/>' for x, y in body)


def stul(y=292, barva=DARKWOOD):
    return f'<rect x="-10" y="{y}" width="930" height="{380 - y}" fill="{barva}"/>'


def za_oknem(x, y, w, h, *dily, nebe="#9fb6c4"):
    """Okno místnosti s výhledem: díly se kreslí v souřadnicích celé scény a ořežou se."""
    return (f'<svg class="okno" x="{x}" y="{y}" width="{w}" height="{h}" viewBox="{x} {y} {w} {h}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{nebe}" stroke="none"/>{"".join(dily)}</svg>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{INK}" stroke-width="20"/><path d="M{x + w / 2},{y}V{y + h}" stroke="{INK}" stroke-width="15"/>'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="none" stroke="{DARKWOOD}" stroke-width="13"/><path d="M{x + w / 2},{y}V{y + h}" stroke="{DARKWOOD}" stroke-width="9"/>')


def pytel(x, y, s=1):
    return velky(x, y, s, f'<path d="M-86,0C-114,-56 -106,-136 -70,-184H68C106,-136 112,-56 86,0Z" fill="{WHITE}"/><path d="M-70,-184C-82,-210 -88,-230 -80,-248C-42,-236 38,-236 78,-248C86,-230 80,-208 68,-184Z" fill="{WHITE}"/>'
                 f'<path d="M-76,-184H74" stroke="{RED}" stroke-width="11"/><path d="M-2,-180C-8,-156 -24,-146 -34,-136M0,-180C12,-160 20,-148 34,-142" stroke="{RED}" fill="none" stroke-width="6"/>')


def mince(x, y, n=8, s=1):
    """Sloupek n mincí."""
    sloupek = "".join(f'<path d="M-44,{-6 - i * 19}v-14a44,12 0 0 1 88,0v14a44,12 0 0 1 -88,0Z" fill="{GOLD if i % 3 else "#d49a25"}"/>' for i in range(n))
    return velky(x, y, s, sloupek + f'<ellipse cy="{-20 - (n - 1) * 19}" rx="44" ry="12" fill="#f0c55a"/>')


def napis(x, y, text, velikost=40, barva=INK):
    return f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Georgia,serif" font-weight="700" font-size="{velikost}" fill="{barva}" stroke="none">{text}</text>'


def vrata(x, y, s=1, cislo=""):
    c = f'<rect x="-24" y="-256" width="48" height="56" rx="5" fill="{BLUE}"/>' + napis(0, -214, cislo, 42, WHITE) if cislo else ""
    return velky(x, y, s, f'<path d="M-170,0V-236C-90,-300 90,-300 170,-236V0Z" fill="{WHITE}"/><path d="M-104,0V-150C-60,-198 60,-198 104,-150V0Z" fill="{WOOD}"/><path d="M0,0V-186M-70,0V-172M-36,0V-182M36,0V-182M70,0V-172" stroke-width="3"/>'
                 f'<path d="M-102,-138H-8M-102,-50H-8M8,-138H102M8,-50H102" stroke="{IRON}" stroke-width="11"/><circle cx="-16" cy="-96" r="11" fill="none" stroke="{IRON}" stroke-width="6"/><circle cx="16" cy="-96" r="11" fill="none" stroke="{IRON}" stroke-width="6"/>{c}')


def velka_ovce(x, y, s=1):
    return velky(x, y, s, f'<path d="M-58,-70V0M-22,-64V0M56,-64V0M92,-70V0" stroke-width="18"/><path d="M-96,-82C-136,-86 -142,-128 -108,-140C-122,-178 -80,-200 -52,-184C-38,-218 12,-222 30,-196C58,-222 104,-212 110,-180C148,-186 174,-148 154,-122C178,-96 154,-62 122,-72C106,-46 66,-44 50,-64C28,-42 -14,-46 -24,-66C-44,-52 -82,-56 -96,-82Z" fill="{WHITE}"/>'
                 f'<path d="M-46,-146c14,-14 30,-6 28,8M22,-166c14,-14 30,-6 28,8M80,-126c14,-14 30,-6 28,8M0,-104c14,-14 30,-6 28,8" fill="none" stroke-width="3"/><path d="M-118,-176C-92,-174 -78,-146 -88,-116C-98,-80 -126,-66 -146,-76C-168,-88 -164,-120 -156,-144C-150,-164 -138,-176 -118,-176Z" fill="{INK}"/><path d="M-96,-164C-72,-174 -54,-166 -52,-152C-68,-140 -84,-142 -94,-148Z" fill="{INK}"/><circle cx="-131" cy="-132" r="6" fill="{WHITE}" stroke="none"/>')


def lucerna(x, y, s=1):
    return velky(x, y, s, f'<path d="M-46,-210C-46,-296 46,-296 46,-210" fill="none" stroke="{IRON}" stroke-width="9"/><path d="M-58,-174L-26,-218H26L58,-174Z" fill="{IRON}"/><rect x="-50" y="-174" width="100" height="140" fill="#f6d27a"/>{plamen(0, -56, .62)}'
                 f'<path d="M-50,-174V-34M50,-174V-34M-17,-174V-34M17,-174V-34" stroke-width="6"/><path d="M-66,-34H66V0H-66Z" fill="{IRON}"/>')


def plamen(x, y, s=1):
    return f'<g transform="translate({x},{y}) scale({s})"><path d="M0,0C-48,0 -44,-56 0,-118C44,-56 48,0 0,0Z" fill="{RED}"/><path d="M0,-4C-24,-4 -20,-38 0,-66C20,-38 24,-4 0,-4Z" fill="{GOLD}" stroke="none"/></g>'


def velke_kolo(x, y, r=138):
    """Mlýnské kolo zblízka; x, y = střed. Spodek zakryje voda()."""
    t = "".join(f'<circle r="{a}" fill="none" stroke="{INK}" stroke-width="{b + 8}"/><circle r="{a}" fill="none" stroke="{WOOD}" stroke-width="{b}"/>' for a, b in ((r, 22), (r * .65, 10)))
    for i in range(12):
        t += f'<g transform="rotate({i * 30})">' + (f'<rect x="-6" y="{-r + 6}" width="12" height="{r - 6}" fill="{DARKWOOD}" stroke-width="3"/>' if i % 2 == 0 else "") + f'<rect x="-20" y="{-r - 26}" width="40" height="32" fill="{DARKWOOD}"/></g>'
    return velky(x, y, 1, t + f'<circle r="22" fill="{IRON}"/>')


def velka_kovadlina(x, y, s=1):
    return velky(x, y, s, f'<path d="M-52,0L-44,-84H44L52,0Z" fill="{WOOD}"/><path d="M-48,-30H48" stroke="{IRON}" stroke-width="9"/><path d="M-70,-186H92V-160C62,-156 44,-146 38,-130L52,-110V-84H-48V-110L-30,-130C-36,-148 -48,-156 -70,-160C-104,-156 -134,-164 -152,-176C-124,-186 -98,-186 -70,-186Z" fill="{IRON}"/><path d="M-36,-196H60" stroke="{RED}" stroke-width="13"/>'
                 f'<path d="M10,-240L64,-300" stroke-width="18"/><path d="M10,-240L64,-300" stroke="{WOOD}" stroke-width="11"/><path d="M-22,-242L10,-272L36,-242L4,-210Z" fill="#7f8a92"/><path d="M-50,-210L-76,-236M-62,-198L-98,-206M50,-206L84,-222" stroke="{GOLD}" stroke-width="6"/>')


def nuse(x, y, s=1, dite=True):
    """Nůše, případně s dítětem."""
    d = f'<path d="M-62,-176C-66,-250 62,-250 60,-176Z" fill="{RED}"/><circle cy="-206" r="27" fill="#e8c39e" stroke-width="3"/><path d="M-12,-204q5,5 10,0M4,-204q5,5 10,0" fill="none" stroke-width="3"/>' if dite else ""
    return velky(x, y, s, f'<path d="M-104,-168L-78,0H78L104,-168Z" fill="{WOOD}"/>' + "".join(f'<path d="M{-100 + i * 6},{-140 + i * 34}H{100 - i * 6}" stroke-width="3"/>' for i in range(4)) + "".join(f'<path d="M{a},-166L{a * .76:.0f},-2" stroke-width="3"/>' for a in (-70, -35, 0, 35, 70))
                 + f'{d}<path d="M-112,-180H112V-160H-112Z" fill="{DARKWOOD}"/><path d="M-90,-120C-150,-110 -140,-30 -84,-24" fill="none" stroke="{DARKWOOD}" stroke-width="9"/>')


def kolebka(x, y, s=1):
    return velky(x, y, s, f'<path d="M-112,-20Q0,34 112,-20" fill="none" stroke-width="16"/><path d="M-112,-20Q0,34 112,-20" fill="none" stroke="{DARKWOOD}" stroke-width="9"/><path d="M-120,-210C-90,-236 -60,-226 -52,-200L-46,-140H-110Z" fill="{DARKWOOD}"/><circle cx="-34" cy="-146" r="28" fill="#e8c39e"/><path d="M-46,-144q5,5 10,0M-30,-144q5,5 10,0" fill="none" stroke-width="3"/><path d="M-10,-128C20,-176 90,-170 104,-124Z" fill="{WHITE}"/>'
                 f'<path d="M-118,-130H124L92,-14H-86Z" fill="{WOOD}"/><path d="M-36,-92C-20,-116 0,-104 0,-88C0,-104 20,-116 36,-92C36,-70 12,-56 0,-42C-12,-56 -36,-70 -36,-92Z" fill="{RED}"/>')


def mitra(x, y, s=1):
    """Biskupská mitra na polštáři."""
    return velky(x, y, s, f'<path d="M-120,-10C-140,-40 -130,-62 -104,-60H104C130,-62 140,-40 120,-10C80,4 -80,4 -120,-10Z" fill="{RED}"/><path d="M-84,-64C-100,-130 -80,-190 0,-262C80,-190 100,-130 84,-64Z" fill="{WHITE}"/><path d="M-90,-92C-40,-80 40,-80 90,-92L84,-64H-84Z" fill="{GOLD}"/><path d="M-10,-82V-240H10V-82Z" fill="{GOLD}"/><path d="M0,-190V-130M-26,-164H26" stroke="{RED}" stroke-width="9"/>')


def klice(x, y, s=1):
    """Svazek klíčů na kruhu."""
    def k(uhel, d, barva):
        return f'<g transform="translate(0,-196) rotate({uhel})"><path d="M0,40V{d}M0,{d - 12}H30M0,{d - 42}H22" fill="none" stroke-width="22"/><path d="M0,40V{d}M0,{d - 12}H30M0,{d - 42}H22" fill="none" stroke="{barva}" stroke-width="14"/><circle cy="34" r="21" fill="none" stroke-width="20"/><circle cy="34" r="21" fill="none" stroke="{barva}" stroke-width="12"/></g>'
    return velky(x, y, s, f'{k(26, 176, IRON)}{k(-24, 184, "#7f8a92")}{k(2, 200, GOLD)}<circle cy="-216" r="48" fill="none" stroke-width="17"/><circle cy="-216" r="48" fill="none" stroke="{IRON}" stroke-width="9"/>')


def housle(x, y, s=1):
    return velky(x, y, s, f'<g transform="rotate(14 0 -140)"><path d="M-9,-150V-268H9V-150Z" fill="{INK}"/><path d="M-13,-262C-20,-290 18,-298 14,-272L9,-256H-9Z" fill="{DARKWOOD}"/><path d="M-26,-262H26M-24,-276H24" stroke-width="7"/><path d="M0,-186C48,-190 58,-150 44,-124C36,-108 40,-96 54,-82C78,-46 52,0 0,0C-52,0 -78,-46 -54,-82C-40,-96 -36,-108 -44,-124C-58,-150 -48,-190 0,-186Z" fill="#b5622f"/>'
                 f'<path d="M-26,-112C-14,-104 -34,-76 -22,-68M26,-112C14,-104 34,-76 22,-68" fill="none"/><path d="M-20,-62H20" stroke-width="8"/><path d="M-5,-250V-26M5,-250V-26" stroke="{WHITE}" stroke-width="2"/><path d="M-14,-40H14L8,-8H-8Z" fill="{INK}"/></g><path d="M96,-8L-20,-250" stroke-width="9"/><path d="M96,-8L-20,-250" stroke="{WOOD}" stroke-width="4"/>')


def miska(x, y, s=1):
    """Prázdná miska se lžící."""
    return velky(x, y, s, f'<path d="M-124,-104C-124,-40 -76,0 0,0C76,0 124,-40 124,-104Z" fill="{WOOD}"/><ellipse cy="-104" rx="124" ry="34" fill="{DARKWOOD}"/><path d="M34,-104L118,-222" stroke-width="22"/><path d="M34,-104L118,-222" stroke="#c9a37a" stroke-width="14"/><path d="M-92,-52C-60,-34 60,-34 92,-52" fill="none" stroke-width="3"/>')


def truhla(x, y, s=1):
    """Okovaná truhla."""
    return velky(x, y, s, f'<path d="M-130,0V-108H130V0Z" fill="{WOOD}"/><path d="M-130,-108C-130,-168 -96,-178 0,-178C96,-178 130,-168 130,-108Z" fill="{DARKWOOD}"/><path d="M-80,0V-170M80,0V-170M-130,-108H130" stroke="{IRON}" stroke-width="15"/><rect x="-24" y="-126" width="48" height="54" rx="5" fill="{GOLD}"/><path d="M0,-104V-88" stroke-width="9"/>')


def velky_klobouk(x, y, s=1, barva=INK, stuha=RED, vyska=110):
    """Klobouk: nízký (vyska 60) kněžský, vysoký (110) městský."""
    return velky(x, y, s, f'<path d="M-66,-20C-74,{-vyska} -60,{-vyska - 20} 0,{-vyska - 18}C60,{-vyska - 20} 74,{-vyska} 66,-20Z" fill="{barva}"/><path d="M-68,-42C-30,-30 30,-30 68,-42L66,-18H-66Z" fill="{stuha}"/><path d="M-130,-22C-90,-34 -66,-22 0,-20C66,-22 90,-34 130,-22C110,8 -110,8 -130,-22Z" fill="{barva}"/>')


def volska_hlava(x, y, s=1, barva="#a5673f"):
    return velky(x, y, s, f'<path d="M-70,-196C-130,-196 -156,-232 -146,-280C-120,-250 -92,-236 -56,-232ZM70,-196C130,-196 156,-232 146,-280C120,-250 92,-236 56,-232Z" fill="{WHITE}"/><path d="M-66,-190C-104,-190 -132,-172 -138,-150C-112,-134 -84,-140 -62,-156ZM66,-190C104,-190 132,-172 138,-150C112,-134 84,-140 62,-156Z" fill="{barva}"/>'
                 f'<path d="M0,-242C52,-242 78,-214 72,-166C66,-116 58,-88 54,-52H-54C-58,-88 -66,-116 -72,-166C-78,-214 -52,-242 0,-242Z" fill="{barva}"/><path d="M-60,-64C-74,-24 -50,0 0,0C50,0 74,-24 60,-64C40,-88 -40,-88 -60,-64Z" fill="#e8c9a8"/><g fill="{INK}"><ellipse cx="-26" cy="-38" rx="9" ry="7"/><ellipse cx="26" cy="-38" rx="9" ry="7"/><circle cx="-38" cy="-148" r="8"/><circle cx="38" cy="-148" r="8"/></g><path d="M-22,-240C-14,-210 14,-210 22,-240" fill="{DARKWOOD}"/>')


def korbel(x, y, s=1):
    """Korbel piva s pěnou."""
    return velky(x, y, s, f'<path d="M76,-176C150,-176 150,-52 78,-50" fill="none" stroke-width="28"/><path d="M76,-176C150,-176 150,-52 78,-50" fill="none" stroke="{STONE}" stroke-width="20"/><path d="M-84,0L-78,-214H78L84,0Z" fill="{GOLD}"/><path d="M-42,-22V-180M0,-22V-180M42,-22V-180" stroke="#c98f22" stroke-width="12"/><path d="M-94,-196C-116,-226 -84,-256 -58,-240C-44,-272 0,-272 10,-246C34,-268 74,-262 74,-236C106,-240 112,-202 88,-194C70,-176 52,-196 40,-184C20,-168 -4,-190 -16,-180C-40,-158 -72,-176 -94,-196Z" fill="#fff"/>')


def kotel(x, y, s=1):
    """Kotel na trojnožce nad ohněm."""
    return velky(x, y, s, f'<path d="M-126,0L0,-286L126,0M0,-286V-6" fill="none" stroke-width="16"/><path d="M-126,0L0,-286L126,0" fill="none" stroke="{WOOD}" stroke-width="9"/><path d="M0,-280V-190" stroke="{IRON}" stroke-width="6"/>{plamen(-38, 0, .62)}{plamen(38, 0, .62)}{plamen(0, 4, .78)}<path d="M-82,-168C-104,-96 -66,-52 0,-52C66,-52 104,-96 82,-168Z" fill="{INK}"/><ellipse cy="-168" rx="88" ry="19" fill="{IRON}"/><path d="M-78,-166C-70,-218 70,-218 78,-166" fill="none" stroke="{IRON}" stroke-width="7"/>')


def prid(x, y, s=1):
    """Příď parníku zepředu."""
    return velky(x, y, s, f'<path d="M-34,-222L-30,-292H30L34,-222Z" fill="{RED}"/><path d="M-31,-272L-30,-292H30L31,-272Z" fill="{INK}"/><path d="M-84,-190V-226H84V-190Z" fill="{WHITE}"/><g fill="{BLUE}"><rect x="-66" y="-218" width="20" height="16"/><rect x="-32" y="-218" width="20" height="16"/><rect x="12" y="-218" width="20" height="16"/><rect x="46" y="-218" width="20" height="16"/></g>'
                 f'<path d="M-122,-192C-60,-176 60,-176 122,-192C110,-110 60,-30 0,20C-60,-30 -110,-110 -122,-192Z" fill="{INK}"/><path d="M-76,-62C-40,-50 40,-50 76,-62C54,-30 28,-4 0,20C-28,-4 -54,-30 -76,-62Z" fill="{RED}"/><path d="M0,-180V16" stroke="{IRON}"/><path d="M-62,-150V-112M-76,-122C-70,-104 -54,-104 -48,-122" fill="none" stroke="{WHITE}" stroke-width="6"/>')


def vedro(x, y, s=1):
    return velky(x, y, s, f'<path d="M-98,-160C-94,-290 94,-290 98,-160" fill="none" stroke="{IRON}" stroke-width="9"/><path d="M-106,-164L-78,0H78L106,-164Z" fill="{WOOD}"/><path d="M-62,-162L-46,-2M-20,-164L-14,-2M22,-164L16,-2M64,-162L48,-2" stroke-width="3"/><path d="M-100,-128H100M-86,-40H86" stroke="{IRON}" stroke-width="13"/><ellipse cy="-164" rx="106" ry="24" fill="{BLUE}"/><path d="M-50,-166q14,-9 28,0t28,0" fill="none" stroke="{WHITE}" stroke-width="3"/>')


def monstrance(x, y, s=1):
    """Zlatá schránka na ostatky."""
    paprsky = "".join(f'<path d="M-9,-84L0,{-122 if i % 2 else -108}L9,-84Z" transform="translate(0,-186) rotate({i * 22.5})" fill="{GOLD}" stroke-width="3"/>' for i in range(16))
    return velky(x, y, s, f'{paprsky}<circle cy="-186" r="84" fill="{GOLD}"/><circle cy="-186" r="48" fill="{BLUE}"/><path d="M0,-222L9,-197L36,-197L14,-181L22,-155L0,-171L-22,-155L-14,-181L-36,-197L-9,-197Z" fill="{WHITE}" stroke-width="3"/><path d="M-12,-102H12L16,-48H-16Z" fill="{GOLD}"/><circle cy="-74" r="19" fill="{RED}"/><path d="M-70,0C-66,-34 -34,-48 0,-48C34,-48 66,-34 70,0Z" fill="{GOLD}"/>')


def psaci_stroj(x, y, s=1):
    klavesy = "".join(f'<circle cx="{-72 + i * 24 + (r % 2) * 10}" cy="{-62 + r * 21}" r="8.5" fill="{WHITE}" stroke-width="3"/>' for r in range(3) for i in range(7))
    return velky(x, y, s, f'<path d="M-72,-150V-274H72V-150Z" fill="{WHITE}"/><path d="M-52,-250H50M-52,-230H34M-52,-210H46M-52,-190H20" stroke-width="3"/><rect x="-132" y="-174" width="264" height="34" rx="15" fill="{IRON}"/><circle cx="-140" cy="-157" r="16" fill="{INK}"/><circle cx="140" cy="-157" r="16" fill="{INK}"/><path d="M-96,-140H96L108,-82L126,0H-126L-108,-82Z" fill="{INK}"/><path d="M-60,-128H60L68,-98H-68Z" fill="{RED}"/>{klavesy}')


def podkova(x, y, s=1):
    hreby = "".join(f'<circle cx="{a}" cy="{b}" r="7" fill="{INK}" stroke="none"/>' for a, b in ((-80, -72), (-92, -122), (-78, -174), (80, -72), (92, -122), (78, -174)))
    return velky(x, y, s, f'<path d="M-44,-14C-86,-90 -80,-196 0,-200C80,-196 86,-90 44,-14L92,0C148,-104 130,-254 0,-258C-130,-254 -148,-104 -92,0Z" fill="{IRON}"/>{hreby}')


def kalamar(x, y, s=1):
    """Kalamář s brkem."""
    return velky(x, y, s, f'<path d="M10,-92C30,-190 78,-260 128,-292C132,-222 96,-150 24,-92Z" fill="{WHITE}"/><path d="M12,-86C40,-170 76,-230 124,-286M46,-156L84,-178M60,-184L100,-208" fill="none" stroke-width="3"/><path d="M-78,0V-64C-78,-90 -44,-92 -40,-112H40C44,-92 78,-90 78,-64V0Z" fill="{BLUE}"/><ellipse cy="-112" rx="44" ry="13" fill="{INK}"/><path d="M-54,-22V-58" stroke="{WHITE}" stroke-width="7"/>')


def svestky(x, y, s=1):
    def p(a, b):
        return f'<ellipse cx="{a}" cy="{b}" rx="27" ry="34" fill="#5a4a8c"/><path d="M{a - 8},{b - 20}C{a - 16},{b - 4} {a - 14},{b + 10} {a - 6},{b + 20}" fill="none" stroke="#a79ccc"/>'
    return velky(x, y, s, f'<path d="M-130,-150C-60,-190 40,-170 110,-210M-60,-168V-120M0,-172V-100M54,-182V-140" fill="none" stroke="{DARKWOOD}" stroke-width="9"/><path d="M-96,-166C-110,-214 -70,-224 -52,-176ZM20,-176C20,-226 62,-226 60,-186ZM84,-196C108,-170 140,-180 140,-206C124,-226 96,-222 84,-196Z" fill="{LES}"/>{p(-60, -88)}{p(0, -66)}{p(54, -108)}')


def brasna(x, y, s=1):
    """Kožená brašna porodní báby nebo lékaře."""
    return velky(x, y, s, f'<path d="M-46,-168C-46,-242 46,-242 46,-168" fill="none" stroke-width="20"/><path d="M-46,-168C-46,-242 46,-242 46,-168" fill="none" stroke="{WOOD}" stroke-width="12"/><path d="M-96,-168H96C128,-110 134,-50 126,0H-126C-134,-50 -128,-110 -96,-168Z" fill="{DARKWOOD}"/><path d="M-104,-168H104V-146H-104Z" fill="{GOLD}"/><path d="M-120,-92C-60,-74 60,-74 120,-92" fill="none"/><rect x="-18" y="-160" width="36" height="40" rx="4" fill="{GOLD}"/><path d="M-84,-20V-62M84,-20V-62" stroke-width="3"/>')


def buben(x, y, s=1):
    zig = "".join(f"L{-118 + (i + 1) * 39.3:.0f},{-140 if i % 2 else -24}" for i in range(6))
    return velky(x, y, s, f'<path d="M-118,-160V-14C-80,18 80,18 118,-14V-160Z" fill="{BLUE}"/><path d="M-118,-140{zig}" fill="none" stroke="{WHITE}" stroke-width="6"/><path d="M-118,-26C-80,8 80,8 118,-26V-6C80,28 -80,28 -118,-6Z" fill="{RED}"/><path d="M-118,-164C-80,-132 80,-132 118,-164V-140C80,-108 -80,-108 -118,-140Z" fill="{RED}"/><ellipse cy="-164" rx="118" ry="32" fill="{PAPER}"/>'
                 f'<path d="M-96,-262L16,-168M112,-256L-14,-164" stroke-width="15"/><path d="M-96,-262L16,-168M112,-256L-14,-164" stroke="{WOOD}" stroke-width="8"/>')


def velky_kufr(x, y, s=1):
    return velky(x, y, s, f'<path d="M-36,-176V-212H36V-176" fill="none" stroke-width="16"/><path d="M-36,-176V-212H36V-176" fill="none" stroke="{DARKWOOD}" stroke-width="8"/><rect x="-136" y="-178" width="272" height="178" rx="12" fill="{WOOD}"/><path d="M-84,-178V0M84,-178V0" stroke="{DARKWOOD}" stroke-width="22"/><path d="M-136,-116H136"/><rect x="-26" y="-130" width="52" height="28" rx="4" fill="{GOLD}"/><path d="M-20,-76H40V-34H-20Z" fill="{WHITE}" stroke-width="3" transform="rotate(-6)"/>')


def pluh(x, y, s=1):
    return velky(x, y, s, f'<path d="M150,-60L-40,-66L-140,-206M-40,-66L-92,-222" fill="none" stroke-width="24"/><path d="M150,-60L-40,-66L-140,-206M-40,-66L-92,-222" fill="none" stroke="{WOOD}" stroke-width="15"/><path d="M-50,-76C-10,-70 30,-40 66,0H-36C-54,-20 -60,-50 -50,-76Z" fill="{IRON}"/><path d="M62,-62V-14" stroke="{IRON}" stroke-width="13"/>{kolo(136, -36, 30)}')


def uzel(x, y, s=1, barva=RED):
    """Raneček na holi."""
    return velky(x, y, s, f'<path d="M-130,-14L120,-268" stroke-width="18"/><path d="M-130,-14L120,-268" stroke="{WOOD}" stroke-width="10"/><path d="M22,-182C-20,-206 -34,-176 4,-158C-84,-134 -104,-30 -40,-6C20,12 104,4 116,-50C124,-104 82,-146 40,-160C84,-168 78,-206 22,-182Z" fill="{barva}"/><path d="M4,-158C-20,-120 -28,-90 -24,-60M40,-160C54,-124 60,-96 54,-62" fill="none"/><g fill="{WHITE}" stroke="none"><circle cx="-50" cy="-52" r="7"/><circle cx="16" cy="-34" r="7"/><circle cx="78" cy="-58" r="7"/><circle cx="16" cy="-96" r="7"/><circle cx="82" cy="-108" r="7"/></g>')


def stav(x, y, s=1):
    """Tkalcovský stav."""
    nite = "".join(f"M{-84 + i * 14},-214V-96" for i in range(13))
    return velky(x, y, s, f'<path d="M-128,0V-270H-104V0ZM104,0V-270H128V0Z" fill="{WOOD}"/><path d="M-136,-250H136V-226H-136Z" fill="{DARKWOOD}"/><path d="{nite}" stroke="{WHITE}" stroke-width="3"/><path d="M-104,-168H104V-150H-104Z" fill="{DARKWOOD}"/><path d="M-92,-98H92V-16C40,-4 -40,-4 -92,-16Z" fill="{WHITE}"/><path d="M-92,-80H92M-92,-34H92" stroke="{RED}" stroke-width="11"/><path d="M-92,-58H92" stroke="{BLUE}" stroke-width="11"/><path d="M-136,-108H136V-90H-136Z" fill="{DARKWOOD}"/><path d="M-46,-128C-20,-146 24,-146 50,-128C24,-112 -20,-112 -46,-128Z" fill="{GOLD}"/>')


def ozubene_kolo(x, y, r=112, barva=IRON):
    """x, y = střed."""
    zuby = "".join(f'<rect x="-17" y="{-r - 24}" width="34" height="34" transform="rotate({i * 36})" fill="{barva}"/>' for i in range(10))
    return velky(x, y, 1, f'{zuby}<circle r="{r}" fill="{barva}"/><circle r="{r - 34}" fill="#7f8a92"/><circle r="26" fill="{INK}"/>')


def bota(x, y, s=1):
    return velky(x, y, s, f'<path d="M-76,-24V-246H30V-122C40,-84 122,-88 134,-24Z" fill="{DARKWOOD}"/><path d="M-84,-246H38V-212H-84Z" fill="{WOOD}"/><path d="M-84,-26H140V0H-22V-8H-30V0H-84Z" fill="{INK}"/><path d="M-20,-180H26M-20,-154H28M-18,-128H32" stroke="{GOLD}" stroke-width="6"/><path d="M76,-86C84,-66 82,-46 74,-26" fill="none" stroke-width="3"/>')


def kladivka(x, y, s=1):
    """Zkřížené hornické kladívko a mlátek."""
    a = f'<path d="M0,0V-250" stroke-width="22"/><path d="M0,0V-250" stroke="{WOOD}" stroke-width="13"/>'
    return velky(x, y, s, f'<g transform="translate(-86,0) rotate(38)">{a}<path d="M-58,-262H58V-206H-58Z" fill="{IRON}"/></g><g transform="translate(86,0) rotate(-38)">{a}<path d="M-34,-258H40L84,-230L40,-206H-34Z" fill="#7f8a92"/></g>')


def zajic(x, y, s=1):
    return velky(x, y, s, f'<path d="M-52,-176C-92,-236 -84,-292 -64,-290C-42,-286 -34,-232 -30,-184ZM-30,-180C-40,-240 -18,-290 0,-284C18,-276 4,-222 -8,-176Z" fill="#b08a5e"/><path d="M-16,-120C40,-158 104,-104 100,-44C98,-14 80,0 40,0H-60C-66,-22 -44,-30 -30,-32C-52,-60 -46,-96 -16,-120Z" fill="#b08a5e"/><circle cx="104" cy="-28" r="21" fill="{WHITE}"/><path d="M-90,-128C-92,-168 -62,-194 -28,-186C6,-178 12,-140 -4,-116C-24,-92 -80,-96 -90,-128Z" fill="#b08a5e"/><circle cx="-46" cy="-146" r="8" fill="{INK}"/><path d="M-90,-130L-124,-140M-88,-122L-122,-118" stroke-width="3"/><path d="M30,-70C60,-76 78,-50 66,-22" fill="none"/><path d="M-20,0C-24,-20 -10,-30 6,-30" fill="none"/>')


def lokomotiva(x, y, s=1):
    """Lokomotiva zepředu."""
    return velky(x, y, s, f'<path d="M-26,-232L-34,-288H34L26,-232Z" fill="{INK}"/><path d="M-116,-64V-206H-84V-64ZM84,-64V-206H116V-64Z" fill="{INK}"/><circle cy="-146" r="92" fill="{IRON}"/><circle cy="-146" r="66" fill="{INK}"/><path d="M-40,-146H40M0,-186V-106" stroke="{IRON}" stroke-width="7"/><circle cy="-226" r="17" fill="{GOLD}"/><path d="M-130,-72H130V-42H-130Z" fill="{RED}"/><circle cx="-92" cy="-57" r="17" fill="{STONE}"/><circle cx="92" cy="-57" r="17" fill="{STONE}"/><path d="M-96,-42H96L122,0H-122Z" fill="{IRON}"/><path d="M-60,-42L-74,0M-20,-42L-24,0M20,-42L24,0M60,-42L74,0"/>')


def chleb(x, y, s=1):
    """Bochník s ukrojeným krajícem."""
    return velky(x, y, s, f'<path d="M-136,-14C-156,-100 -90,-170 10,-168C96,-166 138,-110 130,-30C126,-4 104,0 60,0H-100C-122,0 -132,-4 -136,-14Z" fill="#b5702f"/><path d="M-76,-128L-46,-94M-26,-150L2,-112M30,-150L52,-116" stroke="#e8c48a" stroke-width="11"/><path d="M34,0C14,-70 40,-128 96,-128C146,-124 158,-62 134,0Z" fill="#b5702f"/><path d="M50,-8C36,-64 56,-112 96,-112C134,-110 142,-58 124,-8Z" fill="{PAPER}"/><g fill="#d8c096" stroke="none"><circle cx="78" cy="-70" r="6"/><circle cx="104" cy="-48" r="7"/><circle cx="98" cy="-86" r="5"/><circle cx="76" cy="-32" r="5"/></g>')


def dzban(x, y, s=1):
    """Džbán a mísa s vodou."""
    return velky(x, y, s, f'<path d="M-36,-214C-96,-206 -98,-108 -44,-96" fill="none" stroke-width="24"/><path d="M-36,-214C-96,-206 -98,-108 -44,-96" fill="none" stroke="{WHITE}" stroke-width="15"/><path d="M-44,-248L52,-248L72,-262L58,-204C96,-160 88,-70 60,-40H-34C-66,-76 -72,-160 -36,-204Z" fill="{WHITE}"/><path d="M-56,-150C-10,-134 40,-134 82,-150" fill="none" stroke="{BLUE}" stroke-width="10"/><circle cx="14" cy="-104" r="13" fill="{RED}"/><path d="M-132,-68C-126,-14 -80,0 0,0C80,0 126,-14 132,-68Z" fill="{STONE}"/><ellipse cy="-68" rx="132" ry="24" fill="{BLUE}"/>')


def svicka(x, y, s=1):
    return velky(x, y, s, f'{plamen(0, -186, .82)}<path d="M-26,-44V-172C-12,-184 14,-184 26,-172V-44Z" fill="{WHITE}"/><path d="M0,-178V-196" stroke-width="5"/><path d="M26,-160C38,-140 34,-120 26,-112" fill="{WHITE}"/><path d="M-84,-46H84C76,-10 46,0 0,0C-46,0 -76,-10 -84,-46Z" fill="{GOLD}"/><path d="M80,-34C124,-44 124,-2 74,-10" fill="none" stroke="{GOLD}" stroke-width="9"/>')


def prsteny(x, y, s=1):
    def p(cx, cy, barva):
        return f'<circle cx="{cx}" cy="{cy}" r="78" fill="none" stroke-width="30"/><circle cx="{cx}" cy="{cy}" r="78" fill="none" stroke="{barva}" stroke-width="22"/>'
    return velky(x, y, s, f'{p(-48, -100, GOLD)}{p(48, -136, "#c98f22")}<path d="M-121,-72A78,78 0 0 0 26,-74" fill="none" stroke="{GOLD}" stroke-width="22"/>')


def venec(x, y, s=1):
    """Svatební věnec se stuhami."""
    listy = "".join(f'<ellipse cy="-92" rx="17" ry="34" transform="translate(0,-156) rotate({i * 24}) rotate(24 0 -92)" fill="{LES if i % 2 else POLE}" stroke-width="3"/>' for i in range(15))
    kvety = "".join(f'<g transform="translate(0,-156) rotate({i * 72}) translate(0,-92)"><circle r="21" fill="{WHITE if i % 2 else RED}"/><circle r="7" fill="{GOLD}" stroke-width="2"/></g>' for i in range(5))
    return velky(x, y, s, f'<path d="M-6,-70C-20,-40 -60,-30 -70,0L-44,-6L-34,10C-26,-20 0,-40 10,-70ZM6,-70C20,-40 60,-30 74,0L46,-6L36,10C28,-20 4,-40 -6,-70Z" fill="{RED}"/>{listy}{kvety}')


def vagon(x, y, s=1):
    """Nákladní vagon s otevřenými dveřmi."""
    return velky(x, y, s, f'<path d="M-180,-52V-236H180V-52Z" fill="{RED}"/><path d="M-196,-232C-100,-276 100,-276 196,-232V-224H-196Z" fill="{INK}"/><path d="M-150,-52V-224M-120,-52V-224M-90,-52V-224M90,-52V-224M120,-52V-224M150,-52V-224" stroke-width="3"/><path d="M-62,-52V-214H62V-52Z" fill="{INK}"/><path d="M-190,-52H190V-34H-190Z" fill="{IRON}"/>{kolo(-116, -24, 26)}{kolo(116, -24, 26)}')


def letadlo(x, y, s=1, barva="#7d8a5a"):
    return dil(x, y, s, f'<path d="M-80,2C-70,-12 40,-18 84,-8L92,-34H106L104,2C60,14 -60,18 -80,2Z" fill="{barva}"/><path d="M-22,2L20,34H40L22,0Z" fill="{barva}"/><path d="M-34,-12C-24,-28 4,-28 12,-14Z" fill="#cfe0ea"/><path d="M-84,-22V24" stroke-width="4"/><circle cx="48" r="10" fill="{BLUE}"/><circle cx="48" r="5.5" fill="{WHITE}" stroke="none"/><circle cx="48" r="2.5" fill="{RED}" stroke="none"/>')


def tezni_vez(x, y, s=1):
    return dil(x, y, s, f'<path d="M-30,0L-6,-120H6L30,0M-24,-30H24M-18,-60H18M-12,-90H12M6,-112L70,0" fill="none" stroke="{INK}" stroke-width="5"/><circle cy="-126" r="17" fill="none" stroke-width="5"/><path d="M34,0V-40H96V0Z" fill="#a4583f"/>')


def kriz(x, y, s=1):
    return dil(x, y, s, f'<path d="M-6,0V-52H-26V-64H-6V-88H6V-64H26V-52H6V0Z" fill="{DARKWOOD}"/>')


DILY = {   # přehled: název, výška podlahy v okně 225 × 180
    "slunce": lambda: slunce(112, 80), "mrak": lambda: mrak(115, 90, 1.3), "dest": lambda: mrak(115, 60, 1, "#a3a8a8") + dest(95, 86),
    "strom": lambda: strom(112, 140), "smrk": lambda: smrk(112, 140, 1.2), "klas": lambda: klas(112, 145, .8), "plot": lambda: plot(48, 130),
    "dum": lambda: dum(112, 140, .9), "chalupa": lambda: chalupa(112, 140), "kostel": lambda: kostel(108, 145, .75), "zamek": lambda: zamek(112, 145, .62),
    "mlyn": lambda: mlyn(74, 130, .44), "kolo": lambda: kolo(112, 90), "tovarna": lambda: tovarna(105, 145, .65), "vlak": lambda: vlak(158, 135, .7, 1),
    "parnik": lambda: parnik(112, 130, .6), "vuz": lambda: vuz(105, 135), "postava": lambda: postava(80, 140) + postava(145, 140, zena=True, saty=GOLD),
    "krava": lambda: krava(118, 135), "ovce": lambda: ovce(112, 125, 1.4), "kniha": lambda: kniha(112, 145, .8), "kovadlina": lambda: kovadlina(120, 145, .85), "kufr": lambda: kufr(112, 130, 1.4),
    # velké předměty do popředí
    "pytel": lambda: pytel(112, 150, .5),
    "mince": lambda: mince(112, 145, 5, .8),
    "vrata": lambda: vrata(112, 150, .45, "7"),
    "velka_ovce": lambda: velka_ovce(112, 150, .5),
    "lucerna": lambda: lucerna(112, 150, .48),
    "velka_kovadlina": lambda: velka_kovadlina(125, 150, .45),
    "nuse": lambda: nuse(112, 150, .5),
    "kolebka": lambda: kolebka(112, 140, .55),
    "mitra": lambda: mitra(112, 150, .5),
    "klice": lambda: klice(112, 150, .5),
    "housle": lambda: housle(112, 150, .48),
    "miska": lambda: miska(112, 150, .6),
    "truhla": lambda: truhla(112, 150, .6),
    "velky_klobouk": lambda: velky_klobouk(112, 140, .75),
    "volska_hlava": lambda: volska_hlava(112, 150, .48),
    "korbel": lambda: korbel(105, 150, .5),
    "kotel": lambda: kotel(112, 150, .48),
    "prid": lambda: prid(112, 140, .46),
    "vedro": lambda: vedro(112, 150, .5),
    "monstrance": lambda: monstrance(112, 152, .46),
    "psaci_stroj": lambda: psaci_stroj(112, 150, .5),
    "podkova": lambda: podkova(112, 150, .5),
    "kalamar": lambda: kalamar(105, 150, .48),
    "svestky": lambda: svestky(112, 150, .6),
    "brasna": lambda: brasna(112, 150, .58),
    "buben": lambda: buben(112, 145, .52),
    "velky_kufr": lambda: velky_kufr(112, 150, .6),
    "pluh": lambda: pluh(112, 150, .6),
    "uzel": lambda: uzel(112, 150, .52),
    "stav": lambda: stav(112, 150, .5),
    "bota": lambda: bota(100, 150, .55),
    "kladivka": lambda: kladivka(112, 150, .5),
    "zajic": lambda: zajic(112, 150, .48),
    "lokomotiva": lambda: lokomotiva(112, 150, .48),
    "chleb": lambda: chleb(112, 140, .65),
    "dzban": lambda: dzban(112, 150, .52),
    "svicka": lambda: svicka(112, 150, .5),
    "prsteny": lambda: prsteny(112, 150, .6),
    "venec": lambda: venec(112, 150, .52),
    "vagon": lambda: vagon(112, 140, .5),
    "letadlo": lambda: letadlo(105, 90),
    "tezni_vez": lambda: tezni_vez(95, 145),
    "kriz": lambda: kriz(112, 140),
}


def prehled():
    sl = 6
    okna = "".join(f'<g transform="translate({i % sl * 225},{i // sl * 180})">{f()}<text x="112" y="170" text-anchor="middle" font-family="sans-serif" font-size="14" stroke="none" fill="{INK}">{n}</text></g>'
                   for i, (n, f) in enumerate(DILY.items()))
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {sl * 225} {-(-len(DILY) // sl) * 180}"><rect width="100%" height="100%" fill="{PAPER}"/>'
            f'<g stroke="{INK}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round">{okna}</g></svg>')


def srovnani(slozka=os.path.join("data", "ilustrace")):
    """Všechny kresby projektu vedle sebe."""
    kresby = []
    for n in sorted(os.listdir(slozka)):
        if n.endswith(".svg"):
            with open(os.path.join(slozka, n), encoding="utf-8") as f:
                t = f.read().replace('id="r"', f'id="r{len(kresby)}"').replace("url(#r)", f"url(#r{len(kresby)})")
            if f'viewBox="0 0 {SIRKA} {VYSKA}"' in t:
                kresby.append((n, t[t.index("<svg"):]))
    sl, w, h = 3, 380, 172
    okna = "".join(f'<g transform="translate({i % sl * w},{i // sl * h})">{t.replace("<svg", "<svg width='360' height='144'", 1)}'
                   f'<text x="4" y="162" font-family="sans-serif" font-size="13">{n}</text></g>' for i, (n, t) in enumerate((n, t.rstrip()) for n, t in kresby))
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -10 {sl * w} {-(-len(kresby) // sl) * h + 10}"><rect x="-10" y="-10" width="100%" height="100%" fill="#fff"/>{okna}</svg>'


if __name__ == "__main__":
    prikazy = {"dily": prehled, "srovnani": srovnani}
    if sys.argv[1:2] and sys.argv[1] not in prikazy or len(sys.argv) < 2:
        sys.exit(__doc__)
    cil = sys.argv[2] if len(sys.argv) > 2 else os.path.join("pracovni", f"kresba_{sys.argv[1]}.svg")
    os.makedirs(os.path.dirname(cil) or ".", exist_ok=True)
    with open(cil, "w", encoding="utf-8", newline="\n") as f:
        f.write(prikazy[sys.argv[1]]() + "\n")
    print("Uloženo", cil)
