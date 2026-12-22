#!/bin/bash
# rebuild everything the renderer reads, on this machine only: clay parts, pasta, sound. Then the contact check. No render, no cost.
cd "$(dirname "$0")/.."; export OMP_NUM_THREADS=1 NUMBA_NUM_THREADS=1; P=.venv/bin/python; mkdir -p cache; rm -f src/__pycache__/*.nb?
[ "$1" = all ] && { nice $P src/textures.py; nice $P src/sculpt.py > out/sculpt.log 2>&1; }
nice $P src/noodles.py > out/sim.log 2>&1; grep -E "Error|last|long" out/sim.log; nice $P src/sound.py 2>&1 | tail -2; nice $P src/check.py > out/check.log 2>&1; grep -vE "^$" out/check.log | cut -c1-230
