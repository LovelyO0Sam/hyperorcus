from test_loop import *
import panel210 as ui
import w167_diag as d
for i,stamp in enumerate([80,0,1536,31,256,80,80,80,80,80,80]):
 with device(0) as m:
  def service(u,k,a,n,v,data):
   if a==TIMER+0x54:m.put32(TIMER+0x554,stamp+(97 if i==5 else 0))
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
  assert t['raw']==stamp and t['delay']==(97 if i==5 else 0)
  assert list(t['rejected'].values())==[int(i==j) for j in range(10)],(i,t)
  assert m.u32(TIMER+0x548)==(2001 if i==10 else 2000)
  assert 'CC5' in ui.display(struct.unpack_from('<12I',call(m,getpkt(7)),16),lambda:w)
  assert call(m,setpkt(0x7f59))[0]==160
  assert call(m,req[:2]+bytes([2])+req[3:])[0]==163
  assert not any(m.uc.mem_read(HW+56,32))
print('PASS ten rejection paths, relay guards, raw stamps, display, stop cleanup')
with device(0) as m:
 trace=[]
 def watch(u,k,a,n,v,data):
  if a in (TIMER+0x54,TIMER+0x1c4,TIMER+0x548,SPIM+0x108):trace.append((a,v))
 m.add_hook(UC_HOOK_MEM_WRITE,watch)
 sof(m,875);sof(m,1000)
 for reg in ('r5','r6','r7'):m.setreg(reg,0x1234)
 end(m,1040)
 assert all(m.reg(reg)==0x1234 for reg in ('r5','r6','r7'))
 assert trace.index((TIMER+0x54,1))<trace.index((SPIM+0x108,0))<trace.index((TIMER+0x1c4,0x80000000))<trace.index((TIMER+0x548,1999))
print('PASS early capture, publish before slew, preserved registers')
