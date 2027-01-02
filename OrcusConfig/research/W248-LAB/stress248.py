"""Evaluate response changes outside the midpoint and default U."""
import model248 as m
import json

def main():
    images=[m.B.firmware87.build(extended=v) for v in (247,248)]
    out=[]
    for rf in (0,1):
        for i,at in enumerate((91,278,451,703,892,1073)):
            for gain in (1,2):
                pair=[m.run(b,im,rf,103,49,22,base=92,gain=gain,step=(48,46,23),
                            change_at=at,seed=786+i)['all_cycles'] for b,im in images]
                out.append(dict(radio=rf,gain=gain,change_at=at,pair=pair))
        for key in ('empty','multi','extra_start'):
            print(rf,key,[sum(r['pair'][v][key] for r in out if r['radio']==rf) for v in (0,1)])
    (m.B.LAB/'stress248.json').write_text(json.dumps(out,indent=2))

if __name__=='__main__': main()
