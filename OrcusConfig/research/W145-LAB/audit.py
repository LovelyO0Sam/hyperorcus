"""W145 ordinary input scheduling reachability audit.

Only local known W134/stock images and saved W134/W138/W139 evidence are read.
Native Thumb replay uses synthetic ordinary input/queue state, no hardware.
No firmware code modification, device access, or physical MMIO. CPU context
switching is not emulated; stop at unmapped CPU control read before any write.
"""
from pathlib import Path
import hashlib,json,sys,struct
from itertools import product

HERE=Path(__file__).resolve().parent
RESEARCH=HERE.parent
sys.path.insert(0,str(RESEARCH/"W134-LAB"))
from test134 import Arm,S,Image,LAB,T,q,w
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
from unicorn import UcError,UC_HOOK_CODE

SHA_W134="345e7f4c8359bb689df257109a282a0c5b4edbb2323d905c3e79ef5aeb606620"
SHA_STOCK="a79c4593c4ba882f5119e69f28aeb5789821b66d2359c0ffce1cfc85624ad7ed"
PINS={
 "W134-LAB/installed.log":"8b9686419daff64ccfb1b957abdfbc20d76dc3b6ea1ca5841553834ff72ff5a7",
 "W138-LAB/audit.py":"77f563531761411dd7b7e9f9bf1a8c16c1ae83c3ca87434e590dc74ef105962c",
 "W138-LAB/results.json":"b8bce8ea0f73ecd1d44902237ab94a55e2434da290939d4e348024ebe679b22a",
 "W139-LAB/native_audit.py":"bfd8c2a8c75182d233c424ceb571ef96def06d32d97a2f7953b4200de869cc04",
 "W139-LAB/native-results.json":"f350f43f88c8e127d0c61f7fc19fcb99d0ddd39a9dce184ace9839e6490c557e",
}
DESC=0xe08a50e
CONF=0x2300d38c
REPORT=0xe072a7c
TIMER_IRQ=0xe06dce8
SPI_LAUNCH=0xe07efbc
WHEEL_SCAN=0xe06c2c8
WHEEL_MAP=0x230027f0
PENDING_XY=0x2300e048
WHEEL=0x2300e711
FLAGS=0x2300d3ac
REPORT_DIV=0x2300e713
REPORT_COUNT=0x2300e714
MOTION_TCB=0x2300b808
WHEEL_TCB=0x2300a400
MACRO_TCB=0x2300a7f8
KERNEL=0x2300de38
WHEEL_Q=0x2300ba74

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()

def pinned():
 for name,value in PINS.items():
  assert sha(RESEARCH/name)==value,name
 assert sha(LAB/"W134-OFFLINE.hex")==SHA_W134
 assert sha(T.IMAGES["mouse"].path)==SHA_STOCK
 log=(RESEARCH/"W134-LAB/installed.log").read_text("utf-8-sig")
 assert "W134" in log and "sensor 4" in log
 old138=(RESEARCH/"W138-LAB/audit.py").read_text("utf-8")
 old139=(RESEARCH/"W139-LAB/native_audit.py").read_text("utf-8")
 assert "m.put32(0x2300d390,0);m.put32(0x2300d394,0)" in old138
 assert "m.put32(0x2300d390,0);m.put32(0x2300d394,0)" in old139
 return Image(LAB/"W134-OFFLINE.hex"),Image(T.IMAGES["mouse"].path)

def instructions(im,a,n):
 return tuple((i.address,i.mnemonic,i.op_str) for i in
  Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS).disasm(im.get(a,n),a))

def one(im,address):
 return instructions(im,address,4)[0][1:]

def static(im,stock):
 # Scope ordinary scheduler/dispatch only. Do not infer dynamic indirect calls
 # or all lifecycle states from a finite direct/literal scan.
 ranges={
 "mode4_config_init":(0xe0728c4,0x12e),
 "mode4_config_reapply":(0xe072a20,0x2c),
 "timer_report_selector":(REPORT,0x1bc),
 "normal_timer_irq_wrapper":(TIMER_IRQ,0x7e),
 "sensor_launch_callback":(SPI_LAUNCH,0x98),
 "wheel_scan":(WHEEL_SCAN,0x19c),
 "ordinary_message_queue_put":(0xe07d3e0,0xb4),
 "ordinary_ready_list_select":(0xe07dcfc,0x80),
 "ordinary_irq_return_scheduler":(0xe075398,0x18),
 "mode4_descriptor":(DESC,0x53),
 "ordered_timer_shutdown":(0xe06de10,0x46),
 "normal_lifecycle_clear_path":(0xe06d538,0x114),
 }
 eq={name:im.get(a,n)==stock.get(a,n) for name,(a,n) in ranges.items()}
 assert all(eq.values()),eq
 assert im.u32(DESC+0x43)==SPI_LAUNCH|1
 assert im.u32(DESC+0x47)==q.PRODUCER|1
 assert im.u32(S.flash_source(0x230068ac))==0xe07d3e1
 assert im.u32(0xe0676c8)==TIMER_IRQ|1
 assert im.u32(0xe0676d4)==0xe06d7a1
 # Exact original orderly shutdown sequence: disable timer before unmask
 # and clearing the mode-4 descriptor. No hardware writes performed here.
 assert one(im,0xe06d56c)==("bl","#0xe06de10")
 assert one(im,0xe06d588)==("msr","basepri, r4")
 assert one(im,0xe06d5a6)==("str","r5, [r4, #4]")
 assert one(im,0xe06d642)==("str","r3, [r4, #4]")
 assert one(im,0xe06de1c)==("bl","#0xe075800")
 assert one(im,0xe075818)==("dsb","sy") and one(im,0xe07581c)==("isb","sy")
 # Kernel ready-list and exit helper compare actual current/candidate.
 assert one(im,0xe07dd60)==("ldrh","r2, [r3, #0xe]")
 assert one(im,0xe07dd62)==("cmp","r2, #0x7f")
 assert one(im,0xe07539e)==("cmp","r2, r3")
 assert one(im,0xe0753aa)==("strne","r3, [r2, #4]") or one(im,0xe0753aa)==("str","r3, [r2, #4]")
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 areas=[(im.base,im.data)]+[(dst,im.get(src,n))for src,dst,n in S.LAYOUT.copies]
 targets={WHEEL_SCAN,WHEEL_MAP,REPORT,0xe0728c4,0xe072a20,SPI_LAUNCH,0xe072d64}
 refs={t:[] for t in targets}
 for base,data in areas:
  for i in range(0,len(data)-3,2):
   h=data[i]|(data[i+1]<<8)
   if h&0xf800 not in (0xe000,0xf000) and h&0xf000!=0xd000:continue
   ins=next(d.disasm(data[i:i+4],base+i,1),None)
   if ins and ins.mnemonic.startswith("b") and ins.op_str.startswith("#"):
    try:t=int(ins.op_str[1:],0)&~1
    except ValueError:continue
    if t in refs:refs[t].append(ins.address)
 assert refs[WHEEL_SCAN]==[0xe06dd28]
 assert refs[REPORT]==[0xe06dd02]
 assert sorted(refs[0xe0728c4])==[0xe06d3e0,0xe06e8b6]
 assert sorted(refs[0xe072a20])==[0xe06d448,0xe06e8d2]
 assert len(refs[WHEEL_MAP])==5  # additional mapped button callers not analyzed
 return {"ordinary_paths_byte_equal_to_stock":eq,
         "saved_w134_readback_sensor_mode":4,
         "mode4_descriptor_launch_slot_points_to_native_spi_callback":True,
         "mode4_descriptor_completion_slot_points_to_native_motion_producer":True,
         "known_timer_report_callsite_only":len(refs[REPORT]),
         "physical_encoder_scan_direct_timer_callsite_count":len(refs[WHEEL_SCAN]),
         "other_mapped_dispatch_direct_callsites":len(refs[WHEEL_MAP]),
         "ordered_shutdown_disables_timer_before_descriptor_clear":True,
         "irq_exit_requests_switch_when_cached_ready_differs_from_current":True,
         "static_only_lifecycle_limit":"Known orderly teardown disables timer; startup timer can be enabled earlier, full dynamic lifecycle not proved. No live pointer/IRQ/peripheral read."}

def install(m,im,entry):
 # Execute original mode-selection and assignment; replace only lower hardware
 # initialization and profile application calls with completed-return stubs.
 for offset in (3,0x17,0x1b,0x23,0x27,0x1f,0x2b,0x4b):
  m.stub(im.u32(DESC+offset)&~1,value=1)
 m.stub(0xe068c18,value=0)
 assert m.run(entry,4)==1
 assert m.u32(CONF+4)==DESC and m.byte(CONF)==4
 assert m.byte(REPORT_DIV)==m.byte(REPORT_COUNT)==0

def pending(m):
 m.uc.mem_write(PENDING_XY,struct.pack("<hh",30,20))
 m.uc.mem_write(WHEEL,b"\x01")
 m.put32(FLAGS,2)
 return bytes(m.uc.mem_read(PENDING_XY,4)),m.byte(WHEEL),m.u32(FLAGS)

def mode4_dispatch(im):
 rows=[]
 for entry,wireless,div,state in product((0xe0728c4,0xe072a20),(False,True),(1,2,4,8),
                                          ("ready","spi_busy","inactive","launch_reject")):
  with Arm(im,layout=S.LAYOUT) as m:
   install(m,im,entry)
   m.stub(0xe087d88,value=0)
   m.stub(0xe06dc34,value=0 if state=="launch_reject" else 1)
   m.stub(0xe06ffc8,value=int(wireless))
   m.stub(0xe06df88,value=1);m.stub(0xe088808,value=1)
   m.uc.mem_write(0x2300f382,bytes([0 if state=="inactive" else 1]))
   m.uc.mem_write(0x2300f377,b"\xb7\0");m.uc.mem_write(0x2300f375,b"\0")
   m.put32(0x2300df78,1 if state=="spi_busy" else 0);m.put32(0x2300df80,0)
   expect=pending(m)
   # Immediately after mode4 installation threshold is zero. The original
   # timer selector cannot publish a report in that no-rate-selected state.
   m.calls.clear();m.run(REPORT)
   assert not m.calls
   m.uc.mem_write(REPORT_DIV,bytes([div]));m.uc.mem_write(REPORT_COUNT,bytes([div-1]))
   m.calls.clear();m.run(REPORT)
   names=[x[0] for x in m.calls]
   assert names.count(0xe06dc34)==int(state in ("ready","launch_reject"))
   assert 0xe06df88 not in names and 0xe088808 not in names
   assert (bytes(m.uc.mem_read(PENDING_XY,4)),m.byte(WHEEL),m.u32(FLAGS))==expect
   rows.append({"configuration":"native_initial" if entry==0xe0728c4 else "native_reapply",
                "transport_fixture":"wireless" if wireless else "wired","divider_fixture":div,
                "sensor_launch_state":state,"direct_old_report_called":False,
                "existing_pending_motion_and_wheel_unchanged":True,
                "zero_divider_control_did_not_publish":True})
 return rows

def fallback_controls(im):
 rows=[]
 for wireless in (False,True):
  with Arm(im,layout=S.LAYOUT) as m:
   # Intentionally violate normal mode4 descriptor premise, as old fixtures did.
   m.put32(CONF+4,0);pending(m)
   m.uc.mem_write(REPORT_DIV,b"\x01");m.uc.mem_write(REPORT_COUNT,b"\0")
   m.stub(0xe06ffc8,value=int(wireless));m.stub(0xe088848,value=0)
   m.stub(0xe06df88,value=1);m.stub(0xe088808,value=1)
   m.stub(0xe06ec84,value=1);m.stub(0xe06d678,value=0)
   m.run(REPORT)
   sends=sum(x[0] in (0xe06df88,0xe088808) for x in m.calls)
   assert sends>0
   rows.append({"transport_fixture":"wireless" if wireless else "wired",
                "deliberately_missing_descriptor":True,"modeled_old_report_call_count":sends,
                "not_asserted_to_be_normal_ORCUS_state":True})
 return rows

def normal_irq_wheel_scan(im):
 rows=[]
 for phases in ((0,1,3,2,0),(0,2,3,1,0),(3,2,0,1,3),(3,1,0,2,3)):
  with Arm(im,layout=S.LAYOUT) as m:
   install(m,im,0xe072a20)
   m.uc.mem_write(0x2300f382,b"\x01");m.uc.mem_write(0x2300f377,b"\xb7\0")
   m.put32(0x2300df78,0);m.put32(0x2300df80,0)
   m.uc.mem_write(REPORT_DIV,b"\x01");m.uc.mem_write(REPORT_COUNT,b"\0")
   m.uc.mem_write(0x2300e1f4,b"\x01");m.uc.mem_write(0x2300e1f5,b"\0")
   # Synthetic conventional user wheel mapping, not live configuration.
   m.uc.mem_write(0x23007714+0x4c,b"\0");m.uc.mem_write(0x23007714+0x45,b"\1")
   m.uc.mem_write(0x2300e135+2,b"\1");m.uc.mem_write(0x2300e135+4,b"\x10")
   m.uc.mem_write(0x2300e135+16+2,b"\1");m.uc.mem_write(0x2300e135+16+4,b"\x11")
   m.uc.mem_write(0x2300e710,bytes([phases[0]]));m.uc.mem_write(0x2300e70e,bytes([phases[0]]))
   timer=im.u32(0xe06dd68)
   # ONLY emulator RAM backed input observations and timer-due flag.
   # No physical register access or instructions for configuring a device.
   m.uc.mem_map(timer&~4095,4096);m.uc.mem_map(0x5f938000,4096)
   events=[];per_isr=[]
   m.stub(0xe087d88,value=0)
   m.stub(0xe06dc34,effect=lambda _:events.append("spi_start_boundary") or 1)
   for addr in (0xe0692dc,0xe075858,0xe075398):m.stub(addr,value=0)
   def map_event(c):
    events.append("wheel_negative" if c.byte(c.reg("r3"))==0x11 else "wheel_positive")
    assert c.reg("r0")==1 and c.reg("r1")==1
    return 0
   m.stub(WHEEL_MAP,effect=map_event)
   m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:events.append("native_wheel_scan") if p==WHEEL_SCAN else None,
              begin=WHEEL_SCAN,end=WHEEL_SCAN)
   m.setreg("ipsr",16+418)
   for i,phase in enumerate(phases):
    events.clear()
    virtual_value=((phase&2)<<4)|((phase&1)<<1)
    m.put32(0x5f93820c,virtual_value);m.put32(timer+0x140,1)
    m.run(TIMER_IRQ)
    assert m.u32(timer+0x140)==0
    assert events[:2]==["spi_start_boundary","native_wheel_scan"],events
    per_isr.append(list(events))
   directions=[e for v in per_isr for e in v if e.startswith("wheel_")]
   assert len(directions)==2 and len(set(directions))==1
   rows.append({"synthetic_quadrature_sequence":list(phases),"ordinary_timer_order":per_isr,
                "native_scanner_generated_mapping_events":2,"direction_fixture":directions[0],
                "not_physical_encoder_resolution_measurement":True})
 return rows

def thread_initialization(im):
 rows=[]
 for name,start,tcb,entry,priority in (
  ("wheel",0xe06c174,WHEEL_TCB,0xe06b18d,2),("motion",0xe07f244,MOTION_TCB,0xe07ef65,6),
  ("macro",0xe06fec0,MACRO_TCB,0xe06fea5,6)):
  with Arm(im,layout=S.LAYOUT) as m:
   m.uc.mem_write(tcb+0xe,b"\xaa\xff")
   seen=[]
   def enter(u,p,n,_):
    seen.append((m.reg("r0"),m.reg("r3"),m.u32(m.reg("sp")+0xc)))
   m.add_hook(UC_HOOK_CODE,enter,begin=0xe07dbd0,end=0xe07dbd0)
   m.ends.add(0xe07dc04)  # native priority AND lock initialization done
   m.run(start)
   assert seen==[(tcb,entry,priority)]
   assert m.byte(tcb+0xe)==priority and m.byte(tcb+0xf)==0 and m.byte(tcb+0xd)==4
   rows.append({"thread":name,"priority":priority,"initial_scheduler_lock_byte":0,
                "native_initial_state_before_start":4})
 return rows

def scheduler_queue_delivery(im):
 rows=[]
 for wait,priority,lock in ((True,2,0),(True,2,1),(True,6,0),(True,7,0),(False,2,0)):
  with Arm(im,layout=S.LAYOUT) as m:
   # Explicit modeled ready/wait list, using actual native TCB locations but
   # not a snapshot of real hardware. Native queue delivery and ready-list
   # selection run; timeout/timeslice bookkeeping is stubbed.
   h=KERNEL+0x1c;dest=0x23022540
   m.run(0xe0855fc,WHEEL_Q,0x2300ba9c,10,8)
   for t,p,s,l in [(MOTION_TCB,6,0x80,lock),(WHEEL_TCB,priority,2 if wait else 4,0)]:
    m.uc.mem_write(t,bytes(200));m.uc.mem_write(t+0xd,bytes([s,p,l]))
   m.put32(MOTION_TCB,h);m.put32(MOTION_TCB+4,h)
   m.put32(h,MOTION_TCB);m.put32(h+4,MOTION_TCB)
   m.put32(KERNEL+8,MOTION_TCB);m.put32(KERNEL+0x18,MOTION_TCB)
   if wait:
    m.put32(WHEEL_Q,WHEEL_TCB);m.put32(WHEEL_Q+4,WHEEL_TCB)
    m.put32(WHEEL_TCB,WHEEL_Q);m.put32(WHEEL_TCB+4,WHEEL_Q);m.put32(WHEEL_TCB+0x10,dest)
   for addr in (0xe085c28,0xe07e528,0xe06bfb4):m.stub(addr,value=0)
   m.uc.mem_write(0x2300e1bb,b"\x01")
   m.uc.mem_write(0x23022500,bytes([0x10,0,0,0,0]))
   m.setreg("ipsr",16+418)
   assert m.reg("ipsr")==434
   m.run(WHEEL_MAP,1,1,0,0x23022500)
   choose=wait and priority<6 and lock==0
   ready=m.u32(KERNEL+0x18)
   assert ready==(WHEEL_TCB if choose else MOTION_TCB)
   assert m.reg("ipsr")==434 and m.reg("basepri")==0
   if wait:
    assert bytes(m.uc.mem_read(dest,10))==bytes([1,1,0,0,0x10,0,0,0,0,0])
    assert m.u32(WHEEL_Q+32)==0 and m.u32(WHEEL_TCB+0x88)==0
   else:
    assert m.u32(WHEEL_Q+32)==1
   stopped=False
   try:
    # Native IRQ-exit helper. System control page stays unmapped, so if
    # it chooses to request a context switch it stops at the first read.
    # We intentionally do NOT execute any system-control write/PendSV.
    m.run(0xe075398)
   except UcError:
    assert m.reg("pc")==0xe0753a4
    stopped=True
   assert stopped==choose
   rows.append({"modeled_waiting_wheel_thread":wait,"wheel_priority_fixture":priority,
                "motion_priority":6,"motion_scheduler_lock_fixture":lock,
                "native_queue_delivered_to_waiter":wait,"native_ready_cache_selects_wheel":choose,
                "irq_exit_switch_request_path_selected_before_unmapped_control_read":stopped,
                "actual_context_switch_executed":False})
 return rows

def motion_worker_lock_observation(im):
 rows=[]
 for wireless,rate,lock in product((False,True),(1,8),(0,1)):
  with Arm(im,layout=S.LAYOUT) as m:
   install(m,im,0xe0728c4)
   # Execute actual callback registration up to the native post-registration
   # boundary before hardware initialization. This uses the original config
   # object, not a substituted motion callback pointer.
   m.stubs.pop(0xe07f190,None)
   m.ends.add(0xe07f1f4)
   m.run(0xe07f190,0xe089fa7)
   m.ends.remove(0xe07f1f4)
   assert m.u32(q.CALLBACK)==0xe072d65
   w.configure(m,int(wireless),0,rate)
   # W134 boot registration marks handoff blocked until its real original
   # queue/boot completion hook. Execute that existing hook, not an invented
   # token value or hardware write.
   m.ends.add(0xe07f216);m.run(0xe07f212);m.ends.remove(0xe07f216)
   assert m.u32(q.CALLBACK)==0xe072d65
   # Neutral ordinary configuration and a previous wheel event pending.
   m.uc.mem_write(im.u32(0xe068c14),b"\0")
   for lit,val in ((0xe072d44,0),(0xe072c3c,rate)):
    m.uc.mem_write(im.u32(lit),bytes([val]))
   m.uc.mem_write(PENDING_XY,bytes(4));m.uc.mem_write(WHEEL,b"\x01");m.put32(FLAGS,2)
   m.put32(0x2300d2d0,0)
   q.produce(m,bytes([0xa0,0xb7])+struct.pack("<hh",5,7))
   # Declared model current worker state, not an actual runtime TCB snapshot.
   m.uc.mem_write(MOTION_TCB,bytes(200));m.uc.mem_write(MOTION_TCB+0xd,bytes([0x80,6,lock]))
   m.put32(KERNEL+8,MOTION_TCB)
   m.setreg("basepri",0);m.setreg("primask",0);m.setreg("ipsr",0)
   # If wireless motion is sent before wheel snapshot, only its ordinary
   # transport-acceptance boundary is modeled. No device transmit.
   if wireless:
    m.stub(0xe088848,value=0);m.stub(0xe088808,value=1);m.stub(0xe06ec84,value=1)
   def masks():
    return [m.reg("basepri"),m.reg("primask"),m.reg("ipsr"),m.byte(MOTION_TCB+0xf)]
   initial=[]
   m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:initial.append(masks()),
              begin=0xe072d64,end=0xe072d64)
   point=0xe072f6e if wireless else 0xe073042
   m.ends.add(point);m.run(q.THREAD)
   assert m.reg("pc")==point and initial==[[0,0,0,lock]],(wireless,rate,lock,initial,hex(m.reg("pc")))
   assert masks()==[0,0,0,lock],(wireless,rate,lock,masks())
   rows.append({"transport_fixture":"wireless" if wireless else "wired","rate_fixture":rate,
                "declared_initial_scheduler_lock_fixture":lock,
                "native_registration_callback_matches":True,
                "callback_entry_BASEPRI_PRIMASK_IPSR_and_lock":initial[0],
                "snapshot_boundary_BASEPRI_PRIMASK_IPSR_and_lock":masks(),
                "current_TCB_state_was_modeled_not_read_from_device":True})
 return rows

def main():
 im,stock=pinned()
 out={"offline_only":True,"physical_device_access":False,"physical_mmio_accesses":0,
      "firmware_modified":False,"actual_incidence_measured":False,
      "saved_log_sha256":PINS["W134-LAB/installed.log"],"prior_fixture_descriptor_forced_null":True,
      "static":static(im,stock),"native_mode4_dispatch":mode4_dispatch(im),
      "fallback_negative_controls":fallback_controls(im),
      "native_timer_wheel_scan":normal_irq_wheel_scan(im),
      "native_thread_init":thread_initialization(im),
      "native_queue_scheduler":scheduler_queue_delivery(im),
      "normal_worker_lock_observation":motion_worker_lock_observation(im)}
 out["counts"]={
     "mode4_native_dispatch_cases":len(out["native_mode4_dispatch"]),
     "descriptor_null_negative_controls":len(out["fallback_negative_controls"]),
     "wheel_scan_synthetic_sequences":len(out["native_timer_wheel_scan"]),
     "native_timer_irq_observations":sum(len(v["ordinary_timer_order"])for v in out["native_timer_wheel_scan"]),
     "native_scanner_mapping_events":sum(v["native_scanner_generated_mapping_events"]for v in out["native_timer_wheel_scan"]),
     "native_thread_initialization_cases":len(out["native_thread_init"]),
     "native_queue_scheduler_cases":len(out["native_queue_scheduler"]),
     "normal_worker_lock_observation_cases":len(out["normal_worker_lock_observation"])}
 assert out["counts"]=={"mode4_native_dispatch_cases":64,"descriptor_null_negative_controls":2,
     "wheel_scan_synthetic_sequences":4,"native_timer_irq_observations":20,"native_scanner_mapping_events":8,
     "native_thread_initialization_cases":3,"native_queue_scheduler_cases":5,"normal_worker_lock_observation_cases":8}
 out["classification"]={
   "excluded_given_active_mode4_descriptor":["W138 direct timer-vs-worker XY double report",
    "W138 direct timer-vs-worker wheel double report","W139 stale wheel increment involving same direct timer report"],
   "same_timer_event_order":"timer native mode4 launch then wheel scan; no thread-mode worker executes until outer IRQ exit. A wheel event awakened in this same IRQ can be selected before the motion worker if ready/unlocked.",
   "conditional_not_measured":"W139 late wheel event after worker snapshot can still occur if a later ordinary IRQ wakes higher-priority wheel thread while older motion work remains in progress and scheduler is unlocked; other mapping sources also exist, their timing not established.",
   "unknown":["physical current descriptor pointer and IRQ state","actual work duration, backlog and inter-event phase",
              "startup/transition/failure overlap outside steady descriptor premise",
              "macro/button alternate mapping schedule","final actual USB/RF acceptance or host event incidence"],
   "no_candidate_firmware":"Correct prior overclaim; no safe actionable source change justified by reachability audit alone."
 }
 print(json.dumps(out,indent=2))
if __name__=="__main__":main()
