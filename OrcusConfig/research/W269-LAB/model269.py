"""Replay W255 inputs using W269's actual Thumb instructions and descriptors."""
from fixture269 import B
import fixture253
fixture253.W267 = True
fixture253.W267 = True
fixture253.W268 = True
import sys, json, tempfile
from pathlib import Path
from functools import lru_cache
from concurrent.futures import ProcessPoolExecutor
OLD=B.LAB.parent/'W255-LAB'
sys.path.extend([str(OLD),str(B.LAB.parent/'W254-LAB')])
import model254

@lru_cache(None)
def image():
    b,im=B.build()
    with tempfile.TemporaryDirectory() as tmp:
        target=Path(tmp)/'W269.hex'
        b.write(target)
        assert target.read_bytes()==(B.LAB/target.name).read_bytes()
    return b,im

def run(row):
    args={k:row[k] for k in ('step','step_after','delay','seed','extra','threshold','base','gain','drop','stale')}
    return model254.case(rf=row['radio'],n=row['samples']+400,version=269,firmware=image(),**args)

def main():
    with ProcessPoolExecutor(max_workers=6) as pool:
        for name in sys.argv[1:] or 'stress24 stress40 nominal independent abrupt transient mixed fixed holdout long'.split():
            old=[r for r in json.loads((OLD/(name+'.json')).read_text()) if r['version']==255]
            assert old
            rows=list(pool.map(run,old))
            (B.LAB/(name+'.json')).write_text(json.dumps(rows,indent=2))
            print(name,len(rows),[sum(r[k] for r in rows) for k in ('warm_empty','warm_multi','empty','multi')],
                  max(r['last_slip'] or 0 for r in rows),flush=True)
            for x,y in zip(rows,old,strict=True):
                assert x['references']==y['references']
                if name=='fixed':
                    assert x['slips']==[tuple(v) for v in y['slips']] and x['center']==x['base']
                elif name in ('abrupt','transient','mixed','holdout'):
                    assert (x['last_slip'] or 0)<800
                else:
                    assert x['empty']==x['multi']==0

if __name__=='__main__':
    main()
