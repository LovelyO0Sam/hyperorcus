"""Additional paired trials generated after choosing the controller."""
import random
from model256 import B, model254, image, ProcessPoolExecutor, json

import model255

def evaluate(args):
    old=model254.case(**args,version=255,firmware=model255.image())
    new=model254.case(**args,version=256,firmware=image())
    assert old['references']==new['references']
    return old,new

if __name__=='__main__':
    rng=random.Random(693818)
    cases=[]
    for i in range(32):
        step=rng.uniform(1.321,1.428)
        args=dict(step=step,step_after=None if i<16 else 2.75-step,
                  stale=rng.choice([0,3,7,13,19]),extra=True,delay=i%4,
                  seed=rng.randrange(1,125),drop=rng.uniform(.08,.37))
        cases.extend(dict(args,rf=rf) for rf in (0,1))
    with ProcessPoolExecutor(max_workers=6) as pool:
        rows=[r for pair in pool.map(evaluate,cases) for r in pair]
    (B.LAB/'fresh.json').write_text(json.dumps(rows,indent=2))
    for v in (255,256):
        for change in (False,True):
            group=[r for r in rows if r['version']==v and (r['step_after'] is not None)==change]
            print(v,change,[sum(r[k] for r in group) for k in ('warm_empty','warm_multi','empty','multi')])
