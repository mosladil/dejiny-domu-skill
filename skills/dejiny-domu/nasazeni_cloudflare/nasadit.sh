#!/bin/bash
# Nasazení webu na Cloudflare Workers za heslem. Spouštět z kořene projektu: nasazeni/nasadit.sh
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -I tools/kontrola.py | tail -3
(cd web && npm run data -- --nasazeni && npm run build)
HASH=$(grep -o "const HASH = '[0-9a-f]*'" web/netlify/edge-functions/brana.js | grep -oE "[0-9a-f]{64}" || true)
# Bez otisku hesla se nenasazuje nic: otevřený web by byl zveřejnění.
[[ ${#HASH} -eq 64 ]] || { echo "CHYBA: chybí otisk hesla (data/web.json, prihlaseni.odpoved)"; exit 1; }
sed "s/{{HASH}}/$HASH/" nasazeni/brana.sablona.js > nasazeni/brana.js
rm -rf nasazeni/public && cp -R web/dist nasazeni/public
printf '.DS_Store\n**/.DS_Store\n' > nasazeni/public/.assetsignore
(cd nasazeni && npx wrangler deploy)
echo "Nasazeno. Ověřte, že bez hesla server vrací 401 (reference/web.md, Zveřejnění na Cloudflare)."
