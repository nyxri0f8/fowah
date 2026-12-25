#!/bin/bash
# every final render, one after another: bash bake/all.sh (about an hour and a half)
cd "$(dirname "$0")"; B="/c/Program Files/Blender Foundation/Blender 5.3/blender.exe"; R() { local f=$1; shift; "$B" -b --factory-startup -noaudio -P $f.py -- shoot "$@" 2>&1 | grep -E "Error|line " ; python pack.py $f 2>&1; date +%H:%M; }
[ "$1" = skies ] && python sky.py
for f in ${2:-port studio yard orbit moon}; do R $f; done
R avenue 0 1 2 3 4 env
