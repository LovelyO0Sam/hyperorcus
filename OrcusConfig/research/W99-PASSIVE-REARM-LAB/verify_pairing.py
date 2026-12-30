"""Proof of stock callback ordering and selected start/read association in native emulator."""
import ctypes,json
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from start_observer import module as f,build,BASE,LAB
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from minimal_build_replay import setup,spi,rx,tx,motion
S=f.S;Arm=f.Arm;e1=f.e1;D=f.D
b,im=build();out=[]
for n in (6,8):
 for age in (0,2,8,124,125):
  with Arm(im,layout=S.LAYOUT) as c:
   setup(c,init=True)
   for stub in (0xe075858,0xe075398,0xe07d750,0xe087d88,0xe07eeb4):c.stub(stub,value=0)
   conf=0x23022100
   c.put32(0x2300d390,conf);c.put32(conf+0x47,0xe07eee1)
   c.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1);c.put32(motion.QUEUE,0x2300b808);c.put32(motion.QUEUE+32,0)
   assert c.run(0xe06d820)==1
   c.uc.mem_write(motion.TRANSPORT,b'\0');c.uc.mem_write(0x2300f382,b'\x01');c.uc.mem_write(f.M.TICKS,b'\x01');c.uc.mem_write(f.M.MOTION_STATE,b'\x00');c.uc.mem_write(0x2300f37f,b'\x00');c.uc.mem_write(0x2300f377,b'\xb7\x00');c.put32(0x2300df78,0);c.put32(0x2300df80,0);c.put32(0x2300df64,0)
   c.stub(0xe0745bc,1);c.run(b.symbols['init65'],2)
   c.put32(D+28,63)
   for p in (e1.SENSOR_READY,e1.TIMER_READY):c.uc.mem_write(p,b'\x01')
   for base in (e1.GPIO,e1.GRTC&~4095):
    try:c.uc.mem_map(base,4096)
    except Exception:pass
   c.put32(e1.GRTC,1000);c.put32(e1.GRTC+4,0)
   c.stub(0xe087d84,value=0)
   # Real native START, then externally modeled END/clock, not an electrical measurement.
   assert c.run(0xe06dc34,0x16,n)==1
   assert c.u32(D+56)==2 and c.u32(D+60)==1000 and c.byte(0x2300e1f1)==1
   c.uc.mem_write(rx,bytes([0xab,0x80,0xb7,1,0x80,0xfe,0x7f,0x64,0]));c.put32(e1.GRTC,1000+age);c.put32(spi+0x108,1)
   events=[]
   def hook(u,a,z,d):
    if a in (b.symbols['spi_end_entry'],b.symbols['phase_age69'],0xe06d7e6):
     events.append((a,c.byte(0x2300e1f1)))
   c.uc.hook_add(UC_HOOK_CODE,hook)
   c.run(0xe06d7a0)
   assert events==[(b.symbols['spi_end_entry'],1),(b.symbols['phase_age69'],1),(0xe06d7e6,1)],events
   assert c.byte(0x2300e1f1)==0 and c.u32(D+16)==int(age<125)
   assert int.from_bytes(c.uc.mem_read(D+8,2),'little')==(age if age<125 else 0)
   prior=c.u32(D+16);c.run(0xe06d7a0);assert c.u32(D+16)==prior
   out.append(dict(length=n,synthetic_age=age,accepted=age<125,busy_at_callback=1,busy_at_clear_instruction=1,busy_after=0,duplicate_count_unchanged=True))
print(json.dumps(dict(model_only=True,hardware_tested=False,case_count=len(out),cases=out),indent=2))
