"""Exact native R29 builder + W76 ACK gate/correction/restore with modeled phase plant."""
from verify76 import *
from receiver29 import build29,DIAG,SERVICE,GRTC,MARKER,HOST,R
from phase_rf_closedloop import NativeHarness,RX_STATE,R_SEQ,RX_ACK,QUEUE,R_TIMER as RT
from phase_rf_ack_lifecycle import ordinary
from replay import peripherals
from audit import load
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
import math
def arm29(d):
 q=bytearray(64);q[0]=0xa0;q[3]=7;q[5]=0xf7;q[6:9]=bytes([0x52,0x29,1]);q[9:13]=struct.pack('<I',0x12345678)
 d.uc.mem_write(0x23007a38,bytes(q));d.run(HOST);a=bytes(d.uc.mem_read(0x23007a38,64))
 assert a[0]==0xa0 and a[3]==9 and a[13:15]==b'\xff\0',a.hex()
def plant():
 b,mouse=build();r27,r29,rlayout=build29()
 # R29 preserves the normal 208 config ACKs while W76 ignores old R27 A8 or AA normal handling.
 old=load()['mouse'];assert ordinary(r27,old,R,S,Arm)==ordinary(r29,mouse,R,S,Arm)
 rows=[]
 for start,drop,drift in product((56,72),(False,True),(0.0,0.01)):
  with setup(b,mouse,1,True) as m,Arm(r29,layout=R.LAYOUT) as d:
   d.uc.mem_map(GRTC&~4095,4096);peripherals(d);d.put32(0x5302c000+0x500,9)
   d.uc.mem_write(0x23004443,b'\x80');d.uc.mem_write(R_SEQ,b'\0\0');d.uc.mem_write(QUEUE,bytes([0,1,0,0,25]));d.uc.mem_write(0x2300456b,b'\0')
   d.ends.add(0x230029ac) if False else None
   from phase_stock_probe import mapped
   d.ends.add(mapped(0xe0c5498,R.LAYOUT.copies));start_ack=mapped(0xe0c5460,R.LAYOUT.copies)
   arm29(d);phase=float(start);tags=0;delivered=0;corrections=0
   for k in range(1,256):
    t=2000+125*k
    d.put32(GRTC,t);d.put32(GRTC+4,0);d.run(SERVICE,0,0,0x23021000,(t//125)&16383)
    d.put32(GRTC,t+round(phase)+16);d.put32(RT+0x554,24)
    d.uc.mem_write(RX_STATE+0x109,bytes([7,0,2])+bytes(13))
    d.setreg('r2',0);d.setreg('r4',RX_STATE);d.setreg('r5',0);d.setreg('r7',1);d.setreg('r8',R_SEQ+1);d.run(start_ack)
    ack=bytes(d.uc.mem_read(RX_ACK,7))
    if k%4==0:
     assert ack[:1]==b'\5' and ack[2:6]==bytes([0xa8,MARKER,round(phase),k]),(k,ack.hex(),phase)
     tags+=1
     if not drop or tags%7!=0:
      marker(m,ack[5],ack[4],t=t,tag=ack[3],length=ack[0]);delivered+=1
      debt=stats(m)[4]
      if debt:
       phase+=debt-125;corrections+=1
       direct_restore(m)
       assert stats(m)[4]==0 and m.u32(RT+0x54c)==125
    else:assert ack[0]==2 and ack[2]==0xa8,(k,ack.hex())
    phase+=drift
   assert tags==63 and corrections<=8 and (not drop or delivered<63)
   assert not drop and 60<=phase<=68 or drop and abs(phase-64)<=abs(start-64)+3,(start,drop,drift,phase)
   assert stats(m)[6]==corrections==stats(m)[7]
   assert d.uc.mem_read(DIAG,2)[1]==255 and not(d.byte(DIAG)&128)
   rows.append(dict(initial=start,drop_every_7th_tag=drop,synthetic_drift_per_slot=drift,final=round(phase,3),tags=tags,delivered=delivered,corrections=corrections))
 # Link changes precisely at entry to atomic apply: gate refuses all compare writes.
 for field,val in ((M.RADIO_STATE+2,0),(e1.TRANSPORT,0),(M.TICKS,4)):
  with setup(b,mouse) as m:
   def change(u,a,n,ctx):
    if a==b.symbols['rf_apply76']:m.uc.mem_write(field,bytes([val]))
   m.uc.hook_add(UC_HOOK_CODE,change);s=qualify(m,56);assert s[6]==0 and s[4]==0 and m.u32(RT+0x54c)==125
 out=dict(model_only=True,physical_tested=False,scenarios=rows,atomic_link_change_cases=3,ordinary_acknowledged=208)
 (LAB/'paired76-29.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print(out)
if __name__=='__main__':plant()
