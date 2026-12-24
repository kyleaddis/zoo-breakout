#!/bin/bash
# Rebuilds assets/*.glb from the scripts in this folder. Usage: build.sh [animals|props|landscape|ground] [asset names...]
# Naming assets rebuilds just those and reuses the cached parts for the rest.
cd "$(dirname "$0")"; B=${BLENDER:-blender}; W=${ZOO_CACHE:-${TMPDIR:-/tmp}/zoo_parts}; OUT=${ZOO_OUT:-../../assets}; JOBS=${JOBS:-3}; mkdir -p "$W" "$OUT"
SET=$1; shift; [ -z "$SET" ] && { "$0" animals && "$0" props && "$0" landscape && "$0" ground; exit $?; }
[ "$SET" = ground ] && { "$B" -b --factory-startup -P ground.py -- "$OUT" $* 2>&1 | grep -E "GROUND|Error|line [0-9]+, in"; exit; }
ALL=$(python3 -c "import re;s=open('$SET.py').read();print(*re.findall(r\"'([\w]+)'\",s[s.rindex('NAMES'):]))")
TODO=${*:-$ALL}; i=0; for n in $TODO; do g[$((i % JOBS))]+=" $n"; i=$((i + 1)); done
for k in "${!g[@]}"; do ( "$B" -b --factory-startup -P build.py -- "$SET" ${g[$k]} --out "$W" > "$W/log$k.txt" 2>&1; grep -E "^ASSET|Error|line [0-9]+, in" "$W/log$k.txt" ) & done; wait
P=""; for n in $ALL; do [ -f "$W/$n.glb" ] && P="$P $W/$n.glb" || { echo "missing $n"; exit 1; }; done
"$B" -b --factory-startup -P pack.py -- "$OUT/$SET.glb" $P 2>&1 | grep -E "PACKED|Error"
