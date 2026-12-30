"""W5 ordinary native SPI transmit buffer initialization; no actual device IO.

Exact W4 baseline, in-memory Thumb tests; never opens a real HID, writes
sensor hardware, changes SPI timing/resources, alters protocol or queue.
"""
import copy,struct,itertools,hashlib,json,sys
from contextlib import contextmanager
from phase_receiver_record_init_candidate import ROOT,baselines,isolated_r4,verify as verify_r4
from phase_hid_record_init_candidate import hash_image,SPECS,matrix as usb_matrix,mouse_life,interleave as usb_interleave
from phase_hid_record_init_package import all_edits,HEX
from phase_guard import isolated_patch,probe
from phase_mouse_motion_candidate import isolated_mouse_motion
from phase_wired_stack_candidate import isolated_stack
from phase_receiver_idle_guard import isolated_receiver_guard
from phase_receiver_usb_guard import isolated_usb_guard
from superlamzu.common import assemble,Builder
from superlamzu.emulation import Arm
from superlamzu.hexfile import Image
from superlamzu.verify import patched_image
from ORCUS import sensor as S,mouse as M,wired as W,receiver as R,target as T,build,motion
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK,UC_ARM_REG_APSR
A=0xe06dc90;E=0xe06dc9c;H=0xe087d30
OLD=bytes.fromhex('1e703868224628441af0d7fc')
POOL=bytes.fromhex('c5fe21467f20e5f7c1fe02b010bd')
def bne(a,t):
    # Encode Thumb-2 conditional B T3 using an exact PC-relative offset,
    # then independently disassemble. Keystone's absolute form is not used.
    off=t-a-4;assert off%2==0 and -2**20<=off<2**20
    i=off&((1<<21)-1)
    h1=0xf040|((i>>20)<<10)|((i>>12)&63)
    h2=0x8000|(((i>>18)&1)<<13)|(((i>>19)&1)<<11)|((i>>1)&2047)
    return struct.pack('<HH',h1,h2)
def blocks():
    x=assemble(['cmp r4,#6'],A)+bne(A+2,H)+assemble(['str r6,[r3]','strh r1,[r3,#4]','strb r1,[r3,#6]'],A+6)
    y=assemble(['strb r6,[r3]','adds r0,r3,#1','mov r2,r4','bl #0xe08864a','b.w #0xe06dc9c'],H)
    d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
    assert len(x)==12 and len(y)==14 and list(d.disasm(x,A))[1].op_str==f'#{H:#x}'
    assert list(d.disasm(y,H))[-1].op_str==f'#{E:#x}'
    return x,y
def candidate(m):
    assert m.get(A,12)==OLD and m.get(H,14)==POOL
    x,y=blocks()
    o=copy.copy(m);o.mem=dict(m.mem)
    for p,z in ((A,x),(H,y)):o.mem.update({p+i:v for i,v in enumerate(z)})
    o.data=bytes(o.mem.get(v,255) for v in range(o.base,o.end))
    assert o.mem.keys()==m.mem.keys() and o.entry==m.entry
    return o
def static(m,o):
    assert hash_image(m,T.IMAGES['mouse'])==HEX['mouse']
    assert m.u32(0xe06d954)==0x2fc0e800 and m.u32(0xe06d958)==0x2300bb7c
    assert m.u32(0xe06d960)==0x2300bb78
    assert m.u32(0xe06dc30)==0x2300bb78  # literal, not an executable conditional branch
    d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
    spans=((A,E),(H,H+14))
    refs=[]
    for base,data in [(m.base,m.data)]+[(dst,m.get(src,size)) for src,dst,size in S.LAYOUT.copies]:
        for i in range(0,len(data)-3,2):
            h=int.from_bytes(data[i:i+2],'little')
            if h&0xf800 not in (0xe000,0xf000) and h&0xf000!=0xd000 and h&0xf500!=0xb100:continue
            ins=next(d.disasm(data[i:i+4],base+i,count=1),None)
            if not ins or not ins.mnemonic.startswith(('b','cb')) or '#' not in ins.op_str:continue
            try:dest=int(ins.op_str.split('#')[-1],0)&~1
            except ValueError:continue
            for lo,hi in spans:
                if lo<=dest<hi and not lo<=ins.address<hi:refs.append((ins.address,dest))
        for lo,hi in spans:
            for v in range(lo,hi,2):
                for p in (v,v|1):assert data.find(p.to_bytes(4,'little'))<0,('pointer reference',hex(p),hex(base))
    # 0x0E06DC30 is the verified RX-pointer literal of the native synchronous
    # reader, producing a false CBNZ when blindly disassembling every halfword.
    assert refs==[(0xe06dc30,0xe06dc92)]
    assert list(d.disasm(m.get(0xe06dbee,2),0xe06dbee))[0].op_str=='r5, [pc, #0x40]'
    prev=list(d.disasm(m.get(0xe087d14,28),0xe087d14))
    assert prev[-1].address==0xe087d2e and (prev[-1].mnemonic,prev[-1].op_str)==('bx','ip')
    assert [(i.address,i.mnemonic,i.op_str) for i in d.disasm(m.get(0xe07eff2,8),0xe07eff2)]==[
      (0xe07eff2,'movs','r1, #6'),(0xe07eff4,'movs','r0, #0x16'),(0xe07eff6,'bl','#0xe06dc34')]
    # Radio IRQ/atomic helpers and DMA start are byte-identical; r1 after
    # semaphore exchange is the original zero r8. No new address is touched.
    assert m.get(0xe08046e,14)==o.get(0xe08046e,14)
    diff={a for a,v in m.mem.items() if o.mem[a]!=v}
    assert diff<=set(range(A,E))|set(range(H,H+14))
    return dict(changed_bytes=len(diff),normal_span=hex(A),generic_fallback=hex(H),fallback_bytes=14,
                stock_tx_initial_address='0x2fc0e800',stock_rx_initial_address='0x2fc0e814',
                verified_no_executable_external_interior_entry=True,
                false_branch_literal=hex(0xe06dc30),predecessor_returns_via_bx=True,
                fast_bytes=o.get(A,12).hex(),fallback_code=o.get(H,14).hex())
tx=0x2fc0e800;rx=tx+20;spi=0x5f9a5000
def matrix(im):
 rows=[]
 with Arm(im,layout=S.LAYOUT) as c:
  c.uc.mem_map(spi,4096);c.uc.mem_map(0x2fc0e000,4096)
  c.uc.mem_map(M.TIMER,4096)
  c.put32(0x23006d04,spi);c.put32(0x2300bb7c,tx);c.put32(0x2300bb78,rx)
  c.stub(0xe08042a)
  trace=[];writes=[]
  c.add_hook(UC_HOOK_CODE,lambda u,pc,n,d:trace.append(pc))
  def w(u,a,p,n,v,d):
   if tx-4<=p<tx+44 or spi<=p<spi+4096 or M.TIMER<=p<M.TIMER+4096:writes.append((p,n,v))
  c.add_hook(UC_HOOK_MEM_WRITE,w)
  for n,cmd,ready,busy,pri,rate,trans,phase,ms in itertools.product((0,1,2,5,6,7,19),(0,0x16,0xff),((0,1),(1,0),(1,1)),(0,1),(0,0x20,0x60),(1,2,4,8),(0,1),(0,48),(0,1)):
   c.put32(0x2300bb80,ready[0]);c.put32(0x2300bb84,ready[1]);c.uc.mem_write(0x2300e1f1,bytes([busy]))
   c.uc.mem_write(tx-4,b'\x5a'*48);c.uc.mem_write(spi,bytes(4096));c.uc.mem_write(M.TIMER,bytes(4096))
   c.uc.mem_write(M.TICKS,bytes([rate]));c.uc.mem_write(M.native_lock.TRANSPORT,bytes([trans]))
   c.uc.mem_write(M.TIMER_READY,b'\x01');c.uc.mem_write(M.STATE+W.OFFSET,bytes([phase])+bytes(W.SIZE-1))
   c.uc.mem_write(0x2300f37f,bytes([ms]))
   c.uc.reg_write(UC_ARM_REG_BASEPRI,pri);c.uc.reg_write(UC_ARM_REG_PRIMASK,0)
   for q in range(4,12):c.setreg(f'r{q}',0x12340000+q)
   trace.clear();writes.clear()
   ret=c.run(0xe06dc34,cmd,n)
   assert ret==int(bool(n and not busy and all(ready)))
   assert c.reg('sp')==S.LAYOUT.stack and all(c.reg(f'r{q}')==0x12340000+q for q in range(4,12))
   assert c.uc.reg_read(UC_ARM_REG_BASEPRI)==pri and c.uc.reg_read(UC_ARM_REG_PRIMASK)==0
   assert bytes(c.uc.mem_read(tx-4,48))==(b'\x5a'*4+bytes([cmd&127])+bytes(n)+b'\x5a'*(43-n) if ret else b'\x5a'*48)
   other=tuple(v for v in writes if not tx-4<=v[0]<tx+44)
   # Flatten TX byte writes. Final byte values/order equal per-byte writes.
   flat=tuple((p+i,(v>>(8*i))&255) for p,k,v in writes if tx-4<=p<tx+44 for i in range(k))
   rows.append((ret,bytes(c.uc.mem_read(tx-4,48)),other,flat,bytes(c.uc.mem_read(M.STATE+W.OFFSET,W.SIZE)),
     c.byte(0x2300e1f1),c.u32(0x2300bb80),c.u32(0x2300bb84),c.uc.reg_read(UC_ARM_REG_APSR)&0xf0000000,len(trace),n))
 return rows

def setup(c,init=False):
    c.uc.mem_map(spi,4096);c.uc.mem_map(0x2fc0e000,4096);c.uc.mem_map(M.TIMER,4096)
    c.put32(0x23006d04,spi)
    c.stub(0xe08042a)
    if init:
        for a in (0xe06d76c,0xe080412,0xe080442,0xe075828,0xe0757e4):
            c.stub(a,value=0)
    else:
        c.put32(0x2300bb7c,tx);c.put32(0x2300bb78,rx)
    c.put32(0x2300bb80,1);c.put32(0x2300bb84,1)
    c.uc.mem_write(0x2300e1f1,b'\0')
    c.uc.reg_write(UC_ARM_REG_BASEPRI,0);c.uc.reg_write(UC_ARM_REG_PRIMASK,0)

def lifecycle(im):
    rows=[]
    with Arm(im,layout=S.LAYOUT) as c:
        setup(c,init=True)
        trace=[];events=[]
        c.add_hook(UC_HOOK_CODE,lambda u,pc,n,d:trace.append(pc))
        # Physical GPIO mode/IRQ notification stubs; all native initialization
        # instructions, pointer assignment and semaphore accesses are real.
        c.stub(0xe075858,value=0);c.stub(0xe075398,value=0);c.stub(0xe07d750,value=0)
        c.stub(0xe087d88,value=0)
        conf=0x23022100
        c.put32(0x2300d390,conf);c.put32(conf+0x47,0xe07eee1)
        c.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1)
        c.put32(motion.QUEUE,0x2300b808);c.put32(motion.QUEUE+32,0)
        c.stub(motion.NATIVE_CALLBACK,effect=lambda a:events.append(('direct',bytes(a.uc.mem_read(a.reg('r0'),6)),a.byte(0x2300e1f1))) or 0)
        c.stub(0xe087d84,effect=lambda a:events.append(('thread',bytes(a.uc.mem_read(0x2300e04e,6)),a.byte(0x2300e1f1))) or 0)
        c.stub(0xe07eeb4,value=0)
        c.uc.mem_write(0x2300f382,b'\x01')
        for rate,trans,direct,ms in itertools.product((1,2,4,8),(0,1),(0,1),(0,1)):
            # Real native init sets the aligned static buffer even if prior
            # pointer data is dirty. Repeat it on each lifecycle fixture.
            c.put32(0x2300bb7c,0x12345679);c.put32(0x2300bb78,0x87654321)
            c.put32(0x2300bb80,0);c.put32(0x2300bb84,0)
            c.uc.mem_write(0x2300e1f1,b'\0');c.uc.mem_write(spi,bytes(4096))
            assert c.run(0xe06d820)==1
            assert c.u32(0x2300bb7c)==tx and c.u32(0x2300bb78)==rx
            assert c.u32(0x2300bb80)==c.u32(0x2300bb84)==1
            c.uc.mem_write(M.TICKS,bytes([rate]));c.uc.mem_write(motion.TRANSPORT,bytes([trans]))
            c.uc.mem_write(M.MOTION_STATE,bytes([motion.DIRECT if direct else 0]));c.uc.mem_write(0x2300f37f,bytes([ms]))
            c.uc.mem_write(0x2300f377,b'\xb7\0')
            c.put32(0x2300df78,0);c.put32(0x2300df80,0);c.put32(0x2300df64,0)
            states=[]
            for i in range(3):
                c.uc.mem_write(tx-4,b'\xdd'*48);events.clear();trace.clear()
                # Native motion callback dispatch invokes the actual launch.
                c.run(0xe07efbc)
                assert c.byte(0x2300e1f1)==1 and c.u32(spi+0x740)==7 and c.u32(spi+0x708)==7
                assert bytes(c.uc.mem_read(tx,7))==b'\x16'+bytes(6)
                # A second attempt and spurious IRQ cannot replace the active
                # record before the actual modeled END event.
                assert c.run(0xe06dc34,0x16,6)==0
                c.put32(spi+0x108,0);c.run(0xe06d7a0)
                assert c.byte(0x2300e1f1)==1 and not events
                c.uc.mem_write(rx,bytes([0xab,0x88,i,1,0x80,0xff,0x7f]))
                c.put32(spi+0x108,1);c.run(0xe06d7a0)
                want='direct' if trans and direct else 'thread'
                assert events==[(want,bytes([1,1,1,0x80,0xff,0x7f]),1)]
                assert c.byte(0x2300e1f1)==0 and c.u32(0x2300bb84)==1 and c.u32(spi+0x108)==0
                c.run(0xe06d7a0);assert len(events)==1
                states.append((tuple(events),bytes(c.uc.mem_read(tx-4,48)),bytes(c.uc.mem_read(spi,4096))))
                # Decoder's second burst byte changes the status; set a
                # documented accepted value for the next simulated sample.
                c.uc.mem_write(0x2300f377,b'\xb7\0')
            rows.append(states)
    return rows

def interleavings(im,new):
    rows=[]
    with Arm(im,layout=S.LAYOUT) as c:
        setup(c)
        c.stub(0xe080412,value=0)
        d=0x23022040
        inner=((0xe06dc34,(0x16,6)),(0xe06dabc,(0x7f,0)),(0xe06db2c,(0,d)),(0xe06dbb4,(0x16,d,6)))
        for at,call,pri in itertools.product((A,0xe06dc98 if new else 0xe088654,E),inner,(0,0x20,0x60)):
            c.put32(0x2300bb80,1);c.put32(0x2300bb84,1);c.uc.mem_write(0x2300e1f1,b'\0')
            c.uc.mem_write(tx-4,b'\x66'*48);c.uc.mem_write(spi,bytes(4096))
            c.uc.mem_write(d,b'\x11'*12)
            c.uc.reg_write(UC_ARM_REG_BASEPRI,pri);c.uc.reg_write(UC_ARM_REG_PRIMASK,0)
            assert c.preempt((0xe06dc34,(0x16,6)),call,at)
            assert c.reg('r0')==1 and c.reg('sp')==S.LAYOUT.stack
            assert c.uc.reg_read(UC_ARM_REG_BASEPRI)==pri and c.uc.reg_read(UC_ARM_REG_PRIMASK)==0
            assert c.byte(0x2300e1f1)==1 and c.u32(0x2300bb84)==0
            assert bytes(c.uc.mem_read(d,12))==b'\x11'*12
            assert bytes(c.uc.mem_read(tx,7))==b'\x16'+bytes(6)
            rows.append((bytes(c.uc.mem_read(tx-4,48)),bytes(c.uc.mem_read(spi,4096))))
    return rows

@contextmanager
def isolated_w5():
    original=M.install;hits=[]
    def install(builder):
        result=original(builder)
        before=patched_image(builder);assert (H,H+14) in builder.pools
        after=candidate(before);fast,fallback=blocks()
        assert builder.alloc('w5_spi_tx_original_length_fallback',fallback)==H
        builder.edit(A,fast,'W5 original SPI command/dummy initialization; six-byte fast path, generic fallback')
        assert patched_image(builder).mem==after.mem
        hits.append(1)
        return result
    M.install=install
    try:yield hits
    finally:M.install=original

DIGEST='e46a572263175cc9a934dd80a3f9fdd4cd4a45db97b30d8b04e74d953b2d7647'
R4_DIGEST='62587d6ccdd8dc207bea00d638dc69ad48c29d613a5785040a7f821d60c2e342'
def verify():
    from phase_motion_sync_native_audit import exercise as ms_switch,motion_fixture
    from phase_low_latency_package import full_mouse_irq
    from phase_usb_submit_lifecycle import explore as usb_lifecycle
    from phase_rf_ack_lifecycle import compare as rf_compare
    assert ROOT.resolve().as_posix().lower()=='d:/code/viperv4pro-openconfig/orcusconfig' and __debug__
    previous,prior=verify_r4()
    old=patched_image(previous['mouse']);rr=patched_image(previous['receiver_cpurad'])
    assert (H,H+14) in previous['mouse'].pools
    assert hash_image(rr,T.IMAGES['receiver_cpurad'])==R4_DIGEST
    o=candidate(old);st=static(old,o)
    assert st['changed_bytes']==26 and hash_image(o,T.IMAGES['mouse'])==DIGEST
    a=matrix(old);z=matrix(o)
    assert len(a)==len(z)==12096 and all(i[:-2]==j[:-2] and i[-1]==j[-1] for i,j in zip(a,z))
    assert set(i[-2]-j[-2] for i,j in zip(a,z) if i[0] and i[-1]==6)=={29}
    assert set(i[-2]-j[-2] for i,j in zip(a,z) if i[0] and i[-1]!=6)=={-2}
    assert set(i[-2]-j[-2] for i,j in zip(a,z) if not i[0])=={0}
    life=lifecycle(old);assert life==lifecycle(o)
    ints=interleavings(old,False);assert ints==interleavings(o,True)
    print('W5 genuine SPI init/normal/fallback/motion chains',len(a),len(life),len(ints),flush=True)
    # Build via the existing project source entry; preserve mouse feature set,
    # and keep R4 & unchanged stock receiver CPUAPP byte-exact.
    rxbase=Image(build.OUTPUT/build.FILENAMES['receiver_cpurad'])
    with isolated_patch(Builder),isolated_mouse_motion(),isolated_stack(Builder),isolated_receiver_guard(rxbase),isolated_usb_guard(),all_edits(),isolated_r4(),isolated_w5() as hits:
        builders,report=build._candidate()
    assert hits==[1] and patched_image(builders['mouse']).mem==o.mem
    assert patched_image(builders['receiver_cpurad']).mem==rr.mem and not builders['receiver_cpuapp'].changes
    # Original V3 GUI's native MS paths same; no command, values, protocol
    # or device changes, and normal read path stays shorter under ON/OFF.
    ms=ms_switch(old);assert ms==ms_switch(o) and len(ms)==360
    o1=motion_fixture(old);o2=motion_fixture(o)
    assert len(o1)==len(o2)==36 and all(a[:2]==b[:2] and a[2]-b[2]==29 and a[3]==b[3] for a,b in zip(o1,o2))
    cases=[(t,x,y,ds,dp,True,0) for t in (1,2,4,8) for x,y in ((0,0),(65535,65535),(65534,65535),(0,65535)) for ds in (0,1,2,7) for dp in (0,1,2,7)]
    cases += [(t,65535,65535,ds,dp,enable,transport) for t in (1,2,4,8) for ds,dp in ((1,1),(2,1),(1,2),(0,0)) for enable,transport in ((False,0),(True,1))]
    assert probe(old,cases,M,W,S,Arm)==probe(o,cases,M,W,S,Arm)
    p=SPECS['mouse'];a1,c1=usb_matrix(old,p);a2,c2=usb_matrix(o,p);assert a1==a2 and c1==c2
    u=mouse_life(old,p);assert u==mouse_life(o,p)
    ip=usb_interleave(old,p,True);assert ip==usb_interleave(o,p,True)
    q=usb_lifecycle(old,True);assert q==usb_lifecycle(o,True)
    irq=full_mouse_irq(old,o,S,M,Arm)
    rf=rf_compare(rr,old,rr,o,R,S,Arm)
    validation=dict(static=st,mouse_hex_sha256=DIGEST,receiver_R4_unchanged=True,
        direct_native_start_cases_each=len(a),fixed_length_savings_instructions=29,
        fixed_length_cases_each=sum(bool(v[0] and v[-1]==6) for v in a),
        fallback_success_cases_each=sum(bool(v[0] and v[-1]!=6) for v in a),
        fallback_extra_instructions=2,rejected_path_instruction_change=0,
        actual_native_motion_driver_init_lifecycle_cases_each=len(life),actual_motion_bursts_each=len(life)*3,
        controlled_nested_attempt_cases_each=len(ints),native_motion_sync_cases_each=len(ms),
        native_motion_sync_synthetic_read_cases_each=len(o1),wired_freshness_guard_cases_each=len(cases),
        usb_report_cases_each=len(a1),usb_failure_lifecycle_cases_each=len(u),usb_report_interleavings_each=len(ip),
        usb_submit_driver_cases_each=len(q[0]),usb_reconnect_chains_each=len(q[1]),usb_driver_interleavings_each=len(q[2]),
        irq_regression=irq,rf_confirmed=rf,existing_full_firmware=report['verification'],
        prior_r4_unit_tests=prior['unit_tests'],hardware_measured=False,physical_flash_tested=False)
    return builders,validation
if __name__=='__main__':
    _,validation=verify()
    print(json.dumps(validation,indent=2))

