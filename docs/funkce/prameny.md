# Prameny

[← Všechny funkce](../../README.md#co-je-navíc)

Tohle dělá asistent při hledání, na webu se ukážou až výsledky.

## Hledání v pramenech

Seznam všech pramenů se zužuje při psaní podle jména, domu nebo roku a výběrem druhu a století.

- **Na webu:** Prameny → Zápisy.
- **Potřebuje:** nic.

## Berní rula

Vyhledá hospodáře vsi z roku 1654 v edici Berní ruly v Krameriu. Vrací krátké úryvky, celé stránky bez přihlášení číst nejdou.

- **Řekněte asistentovi:** „Kdo ve vsi hospodařil v roce 1654?“
- **Potřebuje:** název vsi, i dobový, nebo jméno hospodáře. Nástroj `bernirula.py`.

## Staré listiny

Návod, jak na Monasterium.net najít nejstarší listiny o vsi: první zmínky, zástavy a prodeje. Dům v nich nebývá.

- **Řekněte asistentovi:** „Je naše ves v listinách na Monasterium.net?“
- **Potřebuje:** ves, která patřila klášteru, u jiných se obvykle nic nenajde. Konkrétní příjmení musíte na webu zadat sami.

## Co už je přečtené

Než se kniha znovu otevře, asistent zjistí, co z ní už je zapsané a co se prošlo bez výsledku.

- **Řekněte asistentovi:** „Co už máme z téhle gruntovní knihy?“
- **Potřebuje:** zápisy a deník projektu. Nástroj `precteno.py`.

## Snímek podle roku nebo listu

Asistent si u knihy pamatuje, který rok a která obec je na kterém snímku, a odhadne, kde hledat dál. Číslo listu přepočítá na snímek.

- **Potřebuje:** dva nebo tři už otevřené snímky z knihy. Nástroje `mapa_svazku.py` a `folio.py`.

## Knihy bez rejstříku

Asistent hledá správný rok půlením, ne snímek po snímku. Ve dvou stech snímcích mu stačí nejvýš asi 8 stažení, potom přečte okolí.

- **Potřebuje:** nic, asistent tak postupuje sám.

## Porta fontium

Nástroj smí stahovat pro soukromé nevýdělečné bádání, jen čtené snímky a jeden požadavek za 10 sekund. V originálu stahuje uživatel.

- **Potřebuje:** soukromý nevýdělečný projekt, za peníze portál použít nejde. Zveřejnit obrázky jde dál jen se souhlasem archivu.
