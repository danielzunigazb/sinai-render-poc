#!/bin/bash
# kaggle_push.sh <slug> <station> <spp> <frames> <variants comma> <chunk> <budget_h> [lanes python literal]
# Builds a private Kaggle script kernel from scripts/kaggle_render.py (CONFIG filled in) and runs it on GPU T4 x2.
# Needs: KAGGLE_USERNAME, and the Kaggle CLI wrapper KG (python script that routes the CLI through this session's proxy).
set -e
slug=$1; st=$2; spp=$3; fr=$4; vars=$5; chunk=$6; bud=$7; lanes=${8:-[]}
REPO=/home/user/sinai-render-poc; D=/home/user/dl/kaggle/$slug; rm -rf $D; mkdir -p $D
url=$(git -C $REPO remote get-url origin | sed -E 's#\.git$##; s#^git@github.com:#https://github.com/#; s#https://[^@]*@#https://#')
vlist=$(python3 -c "import sys;print(repr(sys.argv[1].split(',')))" "$vars")
sed -e "s#^REPO_URL = .*#REPO_URL = \"$url\"#" \
    -e "s#^STATION = .*#STATION = \"$st\"; SPP = \"$spp\"; FRAMES = \"$fr\"; VARIANTS = $vlist; CHUNK = $chunk; BUDGET_H = $bud#" \
    -e "s#^LANES = \[\].*#LANES = $lanes#" \
    $REPO/scripts/kaggle_render.py > $D/run.py
cat > $D/kernel-metadata.json <<EOF
{"id": "$KAGGLE_USERNAME/$slug", "title": "$slug", "code_file": "run.py", "language": "python", "kernel_type": "script",
 "is_private": "true", "enable_gpu": "true", "enable_tpu": "false", "enable_internet": "true", "machine_shape": "NvidiaTeslaT4",
 "dataset_sources": [], "competition_sources": [], "kernel_sources": [], "model_sources": []}
EOF
grep -n "^REPO_URL\|^STATION\|^LANES" $D/run.py
python3 $KG kernels push -p $D --accelerator NvidiaTeslaT4
