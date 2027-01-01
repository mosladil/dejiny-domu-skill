import sys; sys.path.insert(0, "tools")
from kresba import *
uloz("kovarna.svg", scena("Kovadlina v ohni výhně", zare(450, 200, 260) + velka_kovadlina(450, 330, 1), nebe="stena", kompozice="detail"))

# plátno vybělené na louce: pruhy rozložené v trávě
platno = "".join(f'<path d="M{x},{y}l150,-34l34,12l-150,36Z" fill="{WHITE}"/>' for x, y in ((470, 276), (545, 300), (620, 326)))
uloz("tkadlec.svg", scena("Chalupa na konci vsi a plátno rozložené na louce", mrak(620, 62, .9), hory(196), kopec(206), smrk(70, 262, 1.1), smrk(118, 274, .9),
     chalupa(270, 290, 1.35), kopec(292, POLE, 10), platno, postava(430, 322, 1.15), postava(800, 300, 1.1, saty=RED, zena=True), nebe="den", kompozice="krajina"))

okna = "#f0c55a"
uloz("svetlo.svg", scena("Náves v zimě a lidé pod první lampou", hvezdy((80, 50), (190, 90), (310, 40), (620, 70), (760, 40), (850, 96)),
     dum(150, 268, 1.15, sklo=okna), dum(740, 268, 1.2, strecha=DARKWOOD, sklo=okna), kopec(262, WHITE, 8), zare(450, 92, 170),
     f'<path d="M444,300V84H456V300Z" fill="{DARKWOOD}"/><path d="M420,86L450,58L480,86Z" fill="{IRON}"/><circle cx="450" cy="100" r="17" fill="{GOLD}"/>',
     postava(340, 322, 1.25), postava(392, 332, 1.2, saty=RED, zena=True), postava(520, 330, 1.25, saty=DARKWOOD), postava(572, 320, .85, saty=LES, klobouk=False),
     snih((60, 150), (230, 120), (300, 200), (420, 40), (540, 150), (610, 210), (690, 110), (830, 170)), nebe="noc", kompozice="lide"))

# obrázek na úvod (vyrezy/kovarna_navsi.jpg): stejné díly, vyšší obraz
uloz("naves.svg", scena("Kovárna na návsi", slunce(770, 60), mrak(180, 60), mrak(560, 40, .8), hory(176), kopec(200), kostel(660, 232, .8), strom(520, 246, .8), strom(850, 262, 1.1),
     kopec(244, POLE, 12), cesta(600, 238, 520), dum(270, 306, 1.6), kovadlina(480, 330, .75), postava(545, 334, 1.15, klobouk=False), krava(740, 322, .8), nebe="den", kompozice="krajina"))
