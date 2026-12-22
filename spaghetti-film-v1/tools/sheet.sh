#!/bin/bash
# sheet.sh DIR OUT COLS WIDTH [glob]
cd "$1" && montage_in=$(ls ${5:-*.png} | sort) && n=$(echo $montage_in | wc -w) && c=$3 && rows=$(( (n+c-1)/c )) && i=0 && t=$(mktemp -d) && for f in $montage_in; do ln -s "$PWD/$f" $t/$(printf %04d $i).png; i=$((i+1)); done && ffmpeg -y -loglevel error -framerate 1 -i $t/%04d.png -vf "scale=$4:-2,tile=${c}x${rows}" -frames:v 1 -q:v 3 "$2"; rm -r $t
