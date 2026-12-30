#!/bin/bash
# Contrôle d'un chapitre de longue avant le vrai rendu (0 crédit). PY = un Python qui a bpy.
#   controle.sh verif  DOSSIER [A B…]          liste des plans + placements (hors cadre, cachés) de chaque décor, sans rendu
#   controle.sh plans  DOSSIER A "12a:.5,12b:.9"   images choisies (part du plan) → /tmp/df/<chap>_A
#   controle.sh github DOSSIER                 écrit .github/blender_scene.json : début et fin de chaque plan à 30 % (à pousser, puis images_rendu.json)
PY=${PY:-/tmp/bv/bin/python}; D=$(cd "$2" && pwd); C=$(basename "$D"); R=$(cd "$(dirname "$0")/../.." && pwd); L=/tmp/liste_$C.txt; cd "$D"
python -W ignore 3_scene.py --liste > "$L" || exit 1
case $1 in
verif) awk '$2>4.2 || ($2 ~ /^[0-9.]+$/ && $2<.5) {print "DUREE", $0}' "$L"; shift 2
  for d in ${@:-$(awk '$3 ~ /^[A-Z]$/ {print $3}' "$L" | sort -u)}; do echo "== $d"; VERIF=1 $PY -W ignore 3_scene.py $d x 2>&1 | grep -E "VERIF|Error" | sed 's/^VERIF //' | awk '{k=$1" "$3" "$4" "$5" "$6; if(!(k in s)){s[k]=1; print}}'; done;;
plans) O=/tmp/df/${C}_$3; rm -rf "$O"; PLAN=$4 PCT=${PCT:-25} ECH=3 DEBRUIT=FAST $PY -W ignore 3_scene.py $3 "$O" 2>&1 | grep -E "^IMG|Error"; echo "$O";;
github) python - "$L" "$R" "$D" "$C" <<'P'
import json, os, re, sys
L, R, D, C = sys.argv[1:]; r = {}
for l in open(L):
    p = l.split()
    if len(p) >= 4 and re.fullmatch(r'[\d.]+', p[0]) and re.fullmatch('[A-Z]', p[2]):
        t, d = float(p[0]), float(p[1]); r.setdefault(p[2], []).extend([[x, x] for x in (round((t + .1) * 24) + 1, round((t + d - .12) * 24) + 1)])
json.dump({'name': C + '_controle', 'dossier': os.path.relpath(D, R), 'rendus': r, 'chunks': 6, 'machines': 3, 'ech': 5, 'debruit': 'FAST', 'pct': 30, 'sans_montage': True}, open(R + '/.github/blender_scene.json', 'w')); print(sum(map(len, r.values())), 'images')
P
;;
esac
