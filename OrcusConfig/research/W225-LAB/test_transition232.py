from transition232 import compare, BINS, N

def row(group, linked):
    values = dict(profile_text=f"{group} · 基础配方 · flags={int(group=='C')} filter=0 profile=1 stage=1 CPI=1600/1600 MS=0",
                  valid='1',state='4')
    for k,n in zip(BINS,N):
        frames = 1+int(k[0])-int(k[1]) if linked else 1
        values['z'+k]=str(0 if frames else n)
        values['s'+k]=str(12*n*frames)
    return values

batch=[row(g,g=='A') for g in 'ACCA']
assert list(compare(batch))[0][-1]==[1,1,1]
assert list(compare([row(g,True) for g in 'ACCA']))[0][-1]==[0,0,0]
for change in (dict(z00='2044',s00='0'),dict(z10='bad'),dict(s10='65535'),dict(state='5'),
               dict(valid='0'),dict(profile_text=batch[1]['profile_text'][:-1]+'1')):
    assert not list(compare([batch[0],dict(batch[1],**change),*batch[2:]]))
print('PASS differential, common effect, idle, invalid and mismatched runs')
