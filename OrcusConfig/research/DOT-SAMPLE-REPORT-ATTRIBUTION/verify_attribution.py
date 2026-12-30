"""Ordinary W134 sample attribution erratum and Ghidra cross-check.
No device access, register writes, firmware build or protected code.
Only known normal input records and ordinary class/source observations.
"""
from pathlib import Path
import hashlib, json, struct, sys
HERE=Path(__file__).resolve().parent
R=HERE.parent
D=R/'DEEPSEEK-STOCK-LAB/whole-firmware/ghidra-output/mouse_cpurad/functions'
DPINS={
 '0x0e07f212.c':'b45323b181aee3940a968657b7ec289fb5b2ff02f12cd21c6b8b21ed5da4aefa',
 '0x0e07eee0.c':'487d909502d202c502b1d7cbe89ddada8280969be6f150e3c3e0f7d85c9f513a',
 '0x0e07ef64.c':'b377439b8d6c77cd3e1aae5c3bba2faddc9d9e01086c34e6961e19a7fff8447d',
 '0x0e06df88.c':'1701e706a491a4bcbd5ebf423bf5a010d452243c05a26a9ba78f052482733cd3',
 '0x23002cbc.c':'431ce55cfa3fae4c7317966e4952734410876afa2042702067f8c9a6a2feed82',
 '0x0e08053c.c':'8505e3cc80869170e0bac5ba6d72e87b142e74cd042c95edaacdd6be273648bb',
 '0x0e080596.c':'f1863192d3ad3615ecad90554862349e792a982eb62bd322ad8035feceaf9d51',
 '0x0e0824a6.c':'f7b7465654856eda19c327c9ddb16a8489753783eaa65f85d9389be51b11c83d',
 '0x23004ea8.c':'a0cce92657fe4ae350ba08193bf1d20f6791c1f6484e89496052bb05f4d386a3',
 '0x23002c5c.c':'ac4aa87335e65aa0cd057e07ca0eab8f19ad9ae3e71acc21638baf2021503ff3',
 '0x0e077294.c':'185b07516d84e6034b0e8fbe29ece3c39912b854bb97fd5cdfbfdc74d51f9a86',
 '0x0e082684.c':'0cbd0719df21540763272103ecd2f697005db8afb4eb8ccf8189c50a7e2ffd5d'}
PINS={
 'W134-LAB/fifo.py':'7bf3c76e5d18efc2b0dd3960953f89f53e9ea8b9fb155dfd614b4daa7ad51899',
 'W134-LAB/README.md':'5b4b3ce550df3c9d6e9a31a62d0bff2e81b64c475f5d7d3bd5901c93937c95a3',
 'W134-LAB/audit134.py':'baca256c3fab26e7a968f7d9b92338296b1639a3c51836a6123c6d1d71f3b78b',
 'W134-LAB/motion.json':'fa754ca24945b5f5ba6e854b18a993a5a48824eccb063b60c734c8d28ed5b2a0',
 'STOCK-ORDINARY-RTOS-PROVENANCE/REPORT.md':'ec095df626b1f37e58259d891c877a0130f474de24a03927c911e0eab04557a2',
 'STOCK-WIRED-LIFECYCLE-DETAIL/evidence.json':'8c146d87cfefea5611f6bcc8262c8ce5dd6e92d84be74f5e7e9f024c6ab4ed4e',
 'STOCK-ORDINARY-USB-PROVENANCE/REPORT.md':'2959002b3cf01b3597350c6ba633baea26a51e896fd011018432ae746c2d0bf1',
 'W157-LAB/evidence.json':'ddcdef3409b2abc800300866200434b5d1c6a1596db4a67a55488aa5fe8b363e',
 'DOT-POST-DEEPSEEK-MOUSE/evidence.json':'9ca4feeb518052ed4999321bc15d01151f437ec914348fa657db79b74e3c490a',
 'W158-LAB/audit158.py':'704e5f71aef7a468eb87b1b8ace896f7585b71f05468d369c00bf8d977180907',
 'STOCK-FUNCTION-MAP-MASTER-V5/master.json':'e4666d75e168f876244e579c7b1bdc46ae3414a65d42f561887027f8a75c2da0',
 'W113-LAB/verify113.py':'250ba5250a0ac5a307c4f28cf5c1243542295abccdc66564a836d68c89326d07',
 '../phase_motion_queue_candidate.py':'92db62ac553d8a7d166a6525d50591bd231278d75581bbd87001ef55768f6975'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for f,h in DPINS.items():assert sha(D/f)==h,f
for f,h in PINS.items():assert sha(R/f)==h,f
sys.path.insert(0,str(R/'W158-LAB'))
from audit158 import Arm,S,pinned,Native,prepare_mode4,q,current,MOTION_TCB,nodes,payload,body,depth
from audit import instructions
from unicorn import UC_HOOK_CODE
def ins(image,begin,n):return [(hex(a),mn,op) for a,mn,op in instructions(image,begin,n)]
def init(image):
 # Actual ordinary native queue setup, stop at its established boot-fixture
 # boundary; do not execute later unknown peripheral setup.
 with Arm(image,layout=S.LAYOUT)as m:
  m.ends.add(0xe07f216);m.run(q.INIT)
  size=m.u32(q.Q+8);capacity=m.u32(q.Q+12)
  start=m.u32(q.Q+16);end=m.u32(q.Q+20)
  assert (size,capacity,end-start)==(4,8,32)
  assert (start,end)==(q.BUF,q.NEXT)
  assert m.u32(q.Q+24)==m.u32(q.Q+28)==start and m.u32(q.Q+32)==0
  return dict(record_bytes=size,slots=capacity,ordinary_native_payload_storage_bytes=end-start,
   empty=True,read_and_write_at_start=True)
def static(w,s):
 j=json.loads((R/'STOCK-FUNCTION-MAP-MASTER-V5/master.json').read_text(encoding='utf-8-sig'))
 wanted={int(p[:-2],16)for p in DPINS}
 mapped={int(e['entry_address'],16):e for e in j['catalogue'] if e['image_role']=='mouse_cpurad' and int(e['entry_address'],16)in wanted}
 assert set(mapped)==wanted
 entries=[dict(entry=hex(addr),aliases=[r['alias'] for r in e['source_records']],
  known_bounded_intervals=e['selected_source_intervals'])for addr,e in mapped.items()]
 qi=ins(s,q.INIT,12)
 assert qi==ins(w,q.INIT,12)
 assert ('0xe07f206','movs','r3, #8')in qi and ('0xe07f208','movs','r2, #4')in qi
 assert ('0xe07f20e','bl','#0xe0855fc')in qi
 # Confirm the *already known* class-ready normal function and SOF callback.
 ready=ins(s,0xe08053c,30)
 assert ready==ins(w,0xe08053c,30)
 assert ('0xe08054c','strb.w','r4, [r0, #0x5a]')in ready
 assert ('0xe080554','strb.w','r3, [r0, #0x58]')in ready
 assert [x for x in ready if x[1]=='bl']==[('0xe080540','bl','#0xe0731a8')]
 assert ins(s,0xe080596,2)==ins(w,0xe080596,2)==[('0xe080596','bx','lr')]
 sof=ins(s,0xe0824a6,14);assert sof==ins(w,0xe0824a6,14)
 assert ('0xe0824b0','bx','r3')in sof
 # Copied code's known application completion wrapper is a tail branch,
 # not independent report completion metadata despite Ghidra duplicated C.
 assert ins(s,0xe08d7c0,4)==ins(w,0xe08d7c0,4)==[('0xe08d7c0','b.w','#0xe08b574')]
 ven=(D/'0x23004ea8.c').read_text(encoding='utf-8-sig')
 core=(D/'0x23002c5c.c').read_text(encoding='utf-8-sig')
 assert 'thunk_FUN_23002c5c(void)'in ven and 'FUN_23002c5c(void)'in core
 # Normal source consumer offsets evidence: length/type/data, not ordinal
 # passed along by type2/3. Other event types are not further pursued.
 c=ins(s,0xe08b5ea,8)
 assert c==ins(w,0xe08b5ea,8)
 assert ('0xe08b5ea','ldrb','r3, [r0, #5]')in c
 assert ('0xe08b5ec','ldrb','r2, [r0, #4]')in c
 # Existing high-level application ordinary known producer+consumer call
 # (no blind matching of other Ghidra functions or synthetic clock).
 ct=(D/'0x23002cbc.c').read_text(encoding='utf-8-sig')
 assert 'FUN_23002a18(uVar3,iVar2 + 6,*(undefined1 *)(iVar2 + 4))'in ct
 assert 'thunk_FUN_0e085e8c(iVar2)'in ct
 return dict(known_Ghidra_entries=entries,actual_native_queue_init=qi,
  known_class_lifecycle_ready_writes=ready,known_generic_SOFTWARE_sof_wrapper=sof,
  registered_mouse_sof_is_noop=True,copied_completion_veneer_is_same_target=True,
  known_source_consumer_length_type_prefix=c,
  automatic_C_init_scope_begins_after_actual_4x8_config=True,
  no_new_verified_sample_identity_or_ready_notification=True)
def trial(w,status):
 # Two distinct ordinary queued XY samples, same ordinary status and valid
 # mode4, then real native worker and ordinary source+USB completion fixture.
 with Arm(w,layout=S.LAYOUT)as m:
  a=Native(m,w);prepare_mode4(m,w);seen=[]
  def observe(u,p,n,_):
   seen.append(dict(token=m.byte(q.SAMPLE),decoded=bytes(m.uc.mem_read(m.reg('r0'),6)).hex()))
  m.add_hook(UC_HOOK_CODE,observe,begin=0xe072d64,end=0xe072d64)
  pairs=((5,-3),(-7,9))
  for x,y in pairs:
   current(m,MOTION_TCB,6);q.produce(m,bytes([status,0xb7])+struct.pack('<hh',x,y))
  assert m.u32(q.Q+32)==2
  queued=bytes(m.uc.mem_read(q.BUF,8))
  assert queued==b''.join(struct.pack('<hh',*xy)for xy in pairs)
  table=m.u32(q.SAMPLE+2)
  nibbles=[(table>>((q.BUF+4*i)&28))&15 for i in range(2)]
  assert nibbles==[5 if status==0xa0 else 7]*2
  reports=[]
  for x,y in pairs:
   current(m,MOTION_TCB,6);m.run(q.THREAD)
   ns=nodes(m);assert len(ns)==1
   b=payload(m,ns[0]);assert b==body(0,x,y)
   reports.append(b.hex());a.drain_source();a.finish();a.close()
  assert [x['token']for x in seen]==nibbles
  assert len(seen)==len(reports)==len(a.results)==2 and not m.u32(q.Q+32)and not depth(m)
  assert seen[0]['decoded']!=seen[1]['decoded'] and reports[0]!=reports[1]
  return dict(ordinary_status=hex(status),queued_two_XY_records=queued.hex(),
   per_slot_status_tokens=nibbles,callback_observation=seen,ordinary_source_reports=reports,
   physical_USB_completion_not_proven=True)
def main():
 w,s=pinned();a=init(s);b=init(w);assert a==b
 st=static(w,s)
 tests=[trial(w,x)for x in (0xa0,0xa8)]
 assert tests[0]['ordinary_source_reports']==tests[1]['ordinary_source_reports']
 assert tests[0]['per_slot_status_tokens']!=tests[1]['per_slot_status_tokens']
 out=dict(pins=PINS,deepseek_pins=DPINS,comparison=st,
   original_ring_native_init=a,W134_ring_native_init=b,normal_W134_two_sample_cases=tests,
   total_native_init_controls=2,total_native_W134_cases=2,unique_token_per_sample=False,
   token_changes_with_ordinary_status_even_if_source_payload_same=True,
   real_device_access=False,physical_SOF_or_latency_or_sensor_exposure_proven=False,firmware_generated=False,
   erratum='STOCK-ORDINARY-RTOS-PROVENANCE/REPORT.md:15 W134 8x10B is wrong; native 8x4 byte XY + per-slot 4-bit status and transient handoff, with no sample ID or timestamp')
 print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__':main()
