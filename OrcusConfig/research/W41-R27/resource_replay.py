"""Offline-only H20 resource and observation proof. No device backend.
No secure-resource writes, no new routing in the firmware.
"""
from pair import *
from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE
from itertools import product
from dataclasses import dataclass
from threading import Lock

MASKS=(0x230074dc,0x230074e0,0x230074e4)
DST=0x23020000
GPIO,GRTC_DOMAIN,TIMER_DOMAIN=0x0e089da4,0x0e089dbc,0x0e089dd4
ALLOC,FREE=0x0e07c22c,0x0e07c36c
OK,EXHAUSTED=0x0bad0000,0x0bad0002

def native_routes():
    fact=T.IMAGES['mouse'];assert sha(fact.path)==fact.sha256
    im=Image(fact.path);result={}
    with Arm(im,layout=S.LAYOUT) as c:
        accesses=[]
        c.uc.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:accesses.append(p),begin=0x40000000,end=0x5fffffff)
        for name,source,sink in [('gpio_grtc',GPIO,GRTC_DOMAIN),('grtc_gpio',GRTC_DOMAIN,GPIO),('gpio_timer',GPIO,TIMER_DOMAIN),('grtc_timer',GRTC_DOMAIN,TIMER_DOMAIN)]:
            ok=fail=0
            for values in product((0,1,2,4,8,13,15,255),repeat=3):
                for a,v in zip(MASKS,values):c.put32(a,v)
                c.put32(DST,0xa5a5a5a5)
                ret=c.run(ALLOC,source,sink,DST)
                if ret==OK:
                    ok+=1;ch=c.byte(DST)
                    assert c.run(FREE,source,sink,ch)==OK
                    assert tuple(c.u32(a) for a in MASKS)==values
                else:
                    assert ret==EXHAUSTED and tuple(c.u32(a) for a in MASKS)==values and c.u32(DST)==0xa5a5a5a5
                    fail+=1
            result[name]={'allocated_and_restored':ok,'rejected_atomically':fail}
        assert not accesses
    # Two independent RAM allocators both believe that they own the same route.
    # This does not simulate CPUAPP firmware; it demonstrates the insufficiency
    # of local-only metadata and local interrupt exclusion as a global lock.
    claimed=[]
    for _ in range(2):
        with Arm(im,layout=S.LAYOUT) as c:
            for a,v in zip(MASKS,(13,13,255)):c.put32(a,v)
            assert c.run(ALLOC,GPIO,GRTC_DOMAIN,DST)==OK
            claimed.append(c.byte(DST))
    assert claimed==[3,3]
    return dict(routes=result,case_count=2048,peripheral_accesses=0,isolated_allocator_collision=claimed,physical_owner_verified=False)

@dataclass(frozen=True)
class Token:
    owner:str
    generation:int
    resources:tuple

class LeaseTable:
    # Reference coordinator only; this lock must become a single authorized
    # service on real hardware, not one Lock per CPU. No MMIO in this model.
    def __init__(self,authorized):
        self.authorized=frozenset(authorized);self.lock=Lock();self.leases={};self.generation=0
    def acquire(self,owner,resources):
        resources=tuple(sorted(set(resources)))
        with self.lock:
            if not resources or any(r not in self.authorized or r in self.leases for r in resources):return None
            self.generation+=1;token=Token(owner,self.generation,resources)
            for r in resources:self.leases[r]=token
            return token
    def release(self,token):
        with self.lock:
            if token is None or any(self.leases.get(r)!=token for r in token.resources):return False
            for r in token.resources:del self.leases[r]
            return True

def proof():
    # A shared interrupt capture and a pending-status bitmap cannot identify
    # which source generated the edge when two causes arrive before service.
    def visible(events):return (max(t for t,_ in events),frozenset(e for _,e in events))
    for a,b in [(100,101),(100,104),(100,124)]:
        x=[(a,'SOF'),(b,'EP')];y=[(a,'EP'),(b,'SOF')]
        assert visible(x)==visible(y) and x[0][0]!=y[1][0]
    # A DATA_READY transition alone is not an exposure timestamp if the
    # processing delay between the two is not independently known.
    assert 70+26==90+6
    from concurrent.futures import ThreadPoolExecutor
    rounds=128
    for _ in range(rounds):
        table=LeaseTable(('domain0','bridge','domain1'))
        with ThreadPoolExecutor(max_workers=2) as ex:
            futures=[ex.submit(table.acquire,k,('domain0','bridge','domain1')) for k in ('rad','app')]
            claims=[f.result() for f in futures]
        assert sum(x is not None for x in claims)==1
        token=next(x for x in claims if x is not None)
        assert not table.acquire('other',('bridge','unowned'))
        assert table.release(token) and not table.release(token)
        next_token=table.acquire('other',('bridge',));assert next_token and not table.release(token)
        assert table.release(next_token) and not table.leases
    return dict(shared_core_ambiguity_cases=3,unidentifiable_exposure_from_ready=True,reference_lease_races=rounds,hardware_owner_service_integrated=False)

def run():return {'native_allocator':native_routes(),'reference_gate':proof()}
if __name__=='__main__':print(json.dumps(run(),indent=2))
