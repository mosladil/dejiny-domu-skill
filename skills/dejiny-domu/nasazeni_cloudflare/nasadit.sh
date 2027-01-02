#!/bin/bash
# Nasazení webu na Cloudflare Workers za heslem. Spouštět z kořene projektu: nasazeni/nasadit.sh
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -I tools/kontrola.py | tail -3
(cd web && npm run data -- --nasazeni && npm run build)
HASH=$(grep -o "const HASH = '[0-9a-f]*'" web/netlify/edge-functions/brana.js | grep -oE "[0-9a-f]{64}" || true)
# Bez otisku hesla se nenasazuje nic: otevřený web by byl zveřejnění.
[[ ${#HASH} -eq 64 ]] || { echo "CHYBA: chybí otisk hesla (data/web.json, prihlaseni.odpoved)"; exit 1; }
# Ověření účtu Google (nebo jen heslo) připravil export podle data/web.json v bráně pro Netlify.
PRISTUP=$(mktemp)
sed -n '/^\/\/ <pristup>/,/^\/\/ <\/pristup>/p' web/netlify/edge-functions/brana.js > "$PRISTUP"
[[ -s "$PRISTUP" ]] || { echo "CHYBA: v bráně chybí část přihlášení – aktualizujte projekt (tools/novy_projekt.py ve skillu)"; exit 1; }
sed -e "s/{{HASH}}/$HASH/" -e "/^{{PRISTUP}}$/{r $PRISTUP" -e 'd;}' nasazeni/brana.sablona.js > nasazeni/brana.js
grep -q googlePusti nasazeni/brana.js || { echo "CHYBA: nasazeni/brana.sablona.js je stará a přihlášení účtem Google neumí – zkopírujte ze skillu novou (nasazeni_cloudflare/)"; exit 1; }
rm -rf nasazeni/public && cp -R web/dist nasazeni/public
printf '.DS_Store\n**/.DS_Store\n' > nasazeni/public/.assetsignore
(cd nasazeni && npx wrangler deploy)
echo "Nasazeno. Ověřte, že bez přihlášení server vrací 401, s Googlem 302 na přihlášení (reference/web.md, Zveřejnění na Cloudflare)."
