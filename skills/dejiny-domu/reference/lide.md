# Jména a statistiky (`data/lide.json`, `data/pocty.json`)

Stránky **Jména** (`/jmena/`) a **Statistiky** (`/statistiky/`) vykládají, co je v zápisech: kolik se v domě narodilo dětí,
kolik žen tu rodilo, jaká jména se opakovala, v kolika letech lidé umírali, čím se živili. `obyvatele` v `domy.py` na to
nestačí (volný text, někdy celá rodina v jednom řádku), proto má každý člověk vlastní položku v `lide.json`.
Stránky i odkazy v menu se objeví samy od 10 lidí; bez `lide.json` se na webu nic nemění. Počítá `tools/lide.py`.

Nabídni je, když je v domě ~15 doložených křtů a úmrtí. Pak zapisuj **s každým dalším křtem, úmrtím a svatbou** i sem.

## Zápis
`python3 -I tools/zapis.py lide <id> pracovni/vstup.json` (další údaj k témuž člověku `--sloucit`), pak `python3 -I tools/lide.py`.
```json
{"jmeno": "Jan Evangelista", "prijmeni": "Novák", "pohlavi": "M", "rodina": "Novákovi",
 "narozeni": {"datum": "19. 12. 1828", "dum": "12", "st": "doc"},
 "umrti": {"datum": "17. 11. 1834", "dum": "12", "vek": "5 let", "pricina": "spála"},
 "otec": "novak_josef_1795", "matka": "novakova_anna_1800",
 "r": ["lhota_krest_cp12_novak_1828", "lhota_umrti_cp12_novak_1834"]}
```
- `id`: `prijmeni_jmeno_rok` bez diakritiky; jméno jen jednou za člověka (i když je v `domy.py` dvakrát).
- `jmeno` piš jako v zápisu: starší podoby (Lidmila, Johann) se počítají u Ludmily a Jana, dvojité jméno u obou.
- `pohlavi`: `M`, `Z`, `?`. Dítě bez jména: `jmeno` vynech. Vdané ženě `rodne`.
- `narozeni.dum` a `umrti.dum` = klíč domu z `domy.py`, **jen když se to stalo v domě**. Jinde = bez `dum`.
  `narozeni.st`: `doc` = zápis jmenuje dům, `prob` = dům plyne ze souvislostí (rodiče tu tehdy žili). Na webu se odliší.
- `datum` jako jinde („5. 8. 1857“, „11/1776“, „asi 1746“). U křtu bez data narození dej den křtu.
  Rok narození spočítaný z věku je vždy „asi“. Věk ze zápisu patří do `umrti.vek` („7 a půl týdne“ piš „7 týdnů“).
- `otec`, `matka` = id z `lide.json` (i lidé, kteří v domě nebydleli celý život); neznámého rodiče vynech, nedomýšlej.
- `svatby`: `[{"datum": "5. 2. 1792", "s": "<id>", "dum": "12"}]`, cizí člověk jménem v `s_kym`. Stačí u obou i u jednoho.
- `povolani`: seznam (`["krejčí", "domkář"]`), u všech stejné tvary. Manželka „krejčího“ povolání nemá. `odkud` = obec původu.
- `dolozen`: rok nebo rozsah („1848–1853“), kdy byl v domě. `domy` = klíče domů, když jich projekt má víc.
  Jen roky v domě, ne celý život: podle něj ho ukáže Dům v roce (`web.md`). Kontrola: `tools/dum_v_roce.py <dům> <rok>`.
- Žil ve dvou domech projektu: `domy` oba, `dolozen` po domech (`{"12": "1812–1820", "12-nove": "1841"}`), u svatby
  mimo dům `z_domu` = kde tehdy bydlel (jinak se počítá u obou).

`pocty.json` = domácnost a obec v číslech (sčítání lidu, lexikony): `zapis.py pocty <id> …`
```json
{"rok": "1890", "dum": "12", "lidi": 7, "zvirata": {"skot": 7, "prasata": 4}, "r": ["lhota_scitani_cp12_1890"]}
{"rok": "1870", "domu": 62, "lidi": 387, "zdroj": "Topografický slovník (1870), s. 777"}
```
Bez `dum` jde o celou obec. Zvířata: skot, ovce, kozy, prasata, koně, slepice, ostatní drůbež, úly. Co arch neuvádí, vynech.

## Stránka člověka (`/clovek/<id>/`)
Každý z `lide.json` ji dostane sám: rodina s odkazy, zápisy a karta z `obyvatele` (`note`, `f`). Karta na stránce domu je
pak krátká (jméno, role, `note`) a údaje `f` jsou jen na stránce člověka. Karta se spojí podle jména a roku narození;
když nesedí nebo je lidí víc, zůstane celá na stránce domu. `tools/lide.py` nespojené vypíše, u jednoho člověka doplň
ke kartě v `domy.py` `osoba="<id>"`. Kdo může žít a `zijici` není zapnuté, stránku nemá.

## Nastavení (`web.json` → `lide`)
- `poznamky`: výklad k částem stránek, `{"matky": "…"}`; klíče `jmena`, `rodiny`, `narozeni`, `matky`, `deti`, `umrti`,
  `svatby`, `povolani`, `domacnosti`, `obec`. Piš, **co čísla znamenají** (mezera v matrikách, epidemie, výměna rodiny),
  ne co je v grafu vidět. Nadpisy (nejvíc dětí, průměrný věk, nejčastější povolání) si stránka složí z čísel sama, neopakuj je.
- `podle_domu`: `true` = každý dům má vlastní Jména a Statistiky (`/statistiky/` je `hlavni_dum`, další
  `/statistiky/<slug>/`, nahoře přepínač). Výklad k dalším domům: `poznamky_domu: {"<klíč domu>": {"matky": "…"}}`.
  Seznam čísel (`["12", "7"]`) = vlastní stránky jen pro tyhle domy, ostatní se nepočítají (web s víc domy, kde je hlavní jeden).
  Bez něj se domy počítají dohromady.
- `zijici`: `true` = počítat i lidi, kteří mohou žít (bez úmrtí a narození nebo doložení v posledních 110 letech). Jen na
  neveřejný web a na přání uživatele (`soukromi.md`). Bez něj se vynechají a stránka řekne kolik.

## Pasti
- **Číslo se přestěhovalo na jiný pozemek** (starý dům zanikl, nový dostal jeho číslo): dva domy v `domy.py`, oba s `cp`
  a `cisla` s obdobím, a `podle_domu`. Jedna společná statistika by sčítala lidi ze dvou domů. Hranice je první jistý
  doklad nového domu, zápisy těsně před ní označ jako nejisté.
- Graf s méně než 5 údaji se neukáže. Pár desítek lidí není vzorek: nepiš „tehdy se vdávaly ve 24“, ale „tady“.
- Narozené bez úmrtí neber jako přeživší, mohli zemřít jinde. Stránka je má v řádku „nevíme“.
- Souhlas s `zajimavosti.md`: počet dětí tam i tady musí být stejný (`tools/lide.py` ho vypíše).

Stránky vycházejí ze stránek Jména a Statistiky ve skillu rodokmen (PR #237 a #243, autor arcao, MIT).
