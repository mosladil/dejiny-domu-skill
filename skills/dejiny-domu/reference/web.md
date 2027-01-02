# Web – stavba, nastavení, zveřejnění

Web je statický (Astro + vyhledávání Pagefind), data bere z `data/` přes `tools/export_web.py`.
Stránky: úvod (lákadlo, hlavní dům s časovou osou, zajímavosti, mapa), příběhy (jeden, nebo rozcestník s kartami
+ galerie fotek po skupinách), zajímavosti, obec (údaje, časová
osa a fotky bez domu), domy (seznam), stránka domu (čísla v čase, časová osa, držitelé, obyvatelé, mapa, fotky, prameny), staré mapy
(Dům v čase: mapy s `zarovnani` ve stejném rámci kolem domu s posuvníkem přes roky a přepínačem Vše / Jen letecké snímky / Jen mapy a plány, druh podle názvu mapy nebo pole `druh` v `mapy.json` – `snimek` / `mapa`; volba „porovnat vedle sebe“ dá vpravo od posuvné hrany jinou mapu; pod prohlížečem odkazy z `web.json → mapy_odkazy`: `[{"text", "url", "popis"}]`, třeba pohled v eArcheo; bez nich mapy stejné `skupiny` vedle sebe, se stejným `vyrez` prolínání; seznam všech map), mapa (OpenStreetMap, letecký snímek a katastr ČÚZK), prameny (s výřezem,
rámečkem, přepisem a překladem), „Co hledáme“, výzkumný deník, hledání, „Co je nového“ (jen s `data/novinky.md`).

## Příkazy (ve složce `web/`)
| příkaz | co dělá |
|---|---|
| `npm ci` | jednou na začátku a po aktualizaci šablony (stáhne knihovny přesně podle `package-lock.json`, ~1 minuta) |
| `npm run data` | převede data do webu (vždy po změně dat; funkční Python 3 vyhledá `scripts/data.mjs`) |
| `npm run build` | sestaví web do `dist/` |
| `npm run uklid` | smaže `dist/` a obrázky v `public/` (`npm run nahled` je obnoví) a uvolní tím místo; pouštěj po skončení práce s webem nebo po nasazení, ne po každém sestavení (to je vytvoří znovu, u velkého projektu minuty) |
| `npm run nahled` | data + build + náhled na http://localhost:4321 (Ctrl+C ukončí) |
| `npm run dev` | vývojový režim při úpravách vzhledu |
| `npm run nasadit` | data + build + nahrání na Netlify |

Náhled spouštěj na pozadí a uživateli pošli odkaz. **Port:** když je 4321 obsazený (jiný projekt), Astro tiše přejde na další (4322…) –
skutečnou adresu vyčti z výstupu (`Preview server running at …`) a před odesláním odkazu ověř, že na ní je tento projekt
(titulek stránky). Vzhled si ověř sám (snímek obrazovky přes prohlížeč, je-li k dispozici).

## `data/web.json`
```json
{
 "nazev": "Horní Lhota čp. 12",
 "popis": "Popis pro sdílení (web je noindex).",
 "zapati": "Dohledáno v digitalizovaných pramenech SOA Třeboň a ČÚZK",
 "kontakt": {"jmeno": "Novákovým", "email": "…"},
 "prihlaseni": {"uvod": "Tenhle web je zatím jen pro známé.", "otazka": "…", "odpoved": "…"},
 "uvod": {"nadpis": "Lákavý nadpis", "odstavce": ["2–3 věty, které chytí"], "foto": "klic_obrazku_ve_vyrezech", "foto_popis": "…"},
 "hlavni_dum": "12",
 "pribeh": {"menu": "Příběh domu", "tlacitko": "Přečíst příběh čp. 12", "hlavni": "cp12"},
 "pojmy": {"misto": "osada", "misto_2": "osady", "stred": "kapličky"},
 "menu": {"popisky": {"/zapisy/": "Zápisy"}},
 "galerie": {"skupiny": [{"id": "tehdy", "nazev": "Tehdy a dnes", "uvod": "Stará fotka a dnešní ze stejného místa."}]},
 "zajimavosti_na_uvodu": [{"nadpis": "Nejstarší zmínka", "text": "1351 – …"}],
 "udalosti_na_uvodu": ["1838", "10. 11. 1858"],
 "texty": {"domy": "Úvodní věta stránky Domy", "pribehy": "Úvodní věta stránky Příběhy"},
 "hlavicka": "tmava",
 "nahled": {"port": 4329, "jmena": ["dum.domaci-sit"]},
 "lide": {"poznamky": {"matky": "Výklad k číslům"}, "zijici": false},
 "weby": [{"nazev": "Horní Lhota čp. 12", "popis": "chalupa na návsi", "adresa": "https://lhota.example.cz"}],
 "novinky": false,
 "verejny": false
}
```
- `kontakt.jmeno` je ve 3. pádě („Napište Petrovi na …“).
- `verejny`: `true` až u webu, který je otevřený všem (`prihlaseni.otevreny`) – pak zápatí nepíše „neveřejný web“.
- **Když uživatel nechce vymýšlet otázku** („jen pro rodinu“, „vygeneruj heslo“): otázka „Heslo k rodinnému webu
  (pošle vám ho <jméno>)“ a odpověď jako náhodná heslová fráze ze 3 slov z dějin domu + číslo (`secrets`), např.
  `mlyn-kaple-hamr-42`. Uživateli řekni, ať ji rodině pošle zvlášť od odkazu.
- **Přihlášení:** otázka, na kterou znají odpověď jen ti, komu je web určený – rodina, sousedé, spolek
  (ne snadno dohledatelná na sociálních sítích).
  Odpověď se porovnává bez diakritiky a velkých písmen. Na serveru i v cookie prohlížeče je jen její otisk (SHA-256),
  samotná odpověď je jen v `data/web.json` projektu (na web se nedostane). Musí mít aspoň jedno písmeno a–z nebo číslici
  (jiná písma než latinka se odstraní – kontrola i export to hlídají). Krátkou nebo běžnou odpověď (jméno, obec) ale jde z otisku uhádnout zkoušením,
  proto ať ji uživatel nepoužívá jako heslo jinde. Bez odpovědi nasazení (`npm run nasadit`, `deploy-caprover`)
  skončí chybou; otevřený web jen výslovně přes `"otevreny": true` v `prihlaseni`, heslo na hostingu přes `"hosting": true`.
  Je to lehká ochrana proti náhodným návštěvníkům, ne bankovní zabezpečení – citlivé věci na web nepatří.
- `uvod.foto` = klíč obrázku ve `vyrezy/` (ulož přes `vyrez.py`). `odstavce` piš bez odkazů, nejvýš s jedním: dál vede tlačítko a karty.
- `hlavni_dum`: čp. hlavního domu (úvodní stránka ho ukáže s časovou osou); bez něj první dům. U projektu celé vsi
  nebo osady, kde jsou domy rovnocenné, `"hlavni_dum": false` – žádný dům nebude zvýrazněný. `pribeh` viz `pribehy.md`
  (`pribeh.hlavni` = slug příběhu, kam vede tlačítko na úvodu; bez něj vede na rozcestník `/pribehy/`).
- `galerie.skupiny`: názvy, úvodní věta a pořadí skupin fotek (`skupina` v `dokumenty.json`) na stránce příběhů,
  na stránce domu (jeho fotky, `domy`) a na stránce obce (fotky bez `domy`).
  Fotky bez skupiny jdou na konec („Další fotografie“). `galerie.skryte`: skupiny, které jsou jen obrázky k příběhům a v galerii být nemají.
  Klik na fotku otevře prohlížeč celé galerie s popiskem a údaji o snímku: na počítači šipky a ←/→, Esc zavře,
  na mobilu fotky pod sebou od vybrané; Zpět prohlížeč zavře. Bez JavaScriptu odkaz otevře obrázek jako dřív.
- `pojmy`: jak se říká místu webu, když to není obec – `misto` (1. pád: osada, enkláva, čtvrť) a `misto_2` (2. pád),
  vyplňte oba. Převezmou je menu, nadpisy, tlačítko mapy a věty o místě (velké písmeno doplní šablona); adresa
  `/obec/` i druh místa „Sousední vsi“ zůstanou. `stred` = 2. pád za „… od“ ve vzdálenosti v bublině mapy (náměstí,
  kapličky); bez něj „středu <misto_2>“. Bez `pojmy` obec / obce / návsi.
- `poznamky_udalosti: true`: `note` u událostí domu a obce se ukáže na časové ose pod rozbalovacím „Víc“. Bez něj na web nejde.
  Než ho zapneš, všechny poznámky přečti: pracovní věty a údaje o žijících lidech oprav nebo vyřaď.
- `nejstarsi_zminka`: rok první písemné zmínky pro úvod (`1351`). Bez něj nejmenší letopočet ze všech událostí, a to může být
  i odhad vzniku vsi („nejspíš před rokem 1250“). Pak ho vyplň. Týká-li se jen domu (dům ve městě), změň popisek:
  `texty.nejstarsi_zminka`, např. „Nejstarší zmínka o místě“.
- `udalosti_na_uvodu`: události hlavního domu (pole rok), které úvod ukáže sbalené v kartě domu. Bez něj je jen popis domu.
- `menu.popisky`: jiný popisek stávající položky menu podle adresy stránky. Má přednost před popiskem odvozeným
  z `pojmy.misto` i před `pribeh.menu`. Popisek `/mapy/` (třeba „Dům na mapách“) je i nadpisem té stránky.
- `mapa_v_obci: true`: mapa domů a míst je na stránce obce (nad časovou osou), položka Mapa z menu zmizí a `/mapa/`
  tam přesměruje. Hodí se, když je bodů málo a map na webu moc. Pravidlo pro hosta: ves v Obci, dům na mapách domu.
- `texty`: vlastní úvodní věta, když výchozí nesedí: `domy`, `pribehy`, `prameny`, `zajimavosti` (dokončení věty „Co nás … překvapilo – “)
  a `mapy` (s tečkou na konci celá věta, bez ní začátek a roky map web doplní). Popisky: `nadpis_obce` místo jména obce
  (dům ve městě: „Čtvrť Na Kopečku“), `drive_tez` místo „Dříve též“.
- `hlavicka`: `"tmava"` = tmavě hnědá hlavička webu, jinak světlá.
- `nahled`: port náhledu (víc projektů na jednom počítači) a jména, pod kterými ho smí otevřít ostatní v domácí síti
  (`astro preview --host`). Na nasazený web vliv nemá. Upravuj tady, ne v `astro.config.mjs`, ať aktualizace nemá konflikt.
- `lide`: stránky Jména a Statistiky, viz `lide.md`.
- `novinky`: `false` = majitel novinky nechce – export stránku „Co je nového“ ani blok na úvodu nevytvoří a Claude
  se na ně už neptá (Novinky níž).
- **Přepínač webů** pod názvem webu (víc domů, rodokmeny): má-li rodina společný web (skill rodokmen-rodina), stojí seznam i fotky
  jen v něm a tady stačí `"rodina": {"slozka": "~/nase-rodina", "adresa": "https://dum.example.cz"}` (`adresa` = tenhle web). V hlavičce je
  pak název ze seznamu, `nazev` zůstává na úvodu a na kartě prohlížeče. Změna seznamu se ukáže po dalším sestavení a nasazení webu.
  Bez společného webu dej stejný seznam `weby` do `web.json` všech projektů: `nazev` (podle něj se vlastní web pozná, jinak `"tady": true`),
  `popis`, `adresa`, u rodokmenu `"druh": "rodokmen"` a `"avatar": "avatar_jana"` (`vyrezy/avatar_jana.jpg`). Nespuštěný web nech bez `adresa`, zatím se neukáže.
- `nazev_kratky`: název do hlavičky na mobilu, když se `nazev` láme na dva řádky.
- `indexovat`: `true` = vyhledávače smí web najít. Bez něj má každá stránka `noindex` (výchozí, chrání soukromí
  lidí z domu). Zapni jen u otevřeného webu, který uživatel výslovně chce mít ve vyhledávání.
- **Otevřený web a podmínky archivů:** obrázek, který archiv bez souhlasu nedovoluje zveřejnit (`podminky.md`),
  export na otevřený web nedá. U zápisu zůstane přepis, překlad a odkaz na snímek v archivu. Kontrola je vypíše.
  Stejně tak fotku s `"verejne": false` v `dokumenty.json` (pamětník souhlasil jen s webem pro rodinu); fotky bez
  `verejne` jsou na webu a kontrola je vypíše k rozhodnutí. Fotky s `verejne: false` skryje i web bez odpovědi na
  přihlašovací otázku (export pak bránu vypne).
- **Vlastní doplňky webu** (tlačítko, odkaz v patičce, skript): soubor `web/src/doplnky/<název>.astro`. Vykreslí se
  na místech `uvod`, `uvod-dum`, `dum` (prop `dum`), `obec` (nad časovou osou), `pribeh` (prop `slug`), `paticka` a `konec` a podle propu
  `misto` sám rozhodne, kde něco ukáže (`{Astro.props.misto === 'paticka' && <> · <a href="…">…</a></>}`).
  Aktualizace skillu nepřepíše soubory navíc ve `web/src/` – vlastní stránky (`web/src/pages/<název>.astro`) ani
  složku `doplnky/`. Úpravy souborů šablony v projektu s gitem sloučí s novou šablonou a smazané nevrátí (stará
  verze jde do zálohy); konflikty vypíše a v souboru je označí `<<<<<<<`/`>>>>>>>`, vyřeš je před sestavením webu.
  Bez gitu (nebo poprvé po zavedení slučování) soubor šablony přepíše a úpravu je třeba převzít ze zálohy.
- **3D model vsi:** stránka, na které jde otáčet vsí podle stabilního katastru a prolnout ji se starou mapou a dneškem.
  Nabídni ho, až je web hotový a uživatel chce ukázat celou ves: půdorysy a čísla domů se musí přečíst z mapy a ověřit,
  to je hlavní práce. Městská čtvrť z 20. století jde podle katastrální mapy 1 : 1 000 (`krytina: tašky`). Návod `model3d/README.md` ve složce skillu; `python3 -I SKILL_DIR/model3d/sestav.py <složka
  s ves.json> web/public/model --web`, stránka `/model/` se vykreslí ve vzhledu webu; položku do `menu.navic` přidej sám.
- **Vlastní stránka v menu:** `menu.navic` ve `web.json`, např. `[{"url": "/sousede/", "nazev": "Sousedé",
  "popis": "kdo bydlel vedle", "skupina": 2}]`. Skupina: 1 Příběhy, 2 Dům a lidé, 3 Obec a mapy, 4 Prameny; položka jde na
  její konec, `popis` (nepovinný) je drobně pod názvem. Celé menu je v `web/src/layouts/Base.astro` (`groups`). Adresa jen `/…` (stránka tohoto webu);
  jinou export odmítne. Data si stránka načte sama, např.
  z `web/src/doplnky/<název>.json`.
- **Otázky na sousedy:** co může vědět jen rodina, piš do `archivni_dotazy.md` pod nadpis `## Otázky na sousedy` (nebo `Otázky na
  pamětníky`), po lidech (`###`), každou s políčkem `- [ ]` a větou, k čemu odpověď je. „Co hledáme“ na oddíl dá nahoře tlačítko.
  Zodpovězenou označ `- [x]` a připiš odpověď. **Proč:** uživatel se ptá v hospodě z mobilu a v dlouhém seznamu archivů je nenajde.
- **Větší písmo a tisk** jsou v patičce každé stránky. Příběh jde vytisknout na A4; vlastní strom nebo schéma v příběhu dej do
  `<div data-strom="…">`, tisk ho nerozdělí přes dvě strany.
- Šablona `web.json` je prázdná – název nastav hned na začátku.
## Zveřejnění na Netlify (výchozí, zdarma)
1. Uživatel si založí účet na netlify.com (stačí přihlášení přes Google/GitHub) – udělá sám.
2. Přihlášení CLI (otevře prohlížeč) – dej uživateli: `! cd web && npx -y netlify-cli@latest login`.
   První stažení netlify-cli je velké a na pomalé síti padá (`ETIMEDOUT`) – předem ho stáhni sám:
   `cd web && npx -y --fetch-retries=5 --fetch-retry-maxtimeout=120000 netlify-cli@latest --version`.
   Když `!` nejde (cloudové prostředí): `npx -y netlify-cli@latest login --request "Dejiny domu"` vypíše odkaz a číslo
   lístku – uživatel odkaz otevře a schválí, pak `npx -y netlify-cli@latest login --check <lístek>`.
3. Založení webu a propojení složky (interaktivní, jednou) – dej uživateli:
   `! cd web && npx -y netlify-cli@latest sites:create` (zvolí tým a název → adresa `https://<název>.netlify.app`),
   případně `npx netlify-cli link`, pokud web už existuje. Je-li uživatel už přihlášený, jde web založit i bez dotazů
   (můžeš spustit sám): `cd web && npx -y netlify-cli@latest sites:create --name <název> --account-slug <tým>`.
   **Windows:** když `!` běží ve Windows PowerShellu 5.1 (`&&` tam nefunguje a `npx` blokuje Execution Policy), ať uživatel
   otevře PowerShell 7 nebo Příkazový řádek, přejde do složky `web` a spustí `npx -y netlify-cli@latest login` (a `sites:create`).
4. Nasazení: `cd web && npm run nasadit` (můžeš spustit sám; vypíše adresu webu).
5. Ověř: otevři adresu **v anonymním okně** → musí se ukázat přihlašovací otázka; po správné odpovědi web.
   Ukáže-li se místo ní přihlášení k Netlify (401, „Login Redirect“), zdědil web ochranu týmu („Team protection“).
   Uživatel ji vypne v administraci webu: Project configuration → Access & security → Visitor access. (V novém rozhraní: Project configuration → General → Visitor access → „Customize this project’s visibility“ → **Public** → Save; „Public“ znamená jen bez přihlášení k Netlify, web dál chrání přihlašovací otázka.) Web pak chrání
   přihlašovací otázka – proto znovu ověř v anonymním okně, že se ukáže.
   Přihlášení zajišťuje Netlify Edge Function `web/netlify/edge-functions/brana.js` (generuje ji export).
Další aktualizace = jen `npm run nasadit`. Vlastní doménu lze nastavit v administraci Netlify.

**Pozor:** „Netlify Drop“ (přetažení složky v prohlížeči) neumí Edge Functions → web by byl bez přihlášení. Nepoužívat.

## Zveřejnění na Cloudflare (vlastní doména, za heslem)
Pro uživatele, který má doménu v účtu Cloudflare a je přihlášený ve wrangleru (`npx wrangler whoami`; přihlášení
`! npx wrangler login` dělá sám).
1. `python3 -I SKILL_DIR/nasazeni_cloudflare/zaloz.py <projekt> <doména> [jméno workeru]` vytvoří `nasazeni/` a doplní `.gitignore`.
2. Otázku a heslo dej do `web.json` → `prihlaseni`. Bez hesla skript nenasadí nic.
3. `nasazeni/nasadit.sh` z kořene projektu: kontrola dat, sestavení a nahrání.
   Doménu a certifikát založí Cloudflare při prvním nasazení, naběhnou do pár minut.
4. Ověř, že bez hesla server vrací 401 na úvod, na některý obrázek z `/img/` i na `/model/`, a s heslem 200.
Brána (`nasazeni/brana.js`) běží před každým souborem, i před obrázky a 3D modelem. Soubor může mít nejvýš 25 MB.

## Přihlášení účtem Google (volitelné)
Jen na výslovné přání a u webu na vlastní doméně v Cloudflare. Lidé se pak místo hesla přihlásí účtem Google, seznam
e-mailů vede uživatel v Cloudflare Access. Účty a nastavení v Cloudflare a u Googlu dělá uživatel sám.
1. V Cloudflare Zero Trust si přidá přihlašování Googlem a aplikaci typu self-hosted s přesnou adresou webu (více rodinných
   webů = víc adres v jedné aplikaci, **ne** hvězdička `*.domena`: zachytila by i weby, které mají zůstat na heslo)
   a pravidlem Allow pro vyjmenované e-maily.
2. Do `web.json` patří jméno týmu (to před `.cloudflareaccess.com`) a AUD tag aplikace:
   `"prihlaseni": {…, "google": {"tym": "novakovi", "aud": "<64 znaků>"}}`. Tajné nejsou. E-maily patří jen do Cloudflare.
3. Nasaď (`nasazeni/nasadit.sh`) a ověř v anonymním okně, že web pošle na přihlášení Googlem.

Projekt se starší složkou `nasazeni/`: `brana.sablona.js` a `nasadit.sh` vezmi znovu z `SKILL_DIR/nasazeni_cloudflare/`.

- Kdo není na seznamu, neprojde ani s heslem. To uživateli řekni předem.
- Po úspěšné zkoušce navrhni `odpoved` a `otazka` smazat: dovnitř pak vede jen Google, a to i při vypnutém Accessu (web je zavřený pro všechny).
  Dokud tam heslo je, slouží jako záloha pro vypnutý Access.
- Platí jen pro tento web; weby v přepínači se řídí každý svým nastavením. Odhlášení: `/cdn-cgi/access/logout`.

## Vlastní webhosting (FTP)
Má-li uživatel běžný webhosting a chce ho použít: `cd web && npm run data -- --nasazeni && npm run build`, pak obsah
`web/dist/` nahraje přes FTP (WinSCP, Total Commander). Přihlašovací otázka tam nefunguje (je to Netlify Edge Function),
proto heslo nastaví uživatel v administraci hostingu (zaheslování adresáře) a do `web.json` dej
`"prihlaseni": {"hosting": true}`. Export a kontrola pak web berou jako neveřejný. Ověř v anonymním okně, že se ptá
na heslo. Bez hesla je web otevřený komukoli: pak `"otevreny": true` a pravidla otevřeného webu.

## Novinky („Co je nového“)
Než nasadíš **větší změnu na web, který už je nasazený**, a projekt nemá `data/novinky.md` ani `"novinky": false`,
zeptej se jednou, jestli majitel chce na webu stránku „Co je nového“. Při „ne“ zapiš `"novinky": false` do `web.json`
(`zapis.py web novinky <vstup>`, ve vstupu jen `false`) a už se neptej. Při „ano“ (nebo když soubor už je)
zapiš novinku před nasazením:
- **Zapiš,** když přibude nová stránka (příběh, dům, mapa, skupina fotek), když se stránka výrazně přepracuje
  nebo když nový nález změní, co o domě víme.
- **Nezapisuj** opravu slova, doplnění pramene ani úpravu vzhledu. **Proč:** novinky čte člověk, který se vrací;
  dlouhý seznam drobností by v něm schoval to podstatné.
- Na začátek `data/novinky.md` oddíl `## <datum nasazení d. m. rrrr>` s jednou až třemi odrážkami a odkazy na nový
  obsah (`data.md`); text ukaž uživateli.

Úvod ukáže nejvýš 3 oddíly z posledních ~3 měsíců (k poslednímu `npm run data`), `/novinky/` je archiv všech.

## Náhled v Claude desktop
Projekt má `.claude/launch.json` – náhled webu v Claude desktop spustí `npm --prefix web run dev` (port 4321). Data se
předtím musí vyexportovat (`cd web && npm run data`). Když náhled nenaběhne (třeba na Windows, kde je `npm` jako `npm.cmd`),
zkus v `launch.json` `"runtimeExecutable": "node"` a `"runtimeArgs": ["web/node_modules/astro/bin/astro.mjs", "dev", "--root", "web"]`
(Astro 7 má spouštěč `astro.mjs`, ne `astro.js`). Server běží jen na tomto počítači – nepřidávej `--host`.

## Vlastní server (pokročilé)
- Docker: `web/Dockerfile` (build Astro → nginx s `nginx.conf` z `nginx.sablona.conf`). Před buildem image vždy `npm run data`.
- CapRover: `npm run deploy-caprover` (vyžaduje nainstalovaný a přihlášený `caprover` CLI).

## Úpravy vzhledu
Vzhled je stejný jako u webu rodokmenu. Styly: `web/src/styles/global.css` (základ a barvy v `:root`), nad ním `modern.css`
(karty, časová osa, formuláře) a `hlavicka.css` (hlavička, menu, hledání) – vzhled měň v `modern.css`. Písma jsou systémová,
nic se nestahuje. Rozložení `web/src/layouts/Base.astro`, stránky `web/src/pages/`, ikony `web/src/lib/ikony.js`.
Upravuj jen na přání uživatele a po úpravě zkontroluj web na mobilu i počítači.

## Dnes před lety (úvod)
Pod čísly na úvodu nejbližší výročí (dnes, jinak do 10 dní): události domů a obce s celým datem a narození a úmrtí v domě.
Vznikne samo od 20 takových událostí (`tools/vyroci.py`), vypne ho `web.json` → `"vyroci": false`. Jen `doc` a `lit`.

## Dům v roce (stránka domu)
Pás držitelů s posuvníkem: pro zvolený rok ukáže držitele, kdo v domě žil, sčítání, události domu i obce a nejbližší mapu
z Domu v čase (jen hlavní dům). Objeví se sám od dvou držitelů s rokem, počítá `tools/dum_v_roce.py`. Odkaz na rok:
`/dum/<slug>/#rok=1880`. Mezera mezi držiteli je „nevíme“, `do` bez roku se nedomýšlí (jen „dosud“ = dodnes).
Lidé jsou z `lide.json`, barva rodiny z pole `rod` u držitele. Prameny domu jsou od 13 zápisů sbalené podle druhu bez výřezů.

## Mapa
Mapa (`components/HouseMap.astro`) má OpenStreetMap, ortofoto ČÚZK (WMS `ags.cuzk.gov.cz/arcgis1/services/ORTOFOTO`) a dnešní
katastr (WMS `services.cuzk.cz/wms/wms.asp`, vrstva `KN`). Staré mapy jsou obrázky v `mapy.json` (ne georeferencované).
- Body: domy z `domy.py` (s `lat`/`lon`) a místa z `mista.json` (pole viz `data.md`), barva podle `druh` (`lib/places.js`).
- Úvodní výřez = domy a místa do 700 m od obce (`OBEC` lat/lon); přepínač **Ves / Okolí** vlevo nahoře (pod +/−) ukáže i vzdálená místa.
  Na stránce domu se mapa přiblíží na dům a přepínač nemá.
- **Vysvětlivky** vlevo dole (jen stránka Mapa) – jen barvy a „přibližná poloha“, nic dalšího; na mobilu sbalené.
- **Bublina** = malá karta: druh, název, vzdálenost od středu obce (`STRED` v `places.js`, výchozí „návsi“), štítek přibližné
  polohy, popis, odkaz. Vybraný bod se zvětší a dostane klidný prstenec (bez animace).
- Stránka Mapa má pod mapou **seznam míst** po skupinách jako karty; „Na mapě“ přiblíží bod a otevře bublinu
  (`el.fmap.select(i)`, pořadí bodů = domy s polohou, pak `mista.json`).

## Aktualizace staršího projektu
Znovu spusť `python3 -I SKILL_DIR/tools/novy_projekt.py <složka projektu>`. Data (`data/`, výřezy) zůstanou, `tools/` se přepíše
a soubory ve `web/`, které se liší od nové šablony, taky – staré verze uloží do `pracovni/zaloha_web_<datum>/` a vypíše jejich seznam.
Upravoval-li jsi s uživatelem vzhled (styly, stránky), převezmi úpravy ze zálohy (porovnej soubory) a ověř web. Pak ve `web/`
`npm ci` a `npm run data`. Starou šablonu přihlášení `export_web.py` odmítne s výzvou k aktualizaci.
