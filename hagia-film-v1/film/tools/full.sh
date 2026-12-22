#!/bin/bash
# tools/full.sh BLEND SHOT COUNT SPP [PEOPLE] : full 1080p render into out/f/SHOT, retried until every frame exists
cd "$(dirname "$0")/.."; mkdir -p out/f/$2; for t in 1 2 3 4; do modal run tools/gpu.py --blend $1 ${5:+--people $5} --shot $2 --frames 0-$(($3-1)) --spp $4 --per ${PER:-40} --out out/f/$2 > out/f_$2.log 2>&1; [ $(ls out/f/$2 | wc -l) -ge $3 ] && break; sleep 20; done; echo "$2 $(ls out/f/$2 | wc -l)/$3"; grep -aE "Error|frames, mean" out/f_$2.log | tail -2
