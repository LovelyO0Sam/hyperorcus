"""Existing HID/UDC identity metadata audit. No firmware created."""
from verify116 import *
from phase_hid_record_init_candidate import D
REQUEST=0xe0824ec
RELEASE_REQ=0xe0823f6
ALTDESC=0x23020400
REPORT=bytes([0x42])+bytes(7)
def static_identity(im):
 with Arm(im,layout=S.LAYOUT)as m:
  dev=life.CLASS;cfg=m.u32(dev+4);cd=m.u32(cfg+4);api=m.u32(cd+8)
  assert (cfg,cd,api)==(0xe08993c,0x23006ff4,0x23007030)
  assert m.u32(cd+0x10)==dev and m.u32(api+0x10)==REQUEST|1
  assert m.u32(api+0x1c)==0xe0824a7
  assert m.u32(life.CALLBACK_TABLE+0x18)==life.COMPLETE|1
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 actual=[(i.mnemonic,i.op_str)for i in d.disasm(im.get(0xe08255e,12),0xe08255e)]
 assert actual==[('ldr.w','r3, [sl, #0x18]'),('cbz','r3, #0xe082578'),('mov','r0, r6'),('ldr','r1, [r4, #0x14]'),('blx','r3')]
 assert im.u32(0xe06eae0)==STABLE
 return dict(class_data=hex(cd),documented_api=hex(api),request_callback=hex(REQUEST),sof_callback=hex(0xe0824a6),app_input_report_done=hex(life.COMPLETE),report_buffer=hex(STABLE),defined_completion_args=['device','report base pointer'],native_IN_error_not_forwarded=True,owner_is_class_context=True)
def enqueue_same(m):
 m.uc.mem_write(D,bytes(8));m.uc.mem_write(0x2300e1f7,b'\x42')
 m.uc.mem_write(SPECS['mouse']['rate'],b'\x08')
 m.run(SPECS['mouse']['entry'],3,D,8)
 assert m.byte(w3.Q+1)==0
def same_history(im,origin,speed,err,copy_desc=False,native_cb=False):
 with Arm(im,layout=S.LAYOUT)as m:
  f=life.Fixture(m);f.reset(0,0,2,0,speed,'ok',True)
  m.uc.mem_write(SCRATCH,REPORT) # valid pre-existing scratch content identical for both histories
  if origin=='queued':
   enqueue_same(m);m.run(FIRST);assert len(f.pending)==1
  elif origin=='direct':
   m.setreg('r6',1);m.setreg('r3',0x42);m.uc.mem_write(S.LAYOUT.stack+3,b'\x42')
   m.ends.add(0x23002906);m.run(0x230028e0);m.ends.remove(0x23002906)
   assert m.reg('pc')==0x23002906 and len(f.pending)==1
   enqueue_same(m)
  else:raise ValueError(origin)
  p,data=f.pending.pop();assert data==REPORT and m.u32(BUSY)==1 and m.byte(w3.Q+1)==0
  raw=bytes(m.uc.mem_read(p,32))
  # This matches documented UDC owner: endpoint and owning USB class,
  # not origin, queue head or generation.
  assert m.u32(p+0xc)==m.u32(p+0x14)==STABLE
  assert m.u32(p+0x1a)==life.CONFIG
  snap=dict(queue=bytes(m.uc.mem_read(w3.Q,640)).hex(),busy=m.u32(BUSY),mode=m.byte(life.MODE),stable=bytes(m.uc.mem_read(STABLE,8)).hex(),
            scratch=bytes(m.uc.mem_read(SCRATCH,8)).hex(),descriptor=raw.hex())
  if copy_desc:
   m.uc.mem_write(ALTDESC,raw);p=ALTDESC
  calls=[];frees=[]
  def trace(u,pc,n,d):
   if pc==life.COMPLETE:calls.append((m.reg('r0'),m.reg('r1')))
  if native_cb:m.add_hook(UC_HOOK_CODE,trace)
  else:m.stub(life.COMPLETE,effect=lambda c:calls.append((c.reg('r0'),c.reg('r1'))) or 0)
  m.stub(RELEASE_REQ,effect=lambda c:frees.append((c.reg('r0'),c.reg('r1'))) or 0)
  assert m.run(REQUEST,life.CONFIG,p,err)==0
  assert calls==[(life.CLASS,STABLE)]and len(frees)==1 and frees[0][1]==p,(calls,frees,p,origin,speed,err)
  if native_cb:
   assert m.byte(w3.Q+1)==1 and m.u32(BUSY)==0 and not f.pending
  return dict(pre=snap,callback=[hex(x)for x in calls[0]],queue_popped=bool(m.byte(w3.Q+1)),busy=m.u32(BUSY),free_descriptor=hex(p))
def main():
 assert __debug__
 old=baseline();b,new=build();s=static_identity(old);assert s==static_identity(new)
 rows=[]
 for imname,im in [('W113',old),('W116 offline',new)]:
  for speed,err,alternate in itertools.product((0,1),(0,0xffffff98,0xffffff94),(False,True)):
   a=same_history(im,'queued',speed,err,alternate)
   c=same_history(im,'direct',speed,err,alternate)
   # Complete descriptor bytes, queue state and known busy/stable/scratch
   # are identical even though report origin differs. Actual class request
   # passes only (device,report address) and calls same callback on errors.
   assert a==c,(imname,speed,err,alternate)
   rows.append(dict(image=imname,speed=speed,err=hex(err),alternate_descriptor=alternate,observable_provenance_equal=True,callback=a['callback'],owner_class=hex(life.CONFIG)))
  # Native class request WITH actual application callback shows that even
  # nonzero IN completion status pops current queue head, not merely the
  # synthetic direct invocation in the earlier residual_audit.
  for origin,speed,err in itertools.product(('queued','direct'),(0,1),(0,0xffffff98,0xffffff94)):
   x=same_history(im,origin,speed,err,False,True)
   assert x['queue_popped'] and x['busy']==0
 result=dict(static=s,identity_cases=len(rows),rows=rows,native_completion_pop_cases=24,input_callback_identity='one same report base pointer for every origin and descriptor reuse',known_metadata='UDC owner points to USB class; endpoint, transfer state and err are controller metadata; no stock app queue head/epoch identity',no_new_state=True,hardware_tested=False,firmware_generated=False)
 (LAB/'identity-audit.json').write_text(json.dumps(result,indent=2)+'\n','utf-8');print(json.dumps({k:v for k,v in result.items()if k!='rows'},indent=2))
if __name__=='__main__':main()
