"""W158 ordinary source private payload copy (virtual reference only).
No firmware patch/build/image output. Original W134 ordinary instructions execute
on an existing virtual CPU. Substitute a readable fixed-length byte-forward
helper at the existing source private copy call ONLY within the virtual fixture.
No original code bytes changed or actual target address allocated; test scratch
address is virtual-only. Physical transport/alloc boundaries explicitly modeled.
"""
from pathlib import Path
import sys,json,struct,hashlib,itertools,collections
HERE=Path(__file__).resolve().parent;R=HERE.parent
sys.path.insert(0,str(R/'W154-LAB'))
from audit154 import Arm,S,pinned,Native,current,MOTION_TCB,USB,BUTTON_TCB,MODE,Q,BUSY,EQ,STABLE,depth,nodes,body,publish
from audit151 import SRC,get,free,payload
from audit152 import prepare_mode4
from audit import q,w,FLAGS,WHEEL,PENDING_XY
from superlamzu.common import assemble
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_MEM_WRITE
COPY=0xe0885fc;CALL=0xe06e010;AFTER=0xe06e014;VIRTUAL_CODE=0x23021000;DATA=0x23022000
PINS={'W154-LAB/audit154.py':'8a70f097025f960aeb8b6b81a68b5e8cbc9e40a56e32bd46e3ad9bde5ff8350c',
 'W151-LAB/audit151.py':'780611c2f41019e788235e61c65dcfca2b555df473460d2082af0c4cf9aa12b4',
 'W152-LAB/audit152.py':'4bfdbbce8e54f16e1b42847361277a177984a0256c98cc4309d8cec7c9d9d13e',
 'W157-LAB/evidence.json':'ddcdef3409b2abc800300866200434b5d1c6a1596db4a67a55488aa5fe8b363e'}

def virtual_reference():
 # Exact original *forward* byte order (not memmove), no alignment assumption,
 # reads and writes 8 bytes and no extra bytes; final scratch regs and NZCV
 # are intentionally equivalent to original generic byte copy. For other
 # lengths only dispatches to untouched original helper; no source operation.
 ops=['cmp r2,#8','bne fallback']
 for i in range(8):ops += [f'ldrb r3,[r1,#{i}]',f'strb r3,[r0,#{i}]']
 ops+=['adds r1,#8','mov r2,r1','add.w r3,r0,#7','cmp r1,r2','bx lr','fallback:','ldr.w pc,=0xe0885fd','.ltorg']
 return assemble(ops,VIRTUAL_CODE)

def regs(m):return [m.reg('r'+str(i))for i in range(13)]+[m.reg('sp'),m.reg('lr'),m.reg('apsr')&0xf80f0000,m.reg('basepri'),m.reg('primask')]
def hx(b):return bytes(b).hex()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def helper_matrix(image):
 # Separate disjoint buffers (all low alignments), and same/overlapping valid
 # 8-byte forward copies in existing ordinary virtual RAM. No device.
 cases=[(n,s,64+d,flag)for n,s,d,flag in itertools.product((0,1,2,4,7,8,9,15,16,17),range(4),range(4),(0,0xa8000000))]
 cases += [(8,16+s,16+s+d,flag)for s,d,flag in itertools.product(range(4),range(-7,8),(0,0xa8000000))]
 variants=[]
 for ref in (False,True):
  out=[]
  with Arm(image,layout=S.LAYOUT)as m:
   m.uc.mem_write(VIRTUAL_CODE,virtual_reference());access=[];pcs=[]
   def watched(u,kind,p,n,v,_):access.append(('W'if kind==UC_MEM_WRITE else 'R',p-DATA,n,v if kind==UC_MEM_WRITE else None))
   m.add_hook(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,watched,begin=DATA,end=DATA+127)
   m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:pcs.append(p))
   for n,s,d,flag in cases:
    seed=bytes(((i*73+19)^(i*11+n*17+s+d))&255 for i in range(128));m.uc.mem_write(DATA,seed)
    for i in range(4,13):m.setreg('r'+str(i),0x12340000+i)
    m.setreg('apsr',flag);m.setreg('basepri',0x60 if flag else 0);m.setreg('primask',int(bool(flag)))
    access.clear();pcs.clear();m.run(VIRTUAL_CODE if ref else COPY,DATA+d,DATA+s,n)
    out.append((regs(m),hx(m.uc.mem_read(DATA,128)),tuple(access),len(pcs)))
   variants.append(out)
 delta=collections.Counter()
 for case,a,b in zip(cases,*variants):
  assert a[:3]==b[:3],(case,a,b)
  delta[(case[0]==8,a[3]-b[3])]+=1
 assert set(delta)=={(True,15),(False,-3)},delta
 return dict(cases=len(cases),data_bytes_and_ordered_byte_accesses_and_abi_final_regs_flags_identical=True,
  fixed8_cases=sum(v for (fast,d),v in delta.items()if fast),non8_cases=sum(v for (fast,d),v in delta.items()if not fast),
  virtual_instruction_count_delta_histogram={f'length8={fast},saved={d}':v for (fast,d),v in delta.items()},
  overlap_and_unaligned_buffers_tested=True)

class Trace:
 def __init__(self,m,ref):
  self.m=m;self.ref=ref;self.active=None;self.rows=[];self.total=0
  if ref:m.uc.mem_write(VIRTUAL_CODE,virtual_reference())
  m.add_hook(UC_HOOK_CODE,self.hook)
 def hook(self,u,p,n,_):
  self.total+=1;m=self.m
  if p==CALL:
   assert self.active is None
   self.active=[m.reg('r0'),m.reg('r1'),m.reg('r2'),0]
   if self.ref:m.setreg('lr',AFTER|1);m.setreg('pc',VIRTUAL_CODE|1)
  if p==AFTER and self.active is not None:
   dst,src,length,count=self.active
   self.rows.append(dict(dst=dst,src=src,length=length,virtual_call_boundary_count=count,result_regs=regs(m),payload=hx(m.uc.mem_read(dst,length))))
   self.active=None
  if self.active is not None:self.active[3]+=1
 def view(self):
  return dict(total_virtual_hooks=self.total,copy_calls=list(self.rows))
 def clear(self):assert self.active is None;self.total=0;self.rows.clear()

def report_state(a):
 m=a.m;return dict(report_queue=hx(m.uc.mem_read(Q,640)),source_fifo=hx(m.uc.mem_read(EQ,16)),
  stable=hx(m.uc.mem_read(STABLE,8)),busy=m.u32(BUSY),depth=depth(m),
  ordinary_completed=[r['payload_at_completion_boundary'] for r in a.results],
  input_xy_and_wheel=[hx(m.uc.mem_read(0x2300e048,4)),m.byte(WHEEL)],ordinary_input_flags=m.u32(FLAGS))

def sample(a,x,y,wheel=0):
 m=a.m;m.uc.mem_write(WHEEL,bytes([wheel&255]));m.put32(FLAGS,2 if wheel else 0)
 current(m,MOTION_TCB,6);q.produce(m,b'\xa0\xb7'+struct.pack('<hh',x,y));m.run(q.THREAD)

def mode4_normal(image,ref):
 rows=[]
 for (x,y),wheel,pressed in itertools.product(((5,-3),(0,0),(-32768,32767),(32767,-32768)),(-127,0,127),(False,True)):
  with Arm(image,layout=S.LAYOUT)as m:
   a=Native(m,image);prepare_mode4(m,image)
   if pressed:a.button(1,True);assert a.accepted()[1]==body(0,0,0,button=1).hex();a.finish();a.close();a.results.clear()
   t=Trace(m,ref);sample(a,x,y,wheel)
   nt=int(bool(x or y or wheel));assert len(nodes(m))==nt
   if nt:
    assert payload(m,nodes(m)[0])==body(wheel,x,y,button=int(pressed))
   a.drain_source();assert depth(m)==nt
   if nt:a.finish()
   a.close();assert len(a.results)==nt and len(t.rows)==nt
   rows.append(dict(case=[x,y,wheel,pressed],state=report_state(a),trace=t.view()))
 return rows

def failure_retry_modes(image,ref):
 rows=[]
 for error in ('usb_allocfail','usb_endpoint_inactive','source_allocfail'):
  with Arm(image,layout=S.LAYOUT)as m:
   a=Native(m,image);prepare_mode4(m,image);t=Trace(m,ref);old=m.byte(a.ep+0x14)
   if error=='usb_allocfail':a.error='allocfail'
   elif error=='usb_endpoint_inactive':m.uc.mem_write(a.ep+0x14,bytes([old&~1])) # existing ordinary software gate fixture
   else:m.stub(0xe07ea68,value=0) # existing ordinary heap failure boundary
   sample(a,5,-3,0);a.drain_source();assert not a.live and not m.u32(BUSY)
   if error=='source_allocfail':
    assert not t.rows and depth(m)==0 and m.uc.mem_read(0x2300e048,4)==struct.pack('<hh',-3,5);m.stubs.pop(0xe07ea68)
    sample(a,-7,9,0);a.drain_source();assert depth(m)==1 and a.accepted()[1]==body(0,-2,6).hex()
   else:
    assert len(t.rows)==1 and depth(m)==1;a.error=None;m.uc.mem_write(a.ep+0x14,bytes([old]));sample(a,-7,9,0);a.drain_source();assert depth(m)==2
   while m.u32(a.ep):a.finish()
   a.close();rows.append(dict(case=error,state=report_state(a),trace=t.view()))
 with Arm(image,layout=S.LAYOUT)as m:
  a=Native(m,image);t=Trace(m,ref)
  # Original button press direct (no source), release normal 1B source.
  a.button(1,True);a.finish();a.close();a.button(1,False);a.finish();a.close()
  assert [r['length']for r in t.rows]==[1]
  rows.append(dict(case='ordinary_direct_press_then_type2_release_generic_control',state=report_state(a),trace=t.view()))
 with Arm(image,layout=S.LAYOUT)as m:
  a=Native(m,image);t=Trace(m,ref)
  for ev in (1,):a.f.lifecycle(ev)
  current(m,MOTION_TCB,6);assert publish(m,body(1))==0 and not t.rows and not nodes(m)
  for ev in (0,5):a.f.lifecycle(ev)
  a.motion(body(-1,-7,9));a.finish();a.close()
  rows.append(dict(case='ordinary_disconnect_denies_then_reconnect_ready',state=report_state(a),trace=t.view()))
 return rows

def queue_life(image,ref):
 rows=[]
 for n,start in ((2,24),(26,0),(26,24)):
  with Arm(image,layout=S.LAYOUT)as m:
   a=Native(m,image,start);t=Trace(m,ref)
   for i in range(n):a.motion(body((-1 if i%2 else 1),i+1,-i-1))
   assert depth(m)==min(n,25)
   while m.u32(a.ep):a.finish()
   a.close();assert len(t.rows)==n
   rows.append(dict(case=['normal_ring_depth',n,start],state=report_state(a),trace=t.view(),full_ring_existing_merge_behavior_not_modified=True))
 # Actual native shared source heap exhaustion, not a fabricated failure.
 with Arm(image,layout=S.LAYOUT)as m:
  a=Native(m,image);t=Trace(m,ref);current(m,MOTION_TCB,6);b=body(1)
  n=0
  while n<260 and publish(m,b)==1:n+=1
  assert n==254 and len(nodes(m))==254 and len(t.rows)==254
  old=get(m);assert payload(m,old)==b;free(m,old);assert publish(m,b)==1 and len(nodes(m))==254 and nodes(m)[-1]==old
  # Fixture cleanup releases exactly one ordinary owner per original message,
  # not a proposed cancellation policy. No USB transfer was accepted here.
  result=dict(case='real_native_heap_exhaustion_and_reuse',native_allocated=n,failed_allocation_had_no_copy=True,
   reuse_after_original_release=True,source_fifo_payloads=[payload(m,p).hex()for p in nodes(m)],trace=t.view())
  while nodes(m):free(m,get(m))
  assert not nodes(m) and not a.live and not depth(m)
  rows.append(result)
 return rows

def wireless_control(image,ref):
 rows=[]
 for ok,(x,y,wh) in itertools.product((0,1),((5,-3,0),(0,0,1),(-32768,32767,-1),(32767,-32768,127),(0,0,0))):
  with Arm(image,layout=S.LAYOUT)as m:
   a=Native(m,image);prepare_mode4(m,image);m.stub(0xe06ffc8,value=1);q.configure(m,1,0,8)
   m.stub(0xe088848,value=0);m.stub(0xe06d678,value=0);seen=[]
   def radio(c):
    kind=c.reg('r0');assert kind in (8,9);seen.append((kind,hx(c.uc.mem_read(c.reg('r1'),8))));return ok
   m.stub(0xe088808,effect=radio);t=Trace(m,ref);sample(a,x,y,wh)
   assert not t.rows and not nodes(m) and not depth(m) and not a.live
   rows.append(dict(case=[ok,x,y,wh],ordinary_native_RF_worker_dispatch_boundary=seen,state=report_state(a),trace=t.view(),RF_physical_result_fixture=True))
 return rows

def compare_rows(a,b):
 savings=collections.Counter();counts=collections.Counter()
 for old,new in zip(a,b,strict=True):
  x=dict(old);y=dict(new);tr=x.pop('trace');tn=y.pop('trace');assert x==y,(x,y)
  assert len(tr['copy_calls'])==len(tn['copy_calls'])
  expected=0
  for o,r in zip(tr['copy_calls'],tn['copy_calls']):
   p=dict(o);q0=dict(r);d=p.pop('virtual_call_boundary_count')-q0.pop('virtual_call_boundary_count')
   assert p==q0,(p,q0);assert d==(15 if p['length']==8 else -3)
   savings[(p['length'],d)]+=1;expected+=d
  delta=tr['total_virtual_hooks']-tn['total_virtual_hooks'];assert expected==delta,(expected,delta,x['case'])
  counts[delta]+=1
 return dict(cases=len(a),actual_copy_dispatch_counts={f'length={n},saved={d}':v for (n,d),v in savings.items()},
  full_scenario_instruction_boundary_delta_histogram={str(d):v for d,v in counts.items()},all_observed_ordinary_state_and_copy_registers_equal=True)

def main():
 for p,h in PINS.items():assert sha(R/p)==h,p
 im,stock=pinned()
 # Prior W118 intentionally excluded W5 because it changes CS-to-START margin;
 # no SPI portion, timing, transport ownership or existing forward16 changed.
 assert im.get(0xe06dc90,12)==stock.get(0xe06dc90,12)
 assert im.get(CALL,4)==stock.get(CALL,4) and im.get(COPY,0x1a)==stock.get(COPY,0x1a)
 out=dict(offline=True,no_firmware_build_patch_image_or_device_access=True,scope='single ordinary source private copy call; original helper untouched elsewhere',
  virtual_reference_code_bytes=len(virtual_reference()),helper=helper_matrix(im),
  W5_not_reintroduced_due_CS_START_margin=True,non8_dispatch_overhead_disclosed=True)
 for name,fn in [('actual_mode4_wired',mode4_normal),('failure_retry_and_control',failure_retry_modes),('queue_wrap_full_and_heap',queue_life),('wireless_no_change',wireless_control)]:
  a=fn(im,False);b=fn(im,True);out[name]=compare_rows(a,b)
 out['conclusion']='Fixed-8 byte-forward local helper reference preserves exact data access order and actual W134 ordinary software source/sink behavior; 15 fewer virtual instruction boundaries per 8-byte copy. Other lengths cost +3 in this guarded reference. No real code placement/space/physical latency proof, no firmware output or deployment; known queue and completion defects not fixed.'
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
