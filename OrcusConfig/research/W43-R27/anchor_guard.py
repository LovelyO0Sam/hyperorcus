
"""R24 ADDRESS-derived ACK sampling: actual Thumb under explicit TIMER model."""
from pair import *
from native_guard import ram
from phase_rf_closedloop import PENDING,CORRECTION
from unicorn import UC_HOOK_MEM_WRITE
def check(im):
 cases=0
 for origin in (1000,0xfffffff0):
  for elapsed in (0,1,7,8,24,32,64,65):
   for bracket in (0,1,2,3):
    for fault in ('none','duplicate','tag','rate','pending','queued','clock'):
     with Arm(im,layout=R.LAYOUT) as d:
      for base in (R_TIMER,RADIO,DPPI,GRTC&~4095):d.uc.mem_map(base,4096)
      d.put32(R_TIMER+0x510,5)
      d.put32(RADIO+0x500,9)
      d.uc.mem_write(0x23004443,bytes([0 if fault=='rate' else 128]))
      d.uc.mem_write(R_SEQ,bytes([0,0 if fault!='duplicate' else 1]))
      d.uc.mem_write(QUEUE,bytes([0,int(fault!='queued'),int(fault=='queued'),0,25]))
      d.uc.mem_write(QUEUE+12,b'\x05\x12\x34\x56\x78')
      d.uc.mem_write(CORRECTION,bytes([3,int(fault=='pending')]))
      d.ends.add(ram(0x0e0c5498))
      for frame,t in [(3,origin-125),(4,origin)]:
       d.put32(GRTC,t&0xffffffff);d.put32(GRTC+4,(t>>32)&0xfffff);d.run(SERVICE,0,0,0x23021000,frame)
      t=(origin+40+elapsed)&0xffffffff
      d.put32(GRTC,t);d.put32(GRTC+4,0xc0000000 if fault=='clock' else ((origin+40+elapsed)>>32)&0xfffff)
      d.uc.mem_write(RX_STATE+0x109,bytes([7,0,0 if fault=='tag' else 0xe2])+bytes(13))
      writes=[]
      def capture(u,a,p,n,v,x):
       if v==1:
        d.put32(R_TIMER+0x554,elapsed)
        d.put32(GRTC,(t+bracket)&0xffffffff)
      d.uc.hook_add(UC_HOOK_MEM_WRITE,capture,begin=R_TIMER+0x54,end=R_TIMER+0x54)
      d.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,n,v,x:writes.append((p,v)),begin=0x53000000,end=0x53030000)
      d.setreg('r4',RX_STATE);d.setreg('r5',0);d.setreg('r7',0)
      d.run(ram(0x0e0c5430))
      pkt=bytes(d.uc.mem_read(RX_ACK,7))
      armed=fault=='none'
      assert writes==([(R_TIMER+0x54,1)] if armed else []),(fault,writes)
      if armed and 8<=elapsed<=64 and bracket<=2:
       assert (pkt[0],pkt[2],pkt[3],pkt[4])==(6,0xa8,0xde,48),pkt
      else:assert pkt[3]!=0xde or pkt[0]!=6,(origin,elapsed,bracket,fault,pkt)
      cases+=1
 return dict(cases=cases,additional_capture_task_only='TIMER020 CAPTURE5 on eligible fresh ACK',new_dppi_writes=0,physical_validation=False)
if __name__=='__main__':print(check(receiver(baseline())))

