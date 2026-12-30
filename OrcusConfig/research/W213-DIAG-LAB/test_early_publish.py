from pathlib import Path
import json,itertools,collections
from test210 import *
from firmware import Image,M
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
P=Path(__file__).resolve().parent
ROOT=P.parents[1]
old=Image(ROOT/'release/W210C-R41-EXPERIMENTAL/Mouse/W210C-CPURAD.hex')
b,new=build()
assert Image(P/'W210.hex').mem==new.mem
def clock(m,t):
 m.put32(e1.GRTC,t&0xffffffff);m.put32(e1.GRTC+4,t>>32)
def initial(m,im,link):
 init_hw(m)
 for addr,val in [(M.TICKS,8),(M.DIVIDER,1),(e1.TRANSPORT,link),(M.RADIO_STATE+1,1),(M.RADIO_STATE+2,1)]:
  m.uc.mem_write(addr,bytes([val]))
 assert call(m,setpkt(0x7f5a))[0]==160
 if not link:
  for t in (875,1000):clock(m,t);m.run(im.u32(0xe089774)&~1)
 else:
  pkt=0x23020000
  m.ends.update((0x230038ae,0x230039a0))
  for t,k in [(500,0),(1000,4)]:
   clock(m,t);m.uc.mem_write(pkt+0x146,bytes([5,0,168,225,0,k]));m.setreg('r4',pkt);m.run(0x23003998)
 assert m.byte(HW+38)==link+1
def measure(im,link,raw,delay,phase):
 with Arm(im,layout=S.LAYOUT) as m:
  initial(m,im,link)
  steps=[];trace=[]
  def write(u,k,a,n,v,data):
   if a in (HW+56,SPIM+0x108,TIMER+0x1c4,TIMER+0x54,TIMER+0x548):trace.append((a,v,len(steps)))
   if a==TIMER+0x54:m.put32(TIMER+0x554,raw+delay)
  m.add_hook(UC_HOOK_CODE,lambda u,p,n,d:steps.append(p))
  m.add_hook(UC_HOOK_MEM_WRITE,write)
  m.put32(TIMER+0x554,raw);clock(m,1000+phase+(delay+8)//16)
  for off,val in [(0x70c,2),(0x744,2),(0x108,1)]:m.put32(SPIM+off,val)
  m.run(im.u32(0xe067000+4*(16+421))&~1)
  publish=[n for a,v,n in trace if a==TIMER+0x1c4 and v==0x80000000]
  pair=[n for a,v,n in trace if a==TIMER+0x54 and v==1]
  assert len(publish)==len(pair)==1
  assert m.byte(HW+1)==1 and m.u32(TIMER+0x554)==1536 and m.u32(TIMER+0xd4)==0
  # logical guard outcomes and result state identical with same injected timestamps
  return dict(publish_steps=publish[0],pair_steps=pair[0],total_steps=len(steps),raw_service=list(m.uc.mem_read(HW+56,8)),rejects=list(m.uc.mem_read(HW+64,20)),period=m.u32(TIMER+0x548),phase_field=m.byte(HW+39),paired=m.byte(HW+122))
rows=[]
for case in itertools.product((0,1),(0,31,80,255,256,1536),(0,32,96,97,150,192,193,319,1024,1025),(10,32,100)):
 link,raw,delay,phase=case
 a,c=measure(old,*case),measure(new,*case)
 assert a['pair_steps']<a['publish_steps'] and c['publish_steps']<c['pair_steps']
 # W213 replaces W210C's 96-tick latency threshold with the half-cycle
 # uniqueness bound (1024 ticks), keeping the jitter-cancelling service
 # capture. Outside 97..1024 the outcomes are identical to W210C.
 if delay<=96 or delay>1024:
  for k in ('raw_service','rejects','period','phase_field','paired'):assert a[k]==c[k],(case,k,a,c)
 elif raw==80:
  assert a['paired']==0 and c['paired']>0,(case,a,c)
  assert a['rejects'][10]==1 and c['rejects'][10]==0,(case,a,c)
 assert c['publish_steps']<a['publish_steps'],(case,a,c)
 rows.append(dict(case=case,old=a['publish_steps'],new=c['publish_steps'],old_total=a['total_steps'],new_total=c['total_steps']))
out=dict(cases=len(rows),guard_ticks=1024,early_publish_savings=dict(collections.Counter(str(r['old']-r['new']) for r in rows)),additional_total_instructions=dict(collections.Counter(str(r['new_total']-r['old_total']) for r in rows)),physical_tested=False,rows=rows)
(P/'early-publish.json').write_text(json.dumps(out,indent=2))
print({k:v for k,v in out.items() if k!='rows'})

