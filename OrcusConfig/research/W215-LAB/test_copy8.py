from pathlib import Path
import itertools,collections,json,hashlib
from firmware import build,Arm,S,Image
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_MEM_WRITE
P=Path(__file__).resolve().parent
ROOT=P.parents[1]
old=Image(P.parent/'DEEPSEEK-STOCK-LAB/v1.10/inputs/mouse_cpurad.hex')
b,new=build()
assert Image(P/'W215.hex').mem==new.mem
copy=0xe088668
site=0xe06e034
helper=b.symbols['forward8_private']
alloc=[x for x in b.allocations if x['name']=='forward8_private']
assert len(alloc)==1
size=alloc[0]['bytes']
changed={p for p in set(old.mem)|set(new.mem) if old.mem.get(p)!=new.mem.get(p)}
# W213 changes ref208, ack208/veneer, slew208 (merged deferred service capture
# with 1024-tick half-cycle bound) and hw_advance. Repacking moves byte
# positions; the copy8 routine and its shared data must remain intact.
assert changed
for name in ('ref208','ack208','slew208','hw_advance'):
    addr=b.symbols[name]
    assert any(p in changed for p in range(addr,addr+64)),name
assert 'stamp210_service' not in b.symbols,'W213 merges the deferred service capture into slew208'
assert old.get(copy,26)==new.get(copy,26)
DATA=0x23022000
def regs(m):return [m.reg('r'+str(i)) for i in range(13)]+[m.reg('sp'),m.reg('lr'),m.reg('apsr')&0xf80f0000,m.reg('basepri'),m.reg('primask')]
cases=[(n,s,64+d,flag)for n,s,d,flag in itertools.product((0,1,2,4,7,8,9,15,16,17),range(4),range(4),(0,0xa8000000))]
cases += [(8,16+s,16+s+d,flag) for s,d,flag in itertools.product(range(4),range(-7,8),(0,0xa8000000))]
variants=[]
for image,entry in ((old,copy),(new,helper)):
    out=[]
    with Arm(image,layout=S.LAYOUT) as m:
        access=[];pcs=[]
        def watch(u,kind,p,n,v,_):access.append(('W' if kind==UC_MEM_WRITE else 'R',p-DATA,n,v if kind==UC_MEM_WRITE else None))
        m.add_hook(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,watch,begin=DATA,end=DATA+127)
        m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:pcs.append(p))
        for n,s,d,flag in cases:
            seed=bytes(((i*73+19)^(i*11+n*17+s+d))&255 for i in range(128));m.uc.mem_write(DATA,seed)
            for i in range(4,13):m.setreg('r'+str(i),0x12340000+i)
            m.setreg('apsr',flag);m.setreg('basepri',0x60 if flag else 0);m.setreg('primask',int(bool(flag)))
            access.clear();pcs.clear();m.run(entry,DATA+d,DATA+s,n)
            out.append((regs(m),bytes(m.uc.mem_read(DATA,128)),tuple(access),len(pcs)))
    variants.append(out)
delta=collections.Counter()
for case,a,c in zip(cases,*variants):
    assert a[:3]==c[:3],case
    delta[(case[0]==8,a[3]-c[3])]+=1
assert len(delta)==2 and all(d>0 if fast else d==-3 for (fast,d) in delta),delta
result=dict(cases=len(cases),all_exact=True,actual_image_difference_bytes=len(changed),helper_bytes=size,helper_address=hex(helper),instruction_delta={str(k):v for k,v in delta.items()},physical_tested=False,receiver_changed=False)
(P/'copy8.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))

