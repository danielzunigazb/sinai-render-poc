#!/bin/bash
# push_assets_hd.sh "<message>" : publish /home/user/dl/hd/delivery/corel-assets-hd (+ review/ MP4s and contact sheets, kept OUTSIDE
# corel-assets-hd as the brief asks) to the orphan branch `assets-hd` of this repo. Idempotent; one commit per call.
set -e
REPO=/home/user/sinai-render-poc; WT=/home/user/dl/assets_hd_wt; SRC=/home/user/dl/hd
cd $REPO
# Guard: every station folder must have a clean verification (review/verify_hd_<st>.json, no flicker outliers in either variant),
# unless listed in ACCEPT="st1 st2" after manual review. Prevents an unverified/rejected station riding along with another publish.
python3 - "$SRC" "${ACCEPT:-}" <<'EOF' || { echo "push_assets_hd: refusing to publish"; exit 1; }
import sys, os, json
src, acc = sys.argv[1], sys.argv[2].split(); root = os.path.join(src, 'delivery', 'corel-assets-hd'); bad = []
for d in sorted(os.listdir(root)):
    m = os.path.join(root, d, 'manifest.json')
    if not os.path.isfile(m): continue
    st = json.load(open(m))['station']; v = os.path.join(src, 'review', f'verify_hd_{st}.json')
    if st in acc: continue
    if not os.path.isfile(v): bad.append(f'{st}: no verify report'); continue
    j = json.load(open(v)); o = {k: j[k]['flicker_outliers'] for k in ('h1080', 'v1280') if j[k]['flicker_outliers']}
    if o: bad.append(f'{st}: flicker outliers {o}')
print('\n'.join(bad) or 'guard: all stations verified'); sys.exit(1 if bad else 0)
EOF
if [ ! -d $WT ]; then
  if git ls-remote --exit-code --heads origin assets-hd >/dev/null; then
    git fetch -q origin assets-hd && git worktree add -q $WT assets-hd
  else
    git worktree add -q --detach $WT && (cd $WT && git checkout -q --orphan assets-hd && git rm -rqf . && rm -rf ./*)
  fi
fi
cd $WT
rm -rf corel-assets-hd && mkdir -p corel-assets-hd review
(cd $SRC/delivery && tar cf - corel-assets-hd) | tar xf -
cp $SRC/review/*.mp4 $SRC/review/*.jpg $SRC/review/*.json review/ 2>/dev/null || true
cp $REPO/delivery_hd/README.md README.md
git add -A
git -c user.name="corel-render" -c user.email="noreply@users.noreply.github.com" commit -qm "$1

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_015Dqvq64LwfAtGPyWzHuhWC" || echo "nothing to commit"
for i in 1 2 3 4; do git push -q -u origin assets-hd && break || sleep $((i*15)); done
git log --oneline -1
