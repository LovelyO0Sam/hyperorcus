"""Same native call preparation clock wrap/invalid flag and bounded budget checks."""
import ctypes,itertools,json
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from preparation_only import module as f,build,LAB
from minimal_build_replay import setup,spi,motion
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ
b,im=build();S=f.S;D=f.D;e1=f.e1;Arm=f.Arm
MOD=1<<52;out=[]
for base,delta,flags0,flags1 in itertools.product((1000,2**32-2,MOD-2),(0,2,124,125,-1),(0,1<<30),(0,1<<31)):
 with Arm(im,layout=S.LAYOUT) as c:
  setup(c,init=True);assert c.run(0xe06d820)==1
  c.uc.mem_write(motion.TRANSPORT,b'\0');c.stub(0xe0745bc,1);c.run(b.symbols['init65'],2);c.put32(D+36,16384)
  for p in (e1.SENSOR_READY,e1.TIMER_READY):c.uc.mem_write(p,b'\1')
  c.uc.mem_map(e1.GRTC&~4095,4096)
  c.put32(e1.GRTC,base&0xffffffff);c.put32(e1.GRTC+4,((base>>32)&0xfffff)|flags0)
  def mark(u,a,z,d):
   if a==b.symbols['prep_stamp100']:
    t=(base+delta)%MOD;c.put32(e1.GRTC,t&0xffffffff);c.put32(e1.GRTC+4,((t>>32)&0xfffff)|flags1)
  c.uc.hook_add(UC_HOOK_CODE,mark)
  assert c.run(0xe06dc34,0x16,6)==1
  valid=0<=delta<=124 and not flags0 and not flags1
  assert (c.u32(D+24)>>16)==int(valid) and c.u32(D+40)==int(not valid),(base,delta,flags0,flags1)
  if valid:assert int.from_bytes(c.uc.mem_read(D+20,2),'little')==delta
  out.append(dict(base=base,delta=delta,flags0=flags0,flags1=flags1,accepted=valid))
print(json.dumps(dict(model_only=True,physical_tested=False,cases=len(out),accepted=sum(x['accepted'] for x in out),cases_detail=out),indent=2))
