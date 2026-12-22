#!/bin/bash
# tools/t.sh "shot frames" ... : small test stills, one app per shot
cd "$(dirname "$0")/.."; for q in "$@"; do set -- $q; ( for t in 1 2 3; do modal run tools/gpu.py --blend ${BLEND:-out/old.blend} ${PEOPLE:+--people $PEOPLE} --shot $1 --frames $2 --res ${RES:-960x540} --spp ${SPP:-24} --out out/g/t_$1 > out/t_$1.log 2>&1; grep -q "rate limit" out/t_$1.log || break; sleep 15; done; grep -aE "Error|File|frames, mean" out/t_$1.log ) & sleep 11; done; wait
