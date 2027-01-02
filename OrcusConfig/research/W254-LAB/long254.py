"""Long-run A/B: 2 seconds per case under drift and missed ACK groups."""
from model254 import B, ProcessPoolExecutor, run, json

if __name__ == '__main__':
    jobs=[dict(rf=rf,step=s,seed=p,delay=d,drop=.28,n=16000,extra=True,version=v)
          for rf in (0,1) for s,p,d in [(1.33,23,2),(1.36,54,1),(1.39,91,0),(1.42,110,3)]
          for v in (254,253)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        rows=list(pool.map(run,jobs))
    (B.LAB/'long.json').write_text(json.dumps(rows,indent=2))
    for v in (254,253):
        group=[r for r in rows if r['version']==v]
        print(v,{key:sum(r[key] for r in group) for key in
              ['warm_samples','warm_empty','warm_multi','samples','empty','multi']},
              'last slip',max(r['last_slip'] or 0 for r in group))
        if v==254:
            assert all(r['empty']==r['multi']==0 for r in group)
