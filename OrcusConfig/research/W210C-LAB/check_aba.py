"""Bounded A/B/A, restore feedback even on read error. No firmware updates."""
import w167_diag as d, panel210 as p,time,json
from pathlib import Path
path,=d.find_mouse(True)
assert not d.find_mouse()
h=d.k32.CreateFileW(path,0,3,None,3,0,None)
assert h!=d.INVALID
log=[];t0=time.perf_counter()
def state():
 t=time.perf_counter();w=p.radio(h);t=(t+time.perf_counter())/2
 assert w[0]&255==3
 return dict(t=t-t0,frame=w[1],ref=w[3],corrected_ref=w[4],seq=w[5]&255,source=w[5]>>8&255,phase=w[5]>>24,short=w[6]&65535,long=w[6]>>16,errors=w[2],wraps=list(w[8].to_bytes(4,'little')),lift=w[9]>>16&255,capture=w[10]>>16&255,paired=w[10]>>24,recoveries=w[11],rx=p.radio(h,0))
def window(kind):
 time.sleep(.35)
 a=state();time.sleep(3);b=state()
 x=dict(kind=kind,first=a,last=b,hz=round((b['frame']-a['frame'])/(b['t']-a['t']),1),ref_delta=b['ref']-a['ref'],corrected_ref_delta=b['corrected_ref']-a['corrected_ref'])
 x['corrections']=sum((b[k]-a[k])%65536 for k in ('short','long'));log.append(x);print(x,flush=True)
try:
 assert p.radio(h,0)[0]
 window('on')
 try:
  assert p.radio(h,2)[0]==False
  window('off')
 finally:
  print('restore',p.radio(h,1),flush=True)
 window('restored')
 print('final',p.radio(h,0))
finally:
 d.k32.CloseHandle(h)
 Path('aba-'+str(time.time_ns())+'.json').write_text(json.dumps(log,indent=2))
