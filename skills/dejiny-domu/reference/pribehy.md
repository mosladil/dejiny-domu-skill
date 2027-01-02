# Zajímavosti a příběh domu

Tabulku držitelů nikdo číst nebude. „Dům třikrát vyhořel a pokaždé ho postavili znovu na stejném místě“ nebo
„chalupu koupil čeledín, který na ní dvacet let sloužil“ si přečte každý. Zajímavosti sbírej průběžně, ne až na konci.

## Zajímavosti – sbírej průběžně
Co najdeš při čtení, hned zapiš do `data/zajimavosti.md` (nadpis `##` + krátký text, délka v `texty.md` → Délky,
styl v `texty.md` → Příběh a fakta)
a řekni to uživateli jako příběh. Zajímavost je jeden nález, bez vlastních poznámek `[^…]` a kapitol; pramen jako
odkaz za větou (web ho převede na poznámku). Láká a odkazuje dál na dům, zápis nebo příběh. Co je delší, má kapitoly
nebo vlastní poznámky, piš jako příběh (`pribeh_<slug>.md`, níže) a v zajímavostech nech perex 2–3 věty se stejným
nadpisem a `[Celý příběh →](/pribehy/<slug>/)`, i když uživatel řekne „do zajímavostí“. Jeden nález nerozděluj do
víc zajímavostí, aby se vešel do délky. Nic nezkracuj, jen přesuň. **Proč:** zajímavosti jsou jedna stránka;
dlouhé texty z ní dělají nečitelný svitek. Stejný nadpis drží kotvu `/zajimavosti/#…`.
| Typ | Příklad |
|---|---|
| Nejstarší zmínka | první písemná zmínka o vsi / o gruntu, co v ní stojí doslova |
| Jedna rodina, sto let | stejné příjmení na gruntu přes generace, a kdy a proč se to zlomilo |
| Přiženění | vdova se znovu vdala a grunt přešel na nové příjmení |
| Ceny | za kolik se grunt prodával (kopy, zlaté), co to znamenalo (kolik krav, kolik let práce čeledína) |
| Pohromy | požár, povodeň, mor, cholera (úmrtí v matrice za pár týdnů), válka, rekvizice |
| Dělení a slučování | grunt rozdělený mezi syny, nový domek na dílu pole |
| Řemesla | kovárna, hospoda, mlýn, hamr v domě |
| Dvě vrchnosti | ves rozdělená mezi dvě panství, roboty jinam |
| Přečíslování | „dům měl tři různá čísla“ |
| 20. století | odsun Němců, kolektivizace, chalupáři. Jen fakta, citlivé věci se souhlasem (`soukromi.md`) |
| Mapy | co ukazuje stabilní katastr (1824–1843) a co zmizelo (stodola, rybník, cesta) |
| Ústní podání vs. prameny | co vypráví sousedé a co potvrdil (nebo vyvrátil) archiv |

### Prověrka zajímavostí
Udělej ji, když jich je přes ~25, nebo po napsání příběhu; návrh ukaž uživateli dřív, než něco zmizí. U každé se ptej:
1. **Řekl by ji host doma u stolu?** Jedna pointa, žádný výklad. Statistika patří na Statistiky, výklad metody do příběhu.
2. **Není celá v příběhu?** Pak dvě věty a odkaz, nebo pryč. Silná historka smí zůstat na obou místech.
3. **Nemluví dvě o tomtéž člověku nebo věci?** Spoj je.
Vyřazuj, až když je každý údaj jinde na webu (událost, člověk, zápis, příběh), jinak ho tam nejdřív přesuň. Nejlepší
historky dej první, i když nejsou o hlavním domě. **Proč:** zajímavosti jen přibývají, opakují příběhy a to nejlepší
skončí dole, kam nikdo nedočte.

Nejlepší 2–4 dej na úvod webu (`web.json` → `zajimavosti_na_uvodu`).

## Příběh domu
**Kdy:** když má hlavní dům zhruba 4 doložené držitele nebo pokrytí ~150 let (`kontrola.py` připomene).
**Postup:**
1. Sesbírej: události a držitele domu, obyvatele, zajímavosti, mapy, `pametnici.md`, dějiny obce.
2. Napiš **koncept do chatu** rovnou s poznámkami pod čarou (`[^1]` za tvrzením, `[^1]: …` pod textem), ať se dá
   každá věta ověřit proti prameni. Přesná data, kmotry a svědky dej do poznámek, text drž čtivý
   (`texty.md` → Příběh a fakta). Poznámka = odkaz `[Druh pramene, rok](/zdroj/<klic>/)` a za ním případný komentář
   (`– příjmení čtené nejistě.`), u literatury citace se stranou, u
   pamětníka kdo a kdy. Obecné tvrzení o kraji nebo době označ v poznámce jako obecné, ne jako doklad pro dům; co
   doklad nemá, napiš jako domněnku. Uložíš ho až po schválení.
   **Číslo = odkud to víme, podtržený odkaz = věc, o které věta mluví a čtenář si ji může otevřít** (dům, jiný příběh,
   kresba, fotka, mapa). Doklad dej za větu nebo do poznámky, web z něj udělá číslo. Věc k prohlédnutí odkaž přímo na
   slově, které ji jmenuje („zachytil na [kresbě](/zdroj/…) malíř“), ne za větou. **Proč:** čtenář jinak nepozná, co
   je důkaz a co stojí za kliknutí, a stejná věc vypadá na každé stránce jinak.
3. `data/pribeh.md`:
   ```markdown
   ---
   title: Příběh čp. 12
   lead: Jedna věta, která chytí.
   ---
   ## Ves pod hradem (1352–1650)
   …
   ## Novákovi (1786–1870)
   …
   ```
4. `web.json` → `"pribeh": {"menu": "Příběh domu", "tlacitko": "Přečíst příběh čp. 12"}` a `uvod`.

**Víc příběhů** (dům, výměnek, ves, rodina): každý do `data/pribeh_<slug>.md` → stránka `/pribehy/<slug>/`.
Jakmile je aspoň jeden, `/pribehy/` je rozcestník s kartami (obrázek, období, název, lead) a pod nimi galerie fotek
(`dokumenty.json` → `skupina`, `par`; `web.md` → `galerie`). Frontmatter:
```markdown
---
title: Statek čp. 12
lead: Jedna věta, která chytí.
poradi: 1
obdobi: 1654–dnes
kresba: kovarna.svg
kresba_popis: Kovadlina ve světle výhně. Volná kresba.
obrazek: foto_cp12_1935
---
```
`obdobi` = rok hlavní události (`2020`), rozmezí jen když příběh vypráví celé období: podle prvního roku se řadí a od sedmi příběhů dělí po stoletích; při stejném roce rozhoduje
`poradi`. Ve webu s mnoha příběhy dej každému `tema: Obec` (dům, obec, rodina, ostatní domy): oddíly jsou pak podle témat a v nich
platí `poradi`; pořadí témat určí `web.json` → `"temata": ["Návrat a dům", "Obec"]`. Úvod webu ukáže první tři příběhy podle `poradi`. `obrazek` = klíč ve `vyrezy/`, na kartě je jen bez kresby. Slug `cp<adresa domu>` (čp. 12 → `cp12`, 12a → `cp12a`, ev. 3 → `cpev-3`) přidá tlačítko „Přečíst příběh domu“ na stránku domu, slug `obec`
tlačítko „Přečíst příběh obce“ na stránku obce. Tlačítko na úvodu vede na `web.json` → `pribeh.hlavni` (slug).
Ve webu s více domy patří příběh k domu podle `dum`, jinak podle slugu `cp<adresa>`; k více domům nebo k celé vsi ho přiřadí
`domy: 12, 45, obec` v hlavičce (klíče z `domy.py`). Podle toho funguje výběr domu a část „Příběhy o domě“ na stránce domu.
Starý `pribeh.md` pak už nepoužívej (s rozcestníkem se neukáže) – přejmenuj ho na `pribeh_<slug>.md`.

**Tvar** (800–1500 slov): kapitoly po obdobích nebo po rodinách držitelů. Nadpis = rodina nebo období a roky.
Začni krajinou a vsí (kdy vznikla, komu patřila), pak jednotliví držitelé a obyvatelé: kdo, odkud přišel, za kolik
koupil, kolik měl dětí, co je potkalo. Konkrétně: roky, ceny, citace z pramenů v uvozovkách, doklady v poznámkách pod čarou.
Velké dějiny jen tam, kde se dotkly domu (robota, 1848, války, 1945, kolektivizace). Co nevíme, napiš jako otázku.
Poslední kapitola „Dnes“: jen to, co majitel na web pustí. Příběh čtenáře neodvádí jinam: bez oddílu „Kde číst dál“ a vět „Vypráví
to příběh X →“, stačí odkaz na slově, kterého se týká. Další příběh nabídne web sám.

### Kresba příběhu
Nahoře v příběhu a na jeho kartě. Skládej ji z dílů `tools/kresba.py` v `data/kresby.py` (postup v hlavičce nástroje),
chybějící věc dokresli stejně; soubor v `data/ilustrace/`. Před zveřejněním ji ukaž uživateli.
- Ukazuje okamžik, kterým se příběh liší od ostatních, ne místo děje: má jít poznat i bez názvu.
- Střídej rozvržení (`KOMPOZICE`): sousední příběhy mají různé. Výhled z okna a domek na kopci jsou nouzovka.
- Pozadí jen z palety `NEBE`, výrazná je jedna věc. Hotové porovnej (`kresba.py srovnani`).
- Lidé, stavení a věci odpovídají roku děje: `rok=` u scény, postav i stavení (hlavička nástroje). Skutečný dům kresli
  podle plánu nebo fotky, když je máš.
- Žádná podoba skutečného člověka. `kresba_popis` řekne, co na ní je, a končí „Volná kresba.“ **Proč:** vedle
  archivních snímků si ji čtenář nesmí splést s dokladem.

**Obrázky v příběhu:** `![popisek](/img/<klic>.jpg)` na samostatném řádku; víc takových řádků hned pod sebou je
galerie. Popisek v závorkách čtenář nevidí: co vidět má (co je na kresbě domyšlené, čí je fotka), napiš hned na další řádek
*kurzívou*. Klíč musí být v `dokumenty.json`, `mapy.json` nebo výřez zápisu, jinak ho export webu nezveřejní (a obrázek
pak nemá zapsaný původ).

**Vypravěčský styl** (na přání majitele): fakta se nemění.
- Jména, roky, ceny a místa jen z pramenů, poznámky pod čarou zůstávají. Dobová atmosféra smí být obecná (jak se
  v kraji žilo), ale nesmí domu přidat událost, kterou nemá doloženou.
- Domněnku pojmenuj („snad“, „nevíme, zda“). Ústní podání bez opory v prameni (oběšenec, poklad, požár) nepiš jako
  dějiny domu: buď výslovně jako vyprávění sousedů, nebo vůbec – a když ho majitel nechce, vynech ho.
- Pověsti obce patří do samostatné kapitoly se zdrojem (sbírka pověstí, kronika), ať čtenář pozná pověst od dějin.
- Po přepsání projdi text znovu proti datům (`domy.py`, zápisy): při přepisování se snadno posune rok, pořadí válek,
  odkud kdo přišel nebo kolik lidí odešlo.

## Příběh bez webu – jedna stránka
Kdo nechce web, dá příběh rodině jako jednu stránku: `pribeh_stranka.py` (volby v `--help`). Kdo ji dostane, může ji
poslat dál: před sdílením mimo rodinu projdi `soukromi.md` (žijící lidé, dnešní majitelé) a varování nástroje k obrázkům.
