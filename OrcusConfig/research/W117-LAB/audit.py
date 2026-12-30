"""W117 native USB cancellation, deferred event, and application busy-state audit.
No firmware output. Hardware disable and kernel queue/scheduler boundaries are
fixtures; native controller event carrier and request drain are executed.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'W116-LAB'))
from verify116 import *
from identity_audit import RELEASE_REQ
LAB=Path(__file__).resolve().parent
DRV=0xe088ec0
UDCDATA=0x23007064
CTX=life.DEVICE
EP=0x23020300
MSG=0x23020900
CARRIER=0xe077294
WORKER=0xe0772dc
WORK_DISPATCH=0xe077588
BUS_EVENT=0xe08248a
END_DRAIN=0xe07731a
DWC_DEQUEUE=0xe083b8a

def static(im):
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 def ops(a,b):
  return [(i.mnemonic,i.op_str)for i in d.disasm(im.get(a,b-a),a)]
 with Arm(im,layout=S.LAYOUT)as m:
  assert m.u32(CTX+0x18)==DRV and m.u32(DRV+8)==0xe0899c0
  assert m.u32(DRV+0x10)==UDCDATA and m.u32(0xe0899c0+8)==DWC_DEQUEUE|1
  assert bytes(m.uc.mem_read(m.u32(DRV),12))==b'usbhs@86000\x00'
  assert m.u32(0xe077530)==CARRIER|1
  assert m.u32(0xe0774e4)==WORKER|1
  assert m.u32(0xe06dedc)==0x23002cbd
  assert m.u32(0xe07337c)==life.LIFE|1
  assert m.u32(0xe077684)==0x23006a10 and m.u32(0x23006a14)==WORK_DISPATCH|1
  assert m.u32(0xe07eab8)==0xe089e6c
  assert bytes(m.uc.mem_read(m.u32(0xe089e6c),9))==b'sysworkq\x00'
 assert ('mvn','r3, #7') in ops(0xe077470,0xe07749a)
 assert ('mov.w','r3, #-1') in ops(0xe07ea98,0xe07eaae)
 assert ('movs','r2, #9') in ops(0xe06de94,0xe06dec2)
 assert ('bl','#0xe083b8a') not in ops(0xe082bfc,0xe082c32) # indirect driver API slot
 assert ('bl','#0xe082914') in ops(DWC_DEQUEUE,0xe083bb8)
 assert ('mvn','r2, #0x70') in ops(DWC_DEQUEUE,0xe083bb8)
 assert ('bl','#0xe082868') in ops(DWC_DEQUEUE,0xe083bb8)
 assert ('bl','#0xe07e1c0') in ops(0xe08231e,0xe08234a)
 assert ('bl','#0xe081ddc') in ops(0xe0817b6,0xe0817f2)
 assert ('b.w','#0xe077618') in ops(BUS_EVENT,0xe0824a6)
 assert ('bl','#0xe07db5c') in ops(0xe077618,0xe077674)
 assert ('bl','#0xe082000') in ops(0xe07734c,0xe077386)
 refs=[]
 for base,data in [(im.base,im.data)]+[(dst,im.get(src,n))for src,dst,n in S.LAYOUT.copies]:
  p=-1
  while True:
   p=data.find(BUSY.to_bytes(4,'little'),p+1)
   if p<0:break
   refs.append(base+p)
 assert refs==[0xe06e108,0xe06ead8,0xe0734cc,0xe08b5cc,0x23002cb4],refs
 return dict(usb_controller='stock USBHS DWC2 native API',driver=hex(DRV),api='0xe0899c0',dequeue=hex(DWC_DEQUEUE),event_carrier=hex(CARRIER),request_worker=hex(WORKER),deferred_publication=hex(BUS_EVENT),deferred_dispatch=hex(WORK_DISPATCH),native_worker_priority=-8,system_workqueue_priority=-1,first_queue_worker_priority=9,busy_literal_references=list(map(hex,refs)),native_carrier_differs_from_vanilla_sdk=True)

def cancel_and_drain(im,speed,n,origin,event_type,mode,enqueue_outcome):
 with Arm(im,layout=S.LAYOUT)as m:
  f=life.Fixture(m);f.reset(0,n,2,0,speed,'ok',True)
  if origin=='queued':
   assert n>=1
   m.run(FIRST)
  else:
   m.uc.mem_write(P1,A);assert m.run(ENTRY,P1,8)==0
  assert len(f.pending)==1
  p,data=f.pending.pop()
  m.put32(UDCDATA+0xa0,1);m.put32(UDCDATA+0x98,CARRIER|1);m.put32(UDCDATA+0x9c,CTX)
  m.put32(CTX+0x20,0);m.put32(CTX+0x24,0)
  m.uc.mem_write(EP+0x14,b'\x10')
  events=[]
  m.stub(0xe083900,effect=lambda c:events.append(('driver-disable',c.reg('r0'),c.reg('r1')))or 0)
  m.stub(0xe0828a6,effect=lambda c:events.append(('controller-detach',c.reg('r0')))or p)
  m.stub(0xe07d3e0,effect=lambda c:events.append(('event-put',bytes(c.uc.mem_read(c.reg('r1'),12))))or 0)
  assert m.run(DWC_DEQUEUE,DRV,EP)==0
  assert m.u32(CTX+0x20)==m.u32(CTX+0x24)==p
  assert m.u32(p+0x1e)==0xffffff8f and m.byte(EP+0x14)==0 and m.u32(BUSY)==1
  # The actual native driver posts an abort; app callback has not run.
  assert [e[0]for e in events]==['driver-disable','controller-detach','event-put']
  evt=bytearray(events[-1][1]);evt[0]=event_type
  f.result=enqueue_outcome
  m.uc.mem_write(life.MODE,bytes([mode]))
  m.stub(0xe07d494,effect=lambda c:c.uc.mem_write(c.reg('r1'),bytes(evt))or 0)
  m.stub(RELEASE_REQ,effect=lambda c:events.append(('released',c.reg('r1')))or 0)
  m.ends.add(END_DRAIN);m.run(WORKER);m.ends.remove(END_DRAIN)
  assert m.u32(CTX+0x20)==m.u32(CTX+0x24)==0
  assert events[-1]==('released',p)
  assert m.u32(BUSY)==0 and not f.pending
  # Whether queued or directly pushed, current app stock callback pops
  # current queue head if one exists, even for an aborted transfer.
  assert m.byte(w3.Q+1)==int(n<=1)
  return dict(speed=speed,origin=origin,queued=n,first_event=event_type,mode=mode,enqueue_outcome=enqueue_outcome,cancel_was_posted_not_completed=True,old_request_drained_before_event_dispatch=True,queue_empty=bool(m.byte(w3.Q+1)))

def busy_semantics(im,v):
 out={}
 for path in ('first','submit','complete'):
  with Arm(im,layout=S.LAYOUT)as m:
   f=life.Fixture(m);f.reset(v,1,2,0,1,'ok',True)
   if path=='first':m.run(FIRST)
   elif path=='submit':
    m.uc.mem_write(P1,A);ret=m.run(ENTRY,P1,8)
    assert ret==(0xff if v==1 else 0)
   else:m.run(life.COMPLETE,life.CLASS,STABLE)
   out[path]=dict(busy=m.u32(BUSY),submissions=len(f.pending),queue_empty=bool(m.byte(w3.Q+1)))
 assert out['first']['submissions']==int(v==0)
 assert out['submit']['submissions']==int(v!=1)
 assert out['complete']['queue_empty']==(v==1)
 return dict(initial=v,paths=out)

def deferred(im):
 with Arm(im,layout=S.LAYOUT)as m:
  f=life.Fixture(m);f.reset(1,0,1,0,1,'ok',True)
  m.put32(CTX+0x1c,life.LIFE|1)
  m.uc.mem_write(CTX+0x70,b'\x01')
  m.put32(0x2300d550,0);m.put32(0x2300d554,0)
  work=[]
  def alloc(c):
   c.put32(c.reg('r1'),MSG);return 0
  m.stub(0xe07d34c,effect=alloc)
  m.stub(0xe07db5c,effect=lambda c:work.append('scheduled')or 0)
  m.stub(0xe085572,effect=lambda c:work.append('freed')or 0)
  m.run(BUS_EVENT,CTX,5,1)
  assert m.u32(BUSY)==1 and m.byte(life.MODE)==1 and work==['scheduled']
  assert m.u32(0x2300d550)==MSG and m.u32(MSG+4)==CTX and m.byte(MSG+8)==5
  m.run(WORK_DISPATCH,0x23006a10)
  assert m.u32(BUSY)==0 and m.byte(life.MODE)==2 and work==['scheduled','freed']
  return dict(configuration_publication_is_deferred=True,app_busy_unchanged_until_worker=True,config_callback_clears_busy=True,native_worklist_drained=True)

def main():
 assert __debug__
 im=baseline();facts=static(im);rows=[]
 for speed,n,event_type,mode,out in itertools.product((0,1),(1,2),(4,6),(0,2),('allocfail','enqueuefail')):
  rows.append(cancel_and_drain(im,speed,n,'queued',event_type,mode,out))
 for speed,n,event_type in itertools.product((0,1),(0,1),(4,6)):
  rows.append(cancel_and_drain(im,speed,n,'direct',event_type,0,'allocfail'))
 busies=[busy_semantics(im,v)for v in (0,1,2,3,0xffffffff)]
 result=dict(base_sha256='78f588d4780a3f8f0378079b4fffb200c4db71834b3ef9c4b36761fb12b97137',facts=facts,cancellation_drain_cases=len(rows),rows=rows,busy_cases=busies,deferred=deferred(im),hardware_tested=False,firmware_generated=False,notes=['Driver hardware disable and endpoint detached-list source modeled; actual DWC2 dequeue, event carrier, linked-list drain, HID callback, app completion executed.','Ordinary event 4 or endpoint event 6 passed to native worker with pending request list; list drained before requested dispatch. Scheduling reachability not inferred from emulation.','No app token and non-Boolean busy values fail existing native checks.'])
 (LAB/'audit.json').write_text(json.dumps(result,indent=2)+'\n','utf-8')
 print(json.dumps({k:v for k,v in result.items()if k!='rows'},indent=2))
if __name__=='__main__':main()
