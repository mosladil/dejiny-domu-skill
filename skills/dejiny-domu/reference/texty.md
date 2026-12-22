# Jak psát texty na web

Čtenář není badatel. Je to host na chalupě, soused nebo vnuk, který si to čte na mobilu u kávy.
Chce vědět, kde je, kdo tu žil a co se tu stalo. Zdroj ho zajímá až potom (a ten ukazují štítky a odkazy).

## Platí pro všechno, co jde na web
Úvod (`web.json` → `uvod`), popis obce a domů (`popis`), události časové osy (`text`), poznámky (`note`),
zajímavosti, příběh, popisky map a fotek, shrnutí a překlady zápisů (`shrnuti`, `cs`).

## Pravidla
1. **Nejdřív to zajímavé, pak podrobnosti.** „V roce 1871 shořela skoro celá ves.“ – ne „Podle zprávy v novinách Budivoj
   z 31. 8. 1871, která uvádí…“. Zdroj patří do `r`/`zdroj`, web ho ukáže jako štítek.
2. **Krátké věty.** Jedna myšlenka na větu, ideálně do 20 slov. Dlouhé souvětí rozděl.
3. **Konkrétně, ale ne datumově.** Jména, roky, čísla, věci (přesná data níže v Příběh a fakta): „koza, pět slepic a husa“, „za 138 zlatých i s párem volů“.
4. **Bez žargonu.** Archivní slova buď nahraď, nebo vysvětli hned v té větě:
   | místo | piš |
   |---|---|
   | grunt, usedlost | statek, chalupa (u prvního výskytu „grunt – usedlost s poli“) |
   | držitel (gruntu) | „hospodařil na statku“, „statek držel“; **majitel** jen tam, kde pramen vlastnictví dokládá (pozemková kniha, smlouva) – držitel, majitel a hlava domácnosti nemusí být tentýž člověk |
   | reambulace | doplnění mapy |
   | indikační skica | pracovní mapa katastru se jmény majitelů |
   | stavební parcela 62 | (vynech, nebo „pozemek domu“) |
   | majitel bytu (ve sčítání) | hlava domácnosti (ne majitel domu) |
   | podruhyně | nájemnice bez vlastního domu |
   | výměnek, výminek | domek / světnice pro staré hospodáře, kteří předali statek dětem |
   | sn., fol., inv. č., signatury | nikdy v textu – jen v pramenech |
5. **Bez opakování.** Co říká nadpis nebo rok vlevo na časové ose, neopakuj v textu („Sčítání lidu 1890: …“ → „Rodina zedníka…“
   a štítek ukáže, že jde o sčítání).
6. **Nejistotu řekni lidsky.** „nejspíš“, „asi“, „nevíme, kdy přesně“ – ne „prob“, „(?)“ v běžném textu. Otazník v závorce
   jen u nejistého čtení jména nebo data (Nováková?).
7. **Činný rod, slovesa.** „Jakub Novák převzal statek“ – ne „došlo k převzetí statku“.
8. **Oslovení hosta** (úvod, popisky pro návštěvníky): přirozeně, ne reklamně. Bez superlativů a vykřičníků.
9. **Délky:** událost na časové ose 1–2 věty (max ~35 slov). Popis domu 3–4 věty. Zajímavost pár vět, nejvýš ~120 slov (delší je příběh, `pribehy.md`). Úvod 2–3 krátké odstavce.
10. **Metodiku a pochybnosti** („Ve sčítání 1890 ‚majitel bytu‘ = hlava domácnosti…“) nedávej do popisu – patří do `note`
    nebo do „Co hledáme“, a i tam srozumitelně.

## Příběh a fakta – jak psát, aby se to četlo
Převzato z rodokmenu (fork rodokmen-skill 0.13.1+mos.2). Web má pro přesné údaje vlastní místa: rok u události,
fakta u člověka (`f`), shrnutí a přepis u zápisu, tabulky držitelů a obyvatel. Text, který se čte (úvod, popisy,
události, `note`, zajímavosti, příběh), je **vyprávění** a přesné údaje v něm překážejí.
1. **Místo dne a měsíce roční doba, věk nebo odstup:** „na jaře 1835“, „bylo jí devatenáct“, „o dva roky později“.
   V odstavci nejvýš jeden dva letopočty. Přesný den jen tehdy, když je sám pointou (svatba tři měsíce po otcově smrti,
   dvojí datum v knize). U události na časové ose je rok vlevo, v textu ho neopakuj.
2. **Krátké věty, jedna myšlenka v každé.** Závorky, značky `* × †`, zkratky „roz.“, „čp.“, „zl.“, „kr.“, „fol.“ do
   vyprávění nepatří: „dům číslo 9“, „rozená Hurtová“, „za 328 zlatých“.
3. **Kmotři, svědci, kněží, úředníci, podpisy a podoby jména** jen tehdy, když o nich příběh je (svědek je soused
   z jiného domu, kmotr spojuje dvě rodiny). Jinak zůstanou ve faktech a v přepisu zápisu.
4. **Začni tím, co je zvláštní,** ne narozením. Řekni, co údaj znamenal („výbava za 508 zlatých, to bylo víc než
   cena celé chalupy“) – jen když to víš z pramenů.
5. **Nic nedomýšlej:** pocity, počasí, důvody, které v zápisu nejsou. Nejistotu řekni slovem („nejspíš“, „podle
   kroniky“, „nevíme“).
6. **Věk a odstupy spočítej z dat,** neodhaduj. O smrti piš prostě a citlivě.
7. **Přepisuješ-li starší text, nic neztrať:** než z něj přesný údaj vypustíš, ověř, že je ve faktech člověka (`f`),
   v události, ve shrnutí zápisu nebo v poznámce pod čarou příběhu. Chybí-li, doplň ho tam. Odkazy na zápisy
   (`/zdroj/…`) a poznámky pod čarou zůstávají.
8. **Člověk na stránce domu:** karta začíná vyprávěním (`note`, 1–3 krátké věty: kdo to byl a co ho s domem
   spojuje), pod ním jsou fakta (`f`) bod po bodu, nic se z nich nevynechává. Pochybnost o ztotožnění patří na konec
   `note` jednou srozumitelnou větou, podrobnosti do faktů.
9. `kontrola.py` upozorní na odstavce příběhů a zajímavostí s víc než dvěma přesnými daty.

## Vyprávění (inspirace: muzejní popisky a „A House Through Time“)
Osvědčené postupy z muzejní interpretace (Freeman Tilden, *Interpreting Our Heritage*; Beverly Serrell, *Exhibit Labels*)
a z dokumentárního seriálu BBC *A House Through Time*, který dějiny města vypráví přes obyvatele jednoho domu:
1. **Jedna hlavní myšlenka na stránku.** Než začneš psát, řekni jednou větou, o čem stránka je („Chalupa, kde se za 30 let
   vystřídaly čtyři rodiny“). Všechno ostatní ji rozvíjí. Co s ní nesouvisí, patří do pramenů.
2. **Příběh, ne výčet faktů.** Interpretace vypráví; seznam údajů je tabulka (ta už na webu je – držitelé, obyvatelé).
3. **Lidé jako vstupní brána.** Každé období otevři konkrétním člověkem a situací („V roce 1910 tu žije vdova Anna
   s pěti dětmi a jednou kozou“) – teprve pak obecné.
4. **Velké dějiny jen tam, kde se dotkly domu** – a vždy přes lidi z domu (válka = Josef Novák padl 1916, ne „vypukla
   první světová válka“).
5. **Věci, které si čtenář představí.** Koza ve chlévě, kachlová kamna, studna na dvoře. Text u konkrétní věci
   (fotky, mapy, výřezu) se čte víc než samotný text – odkazuj na obrázek.
6. **Vrstvy.** Nadpis (pár slov) → jedna věta, která chytí → podrobnosti → odkaz na pramen. Kdo přečte jen první větu,
   má odnést to hlavní. Úvodní text stránky 20–120 slov.
7. **Tehdy a dnes.** Kde to jde, ukaž rozdíl: kresba 1941 × fotka dnes, políčka 1950 × lány dnes, 164 obyvatel × 27.
8. **Čísla převeď na lidskou míru.** „138 zlatých – asi tolik jako dvě krávy a pár volů“; „dvanáct kusů dobytka – jeden
   z největších statků ve vsi“. Jen když to víš z pramene nebo z literatury, nevymýšlej kurzy.
9. **Nevíme = otázka.** Co nevíme, napiš jako otázku, která láká („Proč se mlynář v roce 1850 najednou
   odstěhoval do vedlejší vsi?“). Patří i do „Co hledáme“.
10. **Bez romantiky a bez soudů.** Bída, nemoc, dluhy, smrt – věcně, s respektem k lidem, kteří tu žili.

## Kontrola po napsání
1. Přečti text nahlas. Kde se zadrhneš, zkrať. Kde chybí „a co?“, doplň, proč je to zajímavé.
2. Proženi texty skillem **humanizer-czech** (styl „přátelský“, je-li nainstalovaný; jinak jeho hlavní pravidla: žádné
   nafouklé uvozování, nominální styl, trpný rod, nadbytečné spojky „navíc / kromě toho / a také“, výčty po třech,
   „představuje“ místo „je“). Výjimka: v češtině piš pomlčku jako „–“ (spojovník/en dash) s mezerami, nikdy „—“.
3. **Skloňování místních jmen ověř, nehádej.** Malé obce bývají pomnožné nebo mají místní tvar (Lhotky → ze Lhotek,
   ve Lhotkách). Zeptej se uživatele nebo ověř (Profous, web obce, internetová jazyková příručka)
   a tvary zapiš do `data/STAV.md`, ať se píšou jednotně.
4. Data v `r`, `st`, `zdroj` se nemění – přepisuje se jen text. Nic nepřidávej, co není v pramenech.
