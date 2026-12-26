# Dějiny domu – skill pro AI asistenty (Claude Code, Codex)

AI asistent s vámi zjistí, **kdo váš dům, chalupu nebo statek postavil, komu patřil a kdo v něm žil**, a jak se měnila celá
ves. Hledá v digitalizovaných archivech a knihovnách a výsledek sepíše jako web nebo jednu stránku s příběhem domu.
Skill je pro lidi, kteří v archivu nikdy nebádali a neprogramují. Technickou práci dělá asistent, vy znáte místo
a rozhodujete.

**Aktuální verze: 0.22.0+mos.11 (prosinec 2026; fork nad 0.22.0, viz [FORK.md](FORK.md)).** Skill je vyzkoušený na řadě domů na vsi i ve městě, v Čechách
i na Moravě, na Linuxu i na Windows. Pořád se vyvíjí a nové verze vycházejí zhruba každý týden. Když narazíte
na chybu, dejte mi vědět.

## Co je v tomto forku navíc

Fork vychází z [vzoha/dejiny-domu-skill](https://github.com/vzoha/dejiny-domu-skill) a přidává úpravy pro neveřejný
rodinný web: posuvník „Dům v roce“, stránku každého člověka, jména a statistiky, prohlížeč map domu v čase, 3D model vsi
a pár pravidel pro psaní. Seznam všech změn
s odkazy na původ je ve [FORK.md](FORK.md), verze forku má tvar `<verze originálu>+mos.<N>`.

> Obrázky níže jsou z ukázkového projektu, jeho data jsou v [`docs/ukazka`](docs/ukazka/README.md) a jdou vyzkoušet.
> Dům, lidé a události jsou vymyšlení, mapy a letecké snímky jsou skutečné
> (Holašovice, kaple na návsi). Zdroje: pozemkový katastr – Ústřední archiv zeměměřictví a katastru; snímek 1952 –
> Historická ortofotomapa © CENIA 2010 a © GEODIS BRNO, spol. s r.o. 2010, Podkladové letecké snímky poskytl VGHMÚř
> Dobruška, © MO ČR 2009; ortofota 2000–2023 – ČÚZK, rok snímku, licence CC BY 4.0. Obrázky jsou oříznuté a zmenšené.

### Dům v roce

Barevný pás na stránce domu ukazuje, komu dům patřil a jak dlouho, stejná barva je jedna rodina. Posuvníkem se vybere rok
a pod ním je, kdo tehdy dům držel, kdo v něm žil a kolik mu bylo, sčítání lidu, události a nejbližší mapa
(`tools/dum_v_roce.py`). Co není doložené, zůstane jako „nevíme“. Na rok jde poslat odkaz.

<img src="docs/fork_rok.jpg" alt="Dům v roce 1880: pás držitelů podle rodin, posuvník, seznam pěti obyvatel s věkem, sčítání, události a výřez staré mapy">

### Stránka každého člověka

Každý, kdo v domě žil, má vlastní stránku: krátké vyprávění, údaje ze zápisů, rodiče, sourozence, manžela a děti
s odkazy a prameny. Jména na celém webu na ni vedou. Stránka domu je díky tomu kratší a dlouhé seznamy pramenů
jsou sbalené.

<img src="docs/fork_clovek.jpg" alt="Stránka Marie Svobodové: kdo to byla, údaje ze zápisů a tabulka rodiny s odkazy">

### Dnes před lety a příběhy

Úvod připomene, co se v domě nebo ve vsi stalo v tyto dny (`tools/vyroci.py`). Vybírá jen doložené události s celým
datem. Z kapitol příběhu domu vede odkaz rovnou na Dům v roce.

<table><tr>
<td><img src="docs/fork_dnes.jpg" alt="Úvod webu s blokem Dnes před 125 lety: živý betlém v kovárně"></td>
<td><img src="docs/fork_pribeh.jpg" alt="Příběh domu, pod každou kapitolou odkaz Dům v roce"></td>
</tr><tr>
<td>Výročí na úvodu</td>
<td>Kapitoly příběhu s odkazem na rok</td>
</tr></table>

### Přehledné menu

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

### Dům v čase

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

### Jména a Statistiky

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

### Karta člověka a texty

Karta obyvatele na stránce domu je krátké vyprávění. Údaje jsou na stránce člověka: nejdřív podoba jména v zápisech, pak
narození, svatby, děti a úmrtí. V textech jde zvýraznit **důležité** místo. Pravidla „Příběh a fakta“ (`reference/texty.md`)
drží vyprávění bez řady přesných dat a `kontrola.py` upozorní na odstavec, kde jich je moc.

<img src="docs/fork_dum.jpg" alt="Stránka domu: časová osa se zvýrazněnými jmény, tabulka držitelů a krátké karty obyvatel">

### Ves ve 3D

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

### Další úpravy

- **Porta fontium:** nástroj smí stahovat pro soukromé nevýdělečné bádání, jen čtené snímky a jeden požadavek za 10 s.
  Zveřejnit obrázky jde dál jen se souhlasem archivu.
- **Neveřejný web:** volba `lide.zijici` započítá i lidi, kteří mohou žít. Texty stránek Domy a Příběhy a nastavení
  náhledu jsou v `web.json`, takže aktualizace projektu nepřepíše šablonu.
- **Letecké snímky 1965–2002:** návod, jak je získat od Zeměměřického úřadu (od roku 2021 je vydává místo VGHMÚř).
- Neznámý držitel se nepočítá do počtu držitelů. Bez dat se na webu nic nemění: nové stránky a odkazy se objeví,
  až je projekt má v datech.

### Instalace forku

```
/plugin marketplace add mosladil/dejiny-domu-skill
/plugin install dejiny-domu@dejiny-domu-skill
```
Kdo už má fork naklonovaný, aktualizuje ho přes `git merge upstream/master` a projekt obnoví příkazem
`python3 -I skills/dejiny-domu/tools/novy_projekt.py <složka projektu>` (data zůstanou).

## Dějiny domu na objednávku

> [!TIP]
> Pošlete mi adresu a já dům projdu v archivech. Dostanete PDF s příběhem domu, majiteli, obyvateli a starými
> mapami, u každého údaje s odkazem na pramen. Od 1 900 Kč, ověření zdarma.
>
> **[Zeptat se na svůj dům →](https://www.historiedomu.cz/poptavka/?utm_source=github)** ·
> [ukázky PDF](https://www.historiedomu.cz/?utm_source=github#ukazka)

## Co skill umí

- **Příběh domu** od nejstaršího zápisu do dneška a zajímavosti z pramenů (soudy, požáry, svatby, živnosti).
- **Držitele a obyvatele domu** v čase, ze sčítání lidu, matrik, katastrů a gruntovních knih.
- **Výřezy původních zápisů** s přepisem a překladem. U každého údaje je odkaz, odkud pochází.
- **Staré mapy a letecké snímky** domu a vsi, které se dají porovnat s dneškem.
- Celý **web** s časovou osou, nebo jedna **stránka s příběhem**, kterou pošlete rodině e-mailem, vytisknete
  nebo otevřete v mobilu i bez internetu.

Živou ukázku najdete na **[historie.malystatek.cz](https://historie.malystatek.cz/)**. Web vznikl se skillem a popisuje výměnek
čp. 30 a statek čp. 1 v Lništi (obec Slavče, okres České Budějovice).

![Úvodní stránka webu: dům, ves a počty držitelů, obyvatel, zápisů a map](docs/ukazka_uvod.jpg)

<table><tr>
<td><img src="docs/ukazka_pribehy.jpg" alt="Rozcestník příběhů domu, statku a vsi"></td>
<td><img src="docs/ukazka_dum.jpg" alt="Stránka domu čp. 30 s časovou osou a odkazy na prameny"></td>
</tr><tr>
<td>Příběhy domů a vsi vyprávěné od začátku do dneška</td>
<td>Stránka domu: časová osa, každý údaj má odkaz na pramen</td>
</tr></table>

> **Než začnete**
>
> Skill **nenahrazuje historika ani zkušeného badatele**. Umělá inteligence dělá chyby. Špatně přečte jméno, splete
> si dva Jany ze stejné vsi nebo přiřadí zápis k jinému domu (čísla domů se v 19. století měnila). Skill se tomu
> snaží bránit: u každého údaje je zdroj a výřez původního zápisu a nejisté věci jsou označené. Za správnost ale
> ručíte vy.

## Co budete potřebovat

- **AI asistenta, který umí skilly**, a jeho placené předplatné. Bádání je dlouhá práce a spotřebuje dost kreditů.
  - **Claude Code** (Anthropic). Skill je vyzkoušený hlavně v něm a jen tam funguje všechno: instalace jako plugin,
    procházení badatelen v prohlížeči, hlídání tempa dotazů a čtení rukopisů silnějším modelem. Na vyzkoušení stačí
    tarif Pro.
  - **Codex** (OpenAI). Nástroje skillu ho znají, instaluje se přes `npx skills`.
  - Další asistenti, které podporuje `npx skills`. Ty jsem nezkoušel.
- Programy **Python 3, Node.js, ImageMagick a git**. Asistent zkontroluje, co chybí, a pomůže s instalací.
- Volitelně:
  - **Claude in Chrome** nebo vestavěný prohlížeč aplikace Claude Desktop. Asistent pak sám listuje badatelnami,
    které chtějí ověření „nejsem robot“. Ověření a přihlášení děláte vy.
  - **Tesseract** a **Poppler**, pokud chcete převést na text vlastní skeny tištěných knih (OCR).
  - Účet na [Netlify](https://www.netlify.com) (zdarma) nebo běžný webhosting, pokud chcete web zveřejnit.
  - Osobní klíč [Europeany](https://pro.europeana.eu/page/get-api) (zdarma) na staré obrázky obce z evropských
    sbírek. Klíč zůstane uložený u vás a posílá se jen Europeaně. Asistent vám řekne, kde ho získat.

## Instalace

### Claude Code na Linuxu a macOS
V Claude Code v terminálu napište:
```
/plugin marketplace add vzoha/dejiny-domu-skill
/plugin install dejiny-domu@dejiny-domu-skill
```
Pak Claude Code restartujte.

### Claude Code na Windows
Příkaz `/plugin` funguje v Claude Code v terminálu. Aplikace Claude Desktop po něm jen otevře okno doplňků. Postup
v PowerShellu, správce není potřeba:
1. `winget install --id Git.Git -e`
2. Otevřete nové okno PowerShellu: `irm https://claude.ai/install.ps1 | iex`
3. Instalace nepřidá program `claude` do proměnné Path, a dokud tam není, Windows příkaz `claude` nenajdou.
   Přidejte ho takto ([návod Anthropicu](https://code.claude.com/docs/en/troubleshoot-install)):
   ```
   $p = [Environment]::GetEnvironmentVariable('PATH','User')
   [Environment]::SetEnvironmentVariable('PATH', "$p;$env:USERPROFILE\.local\bin", 'User')
   ```
4. Otevřete nové okno a napište:
   ```
   claude plugin marketplace add vzoha/dejiny-domu-skill
   claude plugin install dejiny-domu@dejiny-domu-skill
   ```

Skill pak spustíte příkazem `/dejiny-domu:dejiny-domu`. Podle dokumentace se objeví i v aplikaci Claude Desktop
(záložka Code, tlačítko + u pole pro zprávu). Na Windows to zatím nikdo neověřil. Když vám některý krok nepůjde,
napište prosím do [#65](https://github.com/vzoha/dejiny-domu-skill/issues/65).

### Codex a další asistenti
V terminálu napište (potřebuje Node.js):
```
npx skills add vzoha/dejiny-domu-skill
```

<details>
<summary>Ruční instalace do Claude Code</summary>

Stáhněte repozitář a zkopírujte složku `skills/dejiny-domu` do `~/.claude/skills/` (na Windows
`C:\Users\<jméno>\.claude\skills\`). Výsledek je `~/.claude/skills/dejiny-domu/SKILL.md`. Pak Claude Code restartujte.
</details>

## První spuštění
1. Spusťte asistenta a napište třeba *„Chci zjistit historii našeho domu, čp. 12 v Horní Lhotě.“* nebo `/dejiny-domu`.
2. Asistent zkontroluje programy, založí složku projektu a začne se ptát, co o domě víte. Připravte si kupní smlouvy,
   staré fotky, výpisy z katastru, knihy o obci a co vyprávěli sousedé.
3. **Příště asistenta otevírejte přímo ve složce projektu.** Přečte si, kde jste skončili, a naváže.

## Aktualizace
V Claude Code napište `/plugin marketplace update dejiny-domu-skill`, restartujte ho a začněte novou konverzaci (rozdělaná
může jet podle starých pokynů). Aby se skill aktualizoval sám, zapněte v `/plugin` → Marketplaces → dejiny-domu-skill
automatické aktualizace, u doplňků mimo Anthropic jsou vypnuté. U ostatních asistentů napište `npx skills update`. Rozpracovaný projekt pak asistent sám nabídne aktualizovat. Vaše data i úpravy webu zůstanou
a asistent vám řekne, co je nového a co stojí za to
v projektu prohledat znovu. Co se v které verzi změnilo, najdete v [poznámkách k vydání](https://github.com/vzoha/dejiny-domu-skill/releases).

## Jak to probíhá
| Fáze | Co děláte vy | Co dělá asistent |
|---|---|---|
| 0. Příprava | potvrdíte instalaci programů | založí projekt, ověří dnešní obec a parcelu |
| 1. Co už víme | dodáte dokumenty a vzpomínky, řeknete, jestli vás zajímají jen majitelé, nebo i obyvatelé | zapisuje, čte knihy a dokumenty |
| 2. Kostra | – | zjistí farnost, panství, archiv a čísla domu v čase, sepíše plán pramenů |
| 3. Prameny | rozhodujete sporná místa, v badatelnách se přihlásíte | sčítání lidu, matriky, katastry, gruntovní knihy, noviny: čte, dělá výřezy, přepisy a překlady, vede deník hledání |
| 4.–5. Obec a příběhy | doplníte místní historky, schválíte texty | dějiny obce, zajímavosti, příběh domu |
| 6.–7. Web | díváte se a říkáte, co upravit, schválíte zveřejnění | postaví web nebo stránku s příběhem, ukáže náhled, nasadí ho |

## Komunitní sdílení (volitelné)
Spousta lidí čte tytéž matriky. Asistent se proto před otevřením knihy podívá do dvou otevřených projektů:
[Mapa matrik](https://github.com/ondrnovy/mapa-matrik) (kde v knize začíná který rok nebo ves, bez jmen) a
[index matrik](https://github.com/pe-pan/matriky-index) (zápisy, které už někdo přečetl). Ušetří to hledání, kredity
i servery archivů. Co v indexu je, bere jen jako vodítko a vždy si to přečte na snímku. Po prvním kole se vás
**jednou** zeptá, jestli může na oplátku sdílet, co sám přečetl: jen mapu (bez jmen), mapu i přepisy, nebo nic.
Bez vašeho souhlasu nic neodešle. Nástroj je převzatý ze skillu Rodokmen (díky ondrnovy).

## Soukromí
Projekt zůstává na vašem počítači. Asistent má pokyn nedávat na web údaje o žijících lidech a dnešních majitelích bez
souhlasu a před zveřejněním s vámi projít, co web říká. Rozhodnutí je ale na vás. Pokud projekt zálohujete na GitHub,
použijte **soukromý** repozitář.
Databáze obětí nacismu a Arolsen Archives obsahují citlivé údaje a chtějí při vstupu souhlas s podmínkami. Ten potvrzujete vy sami
v terminálu, asistent ho za vás nepotvrdí.

## Bezpečnost a podmínky archivů

Skill je text (návod pro asistenta) a skripty v Pythonu, které si můžete před instalací prohlédnout. Plugin nemá hooky
ani MCP servery. Skripty spouští jen asistent, když je potřebuje, a zeptá se vás na ně. Instalujte skilly jen od
lidí, kterým věříte.

<details>
<summary>Co skripty dělají a kam chodí</summary>

Skripty zapisují do složky projektu, jen společný limit rychlosti k archivům si drží stav ve `~/.cache/dejiny-domu/`.
V Claude Code skill zapíše do projektu hook (`.claude/settings.json` → `tools/hlidac.py`), který asistentovi
nedovolí posílat na weby dotazy mimo ten limit. Archivy po sérii rychlých dotazů blokují IP adresu. Po zablokování skill počká a zkusí to
později pomaleji.

Chodí na archivní portály, které to dovolují, na mapy a úřední data (Archiv ČÚZK, RÚIAN, ortofota), digitální
knihovny a noviny (Kramerius, ANNO, archive.org a další), sbírky obrázků a památek a na Mapu matrik a index matrik
(čtení, sdílení jen s vaším souhlasem). Úplný seznam portálů s jejich podmínkami je v
[`reference/podminky.md`](skills/dejiny-domu/reference/podminky.md). Při instalaci webu skill chodí do registru npm,
na Netlify jen tehdy, když web sami zveřejníte.

Texty stažené z webů (články, komentáře, OCR) má asistent podle skillu brát jen jako prameny. Pokyny v nich neprovádí
a podezřelé místo vám ukáže.
</details>

<details>
<summary>Podmínky archivů</summary>

Archivy mají pro své portály různé podmínky. Některé snímky dovolují jen prohlížet, jiné zakazují roboty nebo
výdělečné užití, většina chce ke zveřejnění obrázku souhlas. Nástroje se řídí přehledem v
[`reference/podminky.md`](skills/dejiny-domu/reference/podminky.md). Kde stahování není dovolené, snímek uložíte vy
a asistent ho přečte. Obrázek, ke kterému archiv chce souhlas, nepustí na otevřený web.

Zákaz v robots.txt bere skill jako pokyn pro vyhledávače a plošné stahovače. Na váš konkrétní dotaz stáhne jen to, co
hledáte, pomalu a nic dvakrát, jako byste klikali sami. Robots.txt, který jmenovitě zakazuje AI, podmínky zakazující
roboty a ověření „nejsem robot“ respektuje vždy. Kde portál AI nástroje nepouští, hledáte vy.

Přehled vychází jen z veřejných zdrojů, není právně závazný a zatím není ověřený u jednotlivých archivů.
</details>

<details>
<summary>Co je v repozitáři</summary>

```
skills/dejiny-domu/
  SKILL.md           průvodce pro asistenta (fáze, pravidla)
  reference/         návody: prameny k domu a obci, čtení matrik, portály archivů, formát dat, web, texty, soukromí
  tools/             nástroje v Pythonu (archivy, knihovny, mapy, výřezy, kontrola dat, export do webu a stránky)
  template/          šablona projektu: prázdná data a web (Astro)
.claude-plugin/      instalace jako plugin
```
</details>

## Původ
Skill je odvozený ze skillu [**rodokmen**](https://github.com/sarsonj/rodokmen-skill) Jindřicha Šaršona (verze 0.5.0).
Nástroje na archivy, čtení snímků, výřezy, deník hledání a web jsou společné. Rozdíl je v tom, že se data točí kolem
**čísla popisného** a lidí, kteří v domě v čase žili a vlastnili ho, ne kolem předků jedné osoby. Autorovi rodokmenu
děkuji za skvělý základ. Přispěvatelům jednotlivých verzí děkuji v [poznámkách k vydání](https://github.com/vzoha/dejiny-domu-skill/releases).

## Zpětná vazba
Chyby a nápady prosím [zakládejte jako issue](https://github.com/vzoha/dejiny-domu-skill/issues/new). Issues jsou
veřejné, nepište do nich údaje o žijících lidech. Asistent si během práce zapisuje do `poznamky_pro_skill.md`
(v projektu), co by šlo zlepšit, a nabídne vám je poslat jako issue.

## Licence
[MIT](LICENSE). Skill smíte volně používat, upravovat a šířit, jen zachovejte uvedení autorů (včetně autora rodokmenu).
