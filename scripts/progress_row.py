"""progress_row.py <station> <runs text> <assets commit> : rewrite the station's HD row in PROGRESS.md from results/hd reports."""
import sys, json
st, runs, c = sys.argv[1:4]
r = json.load(open(f'results/hd/report_{st}.json')); v = json.load(open(f'results/hd/verify_hd_{st}.json'))
h = r['variants']['h1080']; w = r['variants']['v1280']; L = open('PROGRESS.md').read().split('\n')
row = (f"| {st} | — | {h['s_per_frame']['mean']} ({h['s_per_frame']['min']}–{h['s_per_frame']['max']}) | {w['s_per_frame']['mean']} ({w['s_per_frame']['min']}–{w['s_per_frame']['max']}) | {runs} | "
       f"**published** assets-hd {c} (webp h1080 {h['webp']['KB_mean']} KB/frame, v1280 {w['webp']['KB_mean']}; ratio {v['h1080']['boundary_ratio']}/{v['v1280']['boundary_ratio']}) |")
idx = [i for i, l in enumerate(L) if l.startswith(f'| {st} |')]
if idx: L[idx[-1]] = row
else: L.append(row)
open('PROGRESS.md', 'w').write('\n'.join(L)); print(row)
