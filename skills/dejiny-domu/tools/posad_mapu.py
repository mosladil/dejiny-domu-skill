#!/usr/bin/env python3
"""Doladí posazení kreslené mapy (Státní mapa 1 : 5 000, katastrální mapa) podle hranic dnešních parcel.

  posad_mapu.py <klic> [<klic> …]

Proč: mapa posazená jen podle rohů listu sedí o 1–6 m vedle, u nejstarších vydání nejvíc. Hranice parcel se
za desítky let většinou nezměnily, takže se mapa dá posunout, aby se její čáry s nimi kryly.
Vstup: vyrezy/cas_<klic>.jpg (z dum_v_case.py zarovnej) a rámec z data/web.json → mapy_v_case. Parcely v rámci
stáhne ze služby ČÚZK (elipsa.parcely_kn), všechny, ne jen parcelu domu.
Výstup: o kolik mapa nesedí, dvojice bodů pro opravu a kontrolní obrázek pracovni/posad_<klic>.jpg s hranicemi
VŠECH parcel (na jedné parcele posun není nápadný). Do dat nezapisuje.
Jen pro kreslené mapy: na leteckých snímcích čáry nejsou hranice. Potřebuje opencv-python a numpy.
"""
import json
import os
import sys

try:
    import cv2
    import numpy as np
except ImportError:
    cv2 = np = None

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import elipsa


def main(a):
    if not a or a[0].startswith("-"):
        print(__doc__)
        return
    if cv2 is None:
        sys.exit("Chybí knihovny: python3 -m pip install opencv-python numpy")
    r = json.load(open("data/web.json", encoding="utf-8-sig"))["mapy_v_case"]
    px, k, (e0, n0) = r["px"], r["px"] / r["sirka_m"], r["stred"]
    s, m2 = px / 2, r["sirka_m"] / 2
    parcely = [np.array([((e - e0) * k + s, (n0 - n) * k + s) for e, n in poly]) for _jm, _ku, poly in elipsa.parcely_kn([e0 - m2, n0 - m2, e0 + m2, n0 + m2])]
    body = []   # body po 3 px na hranicích parcel v rámci
    for q in parcely:
        q = np.vstack([q, q[:1]])
        for u, v in zip(q[:-1], q[1:]):
            n = max(2, int(np.hypot(*(v - u)) / 3))
            body += [u + (v - u) * t for t in np.linspace(0, 1, n, endpoint=False)]
    body = np.unique(np.round(body), axis=0)
    body = body[((body > px * .025) & (body < px * .975)).all(1)]
    sc = np.array([.001, .001, 1, .001, .001, 1])

    def kam(p, q=body):
        x, y = q[:, 0] - s, q[:, 1] - s
        return np.stack([x * (1 + p[0]) + y * p[1] + p[2] + s, x * p[3] + y * (1 + p[4]) + p[5] + s], 1).astype(np.float32)

    for klic in a:
        im = cv2.imread(f"vyrezy/cas_{klic}.jpg")
        if im is None:
            print(f"{klic}: chybí vyrezy/cas_{klic}.jpg (dum_v_case.py zarovnej)")
            continue
        g = im.max(2)   # nejsvětlejší kanál: hnědé vrstevnice skoro zmizí, černá kresba zůstane
        d = cv2.subtract(cv2.medianBlur(g, 61), g)
        cary = cv2.erode((d > max(35, np.percentile(d, 90) * .8)).astype(np.uint8), np.ones((3, 3), np.uint8)) * 255
        dist = np.minimum(cv2.distanceTransform(255 - cary, cv2.DIST_L2, 5), 60).astype(np.float32)

        def val(p):
            q = kam(p)
            return cv2.remap(dist, q[:, 0:1], q[:, 1:2], cv2.INTER_LINEAR, borderValue=60).ravel()

        def skore(p):
            return np.minimum(val(p), 12).mean()

        m = int(10 * k)   # hledá posun do 10 m
        _, dx, dy = min((skore([0, 0, x, 0, 0, y]), x, y) for x in range(-m, m + 1, 3) for y in range(-m, m + 1, 3))
        p = np.array([0, 0, dx, 0, 0, dy], float)
        for t in (8, 8, 8, 5, 5, 5, 3, 3, 3, 3, 2, 2, 2, 2, 2, 2):   # postupně přísnější, odlehlé čáry váží méně
            v = val(p)
            j = np.stack([(val(p + np.eye(6)[i] * sc[i]) - val(p - np.eye(6)[i] * sc[i])) / 2 for i in range(6)], 1)
            w = 1 / (1 + (v / t) ** 2) ** 2
            krok = np.linalg.solve((j * w[:, None]).T @ j + np.eye(6) * 1e-3, -(j * w[:, None]).T @ v)
            cena = lambda q: np.log1p((val(q) / t) ** 2).mean()
            for f in (1, .5, .25, .1):
                if cena(p + krok * sc * f) < cena(p):
                    p = p + krok * sc * f
                    break
        rohy = np.array([[s, s], [0, 0], [px, 0], [0, px], [px, px]], float)
        o = (kam(p, rohy) - rohy) / k
        v = val(p)
        print(f"{klic}: posun středu {np.hypot(*o[0]):.1f} m, rohů {np.hypot(*o[1:].T).round(1).tolist()} m; "
              f"do 1 m od čáry {100 * (v < k).mean():.0f} % hranic (před {100 * (val(np.zeros(6)) < k).mean():.0f} %)")
        A = np.float32([[1 + p[0], p[1], p[2] + s - s * (1 + p[0] + p[1])], [p[3], 1 + p[4], p[5] + s - s * (1 + p[3] + p[4])]])
        ven = cv2.warpAffine(im, A, (px, px), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP, borderValue=(218, 230, 236))
        for q in parcely:
            cv2.polylines(ven, [np.int32(q)], True, (0, 0, 255), 2)
        cv2.imwrite(f"pracovni/posad_{klic}.jpg", ven)
        print("  správný bod rámce [x, y] → kde ho dnešní zarovnání kreslí [x, y], px:", json.dumps(np.hstack([rohy, kam(p, rohy)]).round(1).tolist()))


if __name__ == "__main__":
    main(sys.argv[1:])
