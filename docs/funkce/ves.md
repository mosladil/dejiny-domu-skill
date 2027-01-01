# Ves a mapy

[← Všechny funkce](../../README.md#co-je-navíc)

## Dům v čase

Všechny mapy a letecké snímky domu natočené a zvětšené do jednoho rámce kolem domu. Posuvníkem, šipkami nebo klávesami ← → se
prochází od stabilního katastru po dnešek, sousední mapy se prolnou. Čárkovaně je obrys dnešní parcely. Přepínač ukáže jen letecké
snímky, nebo jen mapy a plány. Dvě mapy jdou porovnat vedle sebe s posuvnou hranou.

<table><tr>
<td><img src="../fork_cas_vychozi.jpg" alt="Dům v čase: letecký snímek z roku 1952 v rámci kolem domu, vpravo rok, přepínač, posuvník a řada roků"></td>
<td><img src="../fork_cas_porovnani.jpg" alt="Porovnání vedle sebe: vlevo snímek z roku 1952, vpravo ortofoto 2023, mezi nimi posuvná hrana"></td>
</tr><tr>
<td>Jedna mapa v rámci kolem domu, ovládání na jednom místě</td>
<td>Porovnání dvou let vedle sebe, hranou se táhne kdekoli v obrázku</td>
</tr></table>

- **Na webu:** Obec a mapy → Staré mapy.
- **Řekněte asistentovi:** „Zarovnej staré mapy do Domu v čase.“
- **Potřebuje:** číslo dnešní parcely a mapy zarovnané nástrojem `dum_v_case.py`. Postup je v `reference/data.md`.

## Přesnější posazení mapy

Státní mapa posazená podle rohů listu sedí i o několik metrů vedle. Nástroj ji porovná s hranicemi všech dnešních parcel
v okolí, řekne, o kolik je vedle, a nakreslí kontrolní obrázek.

- **Řekněte asistentovi:** „Zkontroluj, jestli mapy v Domě v čase sedí.“
- **Potřebuje:** mapy v Domě v čase a knihovny opencv-python a numpy. Jen kreslené mapy, ne letecké snímky.

## Ves ve 3D

Model celé vsi podle císařského otisku stabilního katastru, kterým jde v prohlížeči otáčet. Přepíná se mezi vsí v daném roce, starou
mapou a dneškem, posuvníkem se vrstvy prolnou. Kliknutí na dům nebo na jeho číslo ukáže číslo, materiál a co na místě stojí teď.

<table><tr>
<td><img src="../../skills/dejiny-domu/model3d/docs/model.jpg" alt="3D model vymyšlené vsi: náves s rybníkem, domy, zahrady a pole"></td>
<td><img src="../../skills/dejiny-domu/model3d/docs/mapa.jpg" alt="Stejná ves s vrstvou staré mapy, domy jsou průhledné"></td>
</tr><tr>
<td>Ves kolem roku 1840</td>
<td>Stará mapa pod průhlednými domy</td>
</tr></table>

*Obrázky jsou z ukázky Vzorov. Ves, domy i mapa jsou vymyšlené.*

U rovinaté vsi jde zvýraznit kopce, stránka pak sama řekne, kolikrát a jaký je skutečný rozdíl výšek.

- **Na webu:** stránka Ves ve 3D s menu jako všude jinde, z domů na ni vede tlačítko.
- **Řekněte asistentovi:** „Udělej 3D model naší vsi.“
- **Potřebuje:** půdorysy a čísla domů. Asistent je připraví z map a vy je potvrdíte, to je hlavní práce. Blender není potřeba.
  Návod: [`model3d/README.md`](../../skills/dejiny-domu/model3d/README.md).

## Letecké snímky 1965–2002

Návod, jak získat černobílé měřické snímky z těchto let. Od roku 2021 je vydává Zeměměřický úřad místo VGHMÚř.

- **Řekněte asistentovi:** „Jak získám letecký snímek domu ze 70. let?“
- **Potřebuje:** objednávku, kterou podáte sami.

### Zdroje obrázků

Mapy a letecké snímky z ukázkového projektu ukazují Holašovice, kapli na návsi. Pozemkový katastr – Ústřední archiv zeměměřictví
a katastru; snímek 1952 – Historická ortofotomapa © CENIA 2010 a © GEODIS BRNO, spol. s r.o. 2010, Podkladové letecké snímky poskytl
VGHMÚř Dobruška, © MO ČR 2009; ortofoto 2023 – ČÚZK, licence CC BY 4.0. Obrázky jsou oříznuté a zmenšené.
