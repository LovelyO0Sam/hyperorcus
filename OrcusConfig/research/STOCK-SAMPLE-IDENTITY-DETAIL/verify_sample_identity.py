"""Ordinary decoded sample identity and source-retry contract.
Known native ordinary virtual CPU paths only; no device/physical MMIO or firmware writes.
No new timing or sensor-register assumptions, no malformed short reads.
"""
from pathlib import Path
import sys,struct,json,hashlib,itertools
HERE=Path(__file__).resolve().parent
R=HERE.parent
ROOT=R.parent
PINS={
'research/STOCK-FUNCTION-MAP-MOUSE/functions.json':'5c3e4124dd13c3c7623a2cffbbbb26deafbb39351156b5cd3f41daae15f941aa',
'research/STOCK-WHEEL-IDLE-DETAIL/verify_wheel_idle.py':'7786bfc75b6fa7b70d014959ccc958d32e12110aad0316beec2c133d372c053b',
'research/STOCK-WHEEL-IDLE-DETAIL/evidence.json':'6c7be6126201ce37dd3414493e819d2476e18f83658698622599dd1797fd0221',
'research/W145-LAB/audit.py':'32f4c7486e81ab2dd1bb6c3297c1f2822edc5e032c8e4d1a2bd70fe8b095c0d5',
'research/W152-LAB/audit152.py':'4bfdbbce8e54f16e1b42847361277a177984a0256c98cc4309d8cec7c9d9d13e',
'research/W154-LAB/audit154.py':'8a70f097025f960aeb8b6b81a68b5e8cbc9e40a56e32bd46e3ad9bde5ff8350c',
'research/W158-LAB/audit158.py':'704e5f71aef7a468eb87b1b8ace896f7585b71f05468d369c00bf8d977180907',
'research/W157-LAB/evidence.json':'ddcdef3409b2abc800300866200434b5d1c6a1596db4a67a55488aa5fe8b363e',
'research/W113-LAB/REPORT.md':'eef9361c01cf76e4cfcac2de90c90ad9cfef2cacc6571974d609048bdc9f8953',
'research/W134-LAB/fifo.py':'7bf3c76e5d18efc2b0dd3960953f89f53e9ea8b9fb155dfd614b4daa7ad51899',
'phase_motion_queue_candidate.py':'92db62ac553d8a7d166a6525d50591bd231278d75581bbd87001ef55768f6975'}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for p,h in PINS.items():assert sha(ROOT/p)==h,p
sys.path.insert(0,str(R/'STOCK-WHEEL-IDLE-DETAIL'))
from verify_wheel_idle import Arm,S,pinned,Native,prepare_mode4,current,MOTION_TCB,q,nodes,payload,body,depth
from audit import PENDING_XY,FLAGS
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_READ
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB
CB=0xe072d64
SIDE=0x2300f377
COUNTERS=0x2300e030
POST=(0xe06a0a4,0xe06a0dc)
ALLOC=0xe07ea68
def cb_data(s,x,y,byte1=0xb7):return bytes([s,byte1])+struct.pack('<hh',x,y)
def counters(m):return tuple(struct.unpack('<HH',m.uc.mem_read(COUNTERS,4)))
def delta(a,b):return tuple((y-x)&0xffff for x,y in zip(a,b))
def pending(m):return bytes(m.uc.mem_read(PENDING_XY,4))
def side(m):return bytes(m.uc.mem_read(SIDE,2))
def static(stock,new):
    rows=[]
    ds=Cs(CS_ARCH_ARM,CS_MODE_THUMB)
    for a,n,name in ((q.PRODUCER,0x2a,'existing normal producer guard and shared side-byte store'),
                    (CB,0x30,'existing normal callback aggregate counters and motion-valid gate')):
        b=stock.get(a,n);assert b==new.get(a,n)
        rows.append(dict(address=hex(a),compared_span_not_function_length=n,sha256=hashlib.sha256(b).hexdigest(),
          name=name,grade='N+',existing_entry_evidence_upgrade_only=True))
    # Only known literal data of these previously verified ordinary paths.
    for a,x in ((0xe07ef50,SIDE),(0xe07ef54,SIDE+1),(0xe072fb0,COUNTERS)):
        assert stock.u32(a)==new.u32(a)==x
    b=stock.get(q.PRODUCER,0x2a)
    ins={i.address:(i.mnemonic,i.op_str)for i in ds.disasm(b,q.PRODUCER)}
    assert ins[0xe07eeec]==('cbz','r1, #0xe07ef3a')
    assert ins[0xe07eef6]==('ldrb','r2, [r4, #1]') and ins[0xe07eefc]==('strb','r2, [r3]')
    assert ins[0xe07ef00]==('mvn.w','r3, r2, lsr #5') and ins[0xe07ef08]==('strb','r3, [r1]')
    ins={i.address:(i.mnemonic,i.op_str)for i in ds.disasm(stock.get(CB,0x30),CB)}
    assert ins[0xe072d74]==('strh','r3, [r2]')
    assert ins[0xe072d76]==('ldrb','r3, [r0]') and ins[0xe072d7a]==('beq.w','#0xe072e80')
    assert ins[0xe072d86]==('strh','r3, [r2, #2]')
    return dict(compared_existing_entries=rows,new_independent_function_entries=0,stock_W134_same_selected_spans=True,
        ordinary_data_anchors=[dict(address=hex(SIDE),role='latest producer-admitted raw byte1, shared outside per-record callback ABI'),
           dict(address=hex(SIDE+1),role='latest raw byte0 bit5 inverted, shared outside per-record callback ABI'),
           dict(address=hex(COUNTERS),role='16-bit ordinary callback-entry and motion-valid-branch counters')],
        physical_sensor_status_semantics_proven=False,
        decoded_flags='ordinary record byte0=raw[0]>>7; byte1=(raw[0]>>3)&1; XY=raw[2:6]',
        no_payload_guard='zero length checks before reads of raw buffer; no assertion lower hardware emits zero length')
class Observer:
    def __init__(self,m):
        self.m=m;self.callbacks=[];self.posts=[]
        m.add_hook(UC_HOOK_CODE,self.record,begin=CB,end=CB)
        for p in POST:m.stub(p,effect=lambda c,p=p:self.posts.append(hex(p))or 0)
    def record(self,u,p,n,_):
        m=self.m;self.callbacks.append(dict(decoded=bytes(m.uc.mem_read(m.reg('r0'),6)).hex(),side_bytes_at_callback=side(m).hex()))
    def produce(self,raw,take=True):
        m=self.m;current(m,MOTION_TCB,6);q.produce(m,raw)
        if take:m.run(q.THREAD)
def source_retry(image):
    rows=[]
    for (x,y),status in itertools.product(((5,-3),(-7,9)),(0,0x08,0x80,0x88)):
        with Arm(image,layout=S.LAYOUT)as m:
            a=Native(m,image);prepare_mode4(m,image);o=Observer(m)
            base=counters(m);refusals=[]
            orig=m.stubs.get(ALLOC)
            # Explicit existing ordinary source allocator NULL/refusal boundary (see W158).
            m.stub(ALLOC,effect=lambda c:refusals.append(1)or 0)
            first=cb_data(0xa0,x,y)
            o.produce(first)
            c1=counters(m);saved=pending(m)
            assert saved==struct.pack('<hh',y,x) and delta(base,c1)==(1,1)
            assert len(refusals)==1 and len(o.callbacks)==1 and not nodes(m) and not depth(m)
            assert o.callbacks[-1]['decoded']==q.decode(first).hex()
            # No subsequent data callback / zero-length producer guard on an otherwise valid local buffer.
            # Do not synthesize a short read, malformed buffer or actual SPI completion/error.
            if orig is None:m.stubs.pop(ALLOC)
            else:m.stubs[ALLOC]=orig
            no_reads=[]
            m.add_hook(UC_HOOK_MEM_READ,lambda u,k,p,n,v,_:no_reads.append((p,n)),begin=q.INPUT,end=q.INPUT+5)
            m.uc.mem_write(q.INPUT,first)
            side0=side(m);snapshot=bytes(m.uc.mem_read(q.SAMPLE,6))
            m.run(q.PRODUCER,q.INPUT,0)
            assert not no_reads and m.u32(q.Q+32)==0 and side(m)==side0 and bytes(m.uc.mem_read(q.SAMPLE,6))==snapshot
            assert counters(m)==c1 and pending(m)==saved and len(o.callbacks)==1 and not nodes(m)
            # First later ordinary completed data sample contains zero XY, not a new relative movement.
            # Both motion-valid flag alternatives, and the ordinary second flag choices already tested
            # in W134's prior per-record ABI; helpers remain opaque fixture boundaries.
            zero=cb_data(status,0,0)
            o.produce(zero)
            c2=counters(m);dd=(1,status>>7)
            assert delta(c1,c2)==dd
            want=q.decode(zero).hex();assert o.callbacks[-1]['decoded']==want
            assert o.posts[-1]==hex(POST[0]if status&8 else POST[1])
            ns=nodes(m);expected=body(0,x,y).hex()
            assert len(ns)==1 and payload(m,ns[0]).hex()==expected and pending(m)==bytes(4) and m.u32(FLAGS)==0
            a.drain_source();assert depth(m)==1 and a.accepted()[1]==expected
            result=a.finish();assert result['payload_at_completion_boundary']==expected
            # Same later zero XY sample with no remaining pending: count callback, send nothing.
            o.produce(zero)
            c3=counters(m);assert delta(c2,c3)==dd
            assert len(o.callbacks)==3 and not nodes(m) and pending(m)==bytes(4)
            a.close();assert len(a.results)==1 and len(o.posts)==3
            rows.append(dict(original_movement=[x,y],later_zero_source_flag_pair=list(q.decode(zero)[:2]),
                initial_explicit_source_refusal=True,pending_after_refusal=saved.hex(),callback_counter_delta_first=[1,1],
                no_payload_gate=dict(cpu_data_reads=0,new_callbacks=0,queue_depth=0,pending_unchanged=True),
                callback_counter_delta_zero=list(dd),existing_opaque_post_status_boundary=hex(POST[0]if status&8 else POST[1]),
                zero_callback_publishes_retained_ordinary_source=expected,ordinary_software_completion_payload=result['payload_at_completion_boundary'],
                next_zero_callback_posts_no_source=True,final_callbacks=3,final_software_reports=1))
    return rows
def side_ownership(image,modern):
    with Arm(image,layout=S.LAYOUT)as m:
        a=Native(m,image);prepare_mode4(m,image);o=Observer(m)
        base=counters(m);seen_side=[]
        # Already established ordinary status examples; neither physical register semantics nor
        # a hidden acquisition identifier is inferred from either byte.
        aa=cb_data(0xa0,5,-3,0xb7);bb=cb_data(0x80,-7,9,0x00)
        for b in (aa,bb):
            o.produce(b,take=False);seen_side.append(side(m).hex())
        assert seen_side==['b700','0001'] and m.u32(q.Q+32)==2
        assert counters(m)==base and not o.callbacks
        cpu_side_reads=[]
        m.add_hook(UC_HOOK_MEM_READ,lambda u,k,p,n,v,_:cpu_side_reads.append((hex(m.reg('pc')),hex(p),n)),begin=SIDE,end=SIDE+1)
        m.run(q.THREAD);m.run(q.THREAD)
        want=[q.decode(aa).hex(),q.decode(bb).hex()] if modern else [q.decode(bb).hex()]*2
        assert [r['decoded']for r in o.callbacks]==want
        assert [r['side_bytes_at_callback']for r in o.callbacks]==['0001','0001']
        assert not cpu_side_reads and delta(base,counters(m))==(2,2)
        observed_sources=[payload(m,n).hex()for n in nodes(m)]
        expect=[body(0,5,-3).hex(),body(0,-7,9).hex()] if modern else [body(0,-7,9).hex()]*2
        assert observed_sources==expect
        a.drain_source()
        while m.u32(a.ep):a.finish()
        a.close();assert [r['payload_at_completion_boundary']for r in a.results]==expect
        return dict(callbacks=o.callbacks,published_sources=observed_sources,
          earlier_side_status=seen_side[0],later_side_status=seen_side[1],native_callback_side_cpu_reads=0,
          callback_counter_deltas=[2,2],ordinary_queue_never_full=True,
          same_side_data_at_both_callbacks=True,physical_side_status_meaning_unknown=True,
          ordinary_software_report_completion_order=expect)
def main():
    # Existing pinned() order is (W134, stock), not the reverse.
    im,stock=pinned();a=source_retry(stock);b=source_retry(im);assert a==b and len(a)==8
    print(json.dumps(dict(scope='ordinary wired mode4 data-only CPU fixture; no device/physical MMIO, no firmware output',
      source_pins=PINS,static=static(stock,im),ordinary_retry_cases_per_image=len(a),
      stock_W134_retry_results_identical=True,retry_cases=a,
      side_identity_native_controls=dict(stock=side_ownership(stock,False),W134=side_ownership(im,True)),
      physical_exposure_or_SPI_launch_identity_proven=False,
      unique_acquisition_id_known_in_ordinary_callback_data=False,
      zero_length_lower_physical_reachability_proven=False,
      no_callback_does_not_imply_physical_stall=True,
      statuses_are_observed_software_flags_not_sensor_register_semantics=True,
      zero_xy_with_motion_valid_flag_zero_can_publish_existing_pending=True,
      hardware_tested=False,device_access=False,firmware_generated=False),indent=2,ensure_ascii=True))
if __name__=='__main__':main()

