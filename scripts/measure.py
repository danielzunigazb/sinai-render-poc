"""Run a command and record wall time, CPU time and peak RSS to a JSON file.  usage: measure.py out.json -- cmd ..."""
import sys, subprocess, time, resource, json, os
out=sys.argv[1]; cmd=sys.argv[sys.argv.index('--')+1:]
t=time.time(); p=subprocess.run(cmd); w=time.time()-t; r=resource.getrusage(resource.RUSAGE_CHILDREN)
json.dump({'cmd':cmd,'returncode':p.returncode,'wall_s':round(w,1),'user_cpu_s':round(r.ru_utime,1),'sys_cpu_s':round(r.ru_stime,1),'peak_rss_MB':round(r.ru_maxrss/1024),'cores':os.cpu_count()},open(out,'w'),indent=1)
