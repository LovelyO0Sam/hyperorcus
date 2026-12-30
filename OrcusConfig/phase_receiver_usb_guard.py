"""R2 USB queue rejection guard. Offline only; no device APIs.

The native queue's length rejection skips the BASEPRI restore. Redirect its
existing BLS to the existing full-queue rejection restore, preserving result,
queue, transport, and the entire normal path. This does not change USB size
validation or claim the exceptional path occurs in healthy devices.
"""
import copy,sys,itertools,json
from contextlib import contextmanager
from pathlib import Path
ROOT=Path(__file__).resolve().parent
SITE=0x23001bfc; FLASH=0x0e0c3f18; ENTRY=0x23001bc0; INIT=0x0e0b2b28
BAD=bytes.fromhex('f9d9'); GOOD=bytes.fromhex('f5d9'); RESTORE=0x23001bea
Q=0x23006b18; STRIDE=640; PAYLOAD=0x23020000

def verify_preimage(image):
    from ORCUS import receiver as R
    from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
    md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
    assert R.flash_source(SITE)==FLASH and image.get(FLASH,2)==BAD
    for raw,dest in ((BAD,0x23001bf2),(GOOD,RESTORE)):
        i=next(md.disasm(raw,SITE));assert i.mnemonic=='bls' and int(i.op_str[1:],0)==dest
    ins=list(md.disasm(image.get(R.flash_source(RESTORE),14),RESTORE))
    assert [(i.address,i.mnemonic,i.op_str) for i in ins[:4]]==[
        (RESTORE,'msr','basepri, r8'),(RESTORE+4,'isb','sy'),
        (RESTORE+8,'movs','r0, #0'),(RESTORE+10,'pop.w','{r3, r4, r5, r6, r7, r8, sb, sl, fp, pc}')]
    # The target is the existing full-queue path, not reclaimed code.
    assert image.get(R.flash_source(0x23001bf8),6)[-2:]==BAD

def patch(image):
    verify_preimage(image)
    result=copy.copy(image);result.mem=dict(image.mem);result.mem[FLASH]=GOOD[0]
    data=bytearray(image.data);data[FLASH-image.base]=GOOD[0];result.data=bytes(data)
    assert result.get(FLASH,2)==GOOD
    return result

@contextmanager
def isolated_usb_guard():
    from ORCUS import receiver_abs
    original=receiver_abs.install; hits=[]
    def install(builder):
        original(builder);verify_preimage(builder.image)
        builder.edit(SITE,GOOD,'R2 USB queue size rejection restores BASEPRI');hits.append(FLASH)
    receiver_abs.install=install
    try:yield hits
    finally:receiver_abs.install=original

def direct(old,new,Arm,R):
    from unicorn.arm_const import UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK
    from unicorn import UC_HOOK_CODE
    cases=list(itertools.product((2,4),(0,0x20,0x40,0x60,0x80,0xa0,0xc0,0xe0),(0,1),
            (0,16,17,24,25),(0,1,15,16,17,23,24,25),((0,1,0,0),(0,0,24,23),(1,0,0,0))))
    # Only queue 2/4 are called by the native adapter. Non-stock capacities
    # exercise fault states, not configuration options. Length24 acceptance
    # remains native behavior; real callers send 16, not 24.
    result=[]
    for image in (old,new):
        rows=[]
        with Arm(image,layout=R.LAYOUT) as c:
            trace=[];c.add_hook(UC_HOOK_CODE,lambda u,pc,n,_:trace.append(pc))
            c.uc.mem_write(PAYLOAD,bytes(range(64)))
            for idx,pri,pm,cap,size,state in cases:
                full,empty,wr,rd=state;q=Q+idx*STRIDE
                c.uc.mem_write(q-4,b'\xaa'*4+bytes([full,empty,wr,rd,25,cap])+bytes(634)+b'\xbb'*4)
                c.uc.reg_write(UC_ARM_REG_BASEPRI,pri);c.uc.reg_write(UC_ARM_REG_PRIMASK,pm)
                saved={f'r{i}':0xa500+i for i in range(4,12)}
                for reg,v in saved.items():c.setreg(reg,v)
                trace.clear();c.run(ENTRY,idx,PAYLOAD,size)
                observed=(c.reg('r0'),bytes(c.uc.mem_read(q-4,648)),c.uc.reg_read(UC_ARM_REG_BASEPRI),
                          c.uc.reg_read(UC_ARM_REG_PRIMASK),trace.copy())
                assert [c.reg(r) for r in saved]==list(saved.values()) and c.reg('sp')==R.LAYOUT.stack
                assert observed[3]==pm
                assert observed[0]==int(not full and size!=0 and size<cap)
                rows.append(observed)
            # Null-pointer rejection before masking must also preserve both masks.
            c.uc.reg_write(UC_ARM_REG_BASEPRI,0x80);c.uc.reg_write(UC_ARM_REG_PRIMASK,1)
            c.run(ENTRY,2,0,16);assert c.reg('r0')==0
            assert c.uc.reg_read(UC_ARM_REG_BASEPRI)==0x80 and c.uc.reg_read(UC_ARM_REG_PRIMASK)==1
        result.append(rows)
    leaks=reject=normal=0
    for test,a,b in zip(cases,*result):
        idx,pri,pm,cap,size,state=test;full,_,_,_=state
        assert a[:2]==b[:2] and a[3]==b[3] and b[2]==pri
        is_reject=not full and size!=0 and size>=cap
        if is_reject:
            reject+=1;leaks+=a[2]!=pri
            assert RESTORE not in a[4] and RESTORE in b[4]
            assert len(b[4])==len(a[4])+2
        else:
            normal+=1;assert a==b
    assert leaks>0
    return dict(cases=len(cases),length_rejection_cases=reject,old_mask_leaks=leaks,new_mask_leaks=0,
                all_other_traces_identical=normal,added_normal_instructions=0,normal_payload_unchanged=True,
                cpurad_only=True,real_peripheral_timing=False)

def adapter(old,new,Arm,R):
    """Actual native USB producer and real queue init/write, with only a
    scheduler notification stub. All native caller writes are 16 bytes."""
    from unicorn.arm_const import UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK
    from unicorn import UC_HOOK_CODE
    results=[]
    for im in (old,new):
        rows=[]
        with Arm(im,layout=R.LAYOUT) as c:
            trace=[];c.add_hook(UC_HOOK_CODE,lambda u,pc,n,_: trace.append(pc))
            c.stub(0x23003980,value=0)
            c.uc.mem_write(PAYLOAD,bytes(range(64)))
            for rate,pri,idx,cap,full in itertools.product((16,32,64,128),(0,0x80),(2,4),(0,25),(0,1)):
                c.uc.mem_write(0x23004443,bytes([rate]));q=Q+idx*STRIDE
                c.uc.mem_write(q,bytes(STRIDE));c.run(INIT,idx)
                assert bytes(c.uc.mem_read(q,6))==bytes([0,1,0,0,25,25])
                c.uc.mem_write(q+5,bytes([cap]));c.uc.mem_write(q,bytes([full]))
                c.uc.reg_write(UC_ARM_REG_BASEPRI,pri);c.uc.reg_write(UC_ARM_REG_PRIMASK,0)
                trace.clear();c.run(0x230018bc,idx,PAYLOAD,8)
                got=(c.reg('r0'),bytes(c.uc.mem_read(q,STRIDE)),c.uc.reg_read(UC_ARM_REG_BASEPRI),trace.copy())
                assert got[0]==int(cap==25 and not full)
                if got[0]:assert got[1][12]==16
                rows.append((rate,pri,idx,cap,full,got))
        results.append(rows)
    repaired=0
    for x,y in zip(*results):
        assert x[:5]==y[:5];_,pri,idx,cap,full=x[:5];a,b=x[5],y[5]
        assert a[:2]==b[:2] and b[2]==pri
        if cap==0 and not full:assert a[2]==0x60 and RESTORE in b[3];repaired+=1
        else:assert a==b
    return dict(cases=len(results[0]),exceptional_repaired=repaired,rate_codes=[16,32,64,128],
                actual_usb_adapter_and_queue_init=True,scheduler_notification_stubbed=True,
                physical_usb_submit_unverified=True)

def run():
    sys.path.insert(0,str(ROOT/'bin/source'))
    from ORCUS import build,target,receiver as R
    from superlamzu.hexfile import Image
    from superlamzu.emulation import Arm
    for image in (Image(target.IMAGES['receiver_cpurad'].path),Image(build.OUTPUT/build.FILENAMES['receiver_cpurad'])):
        new=patch(image);print(json.dumps(dict(image=image.path.name,direct=direct(image,new,Arm,R),adapter=adapter(image,new,Arm,R)),indent=2))

if __name__=='__main__':run()