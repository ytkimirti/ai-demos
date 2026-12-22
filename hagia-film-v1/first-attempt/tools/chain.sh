#!/bin/bash
cd "$(dirname "$0")/.."
PID=$(pgrep -f "out/anim1 --res 320x180" | head -1)
while [ -n "$PID" ] && kill -0 $PID 2>/dev/null; do sleep 5; done
B="nice -n 15 blender -b --python-exit-code 1 --python src/render.py --"
rm -f out/anim1/08[4-9]0.png out/anim1/09[0-4]0.png
$B --start 0 --step 10 --out out/anim1 --res 320x180 --spp 8 --noblur --thr .1 > out/anim1b.log 2>&1
rm -rf out/anim1t; .venv/bin/python src/titles.py out/anim1 out/anim1t
ffmpeg -y -loglevel error -framerate 3 -pattern_type glob -i 'out/anim1t/*.png' -vf "scale=640:360:flags=lanczos" -r 30 -c:v libx264 -crf 18 -pix_fmt yuv420p out/animatic.mp4
touch out/ANIM_DONE
{ time $B --frames 36,525,805,1100,1545,1955 --out out/hero_raw --res 960x540 --spp 48 --thr .04 ; } > out/hero.log 2>&1
rm -rf out/hero; .venv/bin/python src/titles.py out/hero_raw out/hero
montage out/hero/*.png -tile 2x -geometry +4+4 out/hero_sheet.jpg
touch out/ALL_DONE
