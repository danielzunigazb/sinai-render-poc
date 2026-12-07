#!/bin/bash
# publish_hd.sh <station> <runs text> : push assets-hd, update PROGRESS row, commit main (after process_hd.sh + visual check)
set -e; cd /home/user/sinai-render-poc
scripts/push_assets_hd.sh "HD: $1 (verified)" | tail -1
c=$(git -C /home/user/dl/assets_hd_wt log --oneline -1 | cut -d' ' -f1)
python3 scripts/progress_row.py $1 "$2" $c
git add -A && git -c user.name="corel-render" -c user.email="noreply@users.noreply.github.com" commit -qm "HD: $1 verified and published

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_015Dqvq64LwfAtGPyWzHuhWC" && git push -q origin main && echo committed
