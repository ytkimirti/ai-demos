#!/bin/bash
# film.sh DIR OUT.mp4 RES SPP [CONTAINERS]: render every pose that is missing in DIR on Modal (paid), then put the film together with sound.
# Shot lengths come from src/anim.py. Delete frames from DIR to render them again.
cd "$(dirname "$0")/.."; export OMP_NUM_THREADS=1; P=.venv/bin/python
SHOTS=$($P -c "import sys; sys.path.insert(0,'src'); import anim; print(','.join(f'{s}:0-{n-1}' for s,n in anim.SH))")
nice $P src/sound.py 2>&1 | tail -1 | cut -c1-200
modal run tools/gpu.py --shots $SHOTS --out $1 --res $3 --spp $4 --n ${5:-5} 2>&1 | grep -E "Traceback|Error|container|frames|nothing"
nice $P src/post.py $1 $2 $3
