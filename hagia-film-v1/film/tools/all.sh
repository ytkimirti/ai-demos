#!/bin/bash
cd "$(dirname "$0")/.."
tools/full.sh out/old.blend build 96 32 & sleep 14; tools/full.sh out/old.blend fallOut 120 32 & sleep 14; tools/full.sh out/old.blend quake 88 44 & sleep 14; wait
tools/full.sh out/old.blend fallIn 108 44 & sleep 14; tools/full.sh out/old.blend after 108 44 out/people.blend & sleep 14; tools/full.sh out/sunset.blend sunset 226 36 & sleep 14; wait
tools/full.sh out/nave.blend nave 140 44 & sleep 14; tools/full.sh out/old.blend fireA 112 32 out/people.blend & sleep 14; tools/full.sh out/old.blend fireB 84 32 out/people.blend & wait; echo ALLDONE
