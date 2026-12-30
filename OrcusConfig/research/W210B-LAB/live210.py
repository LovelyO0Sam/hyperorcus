"""Read-only paired telemetry. No automatic control, flashing or retry."""
from pathlib import Path
import sys,json,time
import panel210 as p
import w167_diag as d

def capture(mode,duration):
    wired=mode=='wired'
    if wired:m=d.Mouse()
    else:
        path,=d.find_mouse(True)
        h=d.k32.CreateFileW(path,0,3,None,3,0,None)
        if h==d.INVALID:raise IOError('HID unavailable')
    misses=[];data=[];t0=time.perf_counter()
    try:
        while True:
            status=None if wired else p.radio(h,0)
            start=time.perf_counter()
            try:w=d.read(m,7) if wired else p.radio(h)
            except (OSError,RuntimeError) as exc:
                misses.append(dict(t=start-t0,error=str(exc),receiver=status))
                if start-t0>=duration:break
                time.sleep(.18)
                continue
            t=(time.perf_counter()+start)/2-t0
            diag=d.timing(d.read(m,4) if wired else p.radio(h,page=4)) if w[0]&255==3 else None
            data.append(dict(t=t,diag=diag,mode=w[0]&255,frame=w[1],errors=w[2],reference=w[3],sequence=w[5]&255,source=w[5]>>8&255,phase=w[5]>>24,short=w[6]&65535,long=w[6]>>16,wraps=w[8],conflicts=w[10]>>8&255,end=w[10]>>16&255,pairs=w[10]>>24,recoveries=w[11],rx=status))
            if t>=duration:break
            time.sleep(.18)
    finally:
        if wired:m.close()
        else:d.k32.CloseHandle(h)
    if len(data)<2:raise RuntimeError(str(misses[:2]))
    first,last=data[0],data[-1]
    dt=last['t']-first['t']
    delta={k:sum((b[k]-a[k])%(65536 if k in ('short','long') else 2**32) for a,b in zip(data,data[1:])) for k in ('frame','short','long','errors','recoveries')}
    out=dict(timeouts=len(misses),mode=mode,duration=dt,rows=len(data),delta=delta,estimated_frame_rate=round(delta['frame']/dt,1),sources=sorted(set(x['source'] for x in data)),captures=sum(x['end']!=0 for x in data),pair_counter_values=len(set(x['pairs'] for x in data)),optical_verified=False)
    dest=Path('live-'+mode+'-'+str(time.time_ns())+'.json')
    dest.write_text(json.dumps(dict(summary=out,samples=data,misses=misses),indent=2))
    print(dest,out,first,last)
if __name__=='__main__':
    assert sys.argv[1] in ('wired','radio')
    capture(sys.argv[1],int(sys.argv[2]))
