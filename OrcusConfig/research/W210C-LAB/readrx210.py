import time,json,sys
import panel210 as p
import w167_diag as d
from pathlib import Path
def sample(seconds):
 path,=d.find_mouse(True)
 h=d.k32.CreateFileW(path,0,3,None,3,0,None)
 if h==d.INVALID:raise IOError('HID unavailable')
 t=time.perf_counter();rows=[]
 try:
  while time.perf_counter()-t<seconds:
   try:
    r=p.radio(h,0)
    row={'t':time.perf_counter()-t,'receiver':r,'wired':bool(d.find_mouse())}
   except Exception as exc:row={'t':time.perf_counter()-t,'error':str(exc)}
   rows.append(row)
   if len(rows)==1 or len(rows)%30==0:print(row,flush=True)
   time.sleep(.082)
 finally:
  d.k32.CloseHandle(h)
  dest=Path('rx-log-'+str(time.time_ns())+'.json')
  dest.write_text(json.dumps(rows,indent=2))
  print(dest,len(rows),len(set(tuple(x['receiver']) for x in rows if 'receiver' in x)))
if __name__=='__main__':sample(int(sys.argv[1]))
