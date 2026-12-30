"""W159 read-only independent ordinary motion/maintenance cadence audit.
Stock/installed-W134 bytes only. All execution is the existing CPU emulator: one
accepted timer event fixture, child motion/maintenance/wheel calls stubbed.
No device, firmware output, peripheral configuration or physical MMIO.
"""
from pathlib import Path
import hashlib,json,sys
HERE=Path(__file__).resolve().parent;R=HERE.parent
sys.path.insert(0,str(R/'W145-LAB'))
from audit import Arm,S,pinned,instructions,sha,one
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
from ORCUS import mouse as M
from deadline_contract import audit_deadlines
PINS={
 'W74-LONG-LEASE-LAB/firmware.py':'ef984b87515fb0e1a063507778b2f58a0c7778fdd82b82ed788d7d372c296fce',
 'W149-LAB/evidence.json':'4f250b7cc23fea5785c41cb85c61f1f71aaad44ac729aa2d438822ec8a3e5066',
 'W157-LAB/REPORT.md':'a52084c4097aa66d4e060f96cd624d078e83bc48341b8d36ae8c4166576a5915',
}
RATE=0xe06de64;IRQ=0xe06dce8;MOTION=0xe072a7c;WHEEL=0xe06c2c8;MAINT=0xe0692dc

def static(im,stock):
 regions=((RATE,0x26),(IRQ,0x7e),(0xe0704d8,0x220),(MAINT,0xe6),(0xe080596,2))
 assert all(im.get(a,n)==stock.get(a,n)for a,n in regions)
 # Known normal direct call sites only; don't infer reachability of every byte/literal.
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);refs=[]
 areas=[(im.base,im.data)]+[(dst,im.get(src,n))for src,dst,n in S.LAYOUT.copies]
 for base,data in areas:
  for i in range(0,len(data)-3,2):
   h=data[i]|data[i+1]<<8
   if h&0xf800 not in (0xe000,0xf000) and h&0xf000!=0xd000:continue
   ins=next(d.disasm(data[i:i+4],base+i,1),None)
   if ins and ins.mnemonic.startswith('b') and ins.op_str.startswith('#') and int(ins.op_str[1:],0)&~1==RATE:refs.append(ins.address)
 expected={0xe070522:(0xe07051c,1000),0xe0705b8:(0xe0705b2,500),0xe070608:(0xe070604,250),0xe07066c:(0xe070668,125)}
 assert sorted(refs)==sorted(expected)
 for call,(a,request) in expected.items():
  op,arg=one(im,a);assert op in ('movs','mov.w')and int(arg.split('#')[1],0)==request
 # Exact source constraints, not calls to this native hardware-facing function.
 decoded={p:(op,args)for a,n in regions for p,op,args in instructions(im,a,n)}
 for a,op,args in ((0xe06de64,'cbz','r0, #0xe06de8a'),(0xe06de6a,'cmp','r0, #0x7d'),(0xe06de70,'moveq','r1, #0x73'),(0xe06de76,'movne.w','r3, #0x3e8'),(0xe06de80,'udivne','r3, r3, r0'),(0xe06de84,'moveq','r3, #8'),(0xe06dd02,'bl','#0xe072a7c'),(0xe06dd30,'bl','#0xe0692dc'),(0xe06dd28,'bl','#0xe06c2c8')):
  assert decoded[a]==(op,args),(hex(a),decoded[a])
 assert im.get(0xe080596,2)==b'\x70\x47'
 old=(R/'W74-LONG-LEASE-LAB/firmware.py').read_text('utf-8-sig')
 assert 'POST=0xe06dd06' in old and 'b.branch(POST,period' in old and "'cmp r0,r2','beq unlock','str.w r0,[r6,#0x540]'" in old
 assert 'RATE=0xe06de64' in old and 'stock rate reconfiguration clears lease and debt' in old
 prior=json.loads((R/'W149-LAB/evidence.json').read_text('utf-8-sig'))
 rr=prior['offline_rate_cases']['W134'];assert all(r['native_timer_compare']==115 and r['maintenance_threshold']==8 and r['report_divider']==1 for r in rr if r['profile_rate']==8000)
 return dict(original_identical_regions=len(regions),direct_rate_calls=len(expected),known_request_values_us=sorted(v for a,v in expected.values()),
   rate_is_profile_apply_not_independent_motion_control=True,software_class_sof_noop=True,
   old_W74_phase_hook_between_motion_and_maintenance=True,
   review_scope='Finite direct-call/stock ordinary byte evidence; no assertion about all indirect/private APIs.')

def cadence_native(im):
 rows=[]
 for threshold in (7,8):
  for selector in (0,1,3):
   with Arm(im,layout=S.LAYOUT) as m:
    # Same accepted native ordinary IRQ fixture used by W149; no device access.
    e=[];m.uc.mem_map(0x5f9a2000,4096)
    for p,tag in ((MOTION,'motion'),(WHEEL,'wheel'),(MAINT,'maintenance')):
     m.stub(p,effect=lambda c,tag=tag:e.append((i,tag))or 0)
    for p in (0xe075858,0xe075398):m.stub(p,value=0)
    m.uc.mem_write(M.TICKS,bytes([threshold]));m.uc.mem_write(M.SETTINGS+4,b'\0')
    m.uc.mem_write(M.SETTINGS+0x19,bytes([selector]))
    m.uc.mem_write(im.u32(0xe06dd6c),b'\0');m.uc.mem_write(im.u32(0xe06dd78),b'\0')
    # Valid status event with explicit supplied fixture; emulated, no rate change.
    for i in range(1,25):m.put32(0x5f9a2140,1);m.run(IRQ)
    expect=[];mc=0;wc=0
    for j in range(1,25):
     expect.append((j,'motion'));mc+=1
     if mc>=threshold:
      expect.append((j,'maintenance'));mc=0;wc+=1
      if not selector or wc>=selector:expect.append((j,'wheel'));wc=0
     elif not selector:expect.append((j,'wheel'))
    assert e==expect,(threshold,selector,e,expect)
    rows.append(dict(threshold_fixture=threshold,profile_field_selector_fixture=selector,profile_field_semantics_not_inferred=True,
      motion_dispatch_ordinals=[j for j,t in e if t=='motion'],maintenance_ordinals=[j for j,t in e if t=='maintenance'],
      wheel_scan_ordinals=[j for j,t in e if t=='wheel']))
 return rows

def formula_only():
 # Analytical implications of the disassembled ordinary setter and old W74
 # observed controller range. No execution of non-factory rate requests.
 rows=[]
 for request in (121,124,125,126,129):
  compare,threshold=(115,8)if request==125 else(request,1000//request)
  rows.append(dict(hypothetical_request_us=request,formula_native_compare_us=compare,formula_native_maintenance_events=threshold,
    formula_nominal_native_maintenance_elapsed_us=compare*threshold,not_tested_as_a_legal_request=request!=125))
 old=[dict(ideal_timer_spacing_us=t,threshold_unchanged=8,nominal_maintenance_elapsed_us=t*8,
    ordinary_wheel_scan_selector0_spacing_us=t)for t in (115,121,125,129)]
 return dict(ordinary_rate_formula_only=rows,original_W74_shared_cadence_formula_only=old,
   W74_actual_timer_spacing_unknown=True,actual_maintenance_walltime_unknown=True)

def main():
 for p,h in PINS.items():assert sha(R/p)==h,p
 im,stock=pinned();facts=static(im,stock);a=cadence_native(im);b=cadence_native(stock);assert a==b
 out=dict(physical_device_access=False,physical_mmio=False,ordinary_firmware_changed=False,flashable_output=False,
   stock_W134_static=facts,virtual_ordinary_cadence_cases_each=6,virtual_IRQ_events_total=288,cadence_native=a,
   formula_only=formula_only(),software_deadline_reference_model=audit_deadlines(),
   conclusions=['Existing rate entry is not an independent phase adjustment path; only listed factory profile calls observed.',
   'Existing timer cadence governs motion, maintenance and wheel. Retiming it cannot be called motion-only.',
   'No proven software deadline controller adapter under current W134 ownership and lifecycle. Keep original 115.',
   'A software-only deadline target could reduce opportunity age in a mathematical model, without discarding or delaying existing ordinary input.',
   'Need same-epoch launch->ready->admitted report->software service trace, and documented independent timing/owner/lifecycle contract before action. No physical SensorLock claim.'])
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()

