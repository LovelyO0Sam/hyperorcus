"""W154 native ordinary USB report completion ownership (offline only).
No device, physical controller, MMIO, original-file modification, firmware image.
Native normal software enqueue, descriptor dequeue, type-6 event, class and
application completion instructions execute in existing local virtual harness.
Descriptor allocation/free + physical transfer/cancel timing are fixtures.
"""
from pathlib import Path
import sys,struct,json,hashlib
HERE=Path(__file__).resolve().parent;R=HERE.parent
sys.path.insert(0,str(R/'W153-LAB'))
from audit153 import (Arm,S,pinned,sha,setup,driver_software_setup,current,CTRL,DEVICE,SOF_POST,DRIVER_THREAD,
 DT,USB,MODE,Q,BUSY,STABLE,CONNECTED,COMPLETE,DATA,depth,nodes,body,publish,worker,observe_calls,EQ,w,WHEEL_MAP,DESCRIPTOR,ALLOC)
from phase_usb_submit_lifecycle import FREE,CLASS,CLASS_DATA,CALLBACK_TABLE
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
BUTTON_TCB=0x2300a400; MOTION_TCB=0x2300b808; SCRATCH=0x2300e208
IN_DISPATCH=0xe082000; CLASS_COMPLETE=0xe0824ec; APP_COMPLETE=0x23002c5c
PINS={'W153-LAB/audit153.py':'05661f2fa5beeea67b8cd41db1881a4cbe6036da9dd7db0f69643c98820ceba2',
 'W153-LAB/evidence.json':'6738d073aad8f81d7ee10cf18080d2f7dd471a88ab4f07e97a4379e5d4c6ec51',
 'W152-LAB/audit152.py':'4bfdbbce8e54f16e1b42847361277a177984a0256c98cc4309d8cec7c9d9d13e',
 'W151-LAB/audit151.py':'780611c2f41019e788235e61c65dcfca2b555df473460d2082af0c4cf9aa12b4'}

def hx(b):return bytes(b).hex()
def report(v):return body(0,x=0,y=0,button=v)
class Native:
 def __init__(self,m,image,start=0,speed=1):
  self.m=m;self.f=setup(m,True,result='ok',start=start);self.live=set();self.alloc_log=[];self.free_log=[];self.results=[];self.error=None
  w.configure(m,0,0,1);m.put32(0x2300d3a8,0);m.put32(0x2300d2cc,0)
  for p in (0xe068c0c,0xe06a0a4,0xe06a0dc,0xe075858,0xe075398,0xe0692dc,0xe06c2c8,0xe06d678,0xe06ffc8,0xe088848,0xe06bfb4):m.stub(p,value=0)
  for p,v in ((0x2300e70d,1),(MODE,2),(0x2300e711,0),(0x2300e2ac,0),(0x2300e1bb,1)):m.uc.mem_write(p,bytes([v]))
  m.run(0xe0855fc,0x2300ba74,0x2300ba9c,10,8)
  self.ep,_=driver_software_setup(m,self.f,image,speed)
  # Existing ordinary pool stores ten bytes of class/endpoint/status userdata.
  pool=m.u32(m.u32(CLASS+4)+0xc)
  assert m.byte(pool+0x14)==10
  # Synthetic allocation pool at the prior virtual fixture buffer locations.
  # Native software accepts/dequeues distinct descriptors; no address reused
  # before exactly one external free. These are not suggested device addresses.
  m.stub(ALLOC,effect=self.alloc);m.stub(FREE,effect=self.free)
 def alloc(self,c):
  if self.error=='allocfail':self.alloc_log.append(0);return 0
  a=next(a for a in (DESCRIPTOR,DESCRIPTOR+0x40,DESCRIPTOR+0x80)if a not in self.live)
  self.live.add(a);self.alloc_log.append(a);c.uc.mem_write(a,bytes(36));c.uc.mem_write(a+8,b'\1\1');c.uc.mem_write(a+0xb,b'\x0a');return a
 def free(self,c):
  a=c.reg('r0');assert a in self.live,hex(a);self.live.remove(a);self.free_log.append(a);return 0
 def drain_source(self):
  current(self.m,USB,9)
  while nodes(self.m):worker(self.m)
 def button(self,idx,down):
  m=self.m;current(m,BUTTON_TCB,2)
  m.uc.mem_write(0x23022500,bytes([idx,0,0,0,0]));m.run(WHEEL_MAP,1,int(down),idx,0x23022500)
  self.drain_source()
 def motion(self,b):
  current(self.m,MOTION_TCB,6);assert publish(self.m,b)==1;self.drain_source()
 def accepted(self):
  a=self.m.u32(self.ep);assert a in self.live;return a,hx(self.m.uc.mem_read(STABLE,8))
 def take(self):
  a,b=self.accepted();assert self.m.run(0xe08289e,self.ep)==a;return a,b
 def post_completion(self,a,status):
  m=self.m;assert a in self.live and m.u32(DEVICE+0x20)==m.u32(DEVICE+0x24)==0
  # External ordinary completion result, no physical callback executed.
  m.put32(a+0x1e,status&0xffffffff)
  m.uc.mem_write(DATA,bytes([6,0,0,0])+struct.pack('<II',a,CTRL));assert m.run(SOF_POST,CTRL,DATA)==0
  assert m.u32(DEVICE+0x20)==m.u32(DEVICE+0x24)==a
  current(m,DT,-8)
  seen=observe_calls(m,(IN_DISPATCH,CLASS_COMPLETE,COMPLETE,APP_COMPLETE,0x23002e08))
  sig=self.snapshot(a)
  m.ends.add(0xe07731a);m.run(DRIVER_THREAD);m.ends.remove(0xe07731a)
  assert m.reg('basepri')==0 and m.u32(DEVICE+0x20)==m.u32(DEVICE+0x24)==0 and a not in self.live
  chain=[x for x in seen if x[0]!=0x23002e08]
  assert [x[0]for x in chain]==[IN_DISPATCH,CLASS_COMPLETE,COMPLETE,APP_COMPLETE]
  assert chain[0][2:]==(a,status&0xffffffff) and chain[1][2:]==(a,status&0xffffffff)
  assert chain[2][1:3]==(CLASS,STABLE) and chain[3][1:3]==(CLASS,STABLE)
  # Only first two args are documented callback inputs; ignore unpreserved r2.
  return dict(driver_status=status,descriptor=hex(a),callback_args=[hex(CLASS),hex(STABLE)],
   native_pop_count=sum(x[0]==0x23002e08 for x in seen),native_chain=[hex(x[0])for x in chain],
   ring_depth_after=depth(m),busy_after=m.u32(BUSY),snapshot=sig)
 def finish(self,status=0):
  a,b=self.take();r=self.post_completion(a,status);r['payload_at_completion_boundary']=b;self.results.append(r);return r
 def snapshot(self,a):
  m=self.m;return dict(ring=hx(m.uc.mem_read(Q,640)),scratch=hx(m.uc.mem_read(SCRATCH,8)),stable=hx(m.uc.mem_read(STABLE,8)),
   desc=hx(m.uc.mem_read(a,34)),busy=m.u32(BUSY),mode=m.byte(MODE),connected=m.byte(CONNECTED),source=hx(m.uc.mem_read(EQ,16)),
   button_words=[m.u32(0x2300d3a8),m.u32(0x2300d2cc)],
   slot_indices=list(m.uc.mem_read(Q+2,2)),descriptor=hex(a),depth=depth(m),
   endpoint_queue=[m.u32(self.ep),m.u32(self.ep+4)],completion_list=[m.u32(DEVICE+0x20),m.u32(DEVICE+0x24)])
 def close(self):assert not self.live and not self.m.u32(self.ep) and not self.m.u32(BUSY) and depth(self.m)==0

def payload_head(m):
 i=m.byte(Q+3);return hx(m.uc.mem_read(Q+0xe+25*i+2,8))
def short(r):return {k:v for k,v in r.items()if k!='snapshot'}
def ordinary_orders(image):
 rows=[]
 for speed in (0,1):
  for start in (0,24):
   for n in (0,1,2):
    with Arm(image,layout=S.LAYOUT)as m:
     a=Native(m,image,start,speed);a.button(1,True);assert depth(m)==0 and a.accepted()[1]==report(1).hex()
     direct_before=a.accepted()
     moves=[body(1,button=1),body(-2,-7,9,button=1)][:n]
     for b in moves:a.motion(b);assert a.accepted()==direct_before
     assert depth(m)==n
     r=a.finish();assert r['native_pop_count']==int(n!=0)
     assert depth(m)==max(n-1,0)
     while m.u32(a.ep):a.finish()
     assert [x['payload_at_completion_boundary']for x in a.results]==[report(1).hex()]+[b.hex()for b in moves[1:]]
     a.close();a.button(1,False);assert depth(m)==1 and a.accepted()[1]==report(0).hex();release=a.finish();assert release['native_pop_count']==1;a.close()
     rows.append(dict(speed_fixture=speed,initial_ring_index=start,following_motion_count=n,direct_completion=short(r),
       sent_following_motion=[x['payload_at_completion_boundary']for x in a.results[1:-1]],expected_following_motion=[b.hex()for b in moves],
       first_following_motion_lost=bool(n),direct_inflight_unchanged_before_completion=True,subsequent_release_ordinary_ring=short(release)))
  for start in (0,24):
   with Arm(image,layout=S.LAYOUT)as m:
    a=Native(m,image,start,speed);b=body(1);a.motion(b);a.motion(b);assert depth(m)==2
    x=a.finish();y=a.finish();a.close();assert [x['payload_at_completion_boundary'],y['payload_at_completion_boundary']]==[b.hex(),b.hex()]
    assert x['descriptor']!=y['descriptor'] and x['native_pop_count']==y['native_pop_count']==1
    rows.append(dict(speed_fixture=speed,initial_ring_index=start,normal_equal_payload_two_distinct_allocations_and_pops=True,completions=[short(x),short(y)]))
 return rows

def provenance_collision(image):
 rows=[]
 for origin in ('direct','queued'):
  with Arm(image,layout=S.LAYOUT)as m:
   a=Native(m,image)
   # Common valid mapped button history; original type2 while queue nonempty
   # updates button state without a separate ring item. No artificial tag.
   a.button(1,True);a.finish();a.button(2,True);a.finish();a.button(2,False);a.button(1,False);a.finish();a.close()
   assert hx(m.uc.mem_read(SCRATCH,8))==report(1).hex()
   a.button(1,True)
   if origin=='queued':a.finish()
   a.button(2,True)
   if origin=='queued':a.finish()
   a.button(2,False)
   d,b=a.accepted();assert b==payload_head(m)==report(1).hex() and depth(m)==1
   before=a.snapshot(d);assert before['scratch']==before['stable']==report(1).hex()
   r=a.finish();assert r['native_pop_count']==1 and depth(m)==0;a.close()
   rows.append(dict(actual_call_history_origin=origin,correct_pop_count=int(origin=='queued'),actual_pop_count=1,
     descriptor_address_reused_by_external_pool=a.alloc_log.count(d)>1,metadata=before,completion_snapshot=r['snapshot'],callback_args=r['callback_args']))
 assert rows[0]['metadata']==rows[1]['metadata'] and rows[0]['completion_snapshot']==rows[1]['completion_snapshot'] and rows[0]['callback_args']==rows[1]['callback_args']
 # Keep compact independently reproducible evidence, not whole ring dump.
 shared=rows[0]['metadata'];checksum=hashlib.sha256(bytes.fromhex(shared['ring'])).hexdigest()
 for r in rows:r.pop('metadata');r.pop('completion_snapshot')
 shared.pop('ring');shared['ring_640B_sha256']=checksum
 return dict(distinct_normal_input_histories=rows,all_compared_known_ownership_fields_bit_identical=True,
   shared_visible_state=shared,head_payload_equals_submitted_payload_in_both=True,
   different_correct_actions_despite_identical_observables=True,physical_schedule_not_measured=True)

def failures_and_lifecycle(image):
 rows=[]
 for error in ('allocfail','native_endpoint_not_ready'):
  with Arm(image,layout=S.LAYOUT)as m:
   a=Native(m,image);a.error='allocfail'if error=='allocfail'else None
   old=m.byte(a.ep+0x14)
   if error!='allocfail':m.uc.mem_write(a.ep+0x14,bytes([old&~1])) # known ordinary software gate fixture only
   a.motion(body(1));assert depth(m)==1 and not m.u32(BUSY) and not a.live
   a.error=None;m.uc.mem_write(a.ep+0x14,bytes([old]));a.motion(body(-2,-7,9))
   assert depth(m)==2 and a.accepted()[1]==body(1).hex()
   x=a.finish();y=a.finish();a.close();assert [x['payload_at_completion_boundary'],y['payload_at_completion_boundary']]==[body(1).hex(),body(-2,-7,9).hex()]
   rows.append(dict(initial_submit_failure=error,no_desc_or_busy_after_failure=True,existing_new_input_retry_then_fifo_success=[short(x),short(y)]))
 for status in (0,-5,-1):
  with Arm(image,layout=S.LAYOUT)as m:
   a=Native(m,image);a.motion(body(1));assert depth(m)==1
   r=a.finish(status);a.close();assert r['native_pop_count']==1
   rows.append(dict(ordinary_input_completion_result_fixture=status,application_receives_same_callback_and_pops=True,completion=short(r),physical_error_delivery_not_claimed=True))
 # Conditional delayed completion ordering across ordinary disconnect/attach/config
 # callbacks. The existing fixture's physical driver disable/enable/cancel is a
 # boundary. Do not infer the real controller permits this delayed delivery.
 with Arm(image,layout=S.LAYOUT)as m:
  a=Native(m,image);a.motion(body(1));old,b=a.take();states=[]
  for ev in (1,0,5):
   a.f.lifecycle(ev);states.append([m.byte(MODE),m.byte(CONNECTED),m.u32(BUSY),depth(m)])
  assert states==[[0,0,1,1],[1,1,1,1],[2,1,0,1]]
  a.motion(body(-2,-7,9));new,x=a.accepted();assert new!=old and x==b and depth(m)==2
  r=a.post_completion(old,-5);assert r['native_pop_count']==1
  # New queued descriptor still references stable storage; old completion
  # submits next item and mutates that storage without waiting for new one.
  third=m.u32(a.ep+4);assert m.u32(a.ep)==new and third not in (new,old) and m.u32(new)==third
  assert a.live=={new,third} and m.u32(new+0xc)==m.u32(third+0xc)==STABLE
  assert hx(m.uc.mem_read(STABLE,8))==body(-2,-7,9).hex()!=x
  rows.append(dict(conditional_old_completion_after_reconnect=True,lifecycle_states_mode_connected_busy_depth=states,
   stale_error_completion=short(r),two_different_new_live_descriptors_share_stable_storage=True,accepted_new_payload_before_old_completion=x,
   shared_payload_after_old_completion=hx(m.uc.mem_read(STABLE,8)),physical_cancellation_order_unknown=True))
 return rows

def static_pair(image,stock):
 md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 ranges=((IN_DISPATCH,0x12),(CLASS_COMPLETE,0xa0),(0xe082684,0x94),(0xe081384,0x26),(0xe08140c,0xc),(0xe0823c6,0x36),
  (0xe077294,0x48),(DRIVER_THREAD,0xb0),(0xe06ea84,0x54),(0xe06e0d8,0x2c),(0xe075e98,0xf4),(0xe075f94,0x34))
 assert all(image.get(a,n)==stock.get(a,n)for a,n in ranges)
 with Arm(image,layout=S.LAYOUT)as m, Arm(stock,layout=S.LAYOUT)as s:
  for a,n in ((COMPLETE,4),(APP_COMPLETE,0x58),(WHEEL_MAP,0x1d4)):
   assert m.uc.mem_read(a,n)==s.uc.mem_read(a,n)
  assert m.u32(CALLBACK_TABLE+0x18)==COMPLETE|1
 return dict(ordinary_completion_and_direct_mapping_code_identical_stock_W134=True,known_W134_ring_record_zero_init_optimized=True,descriptor_user_data_bytes=10,
  descriptor_userdata_known_fields=['endpoint byte','flags byte','class pointer (4 bytes)','completion result (4 bytes)'],
  unknown_flag_bits_are_not_verified_storage=True,struct_has_no_separate_verified_report_origin_or_epoch_field=True)

def main():
 for p,h in PINS.items():assert sha(R/p)==h,p
 image,stock=pinned();out=dict(native_offline_only=True,physical_device_access=False,no_original_files_changed=True,no_executable_firmware=True,static=static_pair(image,stock))
 for name,im in (('stock',stock),('W134',image)):
  out[name]=dict(normal_orders=ordinary_orders(im),equal_payload_ownership_collision=provenance_collision(im),failure_and_lifecycle=failures_and_lifecycle(im))
 assert out['stock']==out['W134']
 out['conclusion']='Existing ordinary IN completion chain does not encode per-report ownership; identical known metadata can require different actions. Error result is not supplied to the ordinary application completion. Do not infer a safe production patch, add state/permissions, or change the fast path.'
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()


