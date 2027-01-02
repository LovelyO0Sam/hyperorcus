from model252 import *
b,im=B.build()
rows=[]
for rf in (0,1):
    for step in (1.33,1.36,1.39,1.42):
        for seed in (5,61,112):
            rows.append(case(b,im,rf,step,2,24,seed=seed,delay=2,drop=.28))
(B.LAB/'stress24.json').write_text(json.dumps(rows,indent=2))
print(sum(x['multi']+x['empty'] for x in rows),max(x['age_sd'] for x in rows))

nominal=[case(b,im,rf,step,2,24,delay=delay)
    for rf in (0,1) for step,delay in ((1.36,0),(1.39,1),(1.33,1),(1.42,2))]
(B.LAB/'nominal24.json').write_text(json.dumps(nominal,indent=2))
print(sum(x['multi']+x['empty'] for x in nominal),max(x['age_sd'] for x in nominal))
