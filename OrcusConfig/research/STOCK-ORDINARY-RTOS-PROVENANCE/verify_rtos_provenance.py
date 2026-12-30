"""Ordinary RTOS API provenance: exact pinned public Zephyr source reviewed
separately, original normal function anchors compared here read-only. Strong
semantic correspondence is NOT recovered ELF symbols or exact build flags.
Small ordinary virtual sem/known idle work checks only; no devices, firmware,
unknown hardware, resource/permission or protection work.
"""
from pathlib import Path
import sys,hashlib,json
HERE=Path(__file__).resolve().parent;R=HERE.parent;ROOT=R.parent
sys.path.insert(0,str(R/'W145-LAB'))
from audit import Arm,S,pinned,UC_HOOK_CODE
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
PINS={
 'research/FLASH-MOTION-LAB/sdk/PROVENANCE.md':'90f7b1035f85b71dd6e37a57f611c5d2148b048f1822d260761897cb11eff169',
 'research/FLASH-MOTION-LAB/sdk/zephyr_west.yml':'7a8b1e0df37c2c08f3e574f3ece21c7f6ebd74a549d73f36028e287ff0515cb3',
 'research/STOCK-FUNCTION-MAP-MOUSE/functions.json':'5c3e4124dd13c3c7623a2cffbbbb26deafbb39351156b5cd3f41daae15f941aa',
 'research/W145-LAB/evidence.json':'16e8b40d0cfcd257505ae2fbd6303631d344ece3a65d85f0ac7abd37d0ce9e87',
 'research/W151-LAB/evidence.json':'ec2e7f2865790c447577815304ef503f7935800c87bfcd8668b2f90439258ec8',
 'research/W153-LAB/evidence.json':'6738d073aad8f81d7ee10cf18080d2f7dd471a88ab4f07e97a4379e5d4c6ec51',
 'research/W153-LAB/audit153.py':'05661f2fa5beeea67b8cd41db1881a4cbe6036da9dd7db0f69643c98820ceba2',
 'research/W152-LAB/audit152.py':'4bfdbbce8e54f16e1b42847361277a177984a0256c98cc4309d8cec7c9d9d13e',
 'research/STOCK-IDLE-LIFECYCLE-DETAIL/evidence.json':'f23b017c8d20999db9c69198dd5d8859522d5fd9bf0f85a84f33351f7ac36546',
 'research/STOCK-IDLE-LIFECYCLE-DETAIL/verify_idle_lifecycle.py':'a9f9c7d826077c3e53dee2462caee23a0b228493c01e975ebe40ee0ae95862b2',
 'research/STOCK-USER-STATUS-DETAIL/evidence.json':'06a5e254148763f98d16b62306430b506d9b5483672b7f8656befdf3474d4fc5',
 'research/STOCK-PROFILE-SAVE-DETAIL/evidence.json':'5a8cb7668c20bcb4265cf91aadb90f619c2c794726f92b437e61aed832bb42c8',
 'research/STOCK-BUTTON-RECOVERY-DETAIL/verify_button_recovery.py':'d05f695cbc887aaea86c9e5038b92a00881d57ed2fe76ae9197beb80f93a638d',
 'research/STOCK-MOTION-QUALITY-DETAIL/verify_motion_quality.py':'a441a243ca0a4305ae96574438856622a9c2fe0f4039dfdea816791bd2943fbe',
 'research/W134-LAB/lifecycle134.py':'597909a95cae3c2c3fb950dc3c4d63d3ffff180226b7b2b35a5bd1202893e901',
 'phase_motion_queue_candidate.py':'92db62ac553d8a7d166a6525d50591bd231278d75581bbd87001ef55768f6975',
 'phase_usb_submit_lifecycle.py':'a5b959c83bf6f7e8e752ff02fb6c0d4c8ff1fcc6f1364936378f9775e426f554',
}
BASE='https://raw.githubusercontent.com/nrfconnect/sdk-zephyr/1612683d4010/'
# Source URLs reviewed once at exact identified commit in official repo via
# browser; no upstream polling, no source-body copying or invented source SHA.
PUBLIC={
 'msgq':('kernel/msg_q.c','39-62,120-177,206-268,355-380'),
 'queue':('kernel/queue.c','123-191,313-350,378-385'),
 'mutex':('kernel/mutex.c','98-157,198-265'),
 'sem':('kernel/sem.c','85-110,120-151'),
 'work':('kernel/work.c','856-871,910-1026,1038-1051'),
 'header':('include/zephyr/kernel.h','1343-1363,2443-2460,2524-2547,2946-2988,3585-3677,3771-3825'),
 'time':('include/zephyr/sys/time_units.h','671-684'),
 'libc':('lib/libc/minimal/source/string/string.c','264-311,319-343'),
}
# Individually rooted ordinary spans in earlier reports or exact direct known
# ordinary caller, not a whole-binary/source scan. Grade means semantic
# match; not an exported binary symbol or reconstructed build.
SPANS=(
 ('msgq_init','k_msgq_init',0xe0855fc,0xe08561a,'msgq','strong'),
 ('msgq_put','z_impl_k_msgq_put',0xe07d3e0,0xe07d48e,'msgq','strong'),
 ('msgq_get','z_impl_k_msgq_get',0xe07d494,0xe07d554,'msgq','strong'),
 ('msgq_purge','z_impl_k_msgq_purge',0xe08561a,0xe0856a0,'msgq','strong'),
 ('source_queue_append','k_queue_append',0xe0857d0,0xe0857e6,'queue','strong'),
 ('source_queue_get','z_impl_k_queue_get',0xe07d6ec,0xe07d74c,'queue','strong'),
 ('source_queue_peek','z_impl_k_queue_peek_head',0xe0857fa,0xe085802,'queue','strong'),
 ('ordinary_USB_mutex_lock','z_impl_k_mutex_lock',0xe07d55c,0xe07d64c,'mutex','strong'),
 ('ordinary_USB_mutex_unlock','z_impl_k_mutex_unlock',0xe07d64c,0xe07d6dc,'mutex','strong'),
 ('ordinary_SPI_completion_sem_give','z_impl_k_sem_give',0xe07d750,0xe07d7b4,'sem','strong'),
 ('ordinary_delayable_work_init','k_work_init_delayable',0xe08599e,0xe0859b6,'work','strong'),
 ('ordinary_delayable_work_reschedule','k_work_reschedule_for_queue',0xe07db68,0xe07dbbe,'work','strong'),
 ('ordinary_unschedule_helper','unschedule_locked semantic helper',0xe085830,0xe08584e,'work','strong'),
 ('ordinary_async_delayable_cancel','k_work_cancel_delayable',0xe0859ba,0xe0859e0,'work','strong'),
 ('ordinary_forward_byte_copy','memcpy-compatible byte fallback',0xe0885fc,0xe088616,'libc','compatible'),
 ('ordinary_byte_fill','memset-compatible byte fallback',0xe08864a,0xe08865a,'libc','compatible'),
 ('ordinary_rate_timeout_conversion','K_MSEC-like rounding',0xe06ff10,0xe06ff3a,'time','compatible'),
 ('ordinary_idle_timeout_conversion','K_SECONDS-like rounding',0xe06d1a0,0xe06d1d4,'time','compatible'),
 ('ordinary_unsigned_divide_helper','64-bit unsigned division helper; exact toolchain symbol unknown',0xe0682a8,0xe0682d8,None,'arithmetic_only'),
)
def sha(b):return hashlib.sha256(b).hexdigest()
def static(im,st):
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);out=[]
 for alias,api,a,b,src,grade in SPANS:
  raw=st.get(a,b-a);assert raw==im.get(a,b-a)and len(raw)==b-a,alias
  out.append(dict(alias=alias,public_correspondence=api,grade=grade,source=BASE+PUBLIC[src][0]if src else None,start=hex(a),end_exclusive=hex(b),comparison_span_not_exact_function_size=b-a,sha256=sha(raw),stock_W134_equal=True))
 def inst(img,a):
  raw=img.get(S.flash_source(a)if a>=0x23000000 else a,4);i=next(d.disasm(raw,a,1));return i.mnemonic,i.op_str
 # Distinguishing anchors chosen in known normal paths, not opcode matching
 # through unrelated code. Prior native evidence is pinned and reused.
 checks=(
 (0xe0855fc,'strd','r2, r3, [r0, #8]'),(0xe085600,'mla','r2, r3, r2, r1'),(0xe085612,'str','r3, [r0, #0x20]'),
 (0xe07d3fa,'ldr','r0, [r0, #0x20]'),(0xe07d3fc,'ldr','r1, [r4, #0xc]'),(0xe07d420,'bl','#0xe0885fc'),(0xe07d444,'bl','#0xe0885fc'),(0xe07d460,'str','r3, [r4, #0x20]'),(0xe07d488,'mvn','r0, #0x22'),
 (0xe07d4b6,'bl','#0xe0885fc'),(0xe07d4d6,'str','r3, [r4, #0x20]'),(0xe07d4f2,'bl','#0xe0885fc'),(0xe07d50e,'str','r3, [r4, #0x20]'),(0xe07d550,'mvn','r0, #0x22'),
 (0xe085642,'mvn','r7, #0x22'),(0xe085658,'str','r3, [r4, #0x20]'),(0xe08565a,'ldr','r3, [r4, #0x1c]'),(0xe08565c,'str','r3, [r4, #0x18]'),
 (0xe0857d0,'movs','r3, #1'),(0xe0857d6,'movs','r3, #0'),(0xe0857dc,'bl','#0xe0856d8'),(0xe07d70c,'str','r3, [r0]'),(0xe07d716,'bl','#0xe0857a8'),(0xe0857fa,'movs','r1, #0'),(0xe0857fe,'b.w','#0xe0857a8'),
 (0xe07d574,'ldr','r3, [r0, #0xc]'),(0xe07d5a2,'str','r3, [r4, #0xc]'),(0xe07d590,'mvn','r0, #0xf'),(0xe07d5a8,'str','r3, [r4, #8]'),(0xe07d666,'str','r3, [r0, #0xc]'),(0xe07d68a,'strd','r3, r3, [r5, #8]'),
 (0xe07d79e,'ldrd','r3, r2, [r0, #8]'),(0xe07d7a8,'str','r3, [r0, #8]'),
 (0xe0859a8,'bl','#0xe08864a'),(0xe0859ac,'mov.w','r3, #0x100'),(0xe0859b0,'str','r5, [r4, #4]'),(0xe0859b2,'str','r3, [r4, #0xc]'),(0xe07db82,'bl','#0xe085830'),(0xe07dba4,'orr','r3, r3, #8'),(0xe07dbae,'str','r3, [r4, #0x28]'),(0xe07dbb0,'add.w','r0, r4, #0x10'),(0xe07dbb6,'bl','#0xe07e670'),(0xe085842,'bl','#0xe085c28'),(0xe0859cc,'bl','#0xe085830'),(0xe0859d2,'bl','#0xe08585c'),
 (0xe088608,'ldrb','r4, [r1], #1'),(0xe08860e,'strb','r4, [r3, #1]!'),(0xe088654,'strb','r1, [r3], #1'),(0xe06ff10,'movw','r3, #0x7a12'),(0xe06ff20,'addw','r0, r0, #0x3e7'),(0xe06ff24,'bl','#0xe0682a8'),(0xe06d1be,'bl','#0xe0682a8'),
 )
 for a,op,arg in checks:
  assert inst(st,a)==inst(im,a)==(op,arg),(hex(a),inst(st,a))
 # Already-identified direct application callers and exact normal veneers.
 # Stock motion producer/worker changed ownership in W134; record rather than
 # force equal caller addresses where original code changed.
 anchors=((0xe07f20e,'bl',0xe0855fc),(0xe07ef34,'bl',0xe087d84),(0xe07ef40,'bl',0xe087d66),(0xe087d84,'b.w',0xe07d3e0),(0xe087d66,'b.w',0xe08561a),(0xe07ef78,'bl',0xe07d494),(0xe06b1a2,'bl',0xe07d494),(0xe0772f2,'bl',0xe07d494),(0xe06e010,'bl',0xe0885fc),(0xe06e018,'bl',0xe0857d0),(0x23002cca,'bl',0x23006880),(0xe06d7fe,'bl',0xe07d750),(0xe08304c,'b.w',0xe07d55c),(0xe083168,'bl',0xe07d64c),(0xe06ff36,'b.w',0xe07db68),(0xe073594,'b.w',0xe07db68),(0xe06d1d0,'b.w',0xe07db68))
 edges=[]
 for a,op,target in anchors:
  i=(op,f'#{target:#x}');assert inst(st,a)==i,(hex(a),inst(st,a));edges.append(dict(stock_caller=hex(a),target=hex(target),W134_same_anchor=inst(im,a)==i))
 assert st.u32(S.flash_source(0x23006880+4))==0xe07d6ed
 # Existing ordinary controller enqueue descriptor API, only proven lock and
 # unlock slots; not actual driver/hardware init or other API entries.
 api=st.u32(0xe088ec0+8);assert api==im.u32(0xe088ec0+8)==0xe0899c0
 assert st.u32(api+0x3c)==im.u32(api+0x3c)==0xe083035 and st.u32(api+0x40)==im.u32(api+0x40)==0xe083163
 assert inst(st,0xe082bb6)==('blx','r3')and inst(st,0xe082bea)==('blx','r3')
 assert inst(st,0xe083040)==('mov.w','r2, #-1')and inst(st,0xe083048)==('mov.w','r3, #-1')
 return dict(spans=out,distinctive_instruction_checks=len(checks),direct_caller_anchors=edges,queue_get_RAM_veneer_confirmed=True,known_normal_USB_enqueue_lock_unlock_API_slots_and_K_FOREVER_confirmed=True,
  public_names_semantic_correspondences_not_elf_symbols=True,build_config_not_proved=True,ordinary_msgq_field_offsets=dict(msg_size=8,max_msgs=12,buffer_start=16,buffer_end=20,read_ptr=24,write_ptr=28,used_msgs=32),ordinary_mutex_offsets=dict(owner=8,lock_count=12,owner_original_priority=16),ordinary_sem_offsets=dict(count=8,limit=12),ordinary_delayable_offsets=dict(handler=4,flags=12,timeout_subobject=16,scheduled_queue=40))

def small_replay(img):
 with Arm(img,layout=S.LAYOUT)as m:
  # Ordinary standard counting semaphore no-waiter cases, virtual scratch
  # only. Direct known SPI completion give API (already normal caller), NOT
  # actual SPI ISR or hardware. No context switches or pending threads.
  rows=[];p=0x23022000
  for c,l in ((0,1),(1,1),(1,2),(2,2)):
   m.put32(p,p);m.put32(p+4,p);m.put32(p+8,c);m.put32(p+12,l);m.run(0xe07d750,p)
   assert m.u32(p+8)==min(c+1,l)and m.u32(p+12)==l and m.u32(p)==m.u32(p+4)==p and m.reg('basepri')==0
   rows.append(dict(initial_count=c,limit=l,new_count=m.u32(p+8),virtual_no_waiters=True))
  # Reuse already-established normal idle work registration; verify argument
  # identity by actual stored queue field. No running callback, linked clock
  # timeout insertion or real queue scheduling performed.
  dwork=0x2300a700;queue=0x2300a650;m.run(0xe06d4b4);assert m.u32(dwork+4)==0xe06d539 and m.u32(dwork+0xc)==0x100
  insert=[];abort=[];m.stub(0xe07e670,effect=lambda c:insert.append((c.reg('r0'),c.reg('r2'),c.reg('r3')))or 0)
  m.add_hook(UC_HOOK_CODE,lambda u,p,n,_:abort.append(m.reg('r0')),begin=0xe085c28,end=0xe085c28)
  for sec in (60,300):
   m.run(0xe06d4c4,sec);assert m.u32(dwork+0xc)==0x108 and m.u32(dwork+0x28)==queue and m.u32(dwork+4)==0xe06d539
  assert insert==[(dwork+0x10,1875000,0),(dwork+0x10,9375000,0)]and abort==[dwork+0x10]
  m.run(0xe0859ba,dwork);assert m.u32(dwork+0xc)==0x100 and abort==[dwork+0x10]*2
  return dict(ordinary_sem_give_no_waiter_cases=rows,known_idle_reschedule=dict(native_stored_queue_equals_first_argument=True,native_dwork_equals_second_argument=True,delayable_flag_after_init=0x100,flags_after_schedule=0x108,positive_timeout_insert_requests=[1875000,9375000],prior_timeout_abort_request_count=1,flags_after_async_cancel=0x100,actual_callback_and_linked_timeout_not_executed=True))

def main():
 for p,want in PINS.items():assert sha((ROOT/p).read_bytes())==want,p
 provenance=(ROOT/'research/FLASH-MOTION-LAB/sdk/PROVENANCE.md').read_text('utf-8-sig');assert 'v4.1.99-1612683d4010'in provenance and 'v3.1.0-6c6e5b32496e'in provenance
 im,st=pinned();facts=static(im,st)
 a=small_replay(st);b=small_replay(im);assert a==b
 correction=dict(note='Prior variables named Rate KNOWN_WORK / KNOWN_QUEUE and Save WORK / QUEUE were reversed in the separate prior fixture naming. Argument observation and requested ticks remain correct; correct roles from public API + native queue store verification.',rate_queue=hex(0x2300a8a8),rate_dwork=hex(0x2300a958),rate_ticks=157,save_queue=hex(0x2300ad28),save_dwork=hex(0x2300ae08),save_ticks=18750,idle_labels_previously_correct=True)
 print(json.dumps(dict(no_device=True,no_MMIO=True,no_firmware_generation=True,no_unknown_resource_protection_analysis=True,source_pin_count=len(PINS),public_source_review=dict(commit='1612683d4010',files=[dict(name=k,url=BASE+v[0],reviewed_line_regions=v[1])for k,v in PUBLIC.items()],no_upstream_poll=True,source_bodies_not_saved_and_no_claim_of_full_source_hash=True),static=facts,native_stock_W134_equal=True,small_replay=a,previous_role_erratum=correction,
 conclusions=['Strong ordinary source correspondence, not exact binary-symbol proof or a full source decompile. No CONFIG assumptions beyond observed branches.', 'Fixed-message queue copies record into receiver buffer; intrusive source queue moves existing item pointer and does not own payload free by virtue of dequeue.', 'Delayed reschedule cancels earlier still-delayed timeout before new scheduling, not a synchronous completion barrier. Cannot prove actual save worker persistence or timing.', 'Known ordinary USB enqueue lock uses recursive mutex / infinite timeout thread API; not an ISR-safe shortcut. No change to firmware.', 'Direct semaphore take/init ordinary callers not established in scoped evidence; no guesses/extra scan.', 'Timeout unit conversion matches K_MSEC/K_SECONDS rounding for supported values; actual running clock and latency unknown; unsigned divide exact compiler source not identified.']),indent=2))
if __name__=='__main__':main()

