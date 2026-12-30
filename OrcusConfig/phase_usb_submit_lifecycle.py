"""W2 normal USB staging experiment: real native HID driver and lifecycle.
Offline only. No device IO, no firmware output. Driver allocation/enqueue and
hardware attach/detach are explicit fixtures; real transfer timing is not modeled.
"""
import itertools,json
from phase_usb_submit_copy_candidate import (old_image,candidate,setup,Arm,S,FIRST,DONE,Q,BUSY,SCRATCH,STABLE)

CLASS=0x0e088e98
CLASS_DATA=0x2300d5c8
CONFIG=0x23006ff4
DEVICE=0x2300946c
MODE=0x2300e6fd
CONNECTED=0x2300e6fc
LIFE=0x0e0733ac
MESSAGE=0x230201f0
DESCRIPTOR=0x23020080
QUEUE=0x23020000
CALLBACK_TABLE=0x0e089754
REGISTER=0x0e08271e
COMPLETE=0x23004ea8
API=0x0e082684
ALLOC=0x0e075e98
ENQUEUE=0x0e082bac
FREE=0x0e075f94

class Fixture:
    def __init__(self,c):
        self.c=c; self.events=[];self.speed=1;self.result='ok';self.pending=[]
        c.stub(0x0e081632,effect=lambda a:self.speed)
        c.stub(ALLOC,effect=self.alloc)
        c.stub(0x0e0816f2,value=0)
        c.stub(ENQUEUE,effect=self.enqueue)
        c.stub(FREE,effect=self.free)
        for addr in (0x0e0817b6,0x0e08175a,0x0e070084,0x0e070018,0x0e0700dc,0x0e06d734,0x0e06d6f8):
            c.stub(addr,effect=lambda a,p=addr:self.native_event(p))
        self.source=[]
        from unicorn import UC_HOOK_CODE
        c.add_hook(UC_HOOK_CODE,self.trace)
    def trace(self,u,p,n,d):
        if p==0x0e06ea84:
            a=self.c.reg('r0')
            self.source.append((a,self.c.reg('r1')))
        if p==API:
            assert self.c.reg('r0')==CLASS
            assert self.c.reg('r2')==STABLE and self.c.reg('r1')==8
    def native_event(self,p):
        self.events.append(('hardware-boundary',p))
        # Model cancellation ownership at successful native driver-disable;
        # the fixture deliberately does not emulate physical USB cancellation.
        if p==0x0e0817b6:self.pending.clear()
        return 0
    def alloc(self,a):
        self.events.append(('allocate',a.reg('r0'),a.reg('r1')))
        if self.result=='allocfail':return 0
        assert len(self.pending)<1,('more than one active descriptor',self.pending)
        a.uc.mem_write(DESCRIPTOR,bytes(32))
        a.uc.mem_write(DESCRIPTOR+8,b'\x01')
        return DESCRIPTOR
    def enqueue(self,a):
        p=a.reg('r1')
        assert p==DESCRIPTOR
        assert a.u32(p+0xc)==STABLE and a.u32(p+0x14)==STABLE
        assert bytes(a.uc.mem_read(p+0x10,4))==b'\x08\x00\x08\x00'
        data=bytes(a.uc.mem_read(STABLE,8))
        self.events.append(('enqueue',a.reg('r0'),p,a.byte(p+0x18),data.hex(),self.result))
        if self.result=='enqueuefail':return 0xfffffff4
        self.pending.append((p,data))
        return 0
    def free(self,a):
        assert a.reg('r0')==DESCRIPTOR
        self.events.append(('free',a.reg('r0')))
        return 0
    def reset(self,busy,n,mode,start=0,speed=1,result='ok',active=True):
        c=self.c
        setup(c,busy,n,mode,start)
        c.uc.mem_write(QUEUE,bytes(0x200))
        c.uc.mem_write(CLASS_DATA,bytes(0x50))
        c.put32(0x23006db4,CLASS)
        c.put32(CONFIG+4,DEVICE)
        c.put32(0x2300d39c,DEVICE)
        c.uc.mem_write(CONNECTED,b'\x01')
        # Execute actual stock HID class callback registration with its
        # original descriptor pointer and callback table.
        assert c.run(REGISTER,CLASS,0x0e08a09f,0x5b,CALLBACK_TABLE)==0
        assert c.u32(CLASS_DATA+4)==CALLBACK_TABLE
        assert c.u32(CALLBACK_TABLE+0x18)==COMPLETE|1
        c.put32(CLASS_DATA+0x10,int(active))
        c.put32(QUEUE+0x18,1)
        # Set registered table +0x18 nonzero (real table contains completion).
        assert c.u32(c.u32(CLASS_DATA+4)+0x18)==COMPLETE|1
        self.speed=speed;self.result=result
        self.events.clear();self.pending.clear();self.source.clear()
    def capture(self,ret=0):
        c=self.c
        return (ret,c.u32(BUSY),c.byte(MODE),c.byte(CONNECTED),c.reg('basepri'),
                bytes(c.uc.mem_read(Q,640)),bytes(c.uc.mem_read(STABLE,8)),
                bytes(c.uc.mem_read(DESCRIPTOR,32)),tuple(self.events),tuple(self.pending))
    def consume(self):
        c=self.c
        assert len(self.pending)==1
        p,data=self.pending.pop()
        # Descriptor survives originating caller's frame lifetime. Overwrite
        # the former stack snapshot after return and test retained data.
        c.uc.mem_write(S.LAYOUT.stack-40,b'\xda'*32)
        assert a_ptr(c,p)==STABLE
        assert bytes(c.uc.mem_read(a_ptr(c,p),8))==data
        self.events.append(('complete',data.hex()))
        return c.run(c.u32(c.u32(CLASS_DATA+4)+0x18)&~1)
    def lifecycle(self,event):
        c=self.c
        c.uc.mem_write(MESSAGE,bytes([event]))
        return c.run(LIFE,0,MESSAGE)

def a_ptr(c,p):return c.u32(p+0xc)

def explore(image,modern):
    rows=[];chains=[];interleaves=[]
    with Arm(image,layout=S.LAYOUT) as c:
        f=Fixture(c)
        for entry,busy,n,mode,start,speed,result,active in itertools.product(
                (FIRST,COMPLETE),(0,1),(0,1,3,25),(0,1,2,3),(0,23),(0,1),('ok','allocfail','enqueuefail'),(False,True)):
            f.reset(busy,n,mode,start,speed,result,active)
            r=c.run(entry)
            for addr,length in f.source:
                assert length==8
                if modern:assert addr%8==0 and S.LAYOUT.stack-128<=addr<S.LAYOUT.stack
                else:assert addr==SCRATCH
            rows.append(f.capture(r))
        # Exercise actual callback registration, asynchronous payload retention
        # across caller stack reuse, native queue head pop+retry, reconfiguration,
        # and error returns from allocator and final driver queue.
        for start,speed,failure in itertools.product((0,23),(0,1),('allocfail','enqueuefail')):
            f.reset(0,3,2,start,speed,failure)
            row=[f.capture(c.run(FIRST))]
            f.result='ok';row.append(f.capture(c.run(FIRST)))
            assert f.pending
            # Native disconnect leaves busy until config callback clears it.
            row.append(f.capture(f.lifecycle(1)))
            assert c.byte(MODE)==0 and not f.pending
            row.append(f.capture(c.run(FIRST)))
            row.append(f.capture(f.lifecycle(5)))
            assert c.byte(MODE)==2 and c.u32(BUSY)==0
            row.append(f.capture(c.run(FIRST)))
            f.result=failure;row.append(f.capture(f.consume()))
            assert not f.pending and c.u32(BUSY)==0
            f.result='ok';row.append(f.capture(c.run(FIRST)))
            row.append(f.capture(f.consume()));row.append(f.capture(f.consume()))
            assert not f.pending and c.byte(Q+1)==1 and c.u32(BUSY)==0
            chains.append(row)
        # Test controlled ordering of completed USB transfer during initial
        # worker and lifecycle transitions around common real instruction
        # boundaries. NVIC priority and host event timing are not emulated.
        for entry,busy,n,at,event in (
            (FIRST,0,3,0x0e06e0e6,1),
            (FIRST,0,3,0x0e06e0ee,1),
            (FIRST,0,3,0x0e06ea84,1),
            (FIRST,0,3,0x0e06ea92,1),
            (FIRST,0,3,0x0e06eaaa,1),
            (FIRST,0,3,0x0e06eab4,1),
            (FIRST,0,3,0x0e06ea84,5),
            (COMPLETE,1,3,0x23002c84,1),
            (COMPLETE,1,3,0x0e06ea84,1),
            (COMPLETE,1,3,0x0e06eaaa,1),
            (COMPLETE,1,3,0x0e06eab4,1)):
            f.reset(busy,n,2,23)
            c.uc.mem_write(MESSAGE,bytes([event]))
            assert c.preempt((entry,()),(LIFE,(0,MESSAGE)),at)
            interleaves.append(f.capture(c.reg('r0')))
        # Completion callback runs while worker is between actual queue peek
        # and busy test. Supply existing outstanding descriptor fixture.
        for n,at in itertools.product((1,2,25),(0x0e06e0e6,0x0e06e0e8,0x0e06e0ec)):
            f.reset(1,n,2,23)
            assert c.preempt((FIRST,()),(COMPLETE,()),at)
            interleaves.append(f.capture(c.reg('r0')))
    return rows,chains,interleaves

def static_audit(old,new):
    from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
    ranges=((0x0e06e0ee,0x0e06e100,'074a02ab03cb106051601046082100f0c2fc'),
            (0x23002c84,0x23002c9e,'0c4c02ab03cb206061600948002103f065fe0821204603f011fe'))
    owned=set()
    for a,b,preimage in ranges:
        p=S.flash_source(a)
        assert old.get(p,b-a)==bytes.fromhex(preimage)
        owned.update(range(p,p+b-a))
    changed={a for a,v in old.mem.items() if new.mem[a]!=v}
    assert len(changed)==42 and changed<=owned
    assert old.mem.keys()==new.mem.keys() and old.entry==new.entry
    assert old.u32(0x0e088ea0)==0x0e089968
    assert old.u32(0x0e08996c)==API|1
    assert old.u32(CALLBACK_TABLE+0x18)==COMPLETE|1
    # Both patched spans have no other direct branch/pointer to an interior
    # instruction (scan Flash and the two executable RAM copies).
    d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
    for base,data in [(old.base,old.data)]+[(dst,old.get(src,size)) for src,dst,size in S.COPIES]:
        for i in range(0,len(data)-3,2):
            h=int.from_bytes(data[i:i+2],'little')
            if h&0xf800 not in (0xe000,0xf000) and h&0xf000!=0xd000 and h&0xf500!=0xb100:continue
            ins=next(d.disasm(data[i:i+4],base+i,count=1),None)
            if ins is None or not ins.mnemonic.startswith('b') or '#' not in ins.op_str:continue
            try:dest=int(ins.op_str.split('#')[-1],0)&~1
            except ValueError:continue
            for a,b,_ in ranges:assert not(a<dest<b and not a<=ins.address<b),(ins.address,dest)
        for a,b,_ in ranges:
            for dest in range(a+2,b,2):
                for v in (dest,dest|1):assert data.find(v.to_bytes(4,'little'))<0,(base,v)
    # The two native local snapshot writers (RAM copy has Flash mirror).
    # This is a literal/direct call audit, not an exhaustive proof about
    # dynamically computed pointers in arbitrary third-party code.
    ref=SCRATCH.to_bytes(4,'little')
    offsets=[];i=0
    while True:
        i=old.data.find(ref,i)
        if i<0:break
        offsets.append(old.base+i);i+=1
    assert offsets==[0x0e06e10c,0x0e08b5d0]
    return dict(changed_bytes=len(changed),flash_ranges=[[hex(S.flash_source(a)),hex(S.flash_source(a)+b-a)] for a,b,_ in ranges],
        no_direct_interior_entry=True,scratch_literal_sites=[hex(a) for a in offsets],class_callback_and_submit_pinned=True)

def validate(old,new):
    static=static_audit(old,new)
    a=explore(old,False);b=explore(new,True)
    for group,(x,y) in enumerate(zip(a,b)):
        for i,(r,s) in enumerate(zip(x,y)):
            if r!=s:raise AssertionError(('different observable native state',group,i,r[:5],s[:5]))
        assert len(x)==len(y)
    return dict(static=static,real_driver_cases_each=len(a[0]),reconnect_failure_chains_each=len(a[1]),instruction_interleavings_each=len(a[2]),
        native_registration=True,native_descriptor_creation=True,stable_buffer_only=True,identical_observable_states=True,
        hardware_allocator_and_enqueue_stubbed=True,physical_irq_usb_disconnect_not_emulated=True,firmware_written=False)

def main():
    old=old_image();new=candidate(old)
    print(json.dumps(validate(old,new),indent=2))
if __name__=='__main__':main()

