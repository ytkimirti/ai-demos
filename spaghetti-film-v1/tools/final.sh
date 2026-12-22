#!/bin/bash
# THE FINAL RENDER (paid, about $0.70): 1920x1080, 64 samples -> out/clay-spaghetti-v2.mp4. Stops if the contact check finds a noodle inside something.
cd "$(dirname "$0")/.."; nice .venv/bin/python src/check.py --gate || exit 1
exec tools/film.sh out/final-v2 out/clay-spaghetti-v2.mp4 1920x1080 64 5
