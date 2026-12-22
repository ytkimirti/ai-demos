#!/bin/bash
# try.sh OUTDIR SHOTS [RES] [SPP]: a few local poses on the CPU
cd "$(dirname "$0")/.."; nice blender -b --python-exit-code 1 --python src/shoot.py -- --out $1 --shots $2 --res ${3:-960x540} --spp ${4:-20} --threads 10 2>&1 | grep -E "Error|error:|File|FRAME|line"
