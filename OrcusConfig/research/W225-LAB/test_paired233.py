from paired233 import compare
from transition232 import BINS,N


def simulate(t,edge):
    rows=[]
    for i,group in enumerate('ACCA'):
        r=dict(profile_text=f"{group} · 基础配方 · flags={int(group=='C')} filter=0 profile=1 stage=1 CPI=1600/1600 MS=0",
               timestamp=f'2026-12-30T08:00:{i*5:02d}.0000000+08:00',read_us=str(t),valid='1',state='4')
        for k,n in zip(BINS,N):
            a,b=map(int,k)
            count=1+int(edge+4*a>t)-int(edge+4*b>t) if group=='A' else 1
            r['z'+k]=str(n if not count else 0)
            r['s'+k]=str(10*n*count)
        rows.append(r)
    return rows


for edge in range(63,77):
    rows=sum((simulate(t,edge) for t in (68,70,72,74)),[])
    blocks=list(compare(rows))
    assert len(blocks)==4
    for line,key,t,gaps,means,residuals in blocks:
        assert gaps==[int(t-4<edge<=t)]*3 and means==[10]*4 and residuals==[0]*4

rows=simulate(70,68)
for change in (dict(read_us='68'),dict(valid='0'),dict(z01='2049'),dict(timestamp=''),
               dict(timestamp=rows[0]['timestamp']),dict(timestamp='2026-12-30T09:00:00+08:00')):
    assert not list(compare([*rows[:3],dict(rows[-1],**change)]))
print('PASS 56 synthetic phase windows, mixed points, invalid, wrong order and stale sessions')
