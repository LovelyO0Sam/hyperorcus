"""Identify source-edit overlaps of two existing separate in-memory builds.
No merged build, no output image, no devices.
"""
import sys, json, subprocess, collections
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent


def child(name):
    sys.path.insert(0,str(ROOT/name))
    from firmware import build
    b,_=build()
    print('RESULT_JSON:'+json.dumps({str(k):str(v) for k,v in b.reasons.items()}))


def get(name):
    r=subprocess.run([sys.executable,'-B',__file__,'--child',name],cwd=Path(__file__).parent,capture_output=True,text=True,timeout=120)
    if r.returncode!=0: raise RuntimeError(name+' failed: '+r.stderr[-500:])
    out=[s[len('RESULT_JSON:'):] for s in r.stdout.splitlines() if s.startswith('RESULT_JSON:')]
    if len(out)!=1: raise RuntimeError('missing child output')
    return json.loads(out[0])


def main():
    a,b=get('W166-LAB'),get('W206-LAB')
    # Group by named edit rather than treating overlapping allocator ranges as interchangeable.
    differing=collections.Counter((a[k],b[k]) for k in a.keys() & b.keys() if a[k]!=b[k])
    pairs=[{'old_reason':x,'new_reason':y,'overlap_bytes':n} for (x,y),n in differing.most_common()]
    print(json.dumps({'scope':'separate build edit overlap inventory; no merged image','old_edit_bytes':len(a),'new_edit_bytes':len(b),'different_reason_overlap_bytes':sum(differing.values()),'different_reason_pairs':len(pairs),'pairs':pairs},indent=2))

if __name__=='__main__':
    if len(sys.argv)==3 and sys.argv[1]=='--child': child(sys.argv[2])
    else: main()
