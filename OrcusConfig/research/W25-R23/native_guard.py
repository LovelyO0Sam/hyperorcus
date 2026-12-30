
"""Verify the actual native fresh-packet branch, followed by the R23 ACK.
No device access. CRC qualification and ADDRESS hook remain separate offline tests.
"""
from pair import *
from phase_rf_closedloop import PENDING,CORRECTION
from unicorn import UC_HOOK_MEM_WRITE
def ram(a):return R.LAYOUT.copies[0][1]+a-R.LAYOUT.copies[0][0]
def check(image):
 cases=0
 for first in (0,1):
  for length in (7,11):
   for queued in (False,True):
    for pending in (False,True):
     with Arm(image,layout=R.LAYOUT) as d:
      d.uc.mem_map(GRTC&~4095,4096);d.uc.mem_map(RADIO,4096);d.uc.mem_map(R_TIMER,4096)
      d.put32(RADIO+0x500,9)
      d.uc.mem_write(0x23004443,b'\x80')
      d.uc.mem_write(R_SEQ,bytes([0,first]))
      d.uc.mem_write(QUEUE,bytes([0,int(not queued),int(queued),0,25]))
      d.uc.mem_write(QUEUE+12,b'\x05\x12\x34\x56\x78')
      d.uc.mem_write(CORRECTION,bytes([3,int(pending)]))
      d.ends.add(ram(0x0e0c5498))
      for frame,t in [(3,875),(4,1000)]:
       d.put32(GRTC,t);d.run(SERVICE,0,0,0x23021000,frame)
      for retry in (False,True):
       d.put32(GRTC,1064+(8 if length==11 else 0));d.put32(R_TIMER+0x554,24+(8 if length==11 else 0))
       d.uc.mem_write(RX_STATE+0x109,bytes([length,first,0xe2])+bytes(13))
       d.setreg('r4',RX_STATE);d.setreg('r5',0);d.setreg('r7',0)
       d.run(ram(0x0e0c5430))
       packet=bytes(d.uc.mem_read(RX_ACK,7))
       assert d.reg('r7')==int(not retry),(first,retry,d.reg('r7'))
       if pending:assert packet[2:4]==bytes([0xaa,3]),packet
       elif queued:assert packet[2:7]==bytes.fromhex('0512345678'),packet
       elif retry:assert packet[:1]==b'\x02' and packet[2]==0xa8,packet
       else:assert (packet[0],packet[2],packet[3],packet[4])==(6,0xa8,0xdd,40),packet
       cases+=1
 return dict(native_fresh_and_retry_cases=cases,native_crc_to_ack_cases=crc_paths(image),hardware_anchor_in_flash=True)
def crc_paths(image):
 cases=0
 for length in (7,11):
  for first in (0,1):
   for ok in (0,1):
    for match in (0,1):
     for elapsed in (20,140):
      with Arm(image,layout=R.LAYOUT) as d:
       for base in (R_TIMER,RADIO,DPPI,GRTC&~4095):d.uc.mem_map(base,4096)
       d.put32(RADIO+0x500,9);d.put32(RADIO+0xe0c,ok);d.put32(RADIO+0xe10,match)
       d.uc.mem_write(0x23004468,b'\x01');d.uc.mem_write(0x2300456e,(130).to_bytes(2,'little'));d.uc.mem_write(0x23004792,bytes(2))
       d.put32(R_TIMER+0x554,elapsed)
       calls=[0]
       def captured(u,a,p,n,v,x):
        if v==1:
         calls[0]+=1
         d.put32(R_TIMER+0x554,elapsed if calls[0]%2==1 else 24+(8 if length==11 else 0))
       d.uc.hook_add(UC_HOOK_MEM_WRITE,captured,begin=R_TIMER+0x54,end=R_TIMER+0x54)
       d.uc.mem_write(0x23004443,b'\x80');d.uc.mem_write(R_SEQ,bytes([0,first]));d.uc.mem_write(QUEUE,bytes([0,1,0,0,25]));d.uc.mem_write(CORRECTION,bytes(2))
       for frame,t in [(3,875),(4,1000)]:
        d.put32(GRTC,t);d.run(SERVICE,0,0,0x23021000,frame)
       for retry in (False,True):
        d.put32(GRTC,1064+(8 if length==11 else 0))
        calls[0]=0
        incoming=bytes([length,first,0xe2])+bytes(13)
        d.uc.mem_write(RX_ACK,incoming)
        d.uc.mem_write(R.LAYOUT.stack,bytes(32));d.setreg('r4',RX_STATE)
        d.ends.update([ram(0xe0c5498),ram(0xe0c5070),ram(0xe0c5608)])
        d.run(ram(0xe0c52f0))
        packet=bytes(d.uc.mem_read(RX_ACK,7))
        accepted=ok and match and elapsed<130
        if accepted:
         assert d.reg('pc')==ram(0xe0c5498) and d.reg('r7')==int(not retry)
         if retry:assert packet[0]==2 and packet[2]==0xa8,packet
         else:assert (packet[0],packet[2],packet[3],packet[4])==(6,0xa8,0xdd,40),packet
        else:
         assert d.reg('pc')!=ram(0xe0c5498) and packet==incoming[:7],(ok,match,elapsed,packet)
        cases+=1
 return cases
if __name__=='__main__':print(check(receiver(baseline())))

