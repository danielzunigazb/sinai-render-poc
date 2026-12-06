#!/bin/bash
# fetch_verify.sh <station> <run_id> : download all-frames-<station>, verify, contact sheet (frames in /home/user/dl/<station>/x)
set -e; st=$1; run=$2; D=/home/user/dl/$st; mkdir -p $D; cd $D
id=$(gh api "repos/danielzunigazb/sinai-render-poc/actions/runs/$run/artifacts?per_page=50" --jq '.artifacts[]|select(.name|startswith("all-frames"))|.id')
gh api repos/danielzunigazb/sinai-render-poc/actions/artifacts/$id/zip > a.zip && rm -rf x && unzip -q -o a.zip -d x && rm a.zip
. /home/user/corel-phase2/.venv/bin/activate
python -I /home/user/sinai-render-poc/scripts/verify_station.py $D/x $st
python -I /home/user/sinai-render-poc/scripts/contact.py $D/x /tmp/claude-0/s/446587380923/scratchpad/${st}_sheet.jpg
gh api repos/danielzunigazb/sinai-render-poc/actions/runs/$run --jq '"WALL \(.run_started_at) \(.updated_at)"'
