"""W214 read-only telemetry: page 7 link state + page 4 timing snapshot."""
import time,sys,json,statistics
from pathlib import Path
import panel211 as ui,w167_diag as d
def run(link,duration):
 if link not in ('radio','wired') or not 0<duration<=3600:raise ValueError('invalid mode or duration')
 rows=[];errors=[]
 radio=link=='radio'
 if radio:
  path,=d.find_mouse(True)
  h=d.k32.CreateFileW(path,0,3,None,3,0,None)
  if h==d.INVALID:raise IOError('receiver open failed')
  read=lambda page:ui.radio(h,page=page)
 else:
  m=d.Mouse()
  read=lambda page:d.read(m,page)
 t0=time.perf_counter()
 try:
  while time.perf_counter()-t0<duration:
   try:
    start=time.perf_counter()
    w=read(7)
    t=(start+time.perf_counter())/2-t0
    if w[0]&255!=3:raise ValueError(('mode',w[0]&255))
    diag=d.timing(read(4))
    rows.append(dict(t=t,frames=w[1],errors=w[2],event_ts=w[3],ref_ts=w[4],
                     stages=list(w[8].to_bytes(4,'little')),seq=w[5]&255,source=w[5]>>8&255,valid=w[5]>>16&255,age=w[5]>>24,
                     short=w[6]&65535,long=w[6]>>16,
                     conflicts=w[10]>>8&255,end=w[10]>>16&255,pairs=w[10]>>24,
                     recovery=w[11],**diag))
   except d.Rejected as ex:
    errors.append(str(ex));break
   except (RuntimeError,OSError,ValueError) as ex:
    errors.append(str(ex))
    if len(errors)>=3:break
   time.sleep(.11)
 finally:
  if radio:d.k32.CloseHandle(h)
  else:m.close()
 summary=dict(rows=len(rows),failures=len(errors),link=link)
 if any(y[k]<x[k] for x,y in zip(rows,rows[1:]) for k in ('frames','errors','wrap_total','recovery')):
  summary['inconclusive']='counter decreased'
 elif len(rows)>1:
  def delta(key,mod=2**32):
   return sum((b[key]-a[key])%mod for a,b in zip(rows,rows[1:]))
  sec=rows[-1]['t']-rows[0]['t']
  summary.update(stage_lower_bounds=[sum((y['stages'][j]-x['stages'][j])%256 for x,y in zip(rows,rows[1:])) for j in range(4)],seconds=sec,hz=delta('frames')/sec,wraps=delta('wrap_total'),
                 short=delta('short',65536),long=delta('long',65536),
                 errors=delta('errors'),recoveries=delta('recovery'),
                 distinct_ref_ts=len(set(r['ref_ts'] for r in rows)),
                 distinct_seq=len(set(r['seq'] for r in rows)),
                 valid_values=sorted(set(r['valid'] for r in rows)),
                 source_values=sorted(set(r['source'] for r in rows)),
                 ages=sorted(set(r['age'] for r in rows)),
                 rejects={k:sum((b['rejected'][k]-a['rejected'][k])%65536 for a,b in zip(rows,rows[1:])) for k in d.REASONS})
  for k in ['raw','service','delay']:
   vs=[r[k] for r in rows];summary[k]=[min(vs),statistics.median(vs),max(vs)]
 dest=Path(f'W214-{link}-{time.time_ns()}.json')
 dest.write_text(json.dumps(dict(summary=summary,rows=rows,failures=errors),indent=2),encoding='utf8')
 print(dest,summary,errors[:1])
if __name__=='__main__':run(sys.argv[1],float(sys.argv[2]))
