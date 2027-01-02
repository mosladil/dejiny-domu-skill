# Fork mosladil/dejiny-domu-skill

Základ je [vzoha/dejiny-domu-skill](https://github.com/vzoha/dejiny-domu-skill) (verze 0.23.0). Navíc jsou v něm úpravy
pro neveřejný domácí web a stránky převzaté ze skillu rodokmen. Verze forku: `<verze vzohy>+mos.<N>` (soubor
`skills/dejiny-domu/VERZE`).

## Co je odkud

| Zdroj | Co přináší |
|---|---|
| [PR #237 a #243](https://github.com/sarsonj/rodokmen-skill/pulls) skillu rodokmen (arcao, MIT) | předloha stránek **Jména** (`/jmena/`) a **Statistiky** (`/statistiky/`) a grafů `Hist.astro` a `Sloupce.astro`, od 0.23.0+mos.2 i jejich uspořádání (`lib/pocty.js`, sjednocení podob jmen v `lide.py`). Výpočty jsou napsané znovu (`tools/lide.py`, `data/lide.json`, `data/pocty.json`, návod `reference/lide.md`), protože dějiny domu nemají strom předků, ale lidi, kteří v domě žili |
| mosladil (vlastní) | **výklad ke statistikám** (`web.json → lide.poznamky`) a volba `lide.zijici` pro neveřejný web |
| mosladil (vlastní) | Jména a Statistiky pro každý dům zvlášť (`web.json → lide.podle_domu`), pro domy, jejichž číslo se přestěhovalo na jiný pozemek |
| mosladil (vlastní) | texty stránek Domy a Příběhy (`web.json → texty`), port a povolená jména náhledu (`web.json → nahled`). Aktualizace projektu tak nemá konflikty v šabloně |
| mosladil (vlastní) | neznámý držitel (`unk`) se nepočítá do počtu držitelů |
| [rodokmen-skill d699a2a](https://github.com/mosladil/rodokmen-skill/commit/d699a2aa1ae18f649eef3e839dd2ff1cef4f1d61) (mosladil) | pravidla „Příběh a fakta“ v `reference/texty.md` (roční doba místo data, krátké věty, nic neztratit), karta člověka začíná vyprávěním, `kontrola.py` hlídá odstavce s víc než dvěma přesnými daty |
| mosladil (vlastní) | zvýraznění `**text**` v krátkých textech a v odstavcích úvodu |
| mosladil (vlastní) | **Dům v čase** na stránce Staré mapy: mapy zarovnané do stejného rámce kolem domu (`tools/dum_v_case.py`, pole `zarovnani` v `mapy.json`, `web.json → mapy_v_case`), posuvník přes roky s prolínáním a obrysem dnešní parcely, přepínač Vše / Jen letecké snímky / Jen mapy a plány (podle názvu mapy, jinak pole `druh`), porovnání dvou map vedle sebe s posuvnou hranou, odkazy na jiné mapové weby (`web.json → mapy_odkazy`); porovnávání skupin se pak nezobrazuje |
| mosladil (vlastní) | mapa domů a míst přímo na stránce obce (`web.json → mapa_v_obci`), popisek a úvodní věta stránky Staré mapy (`menu.popisky`, `texty.mapy`), místo `obec` pro vlastní doplňky webu |
| mosladil (vlastní) | **Ves ve 3D** (`skills/dejiny-domu/model3d/`): otáčecí model celé vsi podle stabilního katastru s vrstvami stará mapa a dnešek, kartami domů a vymyšlenou ukázkou Vzorov. Součástí je zabalená knihovna three.js (MIT) |
| skill rodokmen (mosladil) | větší písmo a tisk v patičce (`Base.astro`, `modern.css`); navíc obrázky načtené před tiskem a po tisku zase sbalené části |
| mosladil (vlastní) | otázky na sousedy na stránce Co hledáme (`hledame.astro`, oddíl v `archivni_dotazy.md`) |
| mosladil (vlastní) | **nasazení na Cloudflare Workers** na vlastní doménu za heslem (`skills/dejiny-domu/nasazeni_cloudflare/`) |
| mosladil (vlastní) | Ves ve 3D i pro městskou čtvrť (taškové střechy, omítka, patra, neznámý materiál, vlastní věta na kartě domu) a obecné porovnání staré mapy s dneškem (`model3d/doplnky/tehdy_a_dnes.astro`) |
| mosladil (vlastní) | **Dům v roce** na stránce domu (`tools/dum_v_roce.py`): pás držitelů barevně podle rodu (pole `rod`) a posuvník, který k roku ukáže držitele, obyvatele, sčítání, události a mapu |
| mosladil (vlastní) | **stránka každého člověka** `/clovek/<id>/` z `lide.json` a karty v `domy.py` (pole `osoba`), jména na webu vedou na ni |
| skill rodokmen (0.13.1+mos.7, mosladil) | **menu v rozbalovacích skupinách** s popisy stránek (`Base.astro`, `global.css`); navíc zvýrazní skupinu i na podstránkách a `menu.navic` umí skupinu 4 a `popis`; na mobilu menu leží přes stránku (dřív se na odrolované stránce hned zavřelo) |
| mosladil (vlastní) | **Dnes před lety** na úvodu (`tools/vyroci.py`), karty na úvodu vedou na svou zajímavost, návod k prověrce zajímavostí |
| mosladil (vlastní) | lehčí stránky: prameny domu od 13 zápisů sbalené po druzích, přepisy v seznamu Prameny jen na stránce zápisu |
| mosladil (vlastní) | `narp.py`: hláška u id fondů ze staré adresy portal.nacr.cz, jak fond najít znovu (novou adresu už má i originál) |
| mosladil (vlastní) | verze forku `+mos.N` ve `verze.py`, u forku v gitu rada k aktualizaci přes `git merge upstream/master` |
| [ivo-studensky/dejiny-domu-skill](https://github.com/ivo-studensky/dejiny-domu-skill/tree/vylepseni-z-praxe) (větev `vylepseni-z-praxe`, MIT) | otisky 1 : 1000 na Moravě v `cuzk_archiv.py rady` (století bez roku ve své době už má i originál), štítek „tehdy“ jen u dvojic fotek, prázdné Otevřené otázky se skryjí, návody k městským domům a moravským archivům. Zatím nepřevzato: `jen_hlavni_dum`, stránka Staré knihy, kniha v PDF, pomalé čtení archivů v prohlížeči (kříží se s naším pravidlem pro Porta fontium) |
| [mosladil/rodokmen-skill](https://github.com/mosladil/rodokmen-skill) (MIT; `mapa_svazku.py` od miloslavPansky) | `precteno.py`, `mapa_svazku.py`, `folio.py` a `bernirula.py`. Upraveno: `precteno.py` pozná knihu v deníku i podle jména („Lhota 17“, „K 12“, kronika podle let) |
| mosladil (vlastní) | `hroby.py` bere jen vrstvy s číslem hrobu (dřív i dopravní značky), `valecne_hroby.py padli --obec` vypíše zvlášť vojáky, u kterých evidence obec nemá |
| [PR #354](https://github.com/sarsonj/rodokmen-skill/pull/354) skillu rodokmen (KSonny4, MIT) | hledání půlením v knihách bez rejstříku (`reference/matriky.md`), zkráceno |
| skill rodokmen (0.13.1+mos.28, mosladil) | **vzhled webu**: hlavička, písmo, barvy a tlačítka (`hlavicka.css`, `Base.astro`, `znak.js`, `ikony.js`), lišta částí stránky (`ListaSekci.astro`), hledání odkudkoli se skokem na místo výskytu (`Hledani.astro`, `hledani.*`, `nalez.*`). Písma Fraunces a Source Sans 3 z originálu a balíčky pro ně jsou pryč |
| mosladil (vlastní) | stránka domu a obce: karta s údaji, časová osa po stoletích, obyvatelé jako seznam (`KartaMista`, `Timeline`, `Obyvatele`) |
| skill rodokmen (mosladil) | příběhy podle doby s kresbou, kapitolami a přechodem na další (`pribehy.js`, `PribehNav`, `KartaPribehu`, `tools/kresba.py`), zajímavosti v kartách s prameny (`zajimavosti.js`), hledání v pramenech (`zapisy.astro`), náhled člověka po najetí na jméno (`NahledOsoby`) |
| mosladil (vlastní) | čitelnost a ovládání (`vylepseni.css`: délka řádku, deník na mobilu jako karty, plochy pro prst, kontrast štítků), světlá hlavička jako výchozí (`hlavicka_svetla.css`, tmavá přes `hlavicka`), rozměry obrázků po sestavení (`rozmery.mjs`), posazení kreslených map podle dnešních parcel (`posad_mapu.py`), události „př. n. l.“, další klíče `texty` a `galerie.skryte`; stránka Domy se u jediného domu nenabízí |
| skill rodokmen (mosladil) | **přepínač webů** v hlavičce: seznam ze společného webu rodiny (`web.json → rodina`) nebo vlastní (`weby`); `prepinac.py` a `prepinac.css` jsou v obou skillech totožné, hlídá to `test_menu.py`. Ikona webu je domek, číslo domu (`znak`) skončilo |
| mosladil (vlastní) | život člověka na ose s věkem (`zivot.js`), kratší úvod, popisek `texty.nejstarsi_zminka` a `nazev_kratky` |
| mosladil (vlastní) | **výběr domu** (`VyberDomu.astro`, `podle-domu.js`, `sloupce.js`): pole `domy` v hlavičce příběhu a řádek `domy:` u zajímavosti, příběhy na stránce domu, výběr v pramenech; přepínač na Jménech a Statistikách má stejný vzhled |
| mosladil (vlastní) | **přihlášení účtem Google** přes Cloudflare Access (`pristup.py`, `pristup.sablona.js`, brána), `kontrola.py` upozorní na neúplné nastavení a starou bránu v `nasazeni/`; **dobové kresby** k příběhům (`kresba.py`, pravidla v `reference/pribehy.md`). `prepinac.*`, `pristup.*`, `kresba.py` a brána Netlify jsou totožné s forkem rodokmen-skill, hlídá to otisk v `tests/test_menu.py` |

## V čem se fork liší od originálu

- **Porta fontium**: originál nechává stahování na uživateli. Ve forku smí `portafontium.py` stahovat pro soukromé
  nevýdělečné bádání, jen čtené snímky a jeden požadavek za 10 s (robots.txt). Zveřejnění obrázků dál jen se souhlasem
  archivu. Pravidlo je v `tools/podminky.json`, `tools/slusne.py`, `reference/podminky.md` a `reference/portaly.md`.
- **Bez dat se nic nemění**: stránky Jména a Statistiky, odkazy v menu a vlastní texty se objeví, až když je projekt má
  v datech.

## Verze

| Verze | Datum | Co je nového |
|---|---|---|
| 0.23.0+mos.5 | 2. 1. 2027 | přihlášení účtem Google místo hesla; v přepínači webů i rodokmeny a společný web rodiny, se stejným seznamem a fotkami (klíč `znak` zrušen, místo čísla domu je domek); kresby příběhů s oděvem, domy a nářadím podle roku; nepoužitelná odpověď na rodinnou otázku zastaví export |
| 0.23.0+mos.4 | 2. 1. 2027 | srozumitelnější ikony v menu: mapa u starých map, špendlík u dnešní mapy, dva domky u seznamu domů a u čtvrti; na konci příběhu vede jen karta dalšího příběhu, `kontrola.py` hlásí oddíl „Kde číst dál“; pod kapitolami příběhu už nejsou odkazy Dům v roce; v záhlaví úvodu jediné tlačítko, obrázek vede na totéž místo |
| 0.23.0+mos.3 | 1. 1. 2027 | výběr domu na stránkách Příběhy, Zajímavosti a Prameny, příběh u více domů; příběhy podle témat (`tema`, `web.json → temata`), dlouhé století na časové ose začíná hlavními událostmi (`hlavni=True`), „dnes“ místo letošního roku v pásu držitelů; v menu Dům číslo N a Všechny domy (u obce), skupina s jedinou položkou je rovnou odkaz, krátké karty domů |
| 0.23.0+mos.2 | 1. 1. 2027 | příběhy podle doby s vlastní kresbou, život člověka na ose, zajímavosti v kartách, hledání v pramenech, kratší úvod; osa domu otevře století s nejvíc událostmi, popisek nejstarší zmínky, krátký název na mobil; světlá hlavička, čitelnost a větší plochy pro prst, `posad_mapu.py`; Jména a Statistiky uspořádané jako v rodokmenu; ikona webu s číslem domu (`znak`) |
| 0.23.0+mos.1 | 1. 1. 2027 | sloučený originál 0.23.0 a vývoj po něm (do `907b63a`); web vypadá jako web rodokmenu, hledání odkudkoli, přehlednější stránka domu a obce, přepínač webů (`web.json → weby`). Odkaz na zápis uprostřed věty je teď číslo za slovem jako v originálu |
| 0.22.0+mos.15 | 31. 12. 2026 | větší písmo a tisk v patičce; Otázky na sousedy; Jména a Statistiky jen pro vybrané domy (`podle_domu` jako seznam); 3D model jako stránka webu (`sestav.py --web`), zvýraznění kopců (`prevyseni`), jméno domu v nadpisu karty, odkaz na skupinu domů, tlačítko 3D na stránkách domů. Kdo má model jako samostatnou stránku, nic měnit nemusí |
| 0.22.0+mos.14 | 28. 12. 2026 | nástroje z rodokmenu: Berní rula (`bernirula.py`), co je z knihy přečtené (`precteno.py`), mapa svazku a přepočet folia na snímek. Hřbitovní pasporty už neukazují dopravní značky, padlí bez obce se vypíšou zvlášť |
| 0.22.0+mos.13 | 28. 12. 2026 | sloučený vývoj originálu (do `78f565f`): pozemkový katastr je čitelný, bere se z jedné mapy. Od ivo-studensky: „16. století“ se řadí do své doby, otisky 1 : 1000 na Moravě, štítek „tehdy“ jen u dvojic fotek, návody k městským domům |
| 0.22.0+mos.8 | 25. 12. 2026 | `domy.py` → `OBEC["podoby_jmena"]`: tabulka na stránce obce, jak se jméno obce v různých letech psalo, s prameny |
| 0.22.0+mos.8 | 26. 12. 2026 | `reference/prameny.md`: sčítání, ke kterému chybějí archy domů, může mít aspoň přehled obce po číslech domů (lidé, zaměstnání, dobytek) |
| 0.22.0+mos.8 | 26. 12. 2026 | nasazení na Cloudflare za heslem, 3D model městské čtvrti, porovnání tehdy a dnes jako doplněk. Dosavadní modely vypadají stejně |
| 0.22.0+mos.10 | 26. 12. 2026 | `web.json` → `udalosti_na_uvodu`: úvodní stránka ukáže vybrané události domu (podle pole `rok`) místo prvních šesti; odkazy a zvýraznění fungují i v otázkách na stránce Co hledáme |
| 0.22.0+mos.11 | 26. 12. 2026 | 3D model: odkaz na dům (`#cp=5`) i víc domů (`#cp=1,8`) z příběhů, tlačítka skupin (`skupiny`, třeba dvory jednoho rodu), jména u vybraných domů (`domy` → `jmeno`); na mobilu karta nezakrývá vybraný dům |
| 0.22.0+mos.12 | 26. 12. 2026 | 3D model: značka místa má jedno tlačítko místo dvou. Poprvé značku zapne a přiletí k ní, podruhé ji vypne |
| 0.22.0+mos.9 | 26. 12. 2026 | oprava: odkaz na začátku věty nebo hned za jiným odkazem zůstane v textu, dřív se změnil v číslo poznámky a jeho slova zmizela |
| 0.22.0+mos.7 | 25. 12. 2026 | `web.json` → `poznamky_udalosti`: poznámky událostí na časové ose pod „Víc“ (vypnuté, dokud je projekt nezapne) |
| 0.22.0+mos.6 | 25. 12. 2026 | sloučený vývoj originálu po 0.22.0 (do `1df50bc`, zatím bez vydané verze): vězni a nuceně nasazení v Arolsen Archives (`arolsen.py`), Památkový katalog zase hledá; vlastní úpravy beze změny |
| 0.22.0+mos.5 | 25. 12. 2026 | `web.json` → `nejstarsi_zminka`: rok první zmínky na úvodu, když nejstarší událost je jen odhad |
| 0.22.0+mos.4 | 25. 12. 2026 | menu ve čtyřech rozbalovacích skupinách podle skillu rodokmen. Vlastní položky `menu.navic` se skupinou 3 jsou teď v Obec a mapy (dřív vedle Hledat) |
| 0.22.0+mos.3 | 25. 12. 2026 | Dnes před lety na úvodu, odkazy z kapitol příběhu na Dům v roce, návod k prověrce zajímavostí, ukázková data v `docs/ukazka` a nové obrázky v README |
| 0.22.0+mos.2 | 25. 12. 2026 | Dům v roce s pásem držitelů, stránka každého člověka, lehčí stránka domu a Prameny. Dům bez dvou držitelů s rokem a projekt bez `lide.json` vypadají jako dřív, jen dlouhý seznam pramenů je sbalený |
| 0.22.0+mos.1 | 24. 12. 2026 | sloučený originál 0.22.0 a vývoj po něm (do `5d0a995`): databáze vojáků VÚA, osudy obyvatel za války, pražské tituly Městské knihovny, neveřejná strana Krameria nezastaví celou dávku; vlastní úpravy beze změny |
| 0.21.0+mos.7 | 24. 12. 2026 | Ves ve 3D: karta domu se otevře i kliknutím na číslo domu |
| 0.21.0+mos.6 | 24. 12. 2026 | Ves ve 3D: modul `model3d/` s ukázkovou vsí, návodem a testem, oddíl v README |
| 0.21.0+mos.5 | 24. 12. 2026 | Méně míst s mapou: volba `mapa_v_obci` přesune mapu na stránku obce a zruší ji v menu, stránka Staré mapy může mít jiný název, doplňky webu jdou vložit i na stránku obce. Bez nastavení se nic nemění |
| 0.21.0+mos.4 | 23. 12. 2026 | sloučený vývoj originálu po 0.21.0 (do `2d41f97`, zatím bez vydané verze): matriky SOA Litoměřice do Mapy matrik, nové prameny (cizí rodokmeny, mapa urbářů a pozemkových knih), „nenalezeno“ z rukopisu je předběžné; vlastní úpravy beze změny |
| 0.21.0+mos.3 | 23. 12. 2026 | Mobil: rozbalené menu pod názvem na celou šířku (chyba z originálu), menu se zavře posunem stránky, klepnutím mimo a Esc; Dům v čase nepřetéká přes okraj obrazovky |
| 0.21.0+mos.2 | 23. 12. 2026 | Národní archivní portál na nové adrese archiv.gov.cz (`narp.py`), hláška u starých id fondů |
| 0.21.0+mos.1 | 23. 12. 2026 | sloučený originál 0.21.0: kniha v indexu matrik podle adresy, starší id knih ZA Opava; vlastní úpravy beze změny |
| 0.20.0+mos.5 | 23. 12. 2026 | Dům v čase: všechny ovládací prvky v pravém sloupci vedle mapy, mapa na výšku okna, hrana porovnání s úchytem a tažením kdekoli v obrázku, šipky ← → na celé stránce |
| 0.20.0+mos.6 | 23. 12. 2026 | README: sekce „Co je v tomto forku navíc“ s obrázky z ukázkového projektu (vymyšlená data, otevřené mapy Holašovic) v `docs/fork_*.jpg` |
| 0.20.0+mos.4 | 23. 12. 2026 | Dům v čase: porovnání dvou map vedle sebe, odkazy `mapy_odkazy` |
| 0.20.0+mos.3 | 22. 12. 2026 | Dům v čase: přepínač letecké snímky / mapy; letecké měřické snímky 1965–2002 přes Zeměměřický úřad |
| 0.20.0+mos.2 | 22. 12. 2026 | Dům v čase (mapy domu v jednom rámci s posuvníkem), pravidla „Příběh a fakta“ z rodokmenu, zvýraznění `**text**` |
| 0.20.0+mos.1 | 22. 12. 2026 | sloučený originál 0.20.0 a vývoj po něm (do `c3a0346`): snímky židovských matrik z vademecum.nacr.cz, zápisy do indexu matrik po dávkách, srozumitelné chyby u snímků, přepracované README; vlastní úpravy beze změny |
| 0.19.0+mos.3 | 19. 12. 2026 | sloučený vývoj originálu po 0.19.0 (do `40a6dbd`, zatím bez vydané verze): odkazy v krátkých textech, porovnávač map na výšku okna, přísnější podmínky projektu, nové prameny; vlastní úpravy beze změny |
| 0.19.0+mos.2 | 15. 12. 2026 | Jména a Statistiky pro každý dům zvlášť, přepínač domů |
| 0.19.0+mos.1 | 15. 12. 2026 | sloučený originál 0.19.0, vlastní úpravy beze změny |
| 0.18.0+mos.1 | 15. 12. 2026 | první verze forku: nastavení webu ve `web.json`, Porta fontium, stránky Jména a Statistiky, `FORK.md` |

## Jak zapisovat změny

Každá změna proti originálu má řádek v tabulce „Co je odkud“ (zdroj, co přináší, co se vynechalo). Mění-li chování
originálu, i bod v části „V čem se fork liší“. Pak zvyš verzi (viz níže) a přidej řádek do tabulky „Verze“. Údaje
z konkrétního projektu (obec, číslo domu, jména) sem nepatří, fork je veřejný.

## Aktualizace

```bash
git remote add upstream https://github.com/vzoha/dejiny-domu-skill.git      # jednou
git config rerere.enabled true
git fetch --all
git merge upstream/master        # nová verze originálu
```

README je rozcestník a popisuje jen změny forku, podrobnosti jsou v `docs/funkce/`. Při konfliktu v něm nech naši verzi (`git checkout --ours README.md`), text originálu
do něj nevracej.

Po sloučení zvyš verzi (např. `0.20.0+mos.1`) na třech místech: `skills/dejiny-domu/VERZE`,
`.claude-plugin/plugin.json` a README. Pak spusť testy (`python3 -m unittest discover tests`, chtějí Pillow) a nástroje
v projektu obnov přes `python3 -I skills/dejiny-domu/tools/novy_projekt.py <složka projektu>`.
