# Dějiny domu – fork mosladil

Upravená verze skillu [vzoha/dejiny-domu-skill](https://github.com/vzoha/dejiny-domu-skill) (autor Vojtěch Žoha), se kterým
AI asistent hledá v archivech dějiny domu a staví z nich web. Tady je popsané **jen to, co je v tomto forku navíc**.
Co skill umí, co k němu potřebujete a jak zachází s archivy a soukromím, je v
[README originálu](https://github.com/vzoha/dejiny-domu-skill#readme).

**Aktuální verze: 0.22.0+mos.14 (prosinec 2026; fork nad 0.22.0, viz [FORK.md](FORK.md)).** Změny po verzích jsou ve
[vydáních](https://github.com/mosladil/dejiny-domu-skill/releases), původ každé změny ve [FORK.md](FORK.md).

> Obrázky níže jsou z ukázkového projektu, jeho data jsou v [`docs/ukazka`](docs/ukazka/README.md) a jdou vyzkoušet.
> Dům, lidé a události jsou vymyšlení, mapy a letecké snímky jsou skutečné
> (Holašovice, kaple na návsi). Zdroje: pozemkový katastr – Ústřední archiv zeměměřictví a katastru; snímek 1952 –
> Historická ortofotomapa © CENIA 2010 a © GEODIS BRNO, spol. s r.o. 2010, Podkladové letecké snímky poskytl VGHMÚř
> Dobruška, © MO ČR 2009; ortofota 2000–2023 – ČÚZK, rok snímku, licence CC BY 4.0. Obrázky jsou oříznuté a zmenšené.

## Dům v roce

Barevný pás na stránce domu ukazuje, komu dům patřil a jak dlouho, stejná barva je jedna rodina. Posuvníkem se vybere rok
a pod ním je, kdo tehdy dům držel, kdo v něm žil a kolik mu bylo, sčítání lidu, události a nejbližší mapa
(`tools/dum_v_roce.py`). Co není doložené, zůstane jako „nevíme“. Na rok jde poslat odkaz.

<img src="docs/fork_rok.jpg" alt="Dům v roce 1880: pás držitelů podle rodin, posuvník, seznam pěti obyvatel s věkem, sčítání, události a výřez staré mapy">

## Stránka každého člověka

Každý, kdo v domě žil, má vlastní stránku: krátké vyprávění, údaje ze zápisů, rodiče, sourozence, manžela a děti
s odkazy a prameny. Jména na celém webu na ni vedou. Stránka domu je díky tomu kratší a dlouhé seznamy pramenů
jsou sbalené.

<img src="docs/fork_clovek.jpg" alt="Stránka Marie Svobodové: kdo to byla, údaje ze zápisů a tabulka rodiny s odkazy">

## Dnes před lety a příběhy

Úvod připomene, co se v domě nebo ve vsi stalo v tyto dny (`tools/vyroci.py`). Vybírá jen doložené události s celým
datem. Z kapitol příběhu domu vede odkaz rovnou na Dům v roce.

<table><tr>
<td><img src="docs/fork_dnes.jpg" alt="Úvod webu s blokem Dnes před 125 lety: živý betlém v kovárně"></td>
<td><img src="docs/fork_pribeh.jpg" alt="Příběh domu, pod každou kapitolou odkaz Dům v roce"></td>
</tr><tr>
<td>Výročí na úvodu</td>
<td>Kapitoly příběhu s odkazem na rok</td>
</tr></table>

## Přehledné menu

Stránky jsou v menu ve čtyřech rozbalovacích skupinách (Příběhy, Dům a lidé, Obec a mapy, Prameny) a u každé je napsané,
k čemu slouží. Skupina, ve které zrovna jste, je podtržená. Na mobilu se tytéž skupiny rozbalují pod sebou. Podoba menu
je převzatá ze skillu rodokmen.

<table><tr>
<td width="68%"><img src="docs/fork_menu.jpg" alt="Menu na počítači s rozbalenou skupinou Dům a lidé"></td>
<td><img src="docs/fork_menu_mobil.jpg" alt="Totéž menu na mobilu"></td>
</tr><tr>
<td>Na počítači</td>
<td>Na mobilu</td>
</tr></table>

## Dům v čase

Všechny mapy a letecké snímky domu natočené a zvětšené do jednoho rámce kolem domu (`tools/dum_v_case.py`).
Posuvníkem, šipkami nebo klávesami ← → se prochází od stabilního katastru po dnešek, sousední mapy se prolnou.
Čárkovaně je obrys dnešní parcely. Přepínač ukáže jen letecké snímky, nebo jen mapy a plány. Dvě mapy jdou porovnat
vedle sebe s posuvnou hranou. Ovládání je vedle mapy, ta se zvětší na výšku okna.

<table><tr>
<td><img src="docs/fork_cas_vychozi.jpg" alt="Dům v čase: letecký snímek z roku 1952 v rámci kolem domu, vpravo rok, přepínač, posuvník a řada roků"></td>
<td><img src="docs/fork_cas_porovnani.jpg" alt="Porovnání vedle sebe: vlevo snímek z roku 1952, vpravo ortofoto 2023, mezi nimi posuvná hrana"></td>
</tr><tr>
<td>Jedna mapa v rámci kolem domu, ovládání na jednom místě</td>
<td>Porovnání dvou let vedle sebe, hranou se táhne kdekoli v obrázku</td>
</tr></table>

## Jména a Statistiky

Stránky převzaté ze skillu rodokmen ([PR #237 a #243](https://github.com/sarsonj/rodokmen-skill/pulls), autor arcao)
a přepočítané pro lidi, kteří v domě žili (`tools/lide.py`, `data/lide.json`). Jaká jména se v domě dávala dětem, kolik
se jich narodilo, kolik žen tu rodilo, v kolika letech lidé umírali a čím se živili. Ke každé části může být výklad,
co čísla znamenají. Když se číslo domu přestěhovalo na jiný pozemek, má každý dům vlastní stránky s přepínačem.

<table><tr>
<td><img src="docs/fork_jmena.jpg" alt="Stránka Jména: nejčastější mužská a ženská jména s počty a barvou rodiny"></td>
<td><img src="docs/fork_statistiky.jpg" alt="Stránka Statistiky: počty lidí, narozených dětí, matek a úmrtí, tabulka rodin"></td>
</tr><tr>
<td>Jména podle rodin, s výkladem</td>
<td>Statistiky domu, přepínač mezi starým a novým domem</td>
</tr></table>

## Karta člověka a texty

Karta obyvatele na stránce domu je krátké vyprávění. Údaje jsou na stránce člověka: nejdřív podoba jména v zápisech, pak
narození, svatby, děti a úmrtí. V textech jde zvýraznit **důležité** místo. Pravidla „Příběh a fakta“ (`reference/texty.md`)
drží vyprávění bez řady přesných dat a `kontrola.py` upozorní na odstavec, kde jich je moc.

<img src="docs/fork_dum.jpg" alt="Stránka domu: časová osa se zvýrazněnými jmény, tabulka držitelů a krátké karty obyvatel">

## Ves ve 3D

Model celé vsi podle císařského otisku stabilního katastru, kterým jde v prohlížeči otáčet (`skills/dejiny-domu/model3d/`). Přepíná se
mezi vsí v daném roce, starou mapou a dneškem, posuvníkem se vrstvy prolnou. Kliknutí na dům nebo na jeho číslo ukáže číslo, materiál
a co na místě stojí teď. Půdorysy a čísla domů připraví asistent z map a vy je potvrdíte. Blender není potřeba.
Návod je v [`model3d/README.md`](skills/dejiny-domu/model3d/README.md).

> Obrázky jsou z ukázky Vzorov. Ves, domy i mapa jsou vymyšlené.

<table><tr>
<td><img src="skills/dejiny-domu/model3d/docs/model.jpg" alt="3D model vymyšlené vsi: náves s rybníkem, domy, zahrady a pole"></td>
<td><img src="skills/dejiny-domu/model3d/docs/mapa.jpg" alt="Stejná ves s vrstvou staré mapy, domy jsou průhledné"></td>
</tr><tr>
<td>Ves kolem roku 1840</td>
<td>Stará mapa pod průhlednými domy</td>
</tr></table>

## Další úpravy

- **Nástroje k pramenům:** `bernirula.py` vypíše hospodáře vsi z roku 1654, `precteno.py` řekne, co už je z knihy přečtené,
  `mapa_svazku.py` a `folio.py` odhadnou snímek podle roku nebo čísla listu.
- **Knihy bez rejstříku:** asistent hledá správný rok půlením, ne snímek po snímku.
- **Staré listiny:** návod, jak na Monasterium.net najít nejstarší listiny o vsi, hlavně když patřila klášteru.
- **Nasazení na Cloudflare** na vlastní doménu za heslem (`skills/dejiny-domu/nasazeni_cloudflare/`).
- **Porta fontium:** nástroj smí stahovat pro soukromé nevýdělečné bádání, jen čtené snímky a jeden požadavek za 10 s.
  Zveřejnit obrázky jde dál jen se souhlasem archivu.
- **Neveřejný web:** volba `lide.zijici` započítá i lidi, kteří mohou žít. Texty stránek Domy a Příběhy a nastavení
  náhledu jsou v `web.json`, takže aktualizace projektu nepřepíše šablonu.
- **Letecké snímky 1965–2002:** návod, jak je získat od Zeměměřického úřadu (od roku 2021 je vydává místo VGHMÚř).
- Neznámý držitel se nepočítá do počtu držitelů. Bez dat se na webu nic nemění: nové stránky a odkazy se objeví,
  až je projekt má v datech.

## Instalace

```
/plugin marketplace add mosladil/dejiny-domu-skill
/plugin install dejiny-domu@dejiny-domu-skill
```
Pak Claude Code restartujte. Potřebné programy a postup na Windows popisuje
[originál](https://github.com/vzoha/dejiny-domu-skill#instalace), jen v příkazech nahraďte `vzoha` za `mosladil`.

## Aktualizace

V Claude Code napište `/plugin marketplace update dejiny-domu-skill`, restartujte ho a začněte novou konverzaci. Rozpracovaný
projekt pak asistent sám nabídne aktualizovat, vaše data zůstanou.

## Licence

[MIT](LICENSE). Autor skillu je Vojtěch Žoha, skill vychází z [rodokmenu](https://github.com/sarsonj/rodokmen-skill)
Jindřicha Šaršona. Autoři převzatých částí jsou ve [FORK.md](FORK.md).
