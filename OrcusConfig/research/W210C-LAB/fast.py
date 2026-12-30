import w167_diag as d, time, json
from pathlib import Path
m=d.Mouse();rows=[]
try:
 for i in range(250):
  w=d.read(m,7)
  rows.append([time.perf_counter(),*w])
finally:
 m.close()
 if rows:Path('stats-fast.json').write_text(json.dumps(rows))
