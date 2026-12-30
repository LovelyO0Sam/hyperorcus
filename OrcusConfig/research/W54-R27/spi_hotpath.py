
"""W29 vs W30 native final SPI completion instruction differential.
No physical device access. The source and destination overlap by 3 bytes.
"""
from replay import *
from split_timer_replay import spi,rx,BUSY,SEM
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
import importlib.util,random
def mod(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def check(candidate):
 prior=HERE.parent/'W29-R24'
 old_mouse=mod('legacy_mouse29',prior/'mouse23.py')
 old_replay=mod('legacy_replay29',prior/'replay.py')
 old=old_mouse.mouse()
 def run(cand,runner,mode,payload,amount):
  b,im,fn,_=cand
  loc=next(a for a in b.allocations if a['name']=='w16_split_final_done')
  start,size=int(loc['address'],16),loc['bytes']
  assert rx%4==0 and (rx+1+3)%4==0
  with Arm(im,layout=S.LAYOUT) as m:
   if mode>=13:m.uc.mem_map(0x5f938000,4096)
   st,sensor=runner.init(m,im,fn,mode)
   runner.ref(m,st,fn,1 if mode in (1,15) else 3,1)
   steps=[(46,48,2),(50,52,2),(91,92,1)]
   if mode>=13:steps=steps[:2]+[(56,58,0 if (fn.get('conditional_track') or fn.get('passive_probe') and mode in (13,14)) else 2),(74,0,0),(84,0,0)]+steps[2:]
   for t,end,n in steps:
    trigger(m,fn['irq'],st,t)
    if n:complete(m,st,end,n)
   trigger(m,fn['irq'],st,96)
   st['now']=104
   m.put32(spi+0x70c,amount);m.put32(spi+0x744,amount)
   m.uc.mem_write(rx+4,payload)
   insn=[0];writes=[]
   def count(u,a,z,x):insn[0]+=1
   m.uc.hook_add(UC_HOOK_CODE,count,begin=start,end=start+size-1)
   m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,n,v,x:writes.append((p,n,v)),begin=spi,end=spi+4095)
   m.put32(spi+0x108,1);m.run(0xe06d7a0)
   flags=bytearray(m.uc.mem_read(FLAG,96));flags[19]=0
   snap=(bytes(m.uc.mem_read(rx,16)),bytes(flags),m.byte(BUSY),m.u32(SEM),tuple(st['samples']),tuple(st['cs']),tuple(writes))
   return snap,insn[0]
 rng=random.Random(28);saved=[];bad=[]
 for mode in (1,15,16):
  for i in range(32):
   status=(0x84,4,0x8c,0x80)[i%4];obs=(0xb7,0xbf,0x00,0xb7)[(i//4)%4]
   xy=bytes(rng.randrange(256) for _ in range(4));q=(94,95,100,255)[(i//8)%4]
   payload=bytes([status,obs])+xy+bytes([q,rng.randrange(256)])
   amount=7 if i%7==0 else 8
   a,x=run(old,old_replay,mode,payload,amount)
   b,y=run(candidate,sys.modules['replay'],mode,payload,amount)
   if mode>=15:
    assert a[5]==('low','high')*4 and b[5]==('low','high')*3
    a=a[:5]+(a[5][2:],)+a[6:]
   if amount==8 and status==0x80 and obs in (0xb7,0xbf) and q>94:
    assert a[4]==() and len(b[4])==1 and a[1][16]==b[1][16]==1,(mode,i,a,b)
   else:assert a==b,(mode,i,payload.hex(),a,b)
   assert y>=x,(mode,i,x,y)
   (saved if amount==8 else bad).append(x-y)
 assert max(saved)<=0 and max(bad)<=0,(saved,bad)
 return dict(native_cases=len(saved)+len(bad),valid_length_cases=len(saved),rejected_length_cases=len(bad),additional_thumb_instructions=sorted(set(-x for x in saved)),fault_path_added_instructions=sorted(set(-x for x in bad)),aligned_word_copy_retained=True,hardware_tested=False)
if __name__=='__main__':print(check(mouse()))

