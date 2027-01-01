# Dům a lidé

[← Všechny funkce](../../README.md#co-je-navíc)

Obrázky jsou z [ukázkového projektu](../ukazka/README.md). Dům, lidé a události jsou vymyšlení, mapy a letecké snímky skutečné
([zdroje](ves.md#zdroje-obrázků)).

## Přehledná stránka domu a obce

Vedle úvodního textu je karta s fotkou a hlavními údaji. Lišta částí (Kdo tu žil, Časová osa, Držitelé, Obyvatelé, Mapa, Prameny)
drží nahoře a ukazuje, kde na stránce jste. Časová osa delší než 12 událostí je rozdělená po stoletích, obyvatele ukazuje
seznam jmen a celá karta se otevře klepnutím.

<img src="../fork_dum.jpg" alt="Stránka domu: úvodní text, karta s údaji, lišta částí a pod ní pás držitelů">

- **Na webu:** stránka domu a stránka obce.
- **Potřebuje:** nic. Fotka v kartě je první fotka domu z `dokumenty.json`.

## Dům v roce

Barevný pás ukazuje, komu dům patřil a jak dlouho, stejná barva je jedna rodina. Posuvníkem se vybere rok a pod ním je, kdo tehdy
dům držel, kdo v něm žil a kolik mu bylo, sčítání lidu, události a nejbližší mapa. Co není doložené, zůstane jako „nevíme“.

<img src="../fork_rok.jpg" alt="Dům v roce 1880: pás držitelů podle rodin, posuvník, seznam pěti obyvatel s věkem, sčítání, události a výřez staré mapy">

- **Na webu:** stránka domu. Na zvolený rok jde poslat odkaz.
- **Potřebuje:** aspoň dva držitele s rokem v `domy.py`. Obyvatelé jsou z `lide.json`, nejbližší mapa z Domu v čase.

## Stránka každého člověka

Každý, kdo v domě žil, má vlastní stránku: krátké vyprávění, údaje ze zápisů, rodiče, sourozence, manžela a děti s odkazy a prameny.
Jména na celém webu na ni vedou. Stránka domu je díky tomu kratší a dlouhé seznamy pramenů jsou sbalené.

<img src="../fork_clovek.jpg" alt="Stránka Marie Svobodové: kdo to byla, údaje ze zápisů a tabulka rodiny s odkazy">

- **Na webu:** klepnutím na jméno člověka.
- **Řekněte asistentovi:** „Zapiš obyvatele domu, ať má každý svou stránku.“
- **Potřebuje:** člověka v `lide.json`. Kdo může ještě žít, stránku nemá, pokud žijící výslovně nepovolíte.

## Karta obyvatele

Na stránce domu má obyvatel krátké vyprávění bez řady přesných dat, údaje jsou na jeho vlastní stránce. V textech jde zvýraznit
**důležité** místo. Kontrola upozorní na odstavec, kde je přesných dat moc.

<img src="../fork_obyvatele.jpg" alt="Obyvatelé domu: seznam jmen s roky, jedna karta otevřená s krátkým vyprávěním">

- **Na webu:** stránka domu, oddíl s obyvateli.
- **Potřebuje:** obyvatele v `domy.py`. Pravidla pro texty jsou v `reference/texty.md`.

## Jména a Statistiky

Jaká jména se v domě dávala dětem, kolik se jich narodilo, kolik žen tu rodilo, v kolika letech lidé umírali a čím se živili. Ke
každé části může být výklad, co čísla znamenají. Když se číslo domu přestěhovalo na jiný pozemek, může mít každý dům vlastní stránky
s přepínačem.

<table><tr>
<td><img src="../fork_jmena.jpg" alt="Stránka Jména: nejčastější mužská a ženská jména s počty a barvou rodiny"></td>
<td><img src="../fork_statistiky.jpg" alt="Stránka Statistiky: počty lidí, narozených dětí, matek a úmrtí, tabulka rodin"></td>
</tr><tr>
<td>Jména podle rodin, s výkladem</td>
<td>Statistiky domu, přepínač mezi starým a novým domem</td>
</tr></table>

- **Na webu:** Dům a lidé → Jména a Statistiky.
- **Řekněte asistentovi:** „Udělej statistiky lidí z domu.“
- **Potřebuje:** aspoň 10 lidí v `lide.json`. Návod je v `reference/lide.md`.

Předlohou jsou stránky skillu rodokmen ([PR #237 a #243](https://github.com/sarsonj/rodokmen-skill/pulls), autor arcao).

## Dnes před lety

Úvod připomene, co se v domě nebo ve vsi stalo v tyto dny. Vybírá jen doložené události s celým datem.

<img src="../fork_dnes.jpg" alt="Úvod webu s blokem Dnes před 125 lety: živý betlém v kovárně" width="620">

- **Na webu:** úvodní stránka.
- **Potřebuje:** aspoň 20 událostí s celým datem, objeví se sám. Vypne ho `"vyroci": false` ve `web.json`.

## Odkazy z příběhu

Kapitola příběhu s rokem v nadpisu odkazuje rovnou na Dům v roce, takže čtenář hned vidí, kdo tehdy v domě žil.

<img src="../fork_pribeh.jpg" alt="Příběh domu, pod každou kapitolou odkaz Dům v roce" width="620">

- **Na webu:** Příběhy → Příběh domu, pod kapitolami.
- **Potřebuje:** příběh domu s roky v nadpisech kapitol a Dům v roce.
