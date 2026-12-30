from boundary231 import compare
def row(g,n):
    return dict(profile_text=f"{g} · 基础配方 · flags={int(g=='C')} filter=0 profile=1 stage=1 CPI=1600/1600 MS=0",
                valid="1",state="4",remaining="0",hold68="0",hold70=str(n),hold72="0",candidates="60")
batch=[row(g,n) for g,n in zip("ACCA",[50,2,1,48])]
assert list(compare(batch))[0][-1]==[0,46,0]
for change in (dict(valid="0"),dict(state="5"),dict(hold70="61"),dict(profile_text=batch[1]["profile_text"][:-1]+"1")):
    assert not list(compare([batch[0],dict(batch[1],**change),*batch[2:]]))
print('PASS W231 matched ACCA and invalid captures')
