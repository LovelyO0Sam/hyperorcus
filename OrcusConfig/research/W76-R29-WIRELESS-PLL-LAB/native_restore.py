"""Native 8K TIMER020 one-slot restore audit. All hardware modeled, no firmware or real device writes."""
from receiver29 import *
from audit import load
from firmware75 import *
from phase_rf_closedloop import PACKET,R_TIMER,NativeHarness
from replay import motion_packet
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_WRITE_UNMAPPED,UC_HOOK_MEM_READ_UNMAPPED
from itertools import product
RADIO_IRQ=0x23004a3c
RADIO=0x5302c000
DPPI=0x53022000
CORRECT=0x23003872
AFTER_CORRECT=0x230038ae
def init(m,n,link=True):
 for base in (RADIO,DPPI,R_TIMER):
  try:m.uc.mem_map(base,4096)
  except Exception:pass
 m.uc.mem_write(M.RADIO_STATE,bytes([1,1,int(link)])+bytes(0x184))
 m.uc.mem_write(M.RADIO_STATE+0x186,b'\x08')
 m.uc.mem_write(0x23007d00,b'\1\0')
 m.uc.mem_write(0x23007d08,struct.pack('<H',125))
 m.uc.mem_write(0x23007bec,b'\x80');m.run(0x23003ad0);assert m.byte(0x23007d00)==1
 assert m.byte(0x23007bee)==1 and m.u32(0x23007be0)==4
 m.uc.mem_write(0x23007bfe,b'\0')
 # Bounded model of native slot packet queues. Native encoder still executes.
 for k in (0,1,2):
  count=n if k==2 else 0
  m.uc.mem_write(M.QUEUE+k*298,bytes([0,int(count==0),count,0,8 if k==2 else 24,12,0,0,0,0])+bytes.fromhex('0500f9ff')+bytes(8)+bytes.fromhex('0a00f5ff'))
 m.stub(0x23004d88,value=0)
 m.put32(R_TIMER+0x54c,125)
def event(m,offset):
 m.put32(R_TIMER+offset,1)
 if offset==0x14c:m.ends.add(0x23004a60)
 m.run(RADIO_IRQ)
 if offset==0x14c:m.ends.remove(0x23004a60)
 assert m.u32(R_TIMER+offset)==0
def apply_native(m,period):
 m.ends.add(AFTER_CORRECT);m.run(CORRECT,0,0,period);m.ends.remove(AFTER_CORRECT)
 assert m.u32(R_TIMER+0x54c)==period and m.byte(0x23007d01)==1
def trial(im,period,n,link):
 with Arm(im,layout=S.LAYOUT) as m:
  init(m,n,link);m.uc.hook_add(UC_HOOK_MEM_WRITE_UNMAPPED|UC_HOOK_MEM_READ_UNMAPPED,lambda u,a,p,z,v,d:print("UNMAPPED",hex(p),hex(m.reg("pc")),"scenario",period,n,link) or False);apply_native(m,period)
  event(m,0x158);mode=m.byte(M.RADIO_STATE+0x186);before=m.u32(R_TIMER+0x54c)
  event(m,0x14c);after=m.u32(R_TIMER+0x54c)
  return dict(delta=period-125,n=n,link=link,state_after_slot=mode,before_restore=before,after_restore=after,nominal_restored=(after==125))
def main():
 old=load()['mouse'];out=[]
 for period,n,link in product((124,126),(0,1,2),(True,False)):
  out.append(trial(old,period,n,link))
 print(out)
 (HERE/'native-restore.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
if __name__=='__main__':main()




