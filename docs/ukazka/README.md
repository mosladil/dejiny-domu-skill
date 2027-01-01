# Ukázková data

Vymyšlený dům Lhota u Lesa čp. 7, ze kterého jsou obrázky v [README](../../README.md). Dům, lidé, události i prameny
neexistují. Mapy a letecké snímky z obrázků tu nejsou, bez nich se Dům v čase nezobrazí.

Vyzkoušení (z kořene repozitáře):

```
python3 -I skills/dejiny-domu/tools/novy_projekt.py ~/ukazka-domu
cp -R docs/ukazka/data/. ~/ukazka-domu/data/
cp docs/ukazka/vyrezy/* ~/ukazka-domu/vyrezy/
cd ~/ukazka-domu/web && npm ci && npm run nahled
```
