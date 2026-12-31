# Provoz webu

[← Všechny funkce](../../README.md#co-je-navíc)

Obrázky jsou z [ukázkového projektu](../ukazka/README.md). Dům, lidé a události jsou vymyšlení, mapy a letecké snímky skutečné
([zdroje](ves.md#zdroje-obrázků)).

## Přehledné menu

Stránky jsou ve čtyřech rozbalovacích skupinách (Příběhy, Dům a lidé, Obec a mapy, Prameny) a u každé je napsané, k čemu slouží.
Skupina, ve které zrovna jste, je podtržená. Na mobilu se tytéž skupiny rozbalují pod sebou. Podoba je převzatá ze skillu rodokmen.

<table><tr>
<td width="68%"><img src="../fork_menu.jpg" alt="Menu na počítači s rozbalenou skupinou Dům a lidé"></td>
<td><img src="../fork_menu_mobil.jpg" alt="Totéž menu na mobilu"></td>
</tr><tr>
<td>Na počítači</td>
<td>Na mobilu</td>
</tr></table>

- **Na webu:** nahoře na každé stránce.
- **Potřebuje:** nic. Vlastní stránku přidáte přes `menu.navic` ve `web.json`.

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

## Neveřejný web se žijícími

Stránky lidí, Jména a Statistiky zahrnou i lidi, kteří mohou ještě žít. Jinak se vynechají a stránka řekne, kolik jich je.

- **Řekněte asistentovi:** „Web je jen pro rodinu, ukaž i žijící.“
- **Potřebuje:** web, na který se nedostane nikdo cizí, a volbu `"zijici": true` v části `lide` ve `web.json`.

## Vlastní texty a nastavení

Texty stránek Domy a Příběhy a nastavení náhledu jsou ve `web.json`, takže je aktualizace projektu nepřepíše.

- **Řekněte asistentovi:** „Změň úvodní text na stránce Domy.“
- **Potřebuje:** nic.
