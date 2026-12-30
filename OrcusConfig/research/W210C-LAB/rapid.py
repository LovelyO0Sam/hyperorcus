"""Match only our own outstanding read-only requests, including delayed replies."""
import w167_diag as d, panel210 as p, ctypes,time,secrets,json,sys
from pathlib import Path
def window(h,seconds):
 pending={};rows=[];t0=time.perf_counter();i=0
 while time.perf_counter()-t0<seconds:
  n=secrets.randbelow(0xffffffff)+1
  while n in pending:n=secrets.randbelow(0xffffffff)+1
  q=bytearray(d.request(n,False,7));q[3]=2
  pending[n]=(i,time.perf_counter()-t0)
  assert d.hid.HidD_SetFeature(h,bytes(q),65)
  time.sleep(.04)
  a=ctypes.create_string_buffer(65)
  assert d.hid.HidD_GetFeature(h,a,65)
  a=a.raw;reply=int.from_bytes(a[9:13],'little')
  if reply in pending and a[:4] in (bytes([0,161,0,2]),bytes([0,2,0,2])):
   parsed=d.decode(a[:1]+b'\xa1'+a[2:],reply,False,7)
   if parsed and parsed[0]==161:
    j,t=pending.pop(reply);w=parsed[1]
    rows.append(dict(t=t,lag=i-j,frame=w[1],phase=w[5]>>24,raw=w[7]&65535,service=w[7]>>16,ref=w[3],corrected_ref=w[4],source=w[5]>>8&255,seq=w[5]&255,short=w[6]&65535,long=w[6]>>16,wraps=list(w[8].to_bytes(4,'little')),capture=w[10]>>16&255,paired=w[10]>>24,mode=w[0]&255,errors=w[2],recoveries=w[11]))
  i+=1;time.sleep(.012)
 result=dict(requests=i,matches=len(rows),samples=rows)
 if len(rows)>1:
  a,b=rows[0],rows[-1]
  result.update(hz=round((b['frame']-a['frame'])/(b['t']-a['t']),1),lags=[x['lag'] for x in rows].count(1),refs=len(set(x['ref'] for x in rows)),accepted=len(set(x['corrected_ref'] for x in rows)))
  print(a,b)
 print({k:v for k,v in result.items() if k!='samples'},flush=True)
 return result
if __name__=='__main__':
 path,=d.find_mouse(True);h=d.k32.CreateFileW(path,0,3,None,3,0,None)
 try:
  before=p.radio(h,0);data=window(h,15);after=p.radio(h,0)
  print(before,after)
  Path('rapid-'+str(time.time_ns())+'.json').write_text(json.dumps(dict(before=before,after=after,window=data),indent=2))
 finally:d.k32.CloseHandle(h)
