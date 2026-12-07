"""Kaggle GPU runner for the HD batch (free Kaggle notebook, GPU T4 x2). Pushed as a private script kernel by scripts/kaggle_push.sh,
which fills the CONFIG block. Installs Python 3.13 + requirements (bpy 5.3) with uv, clones this public repo, renders the station on GPU
(Cycles OptiX/CUDA, OIDN denoiser like the CPU runs) in chunks, encodes each chunk with scripts/encode_hd.py into /kaggle/working/enc
(the kernel's output) and stops cleanly before the time budget so the output is always saved."""
import subprocess, os, time, json, glob, shutil
# ---- CONFIG (filled by kaggle_push.sh)
REPO_URL = "https://github.com/OWNER/sinai-render-poc"
STATION = "venida"; SPP = "16"; FRAMES = "0-239"; VARIANTS = ["h1080", "v1280"]; CHUNK = 12; BUDGET_H = 11.0
# ----
T0 = time.time(); W = '/kaggle/working'; TMP = '/kaggle/tmp'; os.makedirs(TMP, exist_ok=True); ENC = os.path.join(W, 'enc'); os.makedirs(ENC, exist_ok=True)
LOG = open(os.path.join(W, 'run_log.txt'), 'a')
def log(*a):
    s = time.strftime('%H:%M:%S ') + ' '.join(map(str, a)); print(s, flush=True); LOG.write(s + '\n'); LOG.flush()
def sh(c, check=True):
    log('+', c); r = subprocess.run(c, shell=True, capture_output=True, text=True)
    out = (r.stdout + r.stderr)[-3000:]; LOG.write(out + '\n'); LOG.flush()
    if check and r.returncode: print(out); raise SystemExit(f'failed: {c}')
    return out
log(sh('nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv', check=False))
sh('apt-get update -qq && apt-get install -y -qq libgl1 libegl1 libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 > /dev/null', check=False)
sh('curl -LsSf https://astral.sh/uv/install.sh | sh')
UV = shutil.which('uv') or os.path.expanduser('~/.local/bin/uv'); PY = f'{TMP}/venv/bin/python'; REPO = f'{TMP}/repo'
sh(f'{UV} python install 3.13 && {UV} venv -q -p 3.13 {TMP}/venv')
sh(f'rm -rf {REPO} && git clone -q --depth 1 {REPO_URL} {REPO}')
sh(f'{UV} pip install -q -p {PY} -r {REPO}/requirements.txt')
log('setup done in', round(time.time() - T0), 's; repo', sh(f'git -C {REPO} rev-parse --short HEAD').strip())
def frames(spec):
    out = []
    for tok in spec.split(','):
        if '-' in tok: a, b = tok.split('-'); out += list(range(int(a), int(b) + 1))
        elif tok: out.append(int(tok))
    return out
per = {}   # measured seconds per frame per variant
for v in VARIANTS:
    todo = [k for k in frames(FRAMES) if not os.path.exists(f'{ENC}/{v}/f_{k:03d}.webp')]
    while todo:
        chunk, todo = todo[:CHUNK], todo[CHUNK:]
        left = BUDGET_H * 3600 - (time.time() - T0); need = per.get(v, 0) * len(chunk) + 240
        if per.get(v) and need > left:
            log(f'budget: stopping before {v} {chunk[0]}..{chunk[-1]} (need {need:.0f}s, left {left:.0f}s)'); todo = None; break
        out = f'{TMP}/png_{v}'; shutil.rmtree(out, ignore_errors=True); t = time.time()
        sh(f'cd {REPO} && {PY} scripts/render_station.py --station {STATION} --path camera_path_240.json --variant {v} --depth '
           f'--frames {",".join(map(str, chunk))} --outdir {out} --spp {SPP} --device GPU')
        n = len(glob.glob(f'{out}/frame_*.png')); per[v] = (time.time() - t) / max(n, 1)
        sh(f'cd {REPO} && {PY} -I scripts/encode_hd.py {out} {ENC} {v}')
        if os.path.exists(f'{out}/frames_log.jsonl'):
            with open(f'{ENC}/frames_log_kaggle_{v}.jsonl', 'a') as f: f.write(open(f'{out}/frames_log.jsonl').read())
        log(f'{v} frames {chunk[0]}..{chunk[-1]} done: {n} frames, {per[v]:.1f} s/frame incl. build; elapsed {(time.time()-T0)/3600:.2f} h')
    if todo is None: break
log('finished', json.dumps({v: len(glob.glob(f'{ENC}/{v}/*.webp')) for v in VARIANTS}), 'elapsed h', round((time.time() - T0) / 3600, 2))
