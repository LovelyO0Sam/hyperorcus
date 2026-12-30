"""Original ordinary idle/sleep and resume software, scoped native CPU only.
W135 legal factory settings only. Original activity refresh hardware guard is
NOT executed; stop at first unknown hardware-state access. RTOS timeout-list,
physical sensor/transport and actual scheduling remain explicit fixtures.
"""
from pathlib import Path
import sys,json,itertools,hashlib
HERE=Path(__file__).resolve().parent;R=HERE.parent
sys.path.insert(0,str(R/'W158-LAB'));sys.path.insert(0,str(R/'STOCK-MOUSE-FUNCTION-DETAIL'))
from audit158 import Arm,S,pinned,Native,prepare_mode4,sample,current,q,nodes,depth
from verify_detail import DPI,M,CONF
from audit import REPORT_DIV,REPORT_COUNT
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
from unicorn import UC_HOOK_CODE
PINS={
 'W135-LAB/FactoryProtocol.cs':'e380dba461da0b531c571d0827b1d6cdad7d15eca69287ed7c4350d0c52b0d15',
 'W135-LAB/native_differential.py':'16aea710cf61a9f43581bb5c361a0f2fc38665c60f7748137721e0ac5a752ca5',
 'W146-LAB/check146.py':'0e123bb2b67525dc47d0a3ef1a1e11012a434e4a20c331fa73ff73de4d1be691',
 'W159-LAB/audit159.py':'3ae84a8110a7df074ac1224f3b6e932da6ac0449488b6ac98f1ba2735f8d8a9f',
 'W158-LAB/audit158.py':'704e5f71aef7a468eb87b1b8ace896f7585b71f05468d369c00bf8d977180907',
 'STOCK-WHEEL-IDLE-DETAIL/evidence.json':'6c7be6126201ce37dd3414493e819d2476e18f83658698622599dd1797fd0221',
 'STOCK-BUTTON-RECOVERY-DETAIL/verify_button_recovery.py':'d05f695cbc887aaea86c9e5038b92a00881d57ed2fe76ae9197beb80f93a638d',
 'STOCK-MOUSE-FUNCTION-DETAIL/verify_detail.py':'2fe6625fd0eda39dd26e4bbabf54500ad022a4270d643475b6903e41e6c3a314'}
PROFILE=M.SETTINGS;REFRESH=0xe06d678;WORK_INIT=0xe06d4b4;WORK=0xe07db68
WORK_OBJ=0x2300a700;WORK_QUEUE=0x2300a650;RESUME_TCB=0x2300a5b0
GUARD=0x2300bb70;PRESETS=(60,300,600,900,1200,1500)
MOTION_CB=0xe072d64;RF=0xe088808
def sha(b):return hashlib.sha256(b).hexdigest()
def raw(image,a,n):return image.get(S.flash_source(a)if a>=0x23000000 else a,n)
def ins(image,a):
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);i=next(d.disasm(raw(image,a,4),a,1));return i.mnemonic,i.op_str
def static(im,stock):
 rows=[]
 for name,a,n,g,meaning in (
  ('ordinary_sleep_setter_branch',0xe0722d0,0x42,'N+','legal ordinary sleep profile value storage and known refresh request'),
  ('ordinary_sleep_readback_branch',0xe072312,0x1c,'N+','specified ordinary profile seconds readback'),
  ('ordinary_rate_setter_selector_branch',0xe070d7a,0x34,'N+','selector1 stores ordinary profile rate code; selector0 bypasses store'),
  ('ordinary_transport_selector_getter',0xe06ffc8,8,'N','ordinary software selector byte, physical route not observed'),
  ('ordinary_sleep_work_init',WORK_INIT,0x10,'N+','ordinary registered shutdown work object'),
  ('ordinary_sleep_schedule_dispatch',0xe06d4c4,0x18,'N+','ordinary zero versus positive seconds timeout request'),
  ('ordinary_sleep_seconds_to_ticks',0xe06d1a0,0x38,'N+','normal timeout seconds times31250 into same original work object'),
  ('ordinary_sleep_refresh_software_guard',REFRESH,0x0a,'N+','ordinary software flag suppresses refresh; stop before unknown hardware-state check'),
  ('ordinary_sleep_refresh_after_guard_static_fragment',0xe06d698,0x2a,'S','ordinary status8 selects active profile timeout, otherwise30; actual guard/transport state not established'),
  ('ordinary_single_request_guarded_helper',0xe06d6d4,0x20,'N+','only first software request sets ordinary gate and schedules1; caller unknown'),
  ('ordinary_alternate_1unit_request_prefix',0xe06d6f8,0x2c,'S','another guarded ordinary one-unit scheduler request; trigger unknown, not executed'),
  ('ordinary_resume_request_wrapper',0xe06d4a8,0x0c,'N+','normal resume TCB passed to ordinary scheduler request'),
  ('ordinary_resume_self_suspend_wrapper',0xe06d28c,0x0c,'N+','same TCB passed to normal scheduler suspend routine'),
  ('ordinary_thread_resume_marker_prefix',0xe07e0bc,0x2a,'N+','normal RTOS suspended bit cleared before scheduler selection'),
  ('ordinary_thread_self_suspend_marker_prefix',0xe07de80,0x2c,'N+','normal self-suspend state bit set before real scheduler operation'),
  ('ordinary_resume_shutdown_call_anchor',0xe06d60c,4,'S','normal shutdown path later requests same resume TCB; actual wake antecedent unknown'),
  ('ordinary_wireless_motion_refresh_call_anchor',0xe072f90,4,'N+','ordinary native input report path requests timer refresh under actual branch conditions'),
  ('ordinary_alternate_button_release_refresh_anchor',0xe06be90,4,'S','alternate ordinary button release branch, no active usage proof')):
  b=raw(stock,a,n);assert b==raw(im,a,n),name
  rows.append(dict(name=name,address=hex(a),comparison_span_not_function_length=n,grade=g,meaning=meaning,sha256=sha(b)))
 assert ins(stock,0xe0722ea)==('strh','r2, [r3, #0x10]')and ins(stock,0xe072322)==('ldrh','r3, [r3, #0x10]')
 assert ins(stock,0xe070d92)==('strb.w','r2, [r3, #0x55]')
 assert stock.u32(0xe06d4bc)==0xe06d539 and stock.u32(0xe06d4c0)==WORK_OBJ
 assert stock.u32(0xe06d1d4)==stock.u32(0xe06d4d8)==WORK_OBJ
 assert stock.u32(0xe06d6c4)==stock.u32(0xe06d6f4)==GUARD
 assert stock.u32(0xe06d294)==stock.u32(0xe06d4b0)==RESUME_TCB
 assert ins(stock,0xe072252)==('b.w',f'#{REFRESH:#x}')and ins(stock,0xe072f90)==('bl',f'#{REFRESH:#x}')
 assert ins(stock,0xe06d6aa)==('ldrh','r0, [r3, #0x10]')
 assert ins(stock,0xe06d6bc)==('movs','r0, #0x1e')
 assert ins(stock,0xe06d60c)==('b.w','#0xe06d4a8')
 return dict(entries=rows,ordinary_sleep_profile_halfword_offset=16,ordinary_rate_profile_byte_offset=85,
  legal_sleep_work_callback_is_original_shutdown=True,ordinary_refresh_unknown_hardware_guard_not_executed=True,
  ordinary_one_unit_request_caller_unknown=True,physical_motion_or_button_wake_source_not_proven=True)
def settings(image):
 with Arm(image,layout=S.LAYOUT)as m:
  f=DPI(image,m);m.put32(CONF+4,0);m.stubs.pop(0xe06ffc8,None)
  selector=image.u32(0xe06ffd0);requests=[];rows=[]
  def refresh(c):
   index=c.byte(PROFILE+4)
   requests.append((index,int.from_bytes(c.uc.mem_read(PROFILE+index*M.PROFILE_STRIDE+0x10,2),'little')))
   return 0
  m.stub(REFRESH,effect=refresh)
  m.uc.mem_write(REPORT_DIV,b'\1');m.uc.mem_write(REPORT_COUNT,b'\0')
  def sleep_write(profile,secs,sel):
   m.uc.mem_write(selector,bytes([sel]));p=PROFILE+(profile-1)*M.PROFILE_STRIDE
   old=bytes(m.uc.mem_read(p,M.PROFILE_STRIDE));requests.clear()
   expect=bytes([profile,secs>>8,secs&255])
   assert f.call(0,7,list(expect))==expect
   saves=sum(x[0]==M.SCHEDULE_SAVE for x in m.calls);assert saves>=1
   new=bytes(m.uc.mem_read(p,M.PROFILE_STRIDE))
   assert int.from_bytes(new[0x10:0x12],'little')==secs
   assert all(i in (0x10,0x11)for i,(a,b)in enumerate(zip(old,new))if a!=b)
   assert f.call(0,0x87,[profile],3)==expect
   assert (m.byte(REPORT_DIV),m.byte(REPORT_COUNT))==(1,0)
   selected=m.byte(PROFILE+4);active=int.from_bytes(m.uc.mem_read(PROFILE+selected*M.PROFILE_STRIDE+0x10,2),'little')
   assert requests==([(selected,active)]if sel==1 else [])
   rows.append(dict(profile=profile,legal_seconds=secs,transport_selector_fixture=sel,active_profile=selected+1,
    native_readback=secs,ordinary_refresh_boundary=list(requests),save_request_seen=True,only_sleep_halfword_changed=True,
    ordinary_report_divider_fixture_retained=True))
  # Seed known legal active preset. Raw transport selector1/0 is a virtual
  # ordinary software state, never proof of actual physical connection.
  sleep_write(1,60,0)
  for sel,secs in itertools.product((0,1),PRESETS):sleep_write(2,secs,sel)
  sleep_write(1,600,1)
  requests.clear();f.select(2);assert m.byte(PROFILE+4)==1 and not requests
  sleep_write(1,900,1)
  p=PROFILE+M.PROFILE_STRIDE;sleep_before=int.from_bytes(m.uc.mem_read(p+0x10,2),'little')
  # Legal inactive-profile rate commands, first switch active back to 1.
  f.select(1);m.uc.mem_write(selector,b'\1')
  assert f.call(1,0,[2,128])==bytes([2,128]) and f.call(1,0x80,[2],2)==bytes([2,128])
  assert m.byte(p+0x55)==128
  m.uc.mem_write(selector,b'\0')
  echoed=f.call(1,0,[2,1]);rb=f.call(1,0x80,[2],2)
  assert echoed==bytes([2,1])and rb==bytes([2,128])and m.byte(p+0x55)==128
  m.uc.mem_write(selector,b'\1')
  assert f.call(1,0,[2,1])==bytes([2,1])and f.call(1,0x80,[2],2)==bytes([2,1])
  assert m.byte(p+0x55)==1 and int.from_bytes(m.uc.mem_read(p+0x10,2),'little')==sleep_before
  sleep_write(2,300,1);assert m.byte(p+0x55)==1
  return dict(legal_sleep_write_readbacks=rows,profile_select_defers_full_apply=True,
   legal_rate_selector0_echo_not_storage_proof=True,rate_before=128,selector0_echo=echoed.hex(),selector0_actual_readback=rb.hex(),
   selector1_actual_rate_code=1,rate_change_preserved_sleep_halfword=True,sleep_change_preserved_rate_byte=True,
   physical_applied_rate_and_sleep_timer_not_measured=True)
def scheduler(image):
 with Arm(image,layout=S.LAYOUT)as m:
  m.run(WORK_INIT)
  assert m.u32(WORK_OBJ+4)==0xe06d539 and m.u32(WORK_OBJ+0xc)==0x100
  calls=[];m.stub(WORK,effect=lambda c:calls.append(tuple(c.reg('r'+str(i))for i in range(4)))or 1)
  rows=[]
  for secs in PRESETS+(1,30):
   calls.clear();m.run(0xe06d4c4,secs)
   assert calls==[(WORK_QUEUE,WORK_OBJ,secs*31250,0)]
   rows.append(dict(seconds_argument=secs,legal_ui_preset=secs in PRESETS,same_shutdown_work=True,timeout_ticks=secs*31250))
  # Known internal one-unit guarded helper. Its trigger/caller is NOT known,
  # so these are helper semantics, not a simulated real input wake or sleep.
  m.put32(GUARD,0);calls.clear();m.run(0xe06d6d4)
  assert m.u32(GUARD)==1 and calls==[(WORK_QUEUE,WORK_OBJ,31250,0)]
  m.run(0xe06d6d4);m.run(REFRESH);assert len(calls)==1 and m.u32(GUARD)==1
  # Open software guard reaches first unknown hardware-state access. Do
  # not evaluate it, map it, simulate a value, or jump past it.
  m.put32(GUARD,0);m.ends.add(0xe06d682);m.run(REFRESH);m.ends.remove(0xe06d682)
  assert m.reg('pc')==0xe06d682 and len(calls)==1
  return dict(registered_shutdown_callback=True,legal_preset_timeout_routes=rows,
   internal_single_request_guard_blocks_duplicate_and_refresh=True,internal_helper_trigger_unknown=True,
   open_guard_stopped_before_unknown_hardware=True)
def rearm_marker(image):
 # Full ordinary native work submit, with proven lower timeout insertion
 # boundary recorded only. No actual linked clock list or worker delivery.
 with Arm(image,layout=S.LAYOUT)as m:
  m.run(WORK_INIT);insert=[];unlink=[]
  m.stub(0xe07e670,effect=lambda c:insert.append((c.reg('r0'),c.reg('r2'),c.reg('r3')))or 0)
  m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:unlink.append(m.reg('r0'))if p==0xe085c28 else None)
  for secs in (60,300):
   m.run(0xe06d4c4,secs);assert m.u32(WORK_OBJ+0xc)==0x108 and m.u32(WORK_OBJ+0x10)==0
  assert insert==[(WORK_OBJ+0x10,1875000,0),(WORK_OBJ+0x10,9375000,0)]
  assert unlink==[WORK_OBJ+0x10]
  m.run(0xe0859ba,WORK_OBJ)
  assert m.u32(WORK_OBJ+0xc)==0x100 and m.u32(WORK_OBJ+4)==0xe06d539
  assert unlink==[WORK_OBJ+0x10]*2
  return dict(native_same_work_rearm_seconds=[60,300],timeout_insert_requests=insert,
   prior_pending_marker_rearmed_on_same_object=True,native_ordinary_cancel_clears_marker=True,
   actual_linked_timeout_list_and_shutdown_delivery_not_executed=True)
def resume_state(image):
 # Ordinary virtual same-TCB software state only, stop before scheduler
 # list/wake switch, external services or actual resumed thread body.
 with Arm(image,layout=S.LAYOUT)as m:
  current(m,RESUME_TCB,10);before=m.byte(RESUME_TCB+0xd);assert before==0x80
  m.ends.add(0xe07deac);m.run(0xe06d28c);m.ends.remove(0xe07deac)
  assert m.reg('pc')==0xe07deac and m.byte(RESUME_TCB+0xd)==0x10
  suspended=m.byte(RESUME_TCB+0xd);m.setreg('basepri',0)
  m.ends.add(0xe07e0e2);m.run(0xe06d4a8);m.ends.remove(0xe07e0e2)
  assert m.reg('pc')==0xe07e0e2 and m.byte(RESUME_TCB+0xd)==0
  cleared=m.byte(RESUME_TCB+0xd);m.setreg('basepri',0)
  select=[];m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:select.append(p)if p==0xe07dcfc else None)
  m.run(0xe06d4a8);assert m.byte(RESUME_TCB+0xd)==0 and not select
  return dict(ordinary_resume_tcb_state=[before,suspended,cleared],same_registered_resume_thread=True,
   repeated_request_unsuspended_no_new_scheduler_select=True,actual_thread_switch_or_physical_button_motion_wake_not_proven=True)
def activity(image):
 rows=[]
 for radio,(x,y,wh)in itertools.product((False,True),((0,0,0),(5,-3,0),(0,0,1),(5,-3,1))):
  for ok in ((0,1)if radio else (1,)):
   with Arm(image,layout=S.LAYOUT)as m:
    a=Native(m,image);prepare_mode4(m,image);requests=[];rf=[];callback=[]
    m.stub(REFRESH,effect=lambda c:requests.append(1)or 0)
    if radio:
     m.stub(0xe06ffc8,value=1);q.configure(m,1,0,8);m.stub(0xe088848,value=0)
     m.stub(RF,effect=lambda c:rf.append(c.reg('r0'))or ok)
    m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:callback.append(p)if p==MOTION_CB else None)
    sample(a,x,y,wh);assert len(callback)==1
    expect=int(radio and (x or y or wh and ok)!=0)
    assert len(requests)==expect
    if radio:assert rf==([9]if x or y else [])+([8]if wh else [])
    else:assert len(nodes(m))==int(bool(x or y or wh))
    rows.append(dict(transport_fixture='wireless'if radio else 'wired',valid_decoded_xy=[x,y],
     synthetic_ordinary_pending_wheel=wh,ordinary_RF_accept_fixture=ok if radio else None,
     actual_decoded_motion_callback_count=len(callback),ordinary_RF_kind_attempts=rf,
     ordinary_refresh_request_count=len(requests),ordinary_wired_source_count=len(nodes(m)),
     refresh_hardware_guard_and_full_work_scheduling_not_executed_here=True))
 return rows
def native(image):
 return dict(settings=settings(image),ordinary_sleep_scheduler=scheduler(image),native_rearm_marker=rearm_marker(image),
  ordinary_resume_software_state=resume_state(image),ordinary_activity_refresh_requests=activity(image))
def main():
 for p,h in PINS.items():assert sha((R/p).read_bytes())==h,p
 im,stock=pinned();s=static(im,stock);a=native(stock);b=native(im);assert a==b
 print(json.dumps(dict(scope='known ordinary profile/lifecycle/native CPU only; no physical device/MMIO or firmware write',
   stock_W134_identical=True,pins=PINS,static=s,native_per_image=a,actual_sleep_timeout_or_physical_wake_latency_measured=False,
   actual_normal_motion_or_button_physical_wake_source_proven=False),indent=2,sort_keys=True))
if __name__=='__main__':main()

