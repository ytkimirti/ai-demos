#!/bin/bash
# rough film for review (paid, about $0.20): 960x540, low samples -> out/v2-rough.mp4 and out/v2-rough-sheet.jpg
cd "$(dirname "$0")/.."; exec tools/film.sh out/v2 out/v2-rough.mp4 960x540 ${1:-22} 4
