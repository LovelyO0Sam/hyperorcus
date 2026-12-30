"""M2: carry complete 6-byte motion samples through native k_msgq.

Factory / beta10 / M1 queue contains eight 4-byte notification words, while
its producer overwrites one global sample. A delayed worker can process the
last sample repeatedly. Use the same 32-byte allocation for five 6-byte
records. No new RAM, GPIO, timings or on-air format. Existing overflow purge
policy remains: no claim of motion retention when the worker stalls >5 samples.
The worker checks a failed wake/get before consuming its own stack snapshot.
"""
from pathlib import Path
from contextlib import contextmanager
import copy,sys,json,itertools
ROOT=Path(__file__).resolve().parent
PRODUCER=0x0e07eee0;THREAD=0x0e07ef64;THREAD_END=0x0e07ef88
INIT=0x0e07f206;INIT_END=0x0e07f212;Q=0x2300de70;BUF=0x2300de98;NEXT=0x2300deb8
SAMPLE=0x2300e04e;CALLBACK=0x2300df70;INPUT=0x23022000
OLD_THREAD=bytes.fromhex('73b5084e084d094c4ff0ff334ff0ff32304601a9fef78cfa2b68002bf4d020469847f1e7')
OLD_INIT=bytes.fromhex('08230422');NEW_INIT=bytes.fromhex('05230622')

def consumer():
    from superlamzu.common import assemble
    data=assemble(['push {r0,r1,r4,r5,r6,lr}','ldr r6,[pc,#0x20]','ldr r5,[pc,#0x20]',
        'loop:','mov.w r3,#-1','mov r2,r3','mov r0,r6','mov r1,sp','bl #0x0e07d494',
        'cmp r0,#0','bne loop','ldr r3,[r5]','cmp r3,#0','beq loop','mov r0,sp','blx r3','b loop'],THREAD)
    assert len(data)==THREAD_END-THREAD and data.hex()=='73b5084e084d4ff0ff331a4630466946fef78efa0028f6d12b68002bf3d068469847f0e7'
    return data

def edits(image,m1):
    from superlamzu.common import assemble
    assert image.get(THREAD,len(OLD_THREAD))==OLD_THREAD and image.get(INIT,4)==OLD_INIT
    assert image.u32(0x0e07ef58)==SAMPLE and image.u32(0x0e07ef60)==Q
    assert image.u32(THREAD_END)==Q and image.u32(THREAD_END+4)==CALLBACK
    pointer=0x0e07ef24 if m1 else 0x0e07ef26
    arg=0x0e07ef30 if m1 else 0x0e07ef32
    assert image.get(pointer,2)==bytes.fromhex('ff23') and image.get(arg,2)==bytes.fromhex('01a9')
    # Preserve the producer's stack-local pointer across the original retry loop;
    # the native DMA buffer remains owned until the decoder returns.
    load=assemble('ldr r3,[pc,#0x30]',pointer);assert len(load)==2
    from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
    ins=next(Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS).disasm(load,pointer))
    assert ins.op_str=='r3, [pc, #0x30]' and ((pointer+4)&~3)+0x30==0x0e07ef58
    return {pointer:load,arg:bytes.fromhex('0199'),THREAD:consumer(),INIT:NEW_INIT}

def patch(image,m1):
    changes=edits(image,m1);im=copy.copy(image);im.mem=dict(image.mem);d=bytearray(image.data)
    for addr,b in changes.items():
        for i,v in enumerate(b):assert addr+i in im.mem;im.mem[addr+i]=v;d[addr+i-im.base]=v
    im.data=bytes(d);return im

@contextmanager
def isolated_motion_queue():
    """Nest after M1 and W1 contexts. No edit to their source or release."""
    from ORCUS import mouse
    import phase_mouse_motion_candidate as M1
    previous=mouse.install;code=M1.new_code;hits=[]
    def modified(im,post):
        from superlamzu.common import assemble
        data=bytearray(code(im,post));a=0x0e07ef24-PRODUCER;b=0x0e07ef30-PRODUCER
        assert data[a:a+2]==b'\xff\x23' and data[b:b+2]==b'\x01\xa9'
        data[a:a+2]=assemble('ldr r3,[pc,#0x30]',PRODUCER+a);data[b:b+2]=b'\x01\x99'
        return bytes(data)
    def install(builder):
        ret=previous(builder)
        assert builder.image.get(THREAD,len(OLD_THREAD))==OLD_THREAD and builder.image.get(INIT,4)==OLD_INIT
        builder.edit(THREAD,consumer(),'M2 native worker consumes its own successful 6-byte message')
        builder.edit(INIT,NEW_INIT,'M2 5x6 native message queue uses existing 32-byte backing')
        hits.append(THREAD);return ret
    M1.new_code=modified;mouse.install=install
    try:yield hits
    finally:M1.new_code=code;mouse.install=previous

def init(c,expected):
    c.ends.add(INIT_END);c.run(INIT);c.ends.remove(INIT_END)
    assert c.u32(Q+8)==expected[0] and c.u32(Q+12)==expected[1]
    assert c.u32(Q+16)==BUF and c.u32(Q+20)==BUF+expected[0]*expected[1] <= NEXT
    assert c.u32(Q+24)==BUF and c.u32(Q+28)==BUF and c.u32(Q+32)==0

def payload(i):
    import struct
    return bytes([0xa0|(8 if i&1 else 0),0xb7])+struct.pack('<hh',i+10,-(i+20))

def decode(data):return bytes([data[0]>>7,(data[0]>>3)&1])+data[2:]

def configure(c,mode,direct,rate):
    from ORCUS import mouse as M,motion
    c.uc.mem_write(0x2300f382,b'\x01');c.uc.mem_write(motion.TRANSPORT,bytes([mode]))
    c.uc.mem_write(M.TICKS,bytes([rate]));c.uc.mem_write(M.MOTION_STATE,bytes([motion.DIRECT if direct else 0]))
    c.put32(CALLBACK,motion.NATIVE_CALLBACK|1)

def produce(c,data):c.uc.mem_write(INPUT,data);c.run(PRODUCER,INPUT,6)

def backlog(old,new,Arm,S):
    from ORCUS import motion
    total=0;old_repeated=0;old_loss=0;full=[]
    for image,modern in ((old,False),(new,True)):
        with Arm(image,layout=S.LAYOUT) as c:
            out=[];c.stub(motion.NATIVE_CALLBACK,effect=lambda a:out.append(bytes(a.uc.mem_read(a.reg('r0'),6))))
            c.ends.add(0x0e07ef86)
            for rate,mode,direct,n in itertools.product((1,2,4,8),(0,1),(0,1),range(1,6)):
                # A busy/nonwaiting worker forces the real fallback queue,
                # including when Direct was enabled for wireless.
                c.uc.mem_write(BUF,b'\x55'*32);c.uc.mem_write(NEXT,b'\xbb'*4)
                init(c,(6,5) if modern else (4,8));configure(c,mode,direct,rate);out.clear()
                want=[]
                for i in range(n):
                    data=payload(i);want.append(decode(data));produce(c,data)
                assert c.u32(Q+32)==n
                if modern:assert bytes(c.uc.mem_read(BUF,6*n))==b''.join(want)
                for _ in range(n):c.run(THREAD)
                assert c.u32(Q+32)==0 and bytes(c.uc.mem_read(NEXT,4))==b'\xbb'*4
                if modern:assert out==want;total+=1
                else:
                    assert out==[want[-1]]*n
                    if n>1:old_loss+=n-1;old_repeated+=n-1
            # Native purge on queue full retains only newest. Explicitly test
            # smaller 5-record depth and wrap/reuse; this is a known tradeoff.
            cap=5 if modern else 8;init(c,(6,5) if modern else (4,8));configure(c,1,0,8);out.clear()
            for i in range(cap+1):produce(c,payload(i))
            assert c.u32(Q+32)==1
            c.run(THREAD);assert out==[decode(payload(cap))] and c.u32(Q+32)==0
            for i in range(24):
                produce(c,payload(i));c.run(THREAD);assert out[-1]==decode(payload(i))
            assert bytes(c.uc.mem_read(NEXT,4))==b'\xbb'*4
            full.append(dict(records=cap,oldest_dropped_on_overflow=cap,latest_retained=True,wrap_cases=24))
    return dict(backlog_scenarios_each=total,old_missing_original_samples=old_loss,old_duplicate_final_samples=old_repeated,
                new_missing_or_duplicate_within_capacity=0,overflow=full,ordinary_direct_fallback_tested=True)

def interleave(image,modern,Arm,S):
    """Real worker dequeues A, SPI completion preempts before callback with B.
    Distinct emulated stacks; no assumption about actual IRQ priority/frequency."""
    from ORCUS import motion
    from unicorn import UC_HOOK_CODE
    with Arm(image,layout=S.LAYOUT) as c:
        out=[];c.stub(motion.NATIVE_CALLBACK,effect=lambda a:out.append(bytes(a.uc.mem_read(a.reg('r0'),6))))
        init(c,(6,5) if modern else (4,8));configure(c,1,0,8);produce(c,payload(0))
        c.setreg('sp',S.LAYOUT.stack);c.setreg('lr',c.stop|1)
        hook=c.uc.hook_add(UC_HOOK_CODE,lambda u,pc,n,_: u.emu_stop(),begin=0x0e07ef7c,end=0x0e07ef7c)
        c.uc.emu_start(THREAD|1,c.stop,count=100000);c.uc.hook_del(hook)
        assert c.reg('pc')==0x0e07ef7c and c.u32(Q+32)==0
        context=c.uc.context_save()
        c.uc.mem_write(INPUT,payload(1));c.setreg('sp',S.LAYOUT.stack-0x8000);c.setreg('lr',c.stop|1);c.setreg('r0',INPUT);c.setreg('r1',6)
        c.uc.emu_start(PRODUCER|1,c.stop,count=100000);assert c.reg('pc')==c.stop and c.u32(Q+32)==1
        c.uc.context_restore(context);c.ends.add(0x0e07ef86)
        c.uc.emu_start(0x0e07ef7d,c.stop,count=100000);assert c.reg('pc')==0x0e07ef86
        assert out==[decode(payload(0 if modern else 1))]
        c.run(THREAD);assert out[-1]==decode(payload(1))
    return [x.hex() for x in out]

def wait_and_error(old,new,Arm,S):
    from ORCUS import mouse as M,motion
    from unicorn.arm_const import UC_ARM_REG_BASEPRI
    rows=[]
    for image,modern in ((old,False),(new,True)):
        with Arm(image,layout=S.LAYOUT) as c:
            # The actual native put uses a blocked thread's destination pointer
            # at TCB+0x10. Stub scheduler ownership only, keep native memcpy.
            tcb=0x23021000;dest=0x23021100;callback=[]
            c.stub(motion.NATIVE_CALLBACK,effect=lambda a:callback.append(bytes(a.uc.mem_read(a.reg('r0'),6))))
            for addr in (0x0e0855e2,0x0e085c28,0x0e085a66):c.stub(addr,value=0)
            def unlock(a):a.uc.reg_write(UC_ARM_REG_BASEPRI,a.reg('r1'));return 0
            c.stub(0x0e07e098,effect=unlock)
            for mode,direct,rate in itertools.product((0,1),(0,1),(1,2,4,8)):
                init(c,(6,5) if modern else (4,8));configure(c,mode,direct,rate)
                c.put32(Q,tcb);c.put32(tcb+0x10,dest);c.uc.mem_write(dest,b'\xcc'*8);callback.clear()
                produce(c,payload(7));inline=(mode==1 and direct)
                assert c.u32(Q+32)==0
                if inline:assert callback==[decode(payload(7))] and bytes(c.uc.mem_read(dest,8))==b'\xcc'*8
                else:
                    assert not callback;want=decode(payload(7))+b'\xcc'*2 if modern else b'\xff\0\0\0'+b'\xcc'*4
                    assert bytes(c.uc.mem_read(dest,8))==want
                assert c.byte(M.MOTION_STATE)==(motion.DIRECT if direct else 0)
            # Simulate a failed blocking get (e.g. purge cancellation), then
            # a successful one. The old worker invokes callback on failed get;
            # the new worker retries and never exposes its stale stack bytes.
            copied=[];c.ends.add(0x0e07ef86);callback.clear();configure(c,1,0,8)
            def get(a):
                copied.append(1)
                if len(copied)==1:return 0xffffffdd
                a.uc.mem_write(a.reg('r1'),decode(payload(8)) if modern else b'\xff\0\0\0');return 0
            c.stub(0x0e07d494,effect=get);c.uc.mem_write(SAMPLE,decode(payload(7)))
            c.run(THREAD)
            assert callback==[decode(payload(8 if modern else 7))]
            assert len(copied)==(2 if modern else 1)
            rows.append(dict(waiter_cases=16,failed_get_ignored=modern,actual_queue_memcpy=True,scheduler_services_stubbed=True))
    return rows

def run():
    sys.path.insert(0,str(ROOT/'bin/source'))
    from ORCUS import build,sensor as S
    from superlamzu.hexfile import Image
    from superlamzu.emulation import Arm
    old=Image(build.OUTPUT/build.FILENAMES['mouse']);new=patch(old,False)
    print(json.dumps(dict(backlog=backlog(old,new,Arm,S),interleave_old=interleave(old,False,Arm,S),
              interleave_new=interleave(new,True,Arm,S),wait_and_error=wait_and_error(old,new,Arm,S)),indent=2))

if __name__=='__main__':run()