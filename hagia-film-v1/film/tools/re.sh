#!/bin/bash
cd "$(dirname "$0")/.."; tools/full.sh out/old.blend ott 110 32 & sleep 15; tools/full.sh out/old.blend dome 74 32 & sleep 15; tools/full.sh out/old.blend build 96 32 & wait; tools/full.sh out/old.blend fallOut 120 32; echo REDONE
