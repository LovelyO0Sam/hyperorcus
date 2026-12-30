"""Wireless W223, only query at the two endpoints."""
import json,time
from pathlib import Path
import panel211 as p
d=p.hid
def sample(h):
    a=time.perf_counter()
    w=p.radio(h,page=7)
    b=time.perf_counter()
    if w[0]&255!=3:raise RuntimeError('inactive')
    t=d.timing(p.radio(h,page=4))
    return dict(a=a,b=b,frames=w[1],errors=w[2],source=w[5]>>8&255,ref=w[4],recovery=w[11],wrap=t['wrap_total'],conflicts=w[10]>>8&255)
def run(seconds=30):
    if d.find_mouse(False):raise RuntimeError('wired')
    path,=d.find_mouse(True)
    h=d.k32.CreateFileW(path,0,3,None,3,0,None)
    if h==d.INVALID:raise OSError('receiver')
    try:
        x=sample(h)
        time.sleep(seconds)
        y=sample(h)
    finally:d.k32.CloseHandle(h)
    delta={k:y[k]-x[k] for k in ('frames','errors','recovery','wrap')}
    if min(delta.values())<0 or not delta['frames']:raise RuntimeError('counter reset or stopped')
    n=delta['frames']
    lo,hi=y['a']-x['b'],y['b']-x['a']
    out=dict(start=x,end=y,delta=delta,hz=2*n/(lo+hi),bounds=[n/hi,n/lo],seconds=(lo+hi)/2)
    dest=Path(f'W223-sparse-{time.time_ns()}.json')
    dest.write_text(json.dumps(out,indent=2))
    print(dest,out)
if __name__=='__main__':run()
