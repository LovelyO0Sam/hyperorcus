"""W118 two other native private local report initializers.
W112/W113 official release baselines, no physical device access.
Never edits existing firmware or changes protocol, resource, timer, IRQ, SPI,
USB endpoint ownership, queue policy, W115/W116 or receiver.
"""
import sys,copy,types
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'W116-LAB'))
from verify116 import *
from phase_hid_record_init_candidate import SPECS,reset_queue,matrix,mouse_life,render_image,D
LAB=Path(__file__).resolve().parent
P=SPECS['mouse']
SITES={0x23002a58:'0f2200210df1010003f08aff',0x23002ac6:'0f2200210df1010003f053ff'}
EXPECTED=bytes.fromhex('002300930193029303939b42')
AUXQ=0x2300bbbc+5*640
Q=P['queue']
STACK=S.LAYOUT.stack
INIT_STARTS=set(SITES)
INIT_ENDS={a+12 for a in SITES}
def pinned(version):
 p=LAB.parent/f'{version}-LAB'/f'{version}-RELEASE.hex'
 assert sha(p)==dict(W112='59caff9a5fdefc7620b4578dcc307af2d3485a1ed7728bb0442dfdce431e8d2e',W113='78f588d4780a3f8f0378079b4fffb200c4db71834b3ef9c4b36761fb12b97137')[version]
 return p,Image(p)
def candidate(im):
 new=copy.copy(im);new.mem=dict(im.mem)
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 assert im.get(S.flash_source(0x23002af4),12)==EXPECTED
 assert [(i.mnemonic,i.op_str)for i in d.disasm(EXPECTED,0)]==[('movs','r3, #0'),('str','r3, [sp]'),('str','r3, [sp, #4]'),('str','r3, [sp, #8]'),('str','r3, [sp, #0xc]'),('cmp','r3, r3')]
 for a,v in SITES.items():
  f=S.flash_source(a)
  assert im.get(f,12)==bytes.fromhex(v)
  new.mem.update({f+i:b for i,b in enumerate(EXPECTED)})
 new.data=bytes(new.mem.get(v,255)for v in range(new.base,new.end))
 return new
def static(im,new):
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 assert im.mem.keys()==new.mem.keys() and im.entry==new.entry
 dif={p for p in im.mem if im.mem[p]!=new.mem[p]}
 ranges=[(S.flash_source(a),S.flash_source(a)+12)for a in SITES]
 assert dif<=set(p for a,b in ranges for p in range(a,b))
 assert new.get(S.flash_source(P['entry']),22)==im.get(S.flash_source(P['entry']),22)
 ins=list(d.disasm(im.get(S.flash_source(P['entry']),22),P['entry']))
 assert ins[0].mnemonic=='push.w' and len(ins[0].op_str.strip('{}').split(','))==9
 assert any(i.mnemonic=='sub' and i.op_str=='sp, #0x14' for i in ins)
 valid=[], 
 refs=[];callers=[];target=0x23002a18
 for base,data in [(im.base,im.data)]+[(dst,im.get(src,size))for src,dst,size in S.LAYOUT.copies]:
  for a,b in list((a,a+12)for a in SITES)+ranges:
   for x in range(a+2,b,2):
    for p in (x,x|1):assert data.find(p.to_bytes(4,'little'))<0,('interior pointer',hex(base),hex(p))
  assert data.find(target.to_bytes(4,'little'))<0 and data.find((target|1).to_bytes(4,'little'))<0
  for j in range(0,len(data)-3,2):
   h=int.from_bytes(data[j:j+2],'little')
   if h&0xf800 not in (0xe000,0xf000)and h&0xf000!=0xd000 and h&0xf500!=0xb100:continue
   i=next(d.disasm(data[j:j+4],base+j,1),None)
   if not i or not i.mnemonic.startswith(('b','cb'))or '#'not in i.op_str:continue
   try:t=int(i.op_str.split('#')[-1],0)&~1
   except ValueError:continue
   for a,b in list((a,a+12)for a in SITES)+ranges:
    if a<t<b and not a<=i.address<b:refs.append((i.address,t))
   if t==target:callers.append(i.address)
 assert not refs and callers==[0x23002cec],(refs,callers)
 with Arm(im,layout=S.LAYOUT)as m:
  table=[0x23002a2e+2*int.from_bytes(m.uc.mem_read(0x23002a2e+2*i,2),'little')for i in range(9)]
  assert table==[0x23002ab6,0x23002af4,0x23002c16,0x23002c16,0x23002c1a,0x23002c22,0x23002a40,0x23002c2a,0x23002c32]
 # Source status byte is read before button initializer. Generic source
 # comes from native independent producer message (caller passes ptr+6),
 # copied to SP+2; both native branches overwrite byte0 before publication.
 def at(a,n):
  return [(i.mnemonic,i.op_str)for i in d.disasm(im.get(S.flash_source(a),n),a)]
 assert at(0x23002ad2,6)==[('movs','r3, #3'),('strb.w','r3, [sp]')]
 assert at(0x23002a7e,8)==[('orn','r3, r7, #0x7f'),('strb.w','r3, [sp]')]
 assert at(0x23002c46,4)==[('strb.w','r7, [sp]')]
 assert at(0x23002ce8,8)==[('adds','r1, r0, #6'),('movs','r0, #2'),('bl','#0x23002a18')]
 return dict(changed_bytes=len(dif),sites={hex(a):dict(flash=hex(S.flash_source(a)),before=v,after=EXPECTED.hex())for a,v in SITES.items()},direct_callers=list(map(hex,callers)),native_stack_frame_bytes=56,local_record_bytes=16,tail_reserved_bytes=4)
def run_case(m,meta,key):
 typ,n,qn,an,start,cap,rate,pri,mask,fill=key
 trace,writes,records,inits,local,active=meta
 reset_queue(m,Q,qn,start,cap,3);reset_queue(m,AUXQ,an,start,cap,6)
 for q in P['siblings']:
  if q!=AUXQ:reset_queue(m,q,0,0,25,3)
 payload=bytes(((i*17+fill)&255)for i in range(768))
 m.uc.mem_write(D,payload);m.uc.mem_write(STACK-0x200,bytes([fill])*0x200)
 m.uc.mem_write(P['rate'],bytes([rate]));m.uc.mem_write(0x2300e1f7,b'\x42');m.uc.mem_write(M.native_lock.TRANSPORT,b'\0')
 m.uc.reg_write(UC_ARM_REG_APSR,0x98000000);m.uc.reg_write(UC_ARM_REG_BASEPRI,pri);m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
 for r in range(4,12):m.setreg(f'r{r}',0x98760000+r)
 trace.clear();writes.clear();records.clear();inits.clear();local.clear();active[0]=False;active[1]=None;active[2]=0
 m.uc.ctl_flush_tb()
 rc=m.run(P['entry'],typ,D,n,count=120000)
 assert m.reg('sp')==STACK and all(m.reg(f'r{r}')==0x98760000+r for r in range(4,12))
 assert m.uc.reg_read(UC_ARM_REG_BASEPRI)==pri and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
 assert bytes(m.uc.mem_read(D,768))==payload
 assert not active[0]
 assert all(item[2][16:]==bytes([fill])*4 for item in records)
 return (rc,bytes(m.uc.mem_read(Q-4,648)),bytes(m.uc.mem_read(AUXQ-4,648)),tuple(writes),tuple(records),m.byte(0x2300e1f7),m.uc.reg_read(UC_ARM_REG_APSR),tuple(m.reg(f'r{i}')for i in range(4,12))),tuple(inits),len(trace)
def harness(m):
 trace=[];writes=[];records=[];inits=[];local=[];active=[False,None,0]
 def code(u,pc,n,d):
  trace.append(pc)
  if pc in INIT_STARTS:
   assert not active[0] and m.reg('sp')==STACK-56 and not m.reg('sp')%8
   active[:]=[True,pc,len(trace)]
   local.clear()
  elif pc in INIT_ENDS:
   assert active[0] and pc==active[1]+12
   r=bytes(m.uc.mem_read(STACK-56,20))
   assert r[1:16]==bytes(15) and all(STACK-56<=a and a+k<=STACK-40 for a,k,v in local)
   inits.append((active[1],len(trace)-active[2],len(local),r[1:]))
   active[:]=[False,None,0]
  if pc==P['push'] and m.reg('r2')==16:
   a=m.reg('r1');assert a==STACK-56
   records.append((m.reg('r0'),m.reg('r2'),bytes(m.uc.mem_read(a,20))))
 def write(u,t,a,n,v,d):
  if not STACK-0x200<=a<STACK:writes.append((a,n,v))
  elif a+n>STACK:raise AssertionError('stack overflow')
  if active[0]:local.append((a,n,v))
 m.add_hook(UC_HOOK_CODE,code);m.add_hook(UC_HOOK_MEM_WRITE,write)
 return trace,writes,records,inits,local,active
def grid():
 # Every case in table. Boundary lengths cover both 8- and 12-byte
 # segmentation, final/middle chunks, full queue reject, wrap and rates.
 states=((0,0,0,25),(0,0,24,25),(1,1,24,25),(24,24,24,25),(25,25,0,25),(0,0,0,16),(0,24,24,17))
 stress=((1,0,0,0xA5),(8,0x60,1,0x7F),(4,0x40,0,0xFF))
 for typ in (2,3,4,5,6,7,8,9,10,11):
  for n in ((1,8)if typ in (2,3,4,5,11) else (1,7,8,9,11,12,13,16,24,25,31,64)):
   for state,(rate,pri,mask,fill)in itertools.product(states,stress):
    yield(typ,n,*state,rate,pri,mask,fill)
 for typ in (6,7,8,9,10):
  yield(typ,0,25,25,0,25,8,0,0,0xA5)
def compare(old,new):
 counts=Counter();saves=Counter();init_counts=Counter();total=0
 with Arm(old,layout=S.LAYOUT)as a,Arm(new,layout=S.LAYOUT)as b:
  x,y=harness(a),harness(b)
  for key in grid():
   o,oi,ot=run_case(a,x,key);n,ni,nt=run_case(b,y,key)
   assert o==n,(key,[(i,v,w)for i,(v,w)in enumerate(zip(o,n))if v!=w])
   assert len(oi)==len(ni)
   for u,v in zip(oi,ni):
    assert (u[0],u[3])==(v[0],v[3])
    assert u[1:3]==(70,15)and v[1:3]==(6,4),(key,u,v)
    init_counts[hex(u[0])]+=1
   assert ot-nt==64*len(oi),(key,ot,nt,oi,ni)
   saves[ot-nt]+=1;counts[key[0]]+=1;total+=1
 return dict(cases=total,types=dict(counts),initializations=dict(init_counts),saved_thumb_histogram=dict(saves),exact_after_initialization_and_all_queue_outputs=True)
def main():
 assert __debug__
 results={}
 for ver in ('W112','W113'):
  p,old=pinned(ver);new=candidate(old);info=static(old,new);comp=compare(old,new)
  # Original 2304 motion-only queue matrix, eight control routes. The
  # controls' instruction traces change by design, all other outputs must match.
  om,oc=matrix(old,P);nm,nc=matrix(new,P)
  assert om==nm and len(om)==2304 and len(oc)==len(nc)==8
  assert all(a[:-1]==b[:-1] for a,b in zip(oc,nc))
  ol,nl=mouse_life(old,P),mouse_life(new,P)
  assert ol==nl and len(ol)==32
  from lifecycle111 import lifecycle
  from phase_spi_tx_init_candidate import interleavings
  assert lifecycle(old)==lifecycle(new)
  assert interleavings(old,False)==interleavings(new,False)
  assert old.get(0xe06d7a0,0x80)==new.get(0xe06d7a0,0x80)
  assert old.get(0xe07eee0,0x84)==new.get(0xe07eee0,0x84)
  assert old.get(0xe06dc34,0xb4)==new.get(0xe06dc34,0xb4)
  out=LAB/f'W118-FROM-{ver}-OFFLINE.hex';out.write_bytes(render_image(new,types.SimpleNamespace(path=p)))
  reread=Image(out);assert reread.mem==new.mem and reread.entry==new.entry
  results[ver]=dict(base_sha=sha(p),candidate_sha=sha(out),static=info,comparison=comp,type3_cases=len(om),unaffected_usb_lifecycles=len(ol),SPI_IRQ_and_CS_path_byte_exact=True,SPI_lifecycles=96,SPI_interleavings=36)
  print(ver,json.dumps(results[ver],indent=2),flush=True)
 result=dict(results=results,real_device_io=False,hardware_measured=False,flash=False,receiver_changed=False,diagnostic_schema_unchanged=True,exposure_lock_claim=False)
 (LAB/'regression.json').write_text(json.dumps(result,indent=2)+'\n','utf-8')
if __name__=='__main__':main()

