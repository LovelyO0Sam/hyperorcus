from test_loop import *
import panel211 as ui
import w167_diag as d
for i,stamp in enumerate([80,0,1312,31,256,80,80,80,80,80,80]):
 with device(0) as m:
  def service(u,k,a,n,v,data):
   # W217 uses the shortest half-cycle bound (995 ticks) instead of 192,
   # so only a capture outside the same 125 us phase triggers 'service'.
   if a==TIMER+0x54:m.put32(TIMER+0x554,stamp+(1200 if i==5 else 0))
  m.add_hook(UC_HOOK_MEM_WRITE,service)
  sof(m,875);sof(m,1000)
  if i==0:m.uc.mem_write(HW+106,b'\1')
  if i==6:m.uc.mem_write(HW+38,b'\0')
  if i==8:m.uc.mem_write(HW+38,b'\2')
  end(m,[1010,1010+(1<<52),1250][1 if i==7 else 2 if i==9 else 0],stamp)
  req=getpkt(4)
  reply=call(m,req[:2]+bytes([2])+req[3:])
  assert reply[0]==160
  w=struct.unpack_from('<12I',reply,16)
  t=d.timing(w)
  assert t['raw']==stamp and t['delay']==(1200 if i==5 else 0)
  assert list(t['rejected'].values())==[int(i==j) for j in range(10)],(i,t)
  assert m.u32(TIMER+0x548)==(2003 if i==10 else 1997)
  assert 'CC5' in ui.display(struct.unpack_from('<12I',call(m,getpkt(7)),16),lambda:w)
  assert call(m,setpkt(0x7f59))[0]==160
  assert call(m,req[:2]+bytes([2])+req[3:])[0]==163
  assert not any(m.uc.mem_read(HW+56,32))
# Wireless contention raises the deferred service capture up to ~319 ticks.
# The half-cycle bound must accept those without a service rejection while
# jitter cancellation keeps the age in the same tight band as wired.
for delay in (0,192,319,994,995,996,1024):
 with device(0) as m:
  def service(u,k,a,n,v,data):
   if a==TIMER+0x54:m.put32(TIMER+0x554,80+delay)
  m.add_hook(UC_HOOK_MEM_WRITE,service)
  sof(m,875);sof(m,1000);end(m,1037+delay//16,80)
  t=d.timing(struct.unpack_from('<12I',call(m,getpkt(4)),16))
  assert list(t['rejected'].values())==[int(delay>995 and j==5) for j in range(10)],(delay,t)
print('PASS ten rejection paths, half-cycle service bound, relay guards, raw stamps, display, stop cleanup')
with device(0) as m:
 trace=[]
 def watch(u,k,a,n,v,data):
  if a in (HW+56,TIMER+0x54,TIMER+0x1c4,TIMER+0x548,SPIM+0x108):trace.append((a,v))
 m.add_hook(UC_HOOK_MEM_WRITE,watch)
 sof(m,875);sof(m,1000)
 for reg in ('r5','r6','r7'):m.setreg(reg,0x1234)
 end(m,1040)
 assert all(m.reg(reg)==0x1234 for reg in ('r5','r6','r7'))
 assert trace.index((HW+56,80))<trace.index((SPIM+0x108,0))<trace.index((TIMER+0x1c4,0x80000000))<trace.index((TIMER+0x54,1))<trace.index((TIMER+0x548,1991))
print('PASS early capture, publish before slew, preserved registers')
# Exercise the actual generated code with a modelled fixed 3 tick offset
# plus residual drift in either direction. Use 1/4 tick arithmetic.
for mode in (0,1):
 for residual in (-1,1):
  for initial in (4,82,113):
   with device(mode) as m:
    off=initial*64
    tail=[]
    for i in range(280):
     t=1000+500*i
     if mode:ack(m,t,bytes([5,0,168,225,0,(i*4)%256]))
     else:sof(m,t-125);sof(m,t)
     period_ticks=frame(m,t+(off//64)%125)
     off=(off+(period_ticks-1997)*4+residual*(4 if mode else 1))%8000
     if i>=240:tail.append(off/64)
    assert min(tail)>=29 and max(tail)<=36,(mode,residual,initial,tail)
print('PASS 12 phase convergence sweeps with modelled residual drift')


