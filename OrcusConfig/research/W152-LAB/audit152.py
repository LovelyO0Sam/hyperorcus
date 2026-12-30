"""W152 original ordinary USB SOF/idle timing/recovery independent retries.
Native originals in virtual CPU only; raw hardware IRQ registers are NOT
accessed/emulated. Supply the already identified ordinary type-5 software
event, and real native configured class registration/driver worker instead.
No physical device access, no firmware modification or output.
"""
from pathlib import Path
import sys,struct,json
HERE=Path(__file__).resolve().parent;R=HERE.parent
sys.path.insert(0,str(R/"W151-LAB"))
from audit151 import Arm,S,pinned,setup,worker,publish,body,nodes,payload,depth,observe_calls,sha,MODE,Q,BUSY,STABLE,DATA,FIRST,SRC,EQ
from audit import install,CONF,DESC,FLAGS,WHEEL,PENDING_XY,q,w,REPORT,SPI_LAUNCH,REPORT_DIV,REPORT_COUNT,instructions
from phase_usb_submit_lifecycle import DEVICE,REGISTER,CONNECTED,COMPLETE,API,CALLBACK_TABLE
from ORCUS import mouse as M
CTRL=0xe088ec0;CTRL_DATA=0x23007064;RAW_EVENT_Q=0x230092b4;SOF_POST=0xe077294
DRIVER_THREAD=0xe0772dc;SOF_DONE=0xe0773d4
PINS={"W151-LAB/audit151.py":"780611c2f41019e788235e61c65dcfca2b555df473460d2082af0c4cf9aa12b4",
"W151-LAB/evidence.json":"ec2e7f2865790c447577815304ef503f7935800c87bfcd8668b2f90439258ec8",
"W149-LAB/audit149.py":"c62068b0bd9d09d9ad85771c1e67d279eddbe300e9b3fa7c92759d928c66e14d",
"W69-SOF-PHASE-LAB/firmware.py":"3c4407c138c4b6638323bc12435f1aaf1c2657078a64290fb15b3d6f2995262f"}
WATCH=(FIRST,SRC,0xe06ea84,API,COMPLETE,0xe0857d0,0xe0856d8,0xe085a66)
def ordinary_pending_after_failure(m,error):
 f=setup(m,True,result=error)
 b=body(1);assert publish(m,b)==1;worker(m)
 assert depth(m)==1 and nodes(m)==[] and not f.pending and m.u32(BUSY)==0
 assert m.u32(DEVICE+0x20)==0 and m.u32(DEVICE+0x24)==0
 f.result="ok"  # actual hardware status not measured, supply later ready boundary
 return f,b
def stable_snapshot(m):
 return (bytes(m.uc.mem_read(Q,640)),bytes(m.uc.mem_read(STABLE,8)),
  bytes(m.uc.mem_read(EQ,16)),m.u32(BUSY),m.byte(MODE))
def setup_classes(m,speed):
 # Exact original class objects, original descriptors, actual REGISTER.
 # Existing mouse class registered by fixture; other two real registrations.
 # Sequential USB descriptor registration mutex service is stubbed at the
 # existing ordinary boundary (no concurrent registration).
 m.stub(0xe07d55c,value=0);m.stub(0xe07d64c,value=0);m.stub(0xe081632,value=speed)
 for c,d,n,cb in ((0xe088e70,0xe089ffc,0xa3,0xe089730),(0xe088e48,0xe089fe8,0x14,0xe08970c)):
  assert m.run(REGISTER,c,d,n,cb)==0
 # Seed only the existing software configuration-list selection used by
 # the stock startup. Do not execute full peripheral initialization.
 cn=0x23006d2c+speed*0x14;m.put32(DEVICE+(0x58 if speed==0 else 0x60),cn)
 assert m.byte(m.u32(cn+4)+5)==1
 nodes=[]
 for a in range(0x230094e8+speed*0x48,0x230094e8+(speed+1)*0x48,0x18):
  c=m.u32(m.u32(a+4));assert m.run(0xe082086,DEVICE,c,speed,1)==0;nodes.append(a)
 assert m.u32(cn+0xc)==nodes[0] and m.u32(cn+0x10)==nodes[-1]
 assert [m.u32(a)for a in nodes]==nodes[1:]+[0]
 m.uc.mem_write(DEVICE+0x34,b"\2");m.uc.mem_write(DEVICE+0x3c,b"\1")
 # Native software callback binding (shown in original e077504/e082d1c).
 assert m.u32(CTRL+0x10)==CTRL_DATA and m.u32(DEVICE+0x18)==CTRL
 m.put32(CTRL_DATA+0x9c,DEVICE);m.put32(CTRL_DATA+0x98,SOF_POST|1)
 chain=[]
 for a in nodes:
  usb_class=m.u32(a+4);wrapper=m.u32(m.u32(usb_class+8)+0x1c)
  native_hid=m.u32(usb_class+0x10);cbtable=m.u32(m.u32(native_hid+0x10)+4)
  sof=m.u32(cbtable+0x20)
  chain.append((usb_class,wrapper,native_hid,cbtable,sof))
 assert [x[1]for x in chain]==[0xe0824a7]*3
 assert [x[4]for x in chain]==[0xe080597,0,0]
 return chain
def sof_event(m):
 # Known ordinary native software message after original SOF ISR acknowledges
 # bit and reads frame number. No raw USB controller/MMIO instruction executed.
 raw=bytes([5,0,0,0])+struct.pack("<II",0,CTRL)
 m.uc.mem_write(DATA,raw);assert m.u32(RAW_EVENT_Q+0x20)==0
 assert m.run(SOF_POST,CTRL,DATA)==0 and m.u32(RAW_EVENT_Q+0x20)==1
 # Real event worker drains any existing completion list first. In this
 # separate no-descriptor case, the list is actually empty.
 assert m.u32(DEVICE+0x20)==m.u32(DEVICE+0x24)==0
 m.ends.add(SOF_DONE);m.run(DRIVER_THREAD);m.ends.remove(SOF_DONE)
 assert m.reg("basepri")==0 and m.u32(RAW_EVENT_Q+0x20)==0
def raw_sof_service(image):
 rows=[]
 for speed in (0,1):
  for error in ("allocfail","enqueuefail"):
   with Arm(image,layout=S.LAYOUT)as m:
    f,b=ordinary_pending_after_failure(m,error);chain=setup_classes(m,speed)
    calls=observe_calls(m,(0xe081a80,0xe0824a6,0xe080596)+WATCH)
    before=stable_snapshot(m);driver_events=tuple(f.events)
    for i in range(8):sof_event(m);assert stable_snapshot(m)==before and not f.pending
    # Full software chain reached, not stubbed class callback or a no-op event.
    assert len([x for x in calls if x[0]==0xe081a80])==8
    assert [x[1]for x in calls if x[0]==0xe0824a6]==[x[0]for x in chain]*8
    assert [x[1]for x in calls if x[0]==0xe080596]==[0xe088e98]*8
    assert not [x for x in calls if x[0]in WATCH] and tuple(f.events)==driver_events
    rows.append(dict(speed_fixture=speed,initial_error=error,software_sof_events_dispatched=8,
     registered_classes=[list(map(hex,x))for x in chain],ring_depth=depth(m),inflight=len(f.pending),
     no_ordinary_submit_or_input_wake=True,physical_sof_or_usb_service_timing_unmeasured=True))
 return rows
def prepare_mode4(m,image):
 install(m,image,0xe0728c4);m.stubs.pop(0xe07f190,None)
 m.ends.add(0xe07f1f4);m.run(0xe07f190,0xe089fa7);m.ends.remove(0xe07f1f4)
 w.configure(m,0,0,8);m.ends.add(0xe07f216);m.run(0xe07f212);m.ends.remove(0xe07f216)
 for a in (0xe068c0c,0xe06a0a4,0xe06a0dc,0xe06ffc8):m.stub(a,value=0)
 for lit,val in ((0xe068c14,0),(0xe072d44,0),(0xe072c3c,1)):m.uc.mem_write(image.u32(lit),bytes([val]))
 for p,v in ((0x2300e70d,1),(MODE,2),(WHEEL,0),(0x2300e2ac,0),(0x2300e1bb,1),(REPORT_DIV,1),(REPORT_COUNT,0)):
  m.uc.mem_write(p,bytes([v]))
 m.put32(FLAGS,0);m.put32(PENDING_XY,0);m.put32(0x2300d2d0,0);m.put32(0x2300bb8c,0)
 assert m.u32(CONF+4)==DESC
def idle_native_acquisition(image):
 rows=[]
 for error in ("allocfail","enqueuefail"):
  for status in (0,0x80,0xa0):
   with Arm(image,layout=S.LAYOUT)as m:
    f,b=ordinary_pending_after_failure(m,error);prepare_mode4(m,image)
    launch=[];m.stub(SPI_LAUNCH,effect=lambda a:launch.append(1)or 0)
    calls=observe_calls(m,WATCH);before=stable_snapshot(m);driver_events=tuple(f.events)
    # Known 8K rate divider1. No actual timer MMIO: execute original report
    # selector from its verified ordinary callsite and supply a valid zero
    # displacement motion callback via original worker's existing replay fixture.
    assert m.byte(M.TICKS)==8 and m.byte(REPORT_DIV)==1
    profile_idx=m.byte(image.u32(0xe068a6c)+4)
    assert 0<=profile_idx<=2 and m.byte(image.u32(0xe0689c4)+28*profile_idx)==0
    maint=0
    for i in range(16):
     m.run(REPORT);q.produce(m,bytes([status,0xb7])+struct.pack("<hh",0,0));m.run(q.THREAD)
     if (i+1)%8==0:
      # Actual ordinary inactive-profile maintenance branch (not optional
      # active diagnostics, not virtual register access).
      m.run(0xe0692dc);maint+=1
     assert stable_snapshot(m)==before and not f.pending and nodes(m)==[]
    assert len(launch)==16 and not calls and tuple(f.events)==driver_events
    # Positive control: same owner/descriptor, one valid nonzero XY callback
    # publishes a real new ordinary source message. No handcrafted extra input
    # or manually induced FIRST; existing normal consumer loop retries.
    m.run(REPORT);q.produce(m,b"\xa0\xb7"+struct.pack("<hh",5,-3));m.run(q.THREAD)
    ns=nodes(m);assert len(ns)==1 and payload(m,ns[0])==body(0) and len(launch)==17
    worker(m);assert f.pending[0][1]==b and depth(m)==2
    f.consume();assert f.pending[0][1]==body(0) and depth(m)==1
    f.consume();assert not f.pending and depth(m)==0
    rows.append(dict(initial_error=error,synthetic_valid_status_byte=hex(status),ordinary_mode4_idle_callbacks=16,
        native_report_selector_launch_attempts=16,original_inactive_maintenance_calls=maint,
        no_message_or_submit_during_idle=True,new_nonzero_motion_posted=True,old_then_new_report_order=[b.hex(),body(0).hex()],
        wheel_and_button_neutral_fixture=True,active_optional_maintenance_and_physical_timing_not_tested=True))
 return rows
def same_mode_recovery(image):
 rows=[]
 for error in ("allocfail","enqueuefail"):
  for ret in (0,0xfffffff5,0xffffffed):
   with Arm(image,layout=S.LAYOUT)as m:
    f,b=ordinary_pending_after_failure(m,error);before=stable_snapshot(m)
    calls=observe_calls(m,WATCH+(0xe06df14,))
    # Original application configuration notification (not raw SOF type5);
    # same current mode2, so no reset of ordinary queue/driver in this case.
    f.lifecycle(5)
    assert stable_snapshot(m)==before and not calls and not f.pending
    # Known normal recovery callback calls driver remote-wake API. Supply
    # ordinary API result only; do NOT execute actual low-level power/USB
    # driver operations or claim this return occurred on real same-mode device.
    m.stub(0xe081692,value=ret);m.stub(0xe085ca2,value=1000)
    m.run(0xe0734d4)
    assert stable_snapshot(m)==before and not f.pending
    assert not[x for x in calls if x[0]in WATCH]
    gate=ret in (0,0xfffffff5)
    assert len([x for x in calls if x[0]==0xe06df14])==int(gate)
    assert bool(m.u32(0x2300bb8c))==gate
    rows.append(dict(initial_error=error,same_mode_configuration_notification_no_submit=True,
      wake_driver_result_fixture=ret if ret<0x80000000 else ret-0x100000000,
      native_ordinary_gate_set=gate,ring_depth=depth(m),driver_pending=0,no_report_retry=True,
      actual_driver_recovery_and_mode_switch_not_measured=True))
 return rows
def static_pair(im,stock):
 ranges=((0xe07835c,0x34),(SOF_POST,0x48),(DRIVER_THREAD,0x18e),
  (0xe081a80,0x44),(0xe0824a6,0x10),(0xe080596,2),(0xe077504,0x2c),
  (0xe082d1c,0x4e),(0xe0734d4,0x20),(0xe06df14,0x2c),(REPORT,0x1bc),(0xe0692dc,0xe8))
 vals=[]
 for a,n in ranges:
  same=im.get(a,n)==stock.get(a,n);assert same,hex(a)
  vals.append(dict(address=hex(a),size=n,identical=True))
 assert im.get(0xe080596,2)==bytes.fromhex("7047")
 assert im.u32(0xe089754+0x20)==0xe080597 and im.u32(0xe089730+0x20)==im.u32(0xe08970c+0x20)==0
 assert im.u32(0xe07732c+5*4)==0xe0773cd
 assert im.u32(0xe077530)==SOF_POST|1
 assert any(x[0]==0xe078374 and x[1]=="strh.w"for x in instructions(im,0xe07835c,0x34))
 assert any(x[0]==0xe07837e and x[1:]==("movs","r3, #5")for x in instructions(im,0xe07835c,0x34))
 assert any(x[0]==0xe07838e and x[1:]==("blx","r3")for x in instructions(im,0xe07835c,0x34))
 return dict(ordinary_identical_regions=vals,sof_software_event_type=5,
  native_mouse_sof_callback_is_bx_lr=True,other_two_class_callbacks_null=True,
  raw_driver_worker_drains_actual_pending_completion_list_before_sof_dispatch=True,
  independent_sof_case_has_no_prior_driver_descriptor=True,
  finite_audit_not_coverage_of_unknown_dynamic_callbacks_or_physical_irq=True)
def main():
 for p,h in PINS.items():assert sha(R/p)==h,p
 im,stock=pinned();out=dict(no_device_access=True,no_firmware_modified=True,no_raw_MMIO_replayed=True,static=static_pair(im,stock))
 for name,image in (("stock",stock),("W134",im)):
  out[name]=dict(raw_software_sof=raw_sof_service(image),idle_selector_and_callbacks=idle_native_acquisition(image),
                 same_mode_recovery=same_mode_recovery(image))
 assert out["stock"]==out["W134"]
 out["conclusion"]=["Known original raw software SOF driver queue is processed, but mouse class SOF hook is a no-op; no independent ordinary report retry when no completed descriptor exists.",
  "Original timer selector and native mode4 zero-displacement/no-wheel callbacks (inactive optional maintenance) post no new ordinary input event; a later ordinary nonzero motion event positively retries the old head.",
  "Same-mode configuration notification and the known ordinary recovery wrapper/API-return fixtures do not submit an old head.",
  "Not exhaustive proof of active optional maintenance, other non-covered class/device events, physical IRQ scheduling, unknown callback targets, host/UAC or endpoint behavior. No newly proven independent service; do not integrate W150 or change firmware."]
 print(json.dumps(out,indent=2))
if __name__=="__main__":main()

