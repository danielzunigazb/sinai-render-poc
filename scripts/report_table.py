"""Build the final station table (markdown) from results/verify_*.json + /home/user/dl/package manifests + run walls."""
import json, os, glob, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ORDER = [('eden', 1), ('moriah', 2), ('sinai', 3), ('sion', 4), ('templo', 5), ('nehemias', 6), ('cristo', 7), ('pentecostes', 8), ('venida', 9), ('nueva_jerusalen', 10)]
RUN = dict(eden=47693094017, moriah=47685579768, sinai=47681573170, sion=47687570227, templo=47688653682, nehemias=47692375205, cristo=47690358389,
           pentecostes=47688962721, venida=47693913926, nueva_jerusalen=47693099424)
WALL = dict(sinai='15m49s')
FLAW = dict(eden='mechones de pasto repetitivos; una colina lejana beige', moriah='piedras del altar claras; humo liso', sinai='crestas puntiagudas, humo beige, tiendas de bloque (pipeline original)',
            sion='casas uniformes; la tienda del Arca no se lee', templo='nube de gloria parece vapor; casa = caja; poco paralaje', nehemias='casas muy blancas; ruinas parecen casas bajas',
            cristo='primer plano muy oscuro; colina lisa; sin lámparas', pentecostes='casas en bloque; lenguas de fuego estilizadas; viento no dibujado',
            venida='la columna de luz se lee como un haz blanco delgado; 16 spp', nueva_jerusalen='torres en bloque; muro plano; el centro satura')
def wall(st):
    if st in WALL: return WALL[st]
    try:
        a, b = subprocess.check_output(['gh', 'api', f'repos/danielzunigazb/sinai-render-poc/actions/runs/{RUN[st]}', '--jq', '[.run_started_at,.updated_at]|@tsv'], text=True).split()
        from datetime import datetime as D; s = (D.fromisoformat(b.replace('Z', '+00:00')) - D.fromisoformat(a.replace('Z', '+00:00'))).total_seconds(); return f'{int(s//60)}m{int(s%60):02d}s'
    except Exception: return '?'
rows = ['| # | estación | escena | hero 1280x720 | s/frame (Actions, 960x540) | CPU total | wall total | artefacto / assets | defectos conocidos |', '|---|---|---|---|---|---|---|---|---|']
tot_cpu = 0
for st, n in ORDER:
    vp = os.path.join(R, 'results', f'verify_{st}.json'); v = json.load(open(vp)) if os.path.exists(vp) else {}
    m = glob.glob(f'/home/user/dl/package/{n:02d}-{st}/manifest.json'); m = json.load(open(m[0])) if m else None
    spp = m['render']['spp'] if m else '?'; tot_cpu += v.get('cpu_s_total') or 0
    ok = f"renderizada {v.get('frames')}/180 contiguos, ratio {v.get('boundary_ratio')}" if v.get('contiguous') else 'pendiente'
    rows.append(f"| {n} | {st} | {ok} | heroes/{st}_1280x720.jpg | {v.get('s_per_frame_mean')} ({v.get('s_per_frame_min')}–{v.get('s_per_frame_max')}) @{spp} spp | {round((v.get('cpu_s_total') or 0)/3600,1)} h | {wall(st)} | all-frames-{st}; assets `{n:02d}-{st}`" +
                (f" (WebP {round(m['variants']['webp960']['bytes_total']/1e6,1)} MB / AVIF {round(m['variants']['avif960']['bytes_total']/1e6,1)} MB)" if m else '') + f" | {FLAW[st]} |")
print('\n'.join(rows)); print(f'\nCPU total de render (10 estaciones, sin repeticiones): {round(tot_cpu/3600,1)} h')
