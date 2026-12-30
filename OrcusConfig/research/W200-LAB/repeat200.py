"""W200 repeatability check. Run explicitly with --yes on a wired test device."""
import argparse,json,time
from pathlib import Path
import w167_diag as d

def run(count,output):
    with output.open('x',encoding='utf8') as f:
        for index in range(count):
            m=d.Mouse()
            try:
                try:
                    result=d.compare(m)
                except Exception as exc:
                    f.write(json.dumps(dict(cycle=index+1,error=str(exc)))+'\n')
                    raise
                f.write(json.dumps(result)+'\n')
                f.flush()
                end=result['stopped']
                hz=result['interval']['estimated_frame_hz']
                print(index+1,hz,result['busy_retries'],end['frames'],end['decoded'],end['errors'],end['wraps_p1_to_p4'],end['mode'],flush=True)
                if end['mode'] or end['errors'] or end['frames']!=end['decoded'] or hz<7600:raise RuntimeError('check trace')
            finally:m.close()
            time.sleep(.15)
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--yes',action='store_true',required=True)
    ap.add_argument('count',type=int)
    ap.add_argument('output',type=Path)
    a=ap.parse_args()
    run(a.count,a.output)
