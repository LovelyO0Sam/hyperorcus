"""Compare normal and tagged ACK native paths, no physical test."""
from pair import *
from native_guard import ram
from phase_rf_closedloop import CORRECTION
from unicorn import UC_HOOK_CODE

def check(old,new):
 rows=[]
 for case in ('tag','ordinary','config','queue','retry'):
  outcomes=[]
  for im in (old,new):
   with Arm(im,layout=R.LAYOUT) as d:
    for base in (R_TIMER,RADIO,DPPI,GRTC&~4095):d.uc.mem_map(base,4096)
    d.uc.mem_write(0x23004443,b'\x80');d.uc.mem_write(R_SEQ,bytes([0,int(case=='retry')]));d.uc.mem_write(QUEUE,bytes([0,int(case!='queue'),int(case=='queue'),0,25]));d.uc.mem_write(QUEUE+12,b'\x05\x12\x34\x56\x78');d.uc.mem_write(CORRECTION,bytes([3,int(case=='config')]));d.ends.add(ram(0xe0c5498))
    for frame,t in [(3,875),(4,1000)]:d.put32(GRTC,t);d.run(SERVICE,0,0,0x23021000,frame)
    d.put32(GRTC,1064);d.put32(R_TIMER+0x554,24);d.uc.mem_write(RX_STATE+0x109,bytes([7,0,2 if case=='ordinary' else 0xe2])+bytes(13));d.setreg('r4',RX_STATE);d.setreg('r5',0);d.setreg('r7',0)
    count=[0];d.uc.hook_add(UC_HOOK_CODE,lambda u,a,n,x:count.__setitem__(0,count[0]+1));d.run(ram(0xe0c5430));outcomes.append((count[0],bytes(d.uc.mem_read(RX_ACK,7))))
  a,b=outcomes;assert a[1]==b[1] and (b[0]-a[0]==0 if case!='tag' else b[0]>a[0]);rows.append({'case':case,'R25':a[0],'R26':b[0],'identical_ack':True})
 return rows
