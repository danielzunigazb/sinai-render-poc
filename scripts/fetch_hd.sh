#!/bin/bash
# fetch_hd.sh <station> <run_id> [run_id...] : download every hd-<station>-* artifact of the given runs (later runs fill gaps / override),
# assemble + verify (scripts/assemble_hd.py, scripts/verify_hd.py). Output: /home/user/dl/hd/{<station>/enc, delivery/corel-assets-hd, review}
set -e
st=$1; shift; R=$(git -C /home/user/sinai-render-poc remote get-url origin | sed -E 's#.*github.com[:/]##; s#\.git$##')
B=/home/user/dl/hd; E=$B/$st/enc; mkdir -p $E $B/zips
for run in "$@"; do
  gh api "repos/$R/actions/runs/$run/artifacts?per_page=100" --jq ".artifacts[] | select(.name|startswith(\"hd-$st-\")) | \"\(.id) \(.name)\"" | while read id name; do
    z=$B/zips/$run-$name.zip; [ -s $z ] || gh api repos/$R/actions/artifacts/$id/zip > $z
    mkdir -p $B/x/$run-$name && rm -rf $B/x/$run-$name/* && (cd $B/x/$run-$name && unzip -q -o $z) && cp -r $B/x/$run-$name/. $E/
  done
done
cd /home/user/sinai-render-poc
python -I scripts/assemble_hd.py $E $st $B/delivery
python -I scripts/verify_hd.py $E $st $B/review ${CHUNK_H:-24} ${CHUNK_V:-24}
