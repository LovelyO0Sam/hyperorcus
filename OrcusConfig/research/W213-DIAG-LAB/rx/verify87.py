import sys,struct,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent.parent/'W76-R29-WIRELESS-PLL-LAB'))
sys.path.insert(0,str(HERE.parent.parent/'W63-V3-DPLL-LAB'))
from firmware87 import *
from verify76 import setup,marker as legacy_marker,stats,PACKET,R_TIMER,RADIO_IRQ,RF
from boundary87 import REC_SITE
from itertools import product
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_PRIMASK

def marker(m,k,p,**kwargs):return legacy_marker(m,k,p,tag=0xde,**kwargs)
def time(m,t):m.put32(e1.GRTC,t&0xffffffff);m.put32(e1.GRTC+4,t>>32)
def boundary(m,t,dispatch=False):
 time(m,t)
 if dispatch:
  m.put32(R_TIMER+0x158,1);m.run(RADIO_IRQ);assert m.u32(R_TIMER+0x158)==0
 m.put32(R_TIMER+0x14c,1);m.run(RADIO_IRQ);assert m.u32(R_TIMER+0x14c)==0

def request(m,target):
 q=bytearray(packet(kind='rfstats'));q[2]=target;m.uc.mem_write(M.PACKET,bytes(q));m.run(M.GROUP1);r=bytes(m.uc.mem_read(M.PACKET,64));assert r[0]==0xa0 and r[3]==18 and r[14:16]==struct.pack('<H',SCHEMA);return struct.unpack('<II',r[16:24])
def trial(b,im,n,phase,dynamic,disconnect,dispatch):
 with setup(b,im,n,True) as m:
  for off,val in ((0x540,dynamic[0]),(0x550,dynamic[1])):m.put32(R_TIMER+off,val)
  writes=[];m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((m.reg('pc'),p,v)) if R_TIMER<=p<R_TIMER+4096 else None)
  for k in (4,8,12,16,20):marker(m,k,phase)
  assert not writes and m.u32(R_TIMER+0x54c)==125
  queued=stats(m)[10];assert queued==(126 if phase==121 else 124 if phase==9 else 0),stats(m)
  t=1000+125*20+20
  boundary(m,t,dispatch)
  attempted=phase in (121,9) and max(dynamic)<=115
  # Native dispatch may alter dynamic/rate state. Record actual outcomes, require exact in no-dispatch path.
  got=stats(m)[6]
  if not dispatch:assert got==int(attempted),(dynamic,n,phase,stats(m))
  assert got<=1 and stats(m)[10]==0
  if got:
   assert m.u32(R_TIMER+0x54c)==queued and stats(m)[4]==queued
   if disconnect:m.uc.mem_write(M.RADIO_STATE+2,b'\0')
   boundary(m,t+126,dispatch)
   assert m.u32(R_TIMER+0x54c)==125 and stats(m)[4]==0 and stats(m)[7]==1,(n,dynamic,dispatch,disconnect,stats(m))
  # No MMIO writes from flash injected code except CC3. Original code executes unchanged.
  assert all(p==R_TIMER+0x54c and v in (124,125,126) for pc,p,v in writes if 0xe000000<=pc<0xe100000),writes
  if not dispatch:assert (m.u32(R_TIMER+0x540),m.u32(R_TIMER+0x550))==dynamic
  assert request(m,0)==request(m,2)==(got,got)
  return dict(queue=queued,applied=got,restored=got,dispatch=dispatch,n=n,phase=phase,dynamic=dynamic,disconnect=disconnect)

def faults(b,im):
 rows=[]
 for case in ('expired','link','rate','mode','external_pending','companion','dynamic','duplicate','gap'):
  with setup(b,im) as m:
   for k in (4,8,12,16,20):marker(m,k,121)
   assert stats(m)[10]==126
   t=3520
   if case=='expired':t=3800
   elif case=='link':m.uc.mem_write(M.RADIO_STATE+2,b'\0')
   elif case=='rate':m.uc.mem_write(M.TICKS,b'\4')
   elif case=='mode':m.uc.mem_write(0x23007d00,b'\2')
   elif case=='external_pending':m.uc.mem_write(0x23007d01,b'\1')
   elif case=='companion':m.put32(R_TIMER+0x544,0)
   elif case=='dynamic':m.put32(R_TIMER+0x550,124)
   elif case=='duplicate':marker(m,20,121,t=3501)
   elif case=='gap':marker(m,28,121,t=3501);assert stats(m)[10]==0
   boundary(m,t)
   assert stats(m)[6]==int(case=='duplicate'),(case,stats(m))
   if case=='duplicate':boundary(m,t+126);assert stats(m)[7]==1
   else:assert m.u32(R_TIMER+0x54c)==125 and stats(m)[10]==0
   rows.append(case)
 return rows

def repeated(b,im):
 with setup(b,im) as m:
  m.put32(R_TIMER+0x540,25);m.put32(R_TIMER+0x550,62)
  for epoch in range(2):
   for k in range(4,253,4):
    t=10000+epoch*100000+k*125;m.uc.mem_write(0x23007c10,b'\0\0');marker(m,k,121,t=t);boundary(m,t+20);boundary(m,t+146)
  s=stats(m);assert 0<s[6]<=8 and s[6]==s[7] and s[4]==s[10]==0,s
  return s[6]

def main():
 b,im=build();rows=[]
 for n,phase,dynamic,disconnect,dispatch in product((0,1,2),(121,72,9),((0,0),(25,0),(25,62),(84,62),(124,0)),(False,True),(False,True)):
  rows.append(trial(b,im,n,phase,dynamic,disconnect,dispatch))
 f=faults(b,im);r=repeated(b,im);out=dict(model_only=True,physical_tested=False,scenarios=rows,cases=len(rows),faults=f,repeated_applied=r,ack_mmio_writes=0,only_cc3_write=True)
 (HERE/'boundary87.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print('PASS',len(rows),'native boundary cases',len(f),'faults, repeated corrections',r)
if __name__=='__main__':main()
