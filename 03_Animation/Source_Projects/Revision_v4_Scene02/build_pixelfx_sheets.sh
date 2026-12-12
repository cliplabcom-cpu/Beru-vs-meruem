#!/usr/bin/env bash
# Rebuild every PixelFX sprite sheet used by Scene 2 v4 (needs node >= 18; clones patch-gg/pixelfx, MIT).
# usage: ./build_pixelfx_sheets.sh [path-to-pixelfx-checkout]      outputs: sheets/<effect>__<variant>.png + .json
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
PFX="${1:-$HERE/.pixelfx}"
[ -d "$PFX" ] || git clone --depth 1 https://github.com/patch-gg/pixelfx "$PFX"
cp "$HERE"/pixelfx_custom/rage-*.js "$PFX/src/fx/explosions/"
cd "$PFX"; mkdir -p "$HERE/sheets"; TMP="$(mktemp -d)"
MER='["#0c1a1a","#1f4a44","#3f8f7a","#86d8b4","#c8ffe0","#f0fff6","#ffffff"]'      # Meruem aura: mint
BER='["#1c0a30","#4a1a8c","#8a3ce0","#c48cff","#f0d8ff","#fbf4ff","#ffffff"]'      # Beru: violet
DST='["#1a1424","#3a2c4c","#5e4a78","#9a82b4","#d2c0e0","#f4e8fa","#ffffff"]'      # road / masonry dust
r() { # id variant opts-json
  local id="$1" v="$2" o="$3" n; n="${id#*/}"
  node tools/render.mjs "$id" --sheet --no-actor --opts "$o" --out "$TMP/$v" >/dev/null
  cp "$TMP/$v/$id/$n.png" "$HERE/sheets/${n}__${v}.png"; cp "$TMP/$v/$id/$n.json" "$HERE/sheets/${n}__${v}.json"
}
r impacts/hit-spark   mer  "{\"palette\":$MER}"
r impacts/hit-spark   beru "{\"palette\":$BER}"
r impacts/crit-hit    mer  "{\"palette\":$MER}"
r impacts/crit-hit    beru "{\"palette\":$BER}"
r impacts/blunt-hit   dust "{\"palette\":$DST,\"warm\":\"#d2c0ff\",\"dust\":\"#9a88b0\",\"clod\":\"#5a5070\"}"
r impacts/ground-slam dust "{\"palette\":$DST,\"stone\":\"#4a3f69\"}"
r impacts/heavy-landing dust "{\"palette\":$DST}"
r explosions/rage-gather   aura '{}'
r explosions/rage-release  aura '{}'
echo "sheets: $(ls "$HERE/sheets"/*.png | wc -l)"
