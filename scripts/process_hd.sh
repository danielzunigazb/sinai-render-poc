#!/bin/bash
# process_hd.sh <station> <run_id|kaggle:slug> [...] : fetch+assemble+verify (fails if anything is missing), copy reports into results/hd,
# publish to the assets-hd branch, commit reports on main. Prints the contact sheet path for the visual check.
set -e
st=$1; shift; cd /home/user/sinai-render-poc
runs=(); for r in "$@"; do
  if [[ $r == kaggle:* ]]; then
    s=${r#kaggle:}; O=/home/user/dl/kaggle/out_$s; rm -rf $O; mkdir -p $O
    KAGGLE_USERNAME=danielzzz99 python3 /tmp/claude-0/s/446587380923/scratchpad/kg.py kernels output danielzzz99/$s -p $O >/dev/null 2>&1
    mkdir -p /home/user/dl/hd/$st/enc && cp -r $O/enc/. /home/user/dl/hd/$st/enc/
  else runs+=($r); fi
done
if [ ${#runs[@]} -gt 0 ]; then CHUNK_H=${CHUNK_H:-24} scripts/fetch_hd.sh $st "${runs[@]}"; else
  python -I scripts/assemble_hd.py /home/user/dl/hd/$st/enc $st /home/user/dl/hd/delivery
  python -I scripts/verify_hd.py /home/user/dl/hd/$st/enc $st /home/user/dl/hd/review ${CHUNK_H:-24} ${CHUNK_V:-24}; fi
mkdir -p results/hd; cp /home/user/dl/hd/delivery/report/$st.json results/hd/report_$st.json; cp /home/user/dl/hd/review/verify_hd_$st.json results/hd/
python3 -c "
from PIL import Image
a=Image.open('/home/user/dl/hd/review/${st}_h1080_contact.jpg'); b=Image.open('/home/user/dl/hd/review/${st}_v1280_contact.jpg')
W=Image.new('RGB',(max(a.width,b.width),a.height+b.height+6),'white'); W.paste(a,(0,0)); W.paste(b,(0,a.height+6)); W.save('/tmp/claude-0/s/446587380923/scratchpad/${st}_hd.jpg',quality=85)"
echo CONTACT /tmp/claude-0/s/446587380923/scratchpad/${st}_hd.jpg
