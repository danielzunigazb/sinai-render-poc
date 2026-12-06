#!/bin/bash
# push_assets.sh "<message>" : rebuild index.json from /home/user/dl/package and push the package to the orphan `assets` branch.
set -e; O=/home/user/dl/package; W=/home/user/dl/assets_wt
python3 - <<'PY'
import json,glob,os
os.chdir('/home/user/dl/package'); st=[json.load(open(p)) for p in sorted(glob.glob('*/manifest.json'))]; have={f"{m['corel_index']:02d}-{m['station']}" for m in st}
allst=['01-eden','02-moriah','03-sinai','04-sion','05-templo','06-nehemias','07-cristo','08-pentecostes','09-venida','10-nueva_jerusalen']
idx=dict(version='assets-v1',stations=[dict(dir=f"{m['corel_index']:02d}-{m['station']}",station=m['station'],corel_index=m['corel_index'],progress_center=m['corel_progress_center'],frames=180,
  spp=m['render']['spp'],webp_MB=round(m['variants']['webp960']['bytes_total']/1e6,2),avif_MB=round(m['variants']['avif960']['bytes_total']/1e6,2),webp_KB_avg=m['variants']['webp960']['KB_avg'],avif_KB_avg=m['variants']['avif960']['KB_avg']) for m in st],
  pending=[s for s in allst if s not in have],totals=dict(webp_MB=round(sum(m['variants']['webp960']['bytes_total'] for m in st)/1e6,2),avif_MB=round(sum(m['variants']['avif960']['bytes_total'] for m in st)/1e6,2)))
json.dump(idx,open('index.json','w'),indent=1); print(len(st),'stations',idx['totals'],'pending',idx['pending'])
PY
cp /home/user/dl/package/index.json /home/user/sinai-render-poc/delivery/index.json
cd $W && git checkout -q assets && find $W -mindepth 1 -maxdepth 1 ! -name .git ! -name .gitignore -exec rm -rf {} + && (cd $O && tar cf - --exclude=zips .) | tar xf - -C $W && git add -A && git -c user.name="corel-render" -c user.email="noreply@users.noreply.github.com" commit -q -m "$1

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_015Dqvq64LwfAtGPyWzHuhWC"
for i in 1 2 3 4; do git push -q origin assets && break || sleep $((i*5)); done; git log --oneline -1
