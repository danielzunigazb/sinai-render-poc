#!/bin/bash
# vsweep.sh <station> [frames] [res] : cheap local check of the HD vertical camera (v1280) along the 240-frame path.
st=$1; fr=${2:-0,60,120,180,239}; res=${3:-270x480}; out=/tmp/claude-0/s/446587380923/scratchpad/vsweep_$st; rm -rf $out; mkdir -p $out
cd /home/user/sinai-render-poc && . /home/user/corel-phase2/.venv/bin/activate
if [ "$st" = sinai ]; then
  python scripts/scene_build.py -- --device CPU --path data/camera_path_sinai_240.json --frames "$fr" --outdir $out --res $res --spp 6 \
    --sun_rot -82 --sun_el 10 --exp -3.3 --cirrus 0.5 --variant v1280 --depth 2>&1 | grep -E "Traceback|Error" -A3
else
  python scripts/render_station.py --station $st --path camera_path_240.json --variant v1280 --depth --frames "$fr" --res $res --spp 6 --outdir $out 2>&1 | grep -E "Traceback|Error" -A3
fi
ls $out | head -20
