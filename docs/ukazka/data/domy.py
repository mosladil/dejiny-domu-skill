# Vymyšlená data ukázkového webu (obrázky v README forku). Dům, lidé i události neexistují.
OBEC = dict(
    nazev="Lhota u Lesa", jine_nazvy="Ober-Lhotta", obec="ukázková obec, data jsou vymyšlená",
    farnost="Horní Ves", panstvi="Hluboká",
    popis="Ukázková ves pro obrázky v README. Lidé a události jsou vymyšlení.",
    lat=48.97034, lon=14.27268,
)

OBEC_UDALOSTI = [
    dict(rok="1770", text="Vojenská komise čísluje domy, ves jich má 42.", st="lit", zdroj="vymyšlená kronika, s. 3"),
    dict(rok="1838", text="Zeměměřiči kreslí mapu stabilního katastru.", st="lit", zdroj="vymyšlená kronika, s. 9"),
    dict(rok="11. 6. 1880", text="Krupobití zničí úrodu na polích za vsí.", st="lit", zdroj="vymyšlená kronika, s. 21"),
    dict(rok="28. 12. 1912", text="Na návsi se poprvé rozsvítí elektrické světlo.", st="lit", zdroj="vymyšlená kronika, s. 40"),
]

D = {
 "7": dict(
  nazev="Kovárna", druh="venkovský dům", st="doc",
  popis="Ukázkový dům na návsi. Číslo 7 dostal v roce 1840 po starší chalupě, která stála na konci vsi. Přes osmdesát let tu kovali Dvořákovi a po nich Svobodovi.",
  lat=48.97034, lon=14.27268,
  cisla=[("od 1840", "čp. 7")],
  udalosti=[
   dict(rok="1840", text="Kovář **František Dvořák** staví na návsi nové stavení a dostává pro ně číslo 7.", st="prob", note="Ukázka: číslo se přestěhovalo ze zaniklé chalupy."),
   dict(rok="1862", text="Ke kovárně přibývá stodola.", st="doc"),
   dict(rok="17. 2. 1879", text="Umírá František Dvořák. Kovárnu převezme dcera Marie, které je čtrnáct let. Do svatby za ni hospodaří matka.", st="doc"),
   dict(rok="1880", text="Při sčítání žije v domě pět lidí, mezi nimi kovářský učeň.", st="doc"),
   dict(rok="14. 2. 1886", text="Marie Dvořáková si bere kováře **Josefa Svobodu** z Horní Vsi.", st="doc"),
   dict(rok="25. 12. 1901", text="Kovář Svoboda půjčuje kovárnu na živý betlém. Podle kroniky se do ní vešla půlka vsi.", st="lit", zdroj="vymyšlená kronika, s. 33"),
   dict(rok="30. 6. 1921", text="Umírá Josef Svoboda a kovárna utichne.", st="doc"),
   dict(rok="1930", text="Dům kupuje kolář Karel Marek. Z kovárny je kolářská dílna.", st="doc"),
  ],
  drzitele=[
   dict(od="1840", do="1879", n="František Dvořák", jak="stavba", st="doc", rod="Dvořákovi a Svobodovi"),
   dict(od="1879", do="1930", n="Marie a Josef Svobodovi", jak="dědictví po otci", st="doc", rod="Dvořákovi a Svobodovi"),
   dict(od="1930", do="1961", n="Karel Marek", jak="koupě", st="doc", rod="Markovi"),
   dict(od="1961", do="1974", n="Božena Marková", jak="dědictví po manželovi", st="doc", rod="Markovi"),
   dict(od="1992", do="dosud", n="dnešní majitelé", jak="koupě", st="fam", rod="dnešní majitelé"),
  ],
  obyvatele=[
   dict(n="František Dvořák", y="asi 1812–1879", role="kovář a domkář", f=["v zápisech: Franz Dworzak (německy 1840), František Dworžák (česky 1879)", "* asi 1812 v Horní Vsi", "× 26. 1. 1840 s Kateřinou Malou", "1869 sčítání: v domě 7 lidí", "† 17. 2. 1879 v čp. 7, 67 let, sešlost věkem"], st="doc",
        note="Do vsi přišel jako mladý kovářský tovaryš. Postavil si na návsi kovárnu a skoro čtyřicet let v ní koval."),
   dict(n="Marie Svobodová, roz. Dvořáková", osoba="svobodova_marie_1864", y="1864–1930", role="majitelka domu", f=["v zápisech: Marie Dworžáková (1864), Marie Svobodová (1886)", "* 12. 8. 1864 v čp. 7", "po otci zdědila dům i kovadlinu (1879)", "× 14. 2. 1886 s kovářem Josefem Svobodou z Horní Vsi", "† 2. 2. 1930 v čp. 7, 65 let"], st="doc",
        note="Nejmladší z Dvořákových dětí. Kovárnu zdědila ve čtrnácti a v domě prožila celý život."),
   dict(n="Josef Svoboda", y="asi 1858–1921", role="kovář a rolník", f=["v zápisech: Josef Swoboda (česky 1886)", "× 14. 2. 1886 s Marií Dvořákovou", "† 30. 6. 1921 v čp. 7"], st="doc",
        note="Přiženil se do kovárny a vedl ji pětatřicet let."),
   dict(n="Karel Marek", y="asi 1896–1961", role="kolář", f=["dům koupil v roce 1930", "† 8. 10. 1961 v čp. 7"], st="doc", note="Z kovárny udělal kolářskou dílnu."),
  ],
 ),
 "7-puvodni": dict(
  cp="7", nazev="původní chalupa", druh="zaniklá chalupa", st="prob",
  popis="Chalupa, která měla číslo 7 od prvního číslování v roce 1770. Zanikla kolem roku 1839, její číslo dostala kovárna na návsi.",
  lat=48.97080, lon=14.27200,
  cisla=[("1770–1839", "čp. 7")],
  udalosti=[dict(rok="1770", text="Chalupa tkalce Matěje Nováka dostává číslo 7.", st="doc")],
  drzitele=[dict(od="1770", do="1839", n="Novákovi", jak="neznámo", st="prob")],
  obyvatele=[dict(n="Jan Novák", osoba="novak_jan_1772", y="1772–1838", role="chalupník a tkadlec", f=["v zápisech: Joannes Nowak (latinsky 1772)", "× 1796 s Annou Dvořákovou", "† 9. 9. 1838, 66 let"], st="doc", note="Poslední Novák v chalupě. Po jeho smrti chalupa zanikla.")],
 ),
}

ISSUES = [
    ("Kde stála stará výheň?", "Otevřené: mapa z roku 1838 ji nekreslí."),
]
