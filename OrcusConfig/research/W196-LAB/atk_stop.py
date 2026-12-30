from atk_phase import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
def replay(active,wrap,variant,signal):
 m,put,get,call,stubs=fixture(True)
 m.mem_map(0x5010a000,4096)
 m.mem_write(0x2002a142,b'\1')
 m.mem_write(0x2002a15e,bytes([active,active,1]))
 put(spi+0x100,1);put(spi+0x500,7);put(0xffc340,variant)
 clock=0x500e2740
 seq=[];writes=[]
 def sample(uc,access,a,n,v,z):
  t=len(seq);seq.append(t)
  put(a,((0xffffffd0 if wrap else 0x300)+t)&0xffffffff)
  if t==100 and signal:put(spi+signal,1)
 def capture(uc,access,a,n,v,z):writes.append((a-spi,v))
 m.hook_add(UC_HOOK_MEM_READ,sample,begin=clock,end=clock)
 m.hook_add(UC_HOOK_MEM_WRITE,capture,begin=spi,end=spi+4095)
 rc=call(0x17d50,1)
 assert ((16,1) in writes)==bool(active) and (4,1) in writes and (260,0) in writes,(rc,writes)
 assert rc==(0 if signal else -119),(rc,seq[-3:],writes)
 if signal:
  assert (1280,0) in writes and (1280,7) in writes and 0x1c4fc in stubs and len(seq)==101
 else:
  assert len(seq)==102 and (1280,0) not in writes and 0x1c4fc not in stubs
 return dict(read_phase=active,wrap=wrap,variant=variant,event=signal,rc=rc,clock_reads=len(seq),writes=writes)
results=[replay(*args) for args in itertools.product((0,1),(0,1),(0,41),(0,260,264))]
Path('atk-stop.json').write_text(json.dumps(dict(rows=results,device=False,driver_cleanup_stubbed=True),indent=2))
print('PASS ATK native teardown',len(results))
