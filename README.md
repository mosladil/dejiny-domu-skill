# Dějiny domu – fork mosladil

Upravená verze skillu [vzoha/dejiny-domu-skill](https://github.com/vzoha/dejiny-domu-skill) (autor Vojtěch Žoha), se kterým
AI asistent hledá v archivech dějiny domu a staví z nich web. Tady je popsané **jen to, co je v tomto forku navíc**.
Co skill umí, co k němu potřebujete a jak zachází s archivy a soukromím, je v
[README originálu](https://github.com/vzoha/dejiny-domu-skill#readme).

**Aktuální verze: 0.23.0+mos.5 (leden 2027; fork nad 0.23.0, viz [FORK.md](FORK.md)).** Změny po verzích jsou ve
[vydáních](https://github.com/mosladil/dejiny-domu-skill/releases), původ každé změny ve [FORK.md](FORK.md).

[Co je navíc](#co-je-navíc) · [Instalace](#instalace) · [Aktualizace](#aktualizace) · [Odkud co je](#odkud-co-je)

<img src="docs/fork_uvod.jpg" alt="Úvodní stránka webu: hlavička s názvem domu, menu a hledáním, kresba kovárny, čísla, výročí, tři příběhy s kresbami a zajímavosti">

*Úvodní stránka [ukázkového projektu](docs/ukazka/README.md). Dům, lidé a události jsou vymyšlení.*

## Co je navíc

Každý název vede na popis s tím, kde funkci najdete a co k ní musí být v datech. Bez dat se na webu nic nemění, nové stránky
a odkazy se objeví, až je projekt má z čeho ukázat.

### Dům a lidé

| Funkce | K čemu je |
|---|---|
| [Přehledná stránka domu a obce](docs/funkce/dum.md#přehledná-stránka-domu-a-obce) | karta s údaji, lišta částí a dlouhé seznamy sbalené |
| [Dům v roce](docs/funkce/dum.md#dům-v-roce) | posuvník ukáže, kdo dům v kterém roce držel a kdo v něm žil |
| [Stránka každého člověka](docs/funkce/dum.md#stránka-každého-člověka) | vyprávění, život na ose s věkem, rodina a prameny |
| [Karta obyvatele](docs/funkce/dum.md#karta-obyvatele) | krátké vyprávění na stránce domu místo výčtu dat |
| [Jména a Statistiky](docs/funkce/dum.md#jména-a-statistiky) | jaká jména se dávala, kolik se narodilo dětí, čím se lidé živili |
| [Dnes před lety](docs/funkce/dum.md#dnes-před-lety) | co se v domě nebo ve vsi stalo v tyto dny |

### Ves a mapy

| Funkce | K čemu je |
|---|---|
| [Dům v čase](docs/funkce/ves.md#dům-v-čase) | staré mapy a letecké snímky ve stejném rámci s posuvníkem |
| [Přesnější posazení mapy](docs/funkce/ves.md#přesnější-posazení-mapy) | porovná starou mapu s hranicemi dnešních parcel |
| [Ves ve 3D](docs/funkce/ves.md#ves-ve-3d) | otáčecí model celé vsi podle stabilního katastru |
| [Letecké snímky 1965–2002](docs/funkce/ves.md#letecké-snímky-19652002) | návod, jak je získat |

### Prameny

| Funkce | K čemu je |
|---|---|
| [Hledání v pramenech](docs/funkce/prameny.md#hledání-v-pramenech) | podle jména, domu, roku, druhu a století |
| [Berní rula](docs/funkce/prameny.md#berní-rula) | hospodáři vsi z roku 1654 |
| [Staré listiny](docs/funkce/prameny.md#staré-listiny) | nejstarší listiny o vsi, hlavně klášterní |
| [Co už je přečtené](docs/funkce/prameny.md#co-už-je-přečtené) | ať se tatáž kniha neprochází dvakrát |
| [Snímek podle roku nebo listu](docs/funkce/prameny.md#snímek-podle-roku-nebo-listu) | odhad, kde v knize hledat |
| [Knihy bez rejstříku](docs/funkce/prameny.md#knihy-bez-rejstříku) | správný rok se najde na pár stažení |
| [Porta fontium](docs/funkce/prameny.md#porta-fontium) | šetrné stahování pro soukromé bádání |

### Provoz webu

| Funkce | K čemu je |
|---|---|
| [Přehledné menu](docs/funkce/web.md#přehledné-menu) | stránky ve čtyřech skupinách, i na mobilu |
| [Hledání odkudkoli](docs/funkce/web.md#hledání-odkudkoli) | našeptá lidi, domy i příběhy a skočí na místo v textu |
| [Příběhy s kresbou](docs/funkce/web.md#příběhy-s-kresbou) | podle doby nebo témat, s lištou kapitol a vlastní dobovou kresbou |
| [Zajímavosti v kartách](docs/funkce/web.md#zajímavosti-v-kartách) | po skupinách, prameny u každé zvlášť |
| [Výběr domu](docs/funkce/web.md#výběr-domu) | příběhy, zajímavosti a prameny jen k jednomu domu |
| [Kratší úvod](docs/funkce/web.md#kratší-úvod) | dům, tři příběhy, zajímavosti a mapa |
| [Přepínač webů](docs/funkce/web.md#přepínač-webů) | proklik mezi domy, rodokmeny a společným webem rodiny |
| [Barva hlavičky](docs/funkce/web.md#barva-hlavičky) | světlá, na přání tmavě hnědá |
| [Větší písmo a tisk](docs/funkce/web.md#větší-písmo-a-tisk) | tlačítka v patičce, příběh na papír A4 |
| [Otázky na sousedy](docs/funkce/web.md#otázky-na-sousedy) | na co se zeptat, než to nikdo nebude vědět |
| [Web na vlastní doméně](docs/funkce/web.md#web-na-vlastní-doméně) | nasazení na Cloudflare za heslem |
| [Přihlášení účtem Google](docs/funkce/web.md#přihlášení-účtem-google) | místo společného hesla pustí jen lidi, které sami vyjmenujete |
| [Neveřejný web se žijícími](docs/funkce/web.md#neveřejný-web-se-žijícími) | do počtů a stránek lidí se zahrnou i žijící |
| [Vlastní texty a nastavení](docs/funkce/web.md#vlastní-texty-a-nastavení) | přežijí aktualizaci projektu |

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

## Odkud co je

Část úprav pochází ze skillu rodokmen a z jiných forků. Kdo co udělal a co je proti jejich verzi změněné, je ve [FORK.md](FORK.md).

Licence [MIT](LICENSE). Autor skillu je Vojtěch Žoha, skill vychází z [rodokmenu](https://github.com/sarsonj/rodokmen-skill)
Jindřicha Šaršona.
