#!/bin/bash
# tools/round.sh NAME FRAMES [RES SPP COLS] : render on Modal, add titles, build a sheet, log the cost
cd "$(dirname "$0")/.."; n=$1; fr=$2; res=${3:-960x540}; spp=${4:-48}; c=${5:-3}
rm -rf out/gpu/$n out/gpu/${n}_t; cnt=$(echo $fr | tr ',' '\n' | wc -l); per=$(( (cnt+1)/2 ))
modal run tools/modal_render.py --frames $fr --per $per --out out/gpu/$n --res $res --spp $spp > out/gpu/$n.log 2>&1; grep -E 'FRAME|TOTAL|rror|BUILD' out/gpu/$n.log | tr '\n' ';'
.venv/bin/python src/titles.py out/gpu/$n out/gpu/${n}_t
.venv/bin/python - $n $c <<'P'
import sys,glob
from PIL import Image
n,c=sys.argv[1],int(sys.argv[2]); fs=sorted(glob.glob(f'out/gpu/{n}_t/*.png')); W=1920//c; H=W*9//16; S=Image.new('RGB',(W*c,H*((len(fs)+c-1)//c)))
for k,f in enumerate(fs): S.paste(Image.open(f).resize((W,H),Image.LANCZOS),(k%c*W,k//c*H))
S.save(f'out/gpu/{n}.jpg',quality=88)
P
s=$(grep TOTAL out/gpu/$n.log | grep -oE '[0-9]+' | head -1); echo "| exterior | $n: $cnt frames $res x$spp | $s | $(python3 -c "print(round(${s:-0}*.00095,3))") |" >> GPU-LOG.md
