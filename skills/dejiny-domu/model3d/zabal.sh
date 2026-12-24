#!/bin/sh
# Jen po změně v src/: zabalí prohlížeč do dist/.  THREE = složka balíčku three, ROLLDOWN = rolldown/bin/cli.mjs
set -e; cd "$(dirname "$0")"; : "${THREE:?}" "${ROLLDOWN:?}"
mkdir -p node_modules; ln -sfn "$THREE" node_modules/three
for f in hlavni:prohlizec foto:foto; do node "$ROLLDOWN" src/${f%%:*}.js --format iife --minify -o dist/${f##*:}.js; done
cp "$THREE/LICENSE" dist/three_LICENSE.txt
