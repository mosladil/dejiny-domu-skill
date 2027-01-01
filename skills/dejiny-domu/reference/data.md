# Formát dat projektu

Všechna data jsou v `data/`. Web se z nich generuje (`npm run data`), nikdy needituj `web/src/data/site.json` ručně.
Po změnách spusť `python3 -I tools/kontrola.py`.
Položky do JSON souborů přidávej a měň přes `python3 -I tools/zapis.py` (zachová formát souboru, viz SKILL.md).
Co `zapis.py` neumí (soubor, který nezná, třeba `podminky_projekt.json`; smazání mapy, dokumentu nebo místa), `domy.py`
a markdown uprav nástrojem pro úpravu souborů, vždy jen dotčené místo. Proč: přepsání celého souboru smaže, co mezitím
zapsala jiná session nebo uživatel, a může rozbít formát.

**Po opravě** jména, čísla nebo roku vyhledej starou hodnotu v celém `data/` (i v textech a `STAV.md`) a oprav ji. Zopakuj
hledání, která na ní stála, hlavně ta bez výsledku, a projdi čtení s „(?)“, jestli nejde o totéž jméno. Do deníku přidej
řádek „opravuje ř. N“, starý nemaž. Proč: stará hodnota jinak přežije a čerpá se z ní dál.

## Stavy doložení (`st`)
| stav | význam |
|---|---|
| `doc` | přečteno přímo na snímku pramene (matrika, gruntovní kniha, sčítání, katastr, mapa). Vždy s `r` |
| `lit` | z literatury (kniha, článek, vlastivěda), vždy se `zdroj` („Vlastivěda okresu, 1899, s. 389“); text online jako odkaz `[Vlastivěda, s. 389](https://…)`, na časové ose je klikací |
| `prob` | pravděpodobné (shoda jména, doby a čísla, ale ne přímý doklad, třeba před ztotožněním přečíslování), v `note` proč |
| `fam` | od majitele nebo pamětníka (vyprávění), případně z domovního dokumentu, který nemáš naskenovaný |
| `unk` | neznámé |

`st` říká, **odkud** údaj je. **Jak jistě** platí, říkají dvě nepovinná pole (na webu jako štítek vedle stavu):
- `cteni="nejiste"` – písmo nejde jistě přečíst (jméno, číslo, rok), v textu „Novák (?)“;
- `dum="nejiste"` – zápis se k domu váže jen odhadem (sedí jméno a doba, ne číslo domu); vždy s `note` proč.

`doc` tedy znamená „čteno ze snímku“, ne „pravda“: písař se mohl splést a údaj může mít výhradu.
**Čtení a výklad zvlášť:** v překladu, poznámkách i deníku odděl, co v prameni stojí, od výkladu („čteno: Jan ze
Lniště; výklad: asi bratr držitele“). Příbuzenství, totožnost osoby a komu patří přípisek jsou výklad, pokud je zápis
neříká. Proč: neoznačená domněnka se po čase čte jako doklad.
**Rodinný dokument** (kupní smlouva, stavební povolení, fotka s datem) naskenuj do `dokumenty/`, zapiš jako zápis
druhu `J` se svazkem `{"archiv": "u rodiny Novákových", "svazek": "Kupní smlouva 1923", "soukrome": true}`
(`soukrome` = žádný portál, kontrola nechce odkaz). Údaj z něj je `doc` s `r` – ne `fam`.

## `domy.py`
```python
OBEC = dict(nazev="Horní Lhota", jine_nazvy="Ober-Lhotta", obec="Dolní Lhota, okres Pelhřimov",
            farnost="Dolní Lhota", panstvi="Kamenice (8 domů) a Pacov (10 domů)",
            popis="…", lat=…, lon=…)
# volitelně: tabulka „Jak se jméno psalo“ na stránce obce (řádky v pořadí, jak je napíšeš; podoba přesně podle pramene)
OBEC["podoby_uvod"] = "Písaři psali podle sluchu."
OBEC["podoby_jmena"] = [
 dict(rok="1352", podoba="Lhotta", kde="Listina, vydaná tiskem", st="lit", zdroj="Vlastivěda okresu (1899), s. 389"),
 dict(rok="1786", podoba="Lhotta Horžegssy", kde="Matrika, česky", st="doc", r=["lhota_krest_cp12_1786"]),
]
OBEC_UDALOSTI = [
 dict(rok="22. 7. 1352", text="Ves poprvé zmíněna v listině…", st="lit",
      zdroj="Vlastivěda okresu (1899), s. 389"),
]
D = {
 "12": dict(nazev="", druh="chalupa", st="doc", popis="…", lat=…, lon=…,
     cisla=[("1771–1827", "čp. 21 (?)"), ("od 1827", "čp. 12")],
     udalosti=[dict(rok="1890", text="Sčítání lidu: 7 osob, hospodář …", st="doc", r=["lhota_scitani_cp12_1890"])],
     drzitele=[dict(od="1786", do="1820", n="Jan Novák", jak="koupě od otce za 300 zl.", st="doc", r=[…], note="")],
     obyvatele=[dict(n="Anna Nováková", y="1857–?", role="dcera hospodáře", f=["* 1857 Horní Lhota 12"], st="doc", r=[…])],
     note=""),
}
ISSUES = [("Kdy dům dostal číslo 12?", "Otevřené: v matrice 1786 je Novák na čp. 4…")]
```
- Klíč domu = číslo popisné **jako text** („12“, „12a“, „ev. 3“). Adresa stránky `/dum/12/`.
- Klíč je jen označení domu v datech (`r`, `hlavni_dum`, `domy` v `dokumenty.json`). Když čp. k rozlišení nestačí,
  zvol klíč jiný a číslo dej do `cp` (na webu „čp. 12“, chybí = klíč):
  - **víc částí obce se stejným čp.**: `"lhota-12": dict(cp="12", cast="Horní Lhota", …)`, `cast` = část obce
    (na webu „Horní Lhota čp. 12“). Dům v hlavní části `cast` nemá.
  - **nový dům na místě starého** (starý zbořen, nový dostal stejné číslo): dva domy, např. `"12"` a
    `"12-stary"` s `cp="12"`, oba s obdobím v `cisla`. Stejné číslo ještě neznamená stejný dům a nové číslo nový dům
    – co je stejná stavba, rozhodni podle pramenů a napiš do `note`.
- Kontrola upozorní na dva domy se stejným `cp` a `cast`, kterým chybí období v `cisla`.
- `nazev`: jedno krátké jméno („U Nováků“, „Stará hospoda“), nebo prázdné. Přezdívky po hospodářích, německá a starší
  jména s obdobím patří do `popis`. Proč: `nazev` jde do nadpisu, seznamu domů i na mapu.
- `rok` / `od` / `do` jako text: „1352“, „22. 7. 1352“, „asi 1600“, „před 1654“. Web řadí podle prvního čtyřčíslí,
  bez něj přibližně podle století („konec 18. století“, „50. léta 20. století“); „80. léta“ bez století skončí na konci.
- `udalosti`: stavba, požár, přestavba, dělení gruntu, prodej, sčítání (shrnutí domácnosti), válka, elektrifikace…
  `hlavni=True` (i v `OBEC_UDALOSTI`) označí pár nejdůležitějších: století s víc než 15 událostmi ukáže nejdřív jen je, ostatní
  tlačítkem. Bez značek ukáže prvních deset.
- `drzitele`: jeden řádek = jeden držitel (u manželů „Jan a Marie Novákovi“), `jak` = koupě / dědictví / přiženění / dražba / přídělem.
  `rod` (nepovinné) = společné jméno rodiny, která dům držela přes víc držitelů, i po dceři (`"Novákovi a potomci"`): na webu
  jedna barva pásu a součet let.
- `obyvatele`: lidé, kteří v domě žili (i výměnkáři, čeleď, nájemníci). `f` krátká fakta
  (`* narození`, `× sňatek`, `† úmrtí`). **Žijící jen jméno** (soukromí).
- Na stránky Jména a Statistiky mají lidé vlastní soubor `lide.json` (narození, úmrtí, pohlaví, rodiče), viz `lide.md`.
- `cisla`: všechna čísla domu v čase, dvojice (období, číslo). Ztotožnění doložit v `udalosti` nebo `note`.
- `pribeh` (volitelně): krátký příběh přímo na stránce domu, seznam odstavců; `pribeh_nadpis` (výchozí „Příběh
  domu“). Hodí se u sousedních domů. Delší příběh patří do `data/pribeh_cp<adresa>.md` (`pribehy.md`).
- `poradi` (volitelně): číslo pro pořadí v seznamu domů (menší dřív, bez něj 0), třeba hlavní statek první.

## `zaznamy.json` – zápisy z pramenů
```json
[{"klic": "lhota_scitani_cp12_1890", "svazek": "trebon_123456", "snimek": 65, "druh": "S",
  "datum": "1890", "nazev": "Sčítání lidu 1890, Horní Lhota čp. 12",
  "shrnuti": "Hospodář Jan Novák (* 1830), manželka Marie, 4 děti, čeledín…",
  "odkaz": "https://digi.ceskearchivy.cz/DA?…&id=123456&page=65"}]
```
- `klic`: malá písmena bez diakritiky, `obec_druh_cp_kdo_rok` (druh: krest, snatek, umrti, scitani, grunt, katastr,
  mapa, kronika, kniha…). Je to i název obrázku a adresa `/zdroj/<klic>/` na webu. Klíč s číslem jiného domu
  nebo špatně přečteným jménem oprav `zapis.py --prejmenovat` (změní odkazy i obrázky), zbytečný zápis `--smazat`.
  Proč: čtenář klíč vidí v adrese a ruční přejmenování mine některý z odkazů (domy, příběhy, výřezy).
- `souhlas` (volitelně): souhlas archivu se zveřejněním obrázku, kdo a kdy („SOA Třeboň, e-mail 5. 11. 2026“).
  Bez něj obrázek z archivu, který zveřejnění dovoluje jen se souhlasem, nepustí kontrola na otevřený web (`podminky.md`).
  Stejné pole platí v `mapy.json`.
- `druh`: N křest, O sňatek, Z úmrtí, I rejstřík, S sčítání, G gruntovní / pozemková kniha, K katastr, M mapa,
  C kronika, L literatura, J jiný.
- U literatury (`L`) je `snimek` strana a `odkaz` odkaz do Krameria / Google Books, výřez = sken strany.
- `bez_obrazku` (volitelně): důvod, proč zápis záměrně nemá výřez („DNNT – stahovat zakázáno“). Kontrola pak
  výřez ani rámeček nechce; web i PDF ukážou zápis bez obrázku.

## `svazky.json`
`{"trebon_123456": {"archiv": "SOA Třeboň – SOkA Pelhřimov", "portal": "digi.ceskearchivy.cz",
"svazek": "Sčítání lidu 1890, Horní Lhota", "popis": "Horní Lhota", "url": "…"}}`. Matriky přes `aron_img.py … svazek`, `mza.py svazek` apod.
Gruntovní knihy: „Velkostatek Kamenice, gruntovní kniha Horní Lhota 1650–1780, inv. č. …“.
`svazek` podle katalogu archivu (podle něj ho uživatel najde v badatelně). Stejně archiválii označ v chatu, citaci
i `archivni_dotazy.md`: archiv, fond (NAD a název), inv. č., u matrik i signatura. Nemá-li inv. č., napiš to a uveď,
co katalog má (karton, manipulační číslo). Cizojazyčný název v původním jazyce
a za ním český překlad v hranatých závorkách: „Ortschronik I. [Kronika obce I.]“. Proč: citace, deník i text pak
používají stejný název a dva svazky téhož jména (rukopis × tisk) rozliš rokem nebo druhem.
`signatura` a `farnost` (jen matriky SOA Litoměřice, `"162/2"`, `"Horní Lhota"`): Mapa matrik je vede podle signatury,
adresa svazku ji neobsahuje. Nemusí se psát, když popis svazku obsahuje „sign. 162/2“ a archiv „Farní úřad Horní Lhota“.
`licence` a `licence_url` (volitelně): licence materiálu, když ji zdroj uvádí („CC BY 4.0“) – web ji ukáže u zápisu.
Obě adresy podle pravidla v oddílu „Adresy odkazů“.

## `prepisy.json`, `zvyrazneni.json`
`{"<klic>": {"orig": "[Číslo domu] 30\n[Jméno] …", "cs": "Překlad celou větou…"}}`,
`orig` po sloupcích s `[Názvem sloupce]`, nejisté „(?)“, nečitelné „[…]“.
**Nečitelné nedoplňuj** obvyklou formulací ani tím, co víš odjinud. „(?)“, „[…]“ a obě možnosti čtení přenes i do `cs`,
deníku, `domy.py` a textů; závěr, který na nich stojí, je nejvýš `prob`. Ověření platí jen pro údaje, které se znovu
četly, ne pro celý zápis. Proč: bez značky bere další práce domněnku jako přečtenou.
U smluv a předání hlavního domu je `orig` celý zápis i s okraji. Co jinde vynecháš, popiš („[vynecháno: roboty
a dávky]“), „[…]“ je jen nečitelné. Proč: co je důležité, se ukáže až později a z teček nejde poznat, co chybí.
U gruntovních knih vysvětli staré pojmy
(kopa, vejrunk, výminek, závdavek) v `cs`. Rámečky zapisuje `ramecek.py`. Přepis s údaji, které na web nesmí
(jména vězňů, nemoci), drž celý v `pracovni/`, do `prepisy.json` jen verzi pro web: vše odtud jde do exportu.

## `mapy.json` – staré mapy a letecké snímky
```json
[{"img": "mapa_lhota_1827_cisarsky_otisk", "rok": "1827", "nazev": "Stabilní katastr – císařský otisk",
  "zdroj": "ČÚZK, Archiv ČÚZK, císařský otisk B2/a/6C 570, list 4", "url": "https://ags.cuzk.gov.cz/archiv/openmap.html?typ=cioc&idrastru=B2_a_6C_570-1_4", "popis": "Čp. 12 je dřevěný dům (žlutě) u cesty…",
  "skupina": "ves", "vyrez": {"crs": "EPSG:5514", "bbox": [-747980.0, -1183760.0, -747680.0, -1183460.0]}}]
```
- Obrázek přes `vyrez.py dokumenty/<soubor> <img> 0,0,1,1` (celý) nebo s výřezem (vznikne `vyrezy/` i `zdroje/`).
- `skupina`: mapy ke vzájemnému porovnání. Web je ukáže **vedle sebe**; **prolíná** je posuvníkem jen tehdy, když
  mají všechny stejný `vyrez` (souřadnicový systém a rohy, odchylka do 1 % šířky) a obrázek s poměrem stran
  výřezu. Kontrola řekne, proč skupina prolínaná není. Mapa bez skupiny je jen v galerii.
- `vyrez`: kus krajiny na obrázku, `{"crs": "EPSG:5514", "bbox": [x0, y0, x1, y1]}` (S-JTSK v metrech, jako
  posílá dotaz na mapový server). `ipr_praha.py --zapsat` ho zapíše sám, `cuzk_archiv.py mapa` ho vypíše.
  Platí pro celý stažený obrázek (`vyrez.py … 0,0,1,1`), po oříznutí už ne. Bez vyrezu = jen vedle sebe.
  Ani stejný výřez nedokazuje, že mapa sedí: stará mapa mívá polohové chyby, pozdější doplňky nebo plán, který
  se nepostavil, a bílé místo neznamená, že tam nic nestálo.
  **Snímky obrazovky od uživatele (geoportál, Mapy.cz) `vyrez` nedostávají** (výřez ani měřítko neznáš, odhad
  by prolínání jen předstíral; automatické zarovnání přes OpenCV selhává – jiná sezóna, rozlišení). Pro prolínání stáhni
  sérii se stejným bbox (WMS/ArcGIS export, např. ortofota ČÚZK po letech, `cuzk_archiv.py mapa` se stejným poloměrem).
- `zarovnani`: mapa jde do prohlížeče **Dům v čase** (stránka Staré mapy): všechny mapy domu natočené a zvětšené do
  stejného čtverce kolem domu, posuvník přes roky, sousední mapy se prolnou, nahoře čárkovaně obrys dnešní parcely.
  Postup (`tools/dum_v_case.py`, podrobně `--help`):
  1. jednou `dum_v_case.py ramec --parcela "st. 12"` → `zapis.py web mapy_v_case pracovni/mapy_v_case.json`
     (střed a obrys z dnešního katastru, výchozí 160 × 160 m),
  2. mapy s `vyrez` (ortofota, pozemkový katastr, CENIA): `"zarovnani": {"cisty": "<čistá mapa bez elipsy>"}`,
  3. ostatní (otisky, originální mapy, náčrty, letecké měřické snímky, Státní mapa): `"zarovnani": {"cisty": …,
     "body": [[x, y, "ramec", fx, fy], …]}` – 3–4 stejná místa na mapě a na už zarovnané mapě s nejbližší kresbou
     (`dum_v_case.py mrizka` vykreslí mřížku s čísly pixelů). Katastry a náčrty proti pozemkovému katastru (lomy
     parcely domu a sousedů), letecké snímky proti nejbližšímu ortofotu (rohy budov), Státní mapu proti ortofotu
     z blízkého roku, další vydání proti ní. Nejstarší mapa proti mladší ze stejné řady (otisk proti originální
     mapě). **Pozor na stejná čísla parcel:** parcela domu se v čase rozšiřuje (dům prodloužený k silnici,
     přikoupený dvůr), lomy ber z hranic, které se nezměnily. Popisky čísel nejsou body (bývají jinde).
  4. `dum_v_case.py zarovnej` → `vyrezy/cas_<img>.jpg` a `pracovni/cas_kontrola_<img>.jpg`: prohlédni, jestli čáry
     a budovy sedí na referenci. Chyba bodů do ~2 m dobrá; ruční náčrt i 3 m. Natočení starého katastru proti
     S-JTSK bývá 5–9° (jiný souřadnicový systém), natočení 0° u něj znamená chybu.
  5. Státní mapa a katastrální mapa: `posad_mapu.py <img>` (chce opencv-python a numpy) najde, o kolik sedí vedle hranic
     všech dnešních parcel, a vypíše dvojice bodů na opravu. Ověř `pracovni/posad_<img>.jpg`, pak body přepiš a zarovnej
     znovu. Na letecké snímky a mapy, kde se parcely od té doby přeměřily, ho nepoužívej.
  Mapy jen se vsí (vojenská mapování, mapy Čech) nezarovnávej: zůstanou jen v seznamu. Automatické hledání
  (OpenCV ECC, SIFT) u starých map a náčrtů ujíždí o celou parcelu; použitelné nanejvýš u leteckých snímků
  stejné řady, a i tam výsledek ověř na kontrolním obrázku. Proč: mapy s různým měřítkem a výřezem nejde
  porovnat ani vedle sebe, ani přes sebe, a změna domu v čase se na nich ztratí.
- `zdroj` povinně (autorská práva). Je vidět na webu – žádné TODO ani pracovní poznámky; ty patří do `poznamka`
  (na web nejde). `rok` piš s čtyřčíslím („1827“, „asi 1840“), jinak se mapa řadí jen odhadem nebo na konec.

## `mista.json` – další body na mapě
```json
{"Kaple na návsi": {"dotaz": "…", "lat": 49.432, "lon": 15.219, "popis": "Barokní socha sv. Jana.",
  "druh": "vira", "odkaz": "/zajimavosti/#kaple-na-návsi", "odkaz_text": "Zajímavosti", "priblizne": false}}
```
Bod přidá `mista.py pridej` (poloha z OSM), další pole `zapis.py mista "<název>" <vstup.json> --sloucit`.
- `druh` – barva a skupina v legendě a v seznamu pod mapou: `vira` (kaple, kostely), `pamatka` (kříže, pomníky), `remeslo`
  (mlýny, hamry, kovárny), `verejne` (škola, hospoda, obecní místa), `ves` (sousední vsi), jinak `jine`. Názvy a barvy:
  `web/src/lib/places.js`.
- `odkaz` + `odkaz_text` – kam vede odkaz z bubliny: zajímavost `/zajimavosti/#<id nadpisu>` (id = nadpis malými písmeny,
  mezery → `-`, interpunkce pryč, diakritika zůstává; ověř v `web/dist/zajimavosti/index.html`), zápis `/zdroj/<klíč>/`,
  `/obec/`, `/mapy/`, příběh `/pribehy/<slug>/`. Krátký text, dlouhý se v kartě zalomí pod „Na mapě“: „Celý příběh“
  jen pro `/pribehy/`, na zajímavosti „Zajímavosti“, na zápis např. „Zpráva z novin 1889“.
- `priblizne: true` – poloha jen odvozená (např. „před čp. 24“ z kroniky → dnešní čp. 24 z RÚIAN). Bod je čárkovaný a má štítek
  „poloha přibližná“; v `popis` napiš, odkud poloha je, ne „bod je přibližný“ (to už říká štítek).
- `popis` 1–3 věty pro hosta: co to je a proč to patří k dějinám obce. Nejistotu přiznej („Jestli kříž ještě stojí, nevíme.“).
- Okolní místa (sousední vsi, farní kostel) jen do ~5 km; dál ležící body roztáhnou přepínač „Okolí“ tak, že ves zmizí.
- Přejmenovat bod `zapis.py` neumí: klíč změň nástrojem pro úpravu souborů (jen ten řádek).

## `dokumenty.json` – fotky a dokumenty
`[{"img": "foto_cp12_1935", "popis": "Čp. 12 kolem 1935 (fotka od paní X).", "domy": ["12"]}]`
Obrázek přes `vyrez.py dokumenty/<sken>.jpg foto_cp12_1935 0,0,1,1`.
Volitelně (galerie na stránkách příběhů, domu a obce):
- `skupina` – id skupiny z `web.json` → `galerie.skupiny` (např. `tehdy`, `dnes`, `rekonstrukce`); `poradi` – číslo v rámci galerie.
- `par` – `img` druhé fotky do dvojice „tehdy – dnes“ (stará kresba/fotka + dnešní foto ze stejného místa); ukáží se
  vedle sebe. `"format": "sirka"` u dvojice na šířku (jinak na výšku).
- Údaje pod snímkem (galerie je ukáže, prázdné vynechá): `autor` – kdo snímek pořídil nebo nakreslil; `rok` – kdy,
  i přibližně („1935“, „asi 1925“, „před 1945“); `zdroj` – odkud je („album rodiny Novákových“, „pohlednice, sbírka
  obce“); `url` – odkaz na původní zdroj; `licence` – za jakých podmínek smí na web („CC BY 4.0“, „volné dílo“,
  „se souhlasem rodiny Novákových“); `licence_url` – odkaz na znění licence. Odkaz podle oddílu „Adresy odkazů“
  (jinak ho export vynechá a `kontrola.py` ho vypíše).
- `verejne` – smí fotka na web bez přihlášení (`prihlaseni.otevreny`, nebo prázdná `prihlaseni.odpoved` bez `hosting`)?
  `true` ano, `false` ne: na webu za přihlášením zůstane, na otevřený web ji export nedá – ani jako úvodní foto,
  obrázek příběhu nebo u zápisu či mapy se stejným klíčem (velikost písmen klíče nerozhoduje). Bez pole se fotka
  ukáže jako dosud; `kontrola.py` u webu bez přihlášení vypíše fotky bez `verejne`, ať u každé rozhodnete. Licence
  (`licence`) o tom nerozhoduje – je to jen text pro čtenáře.
- `skryt: true` – na web nedávat (fotka zůstane v datech). Export ji smaže i z `web/public/{img,zdroje}`; Netlify a Docker
  nahrají web celý znovu, na hostingu, kam se jen nahrávají soubory (scp, FTP), ji smaž ručně.

## `web.json`
Viz `web.md`. `hlavni_dum` = čp. domu, o kterém projekt hlavně je (úvodní stránka).

## Adresy odkazů
Jedno pravidlo pro všechna pole s adresou (`zaznamy.odkaz`, `svazky.json` `url` a `licence_url`, `mapy.url`,
`mista.odkaz`, `dokumenty.json` `url` a `licence_url`): `https://…` nebo `http://…`, stránka tohoto webu `/…`
nebo kotva `#…`. Ne `//…` ani `/\…` (prohlížeč obojí čte jako odkaz na cizí server), ne `javascript:` a jiné.
`menu.navic` ve `web.json` jen `/…`. Hlídá to `kontrola.py` i export (`platnost.chyba_odkazu`, `chyba_adresy_menu`).

Odkaz `[text](adresa)` jde zapsat i do krátkých textů: `text` a `zdroj` události (dům i `OBEC_UDALOSTI`), `popis`
domu a `OBEC`, `shrnuti` zápisu, `popis` v `dokumenty.json`, ve `web.json` `uvod.foto_popis` a `text`
v `zajimavosti_na_uvodu`. Např. `"1899 vyhořela [kaple](/zajimavosti/#kaple-na-návsi)."`. Adresa podle stejného
pravidla, bez mezer; odkaz na stránku webu (`/…`, `#…`) se otevře ve stejné záložce, `https://…` v nové. Adresu mimo
pravidlo web ukáže doslova jako text a `kontrola.py` ji vypíše jako chybu. Události, popisky fotek a shrnutí se
ukazují na víc stránkách, proto v nich piš celou adresu `/zajimavosti/#kotva`, ne jen `#kotva`. Jiný markdown (tučné, seznam) tyto texty
neumí, ten patří do příběhů a zajímavostí.

## Co jde na web
Celé, jak jsou: `research_log.md`, `archivni_dotazy.md`, `zajimavosti.md`, `novinky.md`, příběhy a `note` v `domy.py`
(dům, držitel, obyvatel, událost). Piš je pro čtenáře, bez cest k souborům a nástrojů. Pracovní poznámku (odkud co
je v `pracovni/`, „na web ne“) dej v markdownu do `<!-- … -->`, v `domy.py` do komentáře `#`. Export je vynechá,
`kontrola.py` hlásí, co z nich uteklo do textu.

## Markdown
- `research_log.md` – tabulka `| # | datum | zdroj | rozsah | hledáno | výsledek | citace |`, i negativní výsledky.
  Řádek přidávej `zapis.py denik "<zdroj>" "<rozsah>" "<hledáno>" "<výsledek>" "<citace>"`: číslo přidělí pod zámkem
  (ručně zvolené číslo koliduje, když na zakázce běží dvě session).
- `mapy_svazku.json` (na web nejde) – co je na kterém snímku knihy; píše ho jen `mapa_svazku.py`.
- `zajimavosti.md` – `## Nadpis` + krátký text (delší jako příběh, `pribehy.md`), odkazy `[čp. 12](/dum/12/)`,
  `[zápis](/zdroj/<klic>/)`. Od ~10 položek seskup: `## Skupina` (dům, ves, rodina) + jedna věta úvodu, položky `###`,
  ve skupině podle času. Odkaz hned pod `## Skupinou` na samostatném řádku (`[Celý příběh domu →](/pribehy/cp12/)`) web
  ukáže jako tlačítko na konci skupiny. Výběr domu pozná domy z odkazů `/dum/…/`; když to nesedí nebo odkaz chybí, napiš hned
  pod nadpis položky (nebo skupiny) řádek `domy: 12, obec`, na webu není vidět a má přednost.
- `pribeh.md` – „Příběh domu“: frontmatter `title`, `lead` + kapitoly `##` (`pribehy.md`).
- `pribeh_<slug>.md` – další příběhy → `/pribehy/<slug>/`; frontmatter navíc `poradi`, `obdobi`, `kresba`, `obrazek` (`pribehy.md`).
- `pametnici.md` (na web nejde), `archivni_dotazy.md` – volný text.
- `novinky.md` – „Co je nového“ (jen na přání, `web.md` → Novinky): nejnovější nahoře, nadpis `## 12. 3. 2026`
  (datum nasazení) a pod ním odrážky s odkazy na nový obsah (`[Příběh mlýna](/pribehy/mlyn/)`). Nadpis, který není
  datum, se na úvod nedostane.
