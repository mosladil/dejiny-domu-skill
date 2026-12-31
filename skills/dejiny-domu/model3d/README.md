# 3D model vsi podle staré mapy

Stránka, na které jde otáčet celou vsí tak, jak ji zachytil stabilní katastr. Hodí se k webu o dějinách domu: host
hned vidí, kde dům stál, z čeho byl a co je na jeho místě dnes. Model běží v prohlížeči (three.js), Blender ani jiný
3D program není potřeba.

Obrázky jsou z ukázky **Vzorov**. Ves, domy i čísla jsou vymyšlené.

| | |
|---|---|
| ![Celá ves ve 3D](docs/model.jpg) | ![Stará mapa přes model](docs/mapa.jpg) |
| Ves kolem roku 1840 | Stará mapa, domy zprůhlední |
| ![Karta domu po kliknutí](docs/karta.jpg) | ![Dnešní budovy a obrysy starých domů](docs/dnes.jpg) |
| Kliknutí na dům | Dnešní budovy a obrysy starých domů |

## Vyzkoušení

Stačí Python 3:

```
python3 -I sestav.py vzor /tmp/vzorov
```

Pak otevřete `/tmp/vzorov/index.html` dvojklikem.

## Na web projektu

```
python3 -I sestav.py <složka s ves.json> <projekt>/web/public/model --web
```

Stránku `/model/` pak vykreslí web sám, s hlavičkou a menu jako ostatní stránky. Do menu ji přidá `web.json` → `menu.navic`:
`{"url": "/model/", "nazev": "Ves ve 3D", "popis": "otáčecí model vsi", "skupina": 3}`. Tlačítko „Ukázat dům ve 3D“ na stránky
domů dá `doplnky/model_3d.astro` (zkopírovat do `web/src/doplnky/`). Kdo měl model na webu dřív jako samostatnou stránku,
spustí jen tenhle příkaz: starý `index.html` ve složce smaže a adresy s `#cp=` platí dál.

## Co model umí

- **Pohledy** na tlačítko a volné otáčení. Místo, které chytíte nebo na které přibližujete, zůstává na obrazovce stát.
- **Tři vrstvy:** ves v daném roce, stará mapa a dnešek. Posuvníkem se prolínají.
- **Kliknutí na dům nebo na jeho číslo** ukáže číslo, materiál, rozměry a co na místě stojí dnes.
- **Odkaz na dům:** adresa modelu s `#cp=5` přiletí k domu a otevře jeho kartu, `#cp=1,8` zvýrazní víc domů najednou.
  Hodí se do příběhů: „dvůr číslo 5“ vede rovnou na místo ve vsi. Stejně fungují tlačítka skupin, třeba dvory jednoho rodu;
  odkaz na celou skupinu je `#cp=<klíč skupiny>`.
- **Značka místa**, například zaniklé chalupy.
- Ovládání myší, dotykem i klávesnicí (šipky, + a −).

## Vlastní ves

Všechno je v jednom souboru `ves.json`. Nejrychlejší je zkopírovat složku `vzor/` a data v ní vyměnit. Souřadnice jsou
v metrech od středu modelu: x na východ, y na sever, z výška.

| Pole | Co to je |
|---|---|
| `nazev`, `rok`, `nase` | nadpis, rok mapy, číslo hlavního domu (jeho štítek je vidět pořád) |
| `uvod`, `vysvetleni`, `zpet` | texty stránky; `zpet` = `{url, text}` odkazu zpátky na web |
| `teren` | výšky v centimetrech po řádcích od severozápadu: `n` × `n` bodů po `krok` metrech, `sirka` = (n − 1) × krok |
| `prevyseni` | nepovinné: kolikrát zvětšit kopce, třeba `2.5` (1 až 5, bez něj skutečné výšky). Data nechte skutečná, zvětší je až prohlížeč. Větu o zvětšení a skutečný rozdíl výšek stránka připíše sama. |
| `stavby` | `id`, `cp`, `jiste` (číslo je jisté), `material` (`zdivo` / `dřevo` / `neuvedeno`, když ho mapa neříká), `krytina` (nepovinné: `došky` výchozí, `tašky` = městský dům s omítkou a řadami oken) a `podlazi` (jen s taškami), `druh` (`obytná`, `stodola`, `hospodářská`, `malá`), `dily` |
| `dily` | obdélníky půdorysu: `c` střed, `L` délka, `W` šířka, `smer` = kam míří přední štít (stupně od severu po směru hodin), `dvur` = `vlevo` / `vpravo` při pohledu tím směrem. Výšky se dopočítají z terénu. |
| `pohledy` | tlačítka: `nazev`, cíl `c`, azimut `a`, výška nad obzorem `e`, vzdálenost `d`, šířka záběru `s`. První je úvodní. |
| `plochy`, `cesty`, `potoky`, `rybniky` | z nich se namaluje zem; druh plochy: `pole`, `louka`, `pastvina`, `zahrada`, `ves`, `cesta`, `voda` |
| `karta` | nepovinné: věta pod kartou domu, co je z mapy a co odhad (jiná mapa než stabilní katastr) |
| `zeme` | nepovinné: vlastní čtvercový obrázek země místo malované |
| `stromy`, `ploty`, `krizky`, `socha` | nepovinné doplňky |
| `dnes` | nepovinné: dnešní budovy `id`, `cp`, `podlazi`, obrys `p`, otvory `diry`, `evid` = číslo evidenční |
| `vrstvy` | nepovinné: `mapa` a `dnes`, každá má `nazev`, `popis` a buď `obrazek` (čtverec stejný jako model), nebo `kresba`; `budovy: true` ukáže dnešní budovy |
| `misto` | nepovinné: značka místa `p`, `text` a `pohled` (klíč z `pohledy`): jeho tlačítko značku zapne a přiletí k ní, podruhé ji vypne. Bez `pohled` je to jen přepínač s popisem `tlacitko` |
| `domy` | nepovinné: podle čísla domu `text` a `odkaz` {`url`, `text`} na kartu a `jmeno` ke štítku vybraného domu a do nadpisu karty („Číslo 5 – U Nováků“) |
| `skupiny` | nepovinné: tlačítka, která zvýrazní víc domů: `nazev`, `cp` (seznam čísel), `text` a `odkaz` na kartu |

`sestav.py` data zkontroluje a chyby vypíše česky.

**Rovinatá ves:** rozdíl pár desítek metrů na kilometru není v modelu poznat a šikmý úvodní pohled s oříznutými okraji pak působí,
jako by plocha ležela nakřivo. Pomůže `prevyseni` 2 až 2,5 a úvodní pohled rovně od jihu na celý čtverec i s bočním řezem
(`a: 180`, `e: 30`, `d` asi 1,6 × a `s` 1,1 × `sirka`). U kopcovité vsi nechte výšky skutečné.

## Odkud vzít podklady

| Co | Kde (Česko) |
|---|---|
| půdorysy, materiál, pole a cesty | císařský otisk stabilního katastru, Archiv ČÚZK (žlutá = dřevo, růžová = zdivo) |
| čísla domů | indikační skica |
| usazení do souřadnic | pozemkový katastr nebo dnešní katastrální mapa, společné body staré a nové mapy |
| terén | výškopis DMR 5G, ČÚZK |
| dnešní budovy | RÚIAN, vrstva StavebniObjekt |
| letecký snímek | ortofoto ČÚZK |

Mapu, snímek a data vždy citujte a řiďte se podmínkami zdroje (`reference/podminky.md` ve skillu).

**Usazení mapy a přečtení půdorysů modul nedělá.** To je hlavní práce: připraví ji asistent a každý půdorys je potřeba
porovnat s mapou. Čtení čísel ze skici rozhoduje člověk, nejisté dostane `jiste: false` a v modelu otazník.

## Co je doložené a co domyšlené

Z mapy je půdorys, materiál, voda, cesty a pole. Výšky, střechy, okna, účel staveb, ploty a stromy si model domýšlí.
Stránka to říká v oddílu „Co je z mapy a co je domyšlené“ a na kartě domu. Tyto věty nemažte.

Shoda místa neznamená stejný dům. Karta proto říká jen, co na místě stojí dnes, ne že jde o tutéž stavbu.

## Úpravy a testy

- `src/` je kód prohlížeče, `dist/` jeho zabalená podoba. Po změně `src/`: `THREE=… ROLLDOWN=… sh zabal.sh`.
- `node test/test.mjs file:///…/index.html <složka na snímky>` projde stránku v Chromu na počítači i mobilu: vrstvy,
  klikání, otáčení. Cestu k jinému Chromu dejte do proměnné `CHROME`.
- `foto.mjs` vyfotí pohledy s měkkými stíny (`dist/foto.js`). První obrázek `ves_celek.jpg` stránka ukáže tam, kde 3D nejde.
  Do složky modelu nejdřív zkopírujte `foto.html` a `dist/foto.js`, po vyfocení je zase smažte.
- `doplnky/tehdy_a_dnes.astro` je porovnání staré mapy s dneškem posuvnou hranou na stránku Obec. Zkopírujte ho do
  `web/src/doplnky/` a vedle něj dejte `tehdy_a_dnes.json` (co v něm má být, je napsáno na začátku souboru).
- `vzor/vytvor_vzor.py` znovu vyrobí ukázkovou ves.

Součástí je three.js (licence MIT, `dist/three_LICENSE.txt`).
