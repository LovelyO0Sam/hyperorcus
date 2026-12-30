from pathlib import Path
import json,time,w167_diag as d
m=d.Mouse()
try:
 a=d.stats(m);t=time.perf_counter();time.sleep(6);b=d.stats(m);dt=time.perf_counter()-t
 r=dict(start=a,finish=b,interval=d.interval(a,b,dt))
 print(r)
 Path('stats-'+str(time.time_ns())+'.json').write_text(json.dumps(r,indent=2))
finally:m.close()
