"""Monitor W202 with periodic HID stats, stopping at exit."""
import argparse,json,time
from pathlib import Path
import w167_diag as d

def run(seconds,out):
    with out.open('x',encoding='utf8') as f:
        m=d.Mouse()
        def log(label,s):
            rec=dict(stage=label,time=time.time(),**s)
            print(json.dumps(rec),file=f,flush=True)
        try:
            before=d.stats(m)
            log('before',before)
            if before['mode']:raise RuntimeError('already active')
            try:
                retries=d.arm(m)
                start=time.monotonic()
                last=None
                while True:
                    elapsed=time.monotonic()-start
                    s=d.stats(m)
                    log('feed',dict(elapsed=elapsed,**s))
                    if last is None or int(elapsed)//15!=int(last[0])//15 or elapsed>=seconds:
                        print(round(elapsed,2),s,flush=True)
                    if s['mode']!=3 or last and (s['frames']==last[1]['frames'] or s['callbacks']==last[1]['callbacks']):
                        raise RuntimeError('no progress or unexpected mode')
                    if elapsed>=seconds:break
                    last=(elapsed,s)
                    time.sleep(min(.97,seconds-elapsed))
            finally:
                d.read(m,9,True)
                stopped=d.stats(m)
                log('stopped',stopped)
                print('stop',stopped,flush=True)
                if stopped['mode']!=0:raise RuntimeError('stop failed')
        finally:m.close()

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--yes',action='store_true',required=True)
    p.add_argument('seconds',type=int)
    p.add_argument('output',type=Path)
    a=p.parse_args()
    run(a.seconds,a.output)
