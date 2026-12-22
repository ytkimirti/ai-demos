#!/bin/bash
# r4_run.sh NAME FRAMES [res spp per cols]: GPU frames, log line and contact sheet /tmp/NAME.jpg
cd "$(dirname "$0")/.."; N=$1; F=$2; RES=${3:-960x540}; SPP=${4:-32}; PER=${5:-6}; COL=${6:-4}
rm -rf out/gpu/$N; modal run tools/modal_render.py --frames $F --res $RES --spp $SPP --out out/gpu/$N --per $PER > out/gpu/$N.log 2>&1
grep "BUILD\|FRAME\|TOTAL\|Error" out/gpu/$N.log | tail -24 | sort -u | tr '\n' ';'; G=$(grep -o "TOTAL [0-9]*" out/gpu/$N.log | cut -d' ' -f2); echo "| building | $N: $(echo $F | tr ',' '\n' | wc -l) frames $RES x$SPP | $G | $(python3 -c "print(round(${G:-0}*.00085,3))") |" | tee -a GPU-LOG.md
.venv/bin/python - $N $COL <<'P'
import sys,glob; from PIL import Image,ImageDraw
f=sorted(glob.glob(f'out/gpu/{sys.argv[1]}/*.png')); n=int(sys.argv[2]); w=1920//n; h=w*9//16; S=Image.new('RGB',(n*w,max(1,-(-len(f)//n))*h))
for i,p in enumerate(f): im=Image.open(p).convert('RGB').resize((w,h),Image.LANCZOS); ImageDraw.Draw(im).text((5,h-14),p[-8:-4],fill=(255,255,0)); S.paste(im,(i%n*w,i//n*h))
S.save(f'/tmp/{sys.argv[1]}.jpg',quality=87)
P
