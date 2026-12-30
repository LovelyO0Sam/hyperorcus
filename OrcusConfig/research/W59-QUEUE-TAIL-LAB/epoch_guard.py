"""Actual receiver Thumb: old 15-bit stale alias, packed single store, reset and reacquire."""
from pair import *
from native_guard import ram
from unicorn import UC_HOOK_MEM_WRITE
import importlib.util

def run_candidate(im,old=False):
 with Arm(im,layout=R.LAYOUT) as d:
  for base in (R_TIMER,RADIO,DPPI,GRTC&~4095):d.uc.mem_map(base,4096)
  d.uc.mem_map(R.TIMER,4096)
  d.uc.mem_write(0x23004443,b'\x80');d.uc.mem_write(QUEUE,bytes([0,1,0,0,25]));d.uc.mem_write(0x2300456b,b'\x00')
  d.ends.add(ram(0xe0c5498))
  writes=[]
  d.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,n,v,x:writes.append((p,n,v)),begin=STAMP,end=STAMP+3)
  def seed(origin=1000,frame=4):
   for i,t in [(frame-1,origin-125),(frame,origin)]:
    d.put32(GRTC,t&0xffffffff);d.run(SERVICE,0,0,0x23021000,i&16383)
  def ack(t):
   d.uc.mem_write(R_SEQ,bytes(2));d.put32(GRTC,t&0xffffffff);d.put32(R_TIMER+0x554,24)
   d.uc.mem_write(RX_STATE+0x109,bytes([7,0,0xe2])+bytes(13));d.setreg('r2',0);d.setreg('r4',RX_STATE);d.setreg('r5',0);d.setreg('r7',1);d.setreg('r8',R_SEQ+1);d.run(ram(0xe0c5460));return bytes(d.uc.mem_read(RX_ACK,7))
  stale=[];cases=0
  for origin in (1000,0xfffffff0,0x7ffff0):
   writes.clear();seed(origin)
   if not old:assert len(writes)==2 and all(p==STAMP and n==4 for p,n,v in writes),writes
   assert ack(origin+64)[0]==6
   for delta in (32768,65536,1048576,4194304):
    pkt=ack(origin+64+delta)
    stale.append(pkt[0]==6)
    assert (pkt[0]==6)==old,(origin,delta,pkt)
    cases+=1
   if not old:
    assert ack(origin+64+8388608)[0]==6 # Explicit residual modulo limit, not hidden.
    # Native TIMER startup/reset owns the same stamp word. Reset must clear all bytes.
    d.uc.mem_write(R.ENABLE,b'\x01');d.run(0xe0b1b90)
    assert d.u32(STAMP)==0 and ack(origin+64)[0]==2
  return dict(cases=cases,old_aliases=sum(stale),word_write_atomic=not old,remaining_modulo_us=32768 if old else 8388608)

def check(im):
 spec=importlib.util.spec_from_file_location('r24_old',HERE.parent/'W30-R24'/'pair.py');p=importlib.util.module_from_spec(spec);spec.loader.exec_module(p)
 return {'old':run_candidate(p.receiver(baseline()),True),'new':run_candidate(im),'physical_validation':False}
if __name__=='__main__':print(check(receiver(baseline())))
