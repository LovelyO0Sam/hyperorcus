"""Exercise R43 and W223 Thumb together, with synthetic clock/air times."""
from test_loop import *
import subprocess,sys
import panel211 as ui
import w167_diag as diag
# Isolate legacy emulation imports: receiver and mouse use different memory layouts.
subprocess.run([sys.executable,'-B','emit.py'],cwd='rx',check=True)
rows=json.loads(Path('rx/acks.json').read_text())
assert len(rows)==2000;rows=rows[:512]
ages=[];loss=0;published=0
with device(1) as m:
 def capture(u,k,a,n,v,d):
  if a==TIMER+0x54:m.put32(TIMER+0x554,80+delay)
 m.add_hook(UC_HOOK_MEM_WRITE,capture)
 for i,(t,h) in enumerate(rows):
  a=bytes.fromhex(h)
  delay=(i*43)%320
  if i%17 in (4,5,6):
   loss+=1
   assert frame(m,t+32)==1997
   continue
  ack(m,t+a[4],a)
  if i:
   assert m.byte(HW+38)==2 and m.u32(HW+24)==t&0xffffffff
   published+=1
  assert frame(m,t+32+delay//16)==1997
  if i:ages.append(m.byte(HW+39))
  assert not m.byte(HW+38)
 assert min(ages)==31 and max(ages)==32 and not m.u32(HW+40)
# A wrap between ENDs must invalidate both the consumed sample and newly queued ACK.
with device(1) as m:
 def send(t,k):ack(m,t,bytes([5,0,168,225,4,k]))
 send(1000,4);end(m,1030)
 send(1500,8);assert m.byte(HW+38)==2
 m.put32(TIMER+0x148,1);end(m,1510)
 assert m.u32(HW+36)==0 and m.byte(HW+122)==0 and m.u32(HW+100)==1
 for dt in (20,40,70):end(m,1510+dt)
 send(2000,12);assert m.byte(HW+38)==0
 send(2500,16);assert m.byte(HW+38)==2
 for _ in range(17):m.run(b.symbols['hw_deferred'])
 assert m.u32(HW+36)==0 and m.u32(HW+124)==1
 send(3000,20);assert m.byte(HW+38)==0
 send(3500,24);assert m.byte(HW+38)==2
# A read-only resource query leaves pre-existing DPPIC channels alone.
with Arm(im,layout=S.LAYOUT) as m:
 init_hw(m)
 m.put32(DPPIC+0x500,0x81)
 assert struct.unpack_from('<3I',call(m,getpkt(2)),16)==(129,)*3
 assert m.u32(DPPIC+0x500)==129 and call(m,setpkt(0x7f5a))[0]==163
 assert m.u32(DPPIC+0x500)==129
with device(0) as m:
 w=call(m,getpkt(7))
 assert diag.decode(w+bytes(1),0x12345678,False,7)
 try:diag.decode(w[:14]+b'\x1c\x02'+w[16:]+bytes(1),0x12345678,False,7)
 except RuntimeError:pass
 else:raise AssertionError('accepted legacy schema')
 assert '无待消费' in ui.reference(struct.unpack_from('<12I',w,16))
out=dict(generated=len(rows),dropped_groups=loss,published=published,age_us=[min(ages),max(ages)],
 service_ticks=[0,319],false_corrections=0,wrap_reseed=True,stall_reseed=True,physical_tested=False)
Path('coupled.json').write_text(json.dumps(out,indent=2));print(out)

for addr,val in ((M.DIVIDER,2),(M.TICKS,4)):
 with Arm(im,layout=S.LAYOUT) as m:
  init_hw(m)
  m.uc.mem_write(addr,bytes([val]))
  assert call(m,setpkt(0x7f5a))[0]==163 and not m.fake_sensor.writes
  assert not m.u32(DPPIC+0x500) and not m.byte(HW)
def check_rate(f,g):
 times=iter((0,.02,3,3.02));states=iter(([3,f,0,0,100,512]+[0]*6,[3,g,0,0,130,512]+[0]*6))
 return ui.wireless_check(lambda page:next(states),lambda:next(times),lambda t:None)
assert '8000.0 Hz' in check_rate(1,24001)
for end_count in (0,1):
 try:check_rate(1,end_count)
 except RuntimeError:pass
 else:raise AssertionError('invalid rate')
print('PASS lower rate refused before takeover, wireless counter guards')
