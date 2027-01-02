# Provoz webu

[← Všechny funkce](../../README.md#co-je-navíc)

Obrázky jsou z [ukázkového projektu](../ukazka/README.md). Dům, lidé a události jsou vymyšlení, mapy a letecké snímky skutečné
([zdroje](ves.md#zdroje-obrázků)).

## Přehledné menu

Stránky jsou ve čtyřech rozbalovacích skupinách (Příběhy, Dům a lidé, Obec a mapy, Prameny) a u každé je napsané, k čemu slouží.
Skupina, ve které zrovna jste, je podtržená, a skupina s jedinou stránkou je rovnou odkaz. Píše-li web o více domech, hlavní dům je v menu pod svým číslem a seznam všech domů u obce. Na mobilu se tytéž skupiny rozbalují pod sebou. Hlavička, písmo, barvy i tlačítka
jsou stejné jako na webu ze skillu rodokmen, takže weby jedné rodiny vypadají jako celek.

<table><tr>
<td width="68%"><img src="../fork_menu.jpg" alt="Menu na počítači s rozbalenou skupinou Dům a lidé"></td>
<td><img src="../fork_menu_mobil.jpg" alt="Menu na mobilu s rozbalenou skupinou Obec a mapy"></td>
</tr><tr>
<td>Na počítači</td>
<td>Na mobilu</td>
</tr></table>

- **Na webu:** nahoře na každé stránce.
- **Potřebuje:** nic. Vlastní stránku přidáte přes `menu.navic` ve `web.json`.

## Hledání odkudkoli

Hledání se otevře přes stránku, na které zrovna jste: tlačítkem nahoře nebo zkratkou ⌘K (Ctrl K). Našeptává lidi, domy, místa,
příběhy a zajímavosti, pod nimi ukáže místa v textu. Klepnutí na výsledek skočí rovnou na to místo a zvýrazní ho.

<img src="../fork_hledani.jpg" alt="Hledání slova kovář: nalezení lidé, domy a úryvky z příběhů se zvýrazněným slovem" width="620">

- **Na webu:** nahoře na každé stránce.
- **Potřebuje:** nic.

## Příběhy s kresbou

Příběhy jdou za sebou podle doby, od sedmi se dělí po stoletích. Když jich je hodně, můžou být rozdělené podle témat, třeba Dům, Obec a Rodina. Každý může mít vlastní kresbu, stejnou nahoře i na kartě.
Kapitoly jsou na počítači vedle textu, na mobilu v liště nahoře, a zůstávají vidět i při čtení. Když nadpis odjede, ukáže se nad nimi i název příběhu a šipky. Na další nebo předchozí příběh se přejde tlačítkem nebo šipkami na klávesnici.

<img src="../fork_kresba.jpg" alt="Začátek příběhu: roky, název a kresba kovadliny, vpravo přechod mezi příběhy a kapitoly" width="620">

<img src="../fork_temata.jpg" alt="Stránka Příběhy rozdělená podle témat: dům, obec a lidé z kovárny, u každého příběhu kresba" width="620">

*Příběhy rozdělené podle témat.*

- **Na webu:** Příběhy.
- **Řekněte asistentovi:** „Nakresli k příběhům obrázky a ukaž mi je.“ „Rozděl příběhy podle témat.“
- **Potřebuje:** v hlavičce příběhu `obdobi` a `kresba`, pro témata `tema`. Bez kresby zůstane na kartě fotka nebo výřez zápisu.

## Zajímavosti v kartách

Krátké příhody jsou v kartách po skupinách. Prameny má každá u sebe pod „Odkud to víme“.

- **Na webu:** Zajímavosti.
- **Potřebuje:** nic, web si karty složí z `zajimavosti.md`.

## Výběr domu

Píše-li web o více domech, na stránkách Příběhy, Zajímavosti a Prameny jde vybrat jeden z nich nebo celou obec. Příběh patří třeba i
k několika domům a najdete ho na stránce každého z nich.

<img src="../fork_vyber_domu.jpg" alt="Stránka Příběhy s vybraným domem: zůstaly jen příběhy, které k němu patří, na kartách jsou štítky domů" width="620">

- **Na webu:** Příběhy, Zajímavosti, Prameny. Ze stránky domu vedou odkazy rovnou na vyfiltrovaný seznam.
- **Řekněte asistentovi:** „Přiřaď příběhy k domům, o kterých vyprávějí.“
- **Potřebuje:** aspoň dva domy.

## Kratší úvod

Úvod ukazuje dům, tři příběhy, zajímavosti, novinky a mapu. Celá časová osa domu zůstala na jeho stránce.

- **Na webu:** úvodní stránka.
- **Potřebuje:** nic. Které tři příběhy to budou, určí `poradi`, hlavní události domu `udalosti_na_uvodu` ve `web.json`.

## Přepínač webů

Má-li rodina víc webů, třeba o dvou domech nebo i rodokmeny, přechází se mezi nimi klepnutím na název webu nahoře.

<img src="../fork_weby.jpg" alt="Rozbalený název webu: společný web rodiny, dva rodokmeny a dva domy" width="620">

Rodokmeny ze skillu [rodokmen](https://github.com/mosladil/rodokmen-skill) mají fotku toho, od koho začínají, domy jsou pod nimi zvlášť. Má-li rodina
[společný web](https://github.com/mosladil/rodokmen-skill/blob/main/docs/funkce/sdileni.md#společný-web-rodiny), je seznam jen v něm a ostatní weby ho přebírají i s fotkami.

- **Na webu:** název webu v hlavičce.
- **Řekněte asistentovi:** „Propoj tenhle web s webem našeho druhého domu.“
- **Potřebuje:** složku společného webu (`rodina` ve `web.json`), nebo bez něj stejný seznam `weby` ve všech projektech. Web, který ještě neběží, zůstane bez adresy a zatím se neukáže.

## Barva hlavičky

Hlavička webu je světlá. Kdo chce výraznější, přepne ji na tmavě hnědou, třeba aby se dva weby rodiny lišily na první pohled.

<img src="../fork_tmava.jpg" alt="Úvod webu s tmavou hlavičkou" width="620">

- **Na webu:** nahoře na každé stránce.
- **Řekněte asistentovi:** „Chci tmavou hlavičku.“
- **Potřebuje:** pro tmavou `"hlavicka": "tmava"` ve `web.json`.

## Větší písmo a tisk

Tlačítka v patičce každé stránky. Větší písmo si prohlížeč pamatuje. Tisk otevře sbalené části, počká na obrázky a vynechá menu.

- **Na webu:** dole na každé stránce.
- **Řekněte asistentovi:** „Udělej z příběhu PDF k tisku.“
- **Potřebuje:** nic.

## Otázky na sousedy

Na stránce Co hledáme je nahoře tlačítko k otázkám, které může zodpovědět jen rodina nebo sousedé, po lidech a s důvodem.

- **Na webu:** Co hledáme.
- **Řekněte asistentovi:** „Sepiš, na co se mám zeptat sousedů.“
- **Potřebuje:** oddíl Otázky na sousedy v `archivni_dotazy.md`.

## Web na vlastní doméně

Nasazení na Cloudflare Workers pod vlastní adresou a za heslem.

- **Řekněte asistentovi:** „Nasaď web na Cloudflare na moji doménu.“
- **Potřebuje:** účet Cloudflare a doménu v něm. Podklady jsou v `skills/dejiny-domu/nasazeni_cloudflare/`.

## Přihlášení účtem Google

Místo společného hesla se každý přihlásí svým účtem Google a dovnitř pustíte jen lidi, které vyjmenujete. Komu přístup odeberete, ten se
příště nedostane, a ostatní si nemusí pamatovat nové heslo. Stejně funguje i na webech rodokmenu.

- **Na webu:** přihlašovací stránka Cloudflare před celým webem.
- **Řekněte asistentovi:** „Chci přihlášení účtem Google.“
- **Potřebuje:** web na vlastní doméně v Cloudflare. Účty a seznam e-mailů nastavujete sami a zůstanou jen u Cloudflare. Nejdřív jde nechat heslo
  i Google zároveň, a když vše funguje, heslo zrušit.

## Neveřejný web se žijícími

Stránky lidí, Jména a Statistiky zahrnou i lidi, kteří mohou ještě žít. Jinak se vynechají a stránka řekne, kolik jich je.

- **Řekněte asistentovi:** „Web je jen pro rodinu, ukaž i žijící.“
- **Potřebuje:** web, na který se nedostane nikdo cizí, a volbu `"zijici": true` v části `lide` ve `web.json`.

## Vlastní texty a nastavení

Texty stránek Domy a Příběhy a nastavení náhledu jsou ve `web.json`, takže je aktualizace projektu nepřepíše.

- **Řekněte asistentovi:** „Změň úvodní text na stránce Domy.“
- **Potřebuje:** nic.
