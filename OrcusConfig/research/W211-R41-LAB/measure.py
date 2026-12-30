"""Serial read-only measurements. Store each paired read and host midpoint."""
import time,sys,json,statistics
from pathlib import Path
import panel210 as p,w167_diag as d
def run(link,duration):
 rows=[];errors=[]
 radio=link=='radio'
 if radio:
  path,=d.find_mouse(True)
  h=d.k32.CreateFileW(path,0,3,None,3,0,None)
  if h==d.INVALID:raise IOError()
  read=lambda page:p.radio(h,page=page)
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
    rows.append(dict(t=t,frames=w[1],errors=w[2],ref=w[3],accepted=w[4],source=w[5]>>8&255,phase=w[5]>>24,short=w[6]&65535,long=w[6]>>16,wraps=w[8],conflicts=w[10]>>8&255,end=w[10]>>16&255,pairs=w[10]>>24,recovery=w[11],**diag))
   except (RuntimeError,OSError,ValueError) as ex:errors.append(str(ex))
   time.sleep(.11)
 finally:
  if radio:d.k32.CloseHandle(h)
  else:m.close()
 summary=dict(rows=len(rows),failures=len(errors),link=link)
 if len(rows)>1:
  def delta(key,mod=2**32):
   return sum((b[key]-a[key])%mod for a,b in zip(rows,rows[1:]))
  sec=rows[-1]['t']-rows[0]['t']
  summary.update(seconds=sec,hz=delta('frames')/sec,wraps=delta('wrap_total'),short=delta('short',65536),long=delta('long',65536),errors=delta('errors'),recoveries=delta('recovery'),accepted_refs=len(set(r['accepted'] for r in rows)),valid=sum(bool(r['end']) for r in rows),phases=sorted(set(r['phase'] for r in rows)),pairs=len(set(r['pairs'] for r in rows)),rejects={k:sum((b['rejected'][k]-a['rejected'][k])%65536 for a,b in zip(rows,rows[1:])) for k in d.REASONS})
  for k in ['raw','service','delay']:
   vs=[r[k] for r in rows];summary[k]=[min(vs),statistics.median(vs),max(vs)]
 dest=Path(f'{link}-{time.time_ns()}.json')
 dest.write_text(json.dumps(dict(summary=summary,rows=rows,failures=errors),indent=2),encoding='utf8')
 print(dest,summary,errors[:1])
if __name__=='__main__':run(sys.argv[1],float(sys.argv[2]))
