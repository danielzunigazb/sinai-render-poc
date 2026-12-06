#!/bin/bash
# path_sweep.sh <station> : cheap local check of the whole camera path (10 frames, 320x180, 4 spp) for objects crossing the lens.
st=$1; out=/tmp/claude-0/s/446587380923/scratchpad/sweep_$st; rm -rf $out; mkdir -p $out
cd /home/user/sinai-render-poc && . /home/user/corel-phase2/.venv/bin/activate
python scripts/render_station.py --station $st --frames 0,20,40,60,80,100,120,140,160,179 --res 320x180 --spp 4 --outdir $out 2>&1 | grep -E "Traceback|Error:" ; python -I scripts/contact.py $out $out.jpg 0,20,40,60,80,100,120,140,160,179 && echo $out.jpg
