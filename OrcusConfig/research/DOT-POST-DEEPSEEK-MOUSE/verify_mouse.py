"""Pinned DeepSeek C cross-check plus normal wheel recovery/decoded flag fixture.
No device or firmware changes. Only named previously verified ordinary functions.
No Ghidra scripts are run; physical boundaries use existing virtual fixtures.
"""
from pathlib import Path
import hashlib, itertools, json, struct, sys
HERE=Path(__file__).resolve().parent
R=HERE.parent
D=R/'DEEPSEEK-STOCK-LAB/whole-firmware/ghidra-output/mouse_cpurad/functions'
DPINS={
 '0x0e07eee0.c':'487d909502d202c502b1d7cbe89ddada8280969be6f150e3c3e0f7d85c9f513a',
 '0x0e07ef64.c':'b377439b8d6c77cd3e1aae5c3bba2faddc9d9e01086c34e6961e19a7fff8447d',
 '0x0e072d64.c':'c2331c4f081a745181e3f19a23b1373bbb94600fdde92cafb53c6d3c595cbb48',
 '0x0e06df88.c':'1701e706a491a4bcbd5ebf423bf5a010d452243c05a26a9ba78f052482733cd3',
 '0x0e06e0d8.c':'ca02565ac4dabd911a2bbf82d28b6a7074f9423de618ee45b42522c646b3f485',
 '0x0e06e9a8.c':'03aca03045476fb75b54a4d722a86aadb0d8939614e3f68c0062e9ea53caf738',
 '0x0e06ea84.c':'b13626df30d5554f883c775ce0c518b42e42793f22cf40c67fadfd15bdcff5a8',
 '0x23002c5c.c':'ac4aa87335e65aa0cd057e07ca0eab8f19ad9ae3e71acc21638baf2021503ff3'}
PINS={
 'STOCK-FUNCTION-MAP-MASTER-V5/master.json':'e4666d75e168f876244e579c7b1bdc46ae3414a65d42f561887027f8a75c2da0',
 'STOCK-WHEEL-IDLE-DETAIL/verify_wheel_idle.py':'7786bfc75b6fa7b70d014959ccc958d32e12110aad0316beec2c133d372c053b',
 'STOCK-WHEEL-IDLE-DETAIL/evidence.json':'6c7be6126201ce37dd3414493e819d2476e18f83658698622599dd1797fd0221',
 'STOCK-SAMPLE-IDENTITY-DETAIL/verify_sample_identity.py':'68b728f79141f082cb1983eba733d8ceb608135461a61348657d5b98db85f042',
 'STOCK-SAMPLE-IDENTITY-DETAIL/evidence.json':'4be13ab4e28c48b4da27d6868165a8a792b53c65b00d137b1abc13d6b52185fd',
 'STOCK-ORDINARY-RTOS-PROVENANCE/evidence.json':'d49d9ee7722c36eaab1cbd55b9fafe1f55a4333d511a97dc8dbabd214e47d236',
 'W158-LAB/audit158.py':'704e5f71aef7a468eb87b1b8ace896f7585b71f05468d369c00bf8d977180907',
 'W154-LAB/evidence.json':'d0c8ea6d54eb942d65b032c15561269a6582c1fd9b492c4c4e407df529abf681'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def pin():
 for p,h in DPINS.items():assert sha(D/p)==h,p
 for p,h in PINS.items():assert sha(R/p)==h,p
pin() # Verify original local audited fixtures before importing.
sys.path.insert(0,str(R/'STOCK-WHEEL-IDLE-DETAIL'))
from verify_wheel_idle import (Arm,S,pinned,Lab,q,current,RF,BUSY_MARK,MOTION_TCB,nodes,payload,body,depth,FLAGS)
from audit import instructions
def source_check(w,s):
 j=json.loads((R/'STOCK-FUNCTION-MAP-MASTER-V5/master.json').read_text(encoding='utf-8-sig'))
 wanted={int(x[:-2],16)for x in DPINS}
 catalogue={int(e['entry_address'],16):e for e in j['catalogue']
            if e['image_role']=='mouse_cpurad' and int(e['entry_address'],16)in wanted}
 assert set(catalogue)==wanted
 rows=[]
 for a,e in catalogue.items():
  spans=[]
  for rg in e['selected_source_intervals']:
   start,end=(int(rg[x],16) for x in ('begin','end_exclusive'))
   spans.append(dict(begin=hex(start),end_exclusive=hex(end),matches_W134=s.get(start,end-start)==w.get(start,end-start)))
  rows.append(dict(entry=hex(a),labels=[x['alias'] for x in e['source_records']],scope=e['scope_type'],ranges=spans))
 # Read only ordinary known data/control instructions, not unseen functions.
 # Actual original source copy has len in r2, which automatic C omitted.
 copy=instructions(s,0xe06e000,0x14)
 assert copy==instructions(w,0xe06e000,0x14)
 copy_text=[(hex(a),mn,op) for a,mn,op in copy]
 assert ('0xe06e002','mov','r2, r5') in copy_text
 assert ('0xe06e006','movhs','r2, #0x10') in copy_text
 assert ('0xe06e00a','strb','r2, [r0, #4]') in copy_text
 assert ('0xe06e010','bl','#0xe0885fc') in copy_text
 c=(D/'0x0e06df88.c').read_text(encoding='utf-8-sig')
 assert 'FUN_0e0885fc(iVar2 + 6,param_2);' in c
 # Actual stock worker does not branch on return from k_msgq_get. W134 changed.
 worker=instructions(s,0xe07ef64,0x24)
 a0=[(hex(a),mn,op)for a,mn,op in worker]
 assert ('0xe07ef78','bl','#0xe07d494') in a0 and ('0xe07ef7c','ldr','r3, [r5]')in a0
 assert s.get(0xe07ef64,0x24)!=w.get(0xe07ef64,0x24)
 # Native ordinary counter/flag gate exact across both types.
 gate=instructions(s,0xe072d64,0x30)
 gt=[(hex(a),mn,op)for a,mn,op in gate]
 assert gt==[(hex(a),mn,op)for a,mn,op in instructions(w,0xe072d64,0x30)]
 assert ('0xe072d7a','beq.w','#0xe072e80')in gt
 return dict(V5_entries=rows,ordinary_copy_length_R2_actual=copy_text,
             ghidra_copy_call_missing_length=True,stock_worker_receive_and_callback_boundary=a0,
             stock_worker_and_W134_differ=True,ordinary_decoded_flag_gate=gt,
             no_unknown_functions_reviewed=True)
def one(image,radio,d,failed):
 with Arm(image,layout=S.LAYOUT)as m:
  # Real original mapped wheel logical phases and ordinary worker. No sensor
  # or device access. Prior Lab is only normal source/transport CPU fixture.
  lab=Lab(image,m,radio,False)
  for p in ([0,1,3,2,0] if d==1 else [0,2,3,1,0]):lab.tick(p)
  expected=lab.signed_pending()
  assert expected==2*d and lab.snap()['decoded_motion_count']==0
  counters=image.u32(0xe072fb0)
  def counts():return struct.unpack('<HH',bytes(m.uc.mem_read(counters,4)))
  baseline=counts();state={'ok':int(not failed)}
  attempts=[]
  if radio:
   def rf(c):
    kind=c.reg('r0');b=bytes(c.uc.mem_read(c.reg('r1'),8))
    lab.rf.append((kind,b.hex()));attempts.append(dict(kind=kind,body=b.hex(),acceptance_fixture=bool(state['ok'])))
    return state['ok']
   m.stub(RF,effect=rf)
  elif failed:m.stub(0xe07ea68,value=0)  # existing ordinary allocation refusal fixture
  def clear(label):
   old=counts();m.put32(BUSY_MARK,0)
   current(m,MOTION_TCB,6)
   # Previously established ordinary SIX BYTE source-data ABI, synthetic
   # raw status bit7 clear and zero XY. No claim about physical delivery.
   q.produce(m,b'\x20\xb7'+bytes(4));m.run(q.THREAD)
   new=counts();assert new==((old[0]+1)&65535,old[1]),(old,new)
   return dict(stage=label,callback_counts_before=list(old),callback_counts_after=list(new),
               wheel_pending=lab.signed_pending(),wheel_flag=bool(m.u32(FLAGS)&2),
               software_source_records=len(nodes(m)),
               external_ordinary_radio_attempts=len(lab.rf))
  observations=[clear('first')]
  if failed:
   assert lab.signed_pending()==expected and bool(m.u32(FLAGS)&2) and not nodes(m)
   if radio:state['ok']=1
   else:m.stubs.pop(0xe07ea68,None)
   observations.append(clear('ordinary_acceptance_restored'))
  assert lab.signed_pending()==0 and not m.u32(FLAGS)&2
  if radio:
   assert len(lab.rf)==1+failed
   assert all(k==8 and int.from_bytes(bytes.fromhex(b)[3:4],'little',signed=True)==expected for k,b in lab.rf)
   assert sum(x['acceptance_fixture'] for x in attempts)==1
   successful_body=lab.rf[-1][1]
   assert not nodes(m)
  else:
   assert len(nodes(m))==1 and payload(m,nodes(m)[0])==body(expected,0,0)
   successful_body=payload(m,nodes(m)[0]).hex()
   lab.a.drain_source();lab.a.finish();lab.a.close()
   assert len(lab.a.results)==1
  n=len(lab.rf);observations.append(clear('following_callback'))
  assert not nodes(m) and not depth(m) and len(lab.rf)==n and lab.signed_pending()==0
  assert counts()==((baseline[0]+2+failed)&65535,baseline[1])
  return dict(transport='wireless'if radio else 'wired',ordinary_wheel_direction=d,
   first_acceptance_refused_fixture=failed,normal_wheel_pending_before_data_callback=expected,
   decoded_status_first_byte_zero=True,observations=observations,accepted_body=successful_body,
   radio_attempts=attempts,physical_delivery_not_proven=True,
   once_only_ordinary_delivery_or_acceptance_after_refusal=True)
def main():
 w,s=pinned();static=source_check(w,s)
 a=[one(s,*x)for x in itertools.product((False,True),(-1,1),(False,True))]
 b=[one(w,*x)for x in itertools.product((False,True),(-1,1),(False,True))]
 assert a==b
 out=dict(scope='new ordinary flag-clear, zero-XY callback and retained wheel; no physical timing',
  deepseek_individual_C_hashes=DPINS,prior_pins=PINS,source_check=static,
  native_cases_per_image=len(a),native_total=len(a)+len(b),stock_W134_ordinary_observations_equal=True,
  cases=a,real_device_access=False,firmware_generated=False,
  true_exposure_lock_proven=False,hardware_callback_delivery_or_sensor_freeze_recovery_proven=False)
 print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__':main()

