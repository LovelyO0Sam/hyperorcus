"""Native receiver ADDRESS anchor feasibility. In-memory only.
Never opens a HID device, grants DPPI ownership or produces flash output.
The reconstructed time is an ADDRESS estimate, qualified later by CRCOK;
it is not a hardware GRTC SOF capture or a physical latency measurement.
"""
from pair import *
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ

SETUP_ENTRY=0x0e0b1a80
TIMER_INIT=0x0e0b1b0e
ADDRESS_ENTRY=0x0e0c4eb4
ADDRESS_CAPTURE=0x0e0c4ece
ADDRESS_END=0x0e0c4ef6
CRC_ENTRY=0x0e0c52f0
CRC_CHECK=0x0e0c531a
HELPER=0x23021000
OUT=0x23022000

# A prospective hook replacing only the already-executed CAPTURE5 store.
# All other accesses are reads. OUT is emulator-only, not claimed free RAM.
def helper_code(resume=None,value_reg="r2",load_reg="r2",conditional=None):
    return assemble(['push.w {r0-r7,lr}','mrs r7,apsr',f'ldr r4,={GRTC:#x}',
      'ldrd r0,r1,[r4]',f'str {value_reg},[r3,#0x54]','ldrd r4,r5,[r4]',
      f'ldr r6,={OUT:#x}','movs r2,#0','str r2,[r6,#4]',
      'lsrs r1,r1,#30','bne out','lsrs r5,r5,#30','bne out',
      'subs r4,r4,r0','cmp r4,#2','bhi out',
      'ldr.w r2,[r3,#0x554]','cmp r2,#32','bhi out',
      # Confirm the still-owned stock ADDRESS-to-CLEAR route at the point
      # before stock disables it. No publish/subscribe or CHEN writes.
      f'ldr r4,={RADIO:#x}','ldr.w r4,[r4,#0x30c]','ldr r5,=0x80000002','cmp r4,r5','bne out',
      'ldr.w r4,[r3,#0x8c]','cmp r4,r5','bne out',f'ldr r4,={DPPI:#x}',
      'ldr.w r4,[r4,#0x500]','tst r4,#4','beq out',
      'ldr.w r4,[r3,#0x510]','cmp r4,#5','bne out',
      # Lower edge estimate: pre-capture GRTC minus elapsed 1-MHz ticks.
      # The real timing error depends on the bracket and tick quantization.
      'subs r0,r0,r2','str r0,[r6]','movs r0,#1','str r0,[r6,#4]',
      'out:','msr apsr_nzcvq,r7']+(['pop.w {r0-r7,pc}'] if resume is None else ['pop.w {r0-r7,lr}']+(['bls local_fallthrough',f'b.w #{conditional:#x}','local_fallthrough:',f'b.w #{resume:#x}'] if conditional is not None else [f'ldr.w {load_reg},[r3,#0x554]',f'b.w #{resume:#x}']))+['.ltorg'],HELPER)

def native_hook_paths(im):
    # Patch only emulator RAM copy, with exact stock preimage and resume.
    def ram(a):return R.LAYOUT.copies[0][1]+a-R.LAYOUT.copies[0][0]
    site=ram(ADDRESS_CAPTURE);resume=site+6;end=ram(ADDRESS_END)
    assert im.get(ADDRESS_CAPTURE,6)==assemble(['str r2,[r3,#0x54]','ldr.w r2,[r3,#0x554]'],ADDRESS_CAPTURE)
    cases=0
    for origin in (0,0xfffffff0,1000):
     for elapsed in (0,5,32,33):
      for bracket in (0,2,3):
       for owned in (False,True):
        traces=[];states=[]
        for patched in (False,True):
         with Arm(im,layout=R.LAYOUT) as d:
          for base in (R_TIMER,DPPI,RADIO,GRTC&~4095):d.uc.mem_map(base,4096)
          d.stub(0xe0b2044,value=0);d.run(SETUP_ENTRY)
          d.put32(R_TIMER+0x510,5);d.put32(DPPI+0x500,4 if owned else 0)
          d.put32(GRTC,(origin+elapsed)&0xffffffff);d.put32(GRTC+4,0)
          d.put32(RADIO+0x20c,1);d.uc.mem_write(RX_STATE+0x189,bytes([1]));d.uc.mem_write(RX_STATE+8,bytes(1))
          d.uc.mem_write(OUT,bytes(8));d.setreg('r4',RADIO);d.ends.add(end)
          def capture(u,a,p,z,v,x):
           if v==1:d.put32(R_TIMER+0x554,elapsed);d.put32(GRTC,(origin+elapsed+bracket)&0xffffffff)
          d.uc.hook_add(UC_HOOK_MEM_WRITE,capture,begin=R_TIMER+0x54,end=R_TIMER+0x54)
          trace=[];d.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,x:trace.append((p,v)),begin=0x53000000,end=0x53030000)
          if patched:
           d.uc.mem_write(site,assemble([f'b.w #{HELPER:#x}','nop'],site))
           d.uc.mem_write(HELPER,helper_code(resume))
          d.run(ram(ADDRESS_ENTRY),0)
          assert d.reg('pc')==end
          traces.append(trace);states.append(tuple(d.reg('r'+str(i)) for i in range(9)))
          if patched:
           good=owned and elapsed<=32 and bracket<=2
           assert bool(d.u32(OUT+4))==good
           if good:assert d.u32(OUT)==origin
        assert traces[0]==traces[1] and states[0]==states[1],(origin,elapsed,bracket,owned,traces,states)
        cases+=1
    return cases

def state6_native_hook_paths(im):
    # State 6 is the ordinary CRC handler dispatch. It has two distinct
    # existing CAPTURE5 sites; the first is followed by a live conditional
    # branch, the second by a load to r6. Test both actual stock paths.
    def ram(a):return R.LAYOUT.copies[0][1]+a-R.LAYOUT.copies[0][0]
    sites=[(0x0e0c4f4c,4,'r5',None,0x0e0c4f66), (0x0e0c4f8c,6,'r5','r6',None)]
    end=ram(ADDRESS_END);cases=0
    for index,(loc,size,reg,load,cond) in enumerate(sites):
     site=ram(loc);resume=site+size
     original=['str r5,[r3,#0x54]']+([f'bhi #{cond:#x}'] if cond else ['ldr.w r6,[r3,#0x554]'])
     assert im.get(loc,size)==assemble(original,loc)
     for cc0 in ((18,24) if index==0 else (90,92)):
      for elapsed in (0,5,32,33):
       for bracket in (0,2,3):
        traces=[];states=[]
        for patched in (False,True):
         with Arm(im,layout=R.LAYOUT) as d:
          for base in (R_TIMER,DPPI,RADIO,GRTC&~4095):d.uc.mem_map(base,4096)
          d.stub(0xe0b2044,value=0);d.run(SETUP_ENTRY)
          d.put32(R_TIMER+0x510,5);d.put32(DPPI+0x500,4);d.put32(R_TIMER+0x540,cc0)
          d.put32(GRTC,1000+elapsed);d.put32(GRTC+4,0)
          d.uc.mem_write(0x2300456e,(80).to_bytes(2,'little'));d.uc.mem_write(0x23004570,(130).to_bytes(2,'little'))
          d.put32(RADIO+0x20c,1);d.uc.mem_write(RX_STATE+0x189,bytes([6]));d.uc.mem_write(OUT,bytes(8));d.setreg('r4',RADIO);d.ends.add(end)
          def capture(u,a,p,z,v,x):
           if v==1:d.put32(R_TIMER+0x554,elapsed);d.put32(GRTC,1000+elapsed+bracket)
          d.uc.hook_add(UC_HOOK_MEM_WRITE,capture,begin=R_TIMER+0x54,end=R_TIMER+0x54)
          trace=[];d.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,x:trace.append((p,v)),begin=0x53000000,end=0x53030000)
          if patched:
           d.uc.mem_write(site,assemble([f'b.w #{HELPER:#x}']+(['nop'] if size==6 else []),site))
           d.uc.mem_write(HELPER,helper_code(resume,value_reg=reg,load_reg=load or 'r2',conditional=ram(cond) if cond else None))
          d.run(ram(ADDRESS_ENTRY),0)
          assert d.reg('pc')==end and (R_TIMER+0x54,1) in trace,(index,cc0,elapsed,trace)
          traces.append(trace);states.append(tuple(d.reg('r'+str(i)) for i in range(9)))
          if patched:
           good=elapsed<=32 and bracket<=2
           assert bool(d.u32(OUT+4))==good,(index,cc0,elapsed,bracket)
           if good:assert d.u32(OUT)==1000
        assert traces[0]==traces[1] and states[0]==states[1],(index,cc0,elapsed,bracket,traces,states)
        cases+=1
    # Verify the actual native CRCSTATUS + RXMATCH qualification, not merely
    # a Python assertion about CRC. Stop before any ACK or RF transmit.
    crc=0
    for ok in (0,1):
     for rxmatch in (0,1,3):
      for expected in (0,1,3):
       with Arm(im,layout=R.LAYOUT) as d:
        for base in (R_TIMER,RADIO):d.uc.mem_map(base,4096)
        d.put32(RADIO+0xe0c,ok);d.put32(RADIO+0xe10,rxmatch)
        d.uc.mem_write(0x23004468,bytes([expected]));d.uc.mem_write(RX_STATE+0x148,bytes(4))
        d.uc.mem_write(R.LAYOUT.stack,bytes(16));d.setreg('r4',RX_STATE);d.ends.add(ram(0x0e0c5334))
        d.run(ram(CRC_ENTRY),0)
        assert d.byte(d.reg('sp')+7)==int(bool(ok) and rxmatch==expected),(ok,rxmatch,expected)
        crc+=1
    return dict(state6_native_paths=cases,native_crc_rxmatch_cases=crc)

def run():
    fact=T.IMAGES['receiver_cpurad'];assert sha(fact.path)==fact.sha256
    im=Image(fact.path);cases=0;rejected=0
    with Arm(im,layout=R.LAYOUT) as d:
        for base in (R_TIMER,DPPI,RADIO,GRTC&~4095):d.uc.mem_map(base,4096)
        d.stub(0xe0b2044,value=0);d.run(SETUP_ENTRY)
        assert d.u32(RADIO+0x30c)==d.u32(R_TIMER+0xc0)==d.u32(R_TIMER+0x8c)==0x80000002
        d.ends.add(0x0e0b1b44);d.run(TIMER_INIT)
        assert d.u32(R_TIMER+0x510)==5
        trace=[];clock={'elapsed':5,'after':0,'invalid':0}
        def on_capture(u,a,p,z,v,x):
            if p==R_TIMER+0x54 and v==1:
                d.put32(R_TIMER+0x554,clock['elapsed'])
                d.put32(GRTC,(d.u32(GRTC)+clock['after'])&0xffffffff)
                d.put32(GRTC+4,clock['invalid'])
        d.uc.hook_add(UC_HOOK_MEM_WRITE,on_capture,begin=R_TIMER+0x54,end=R_TIMER+0x54)
        d.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,x:trace.append((p,v)),begin=0x53000000,end=0x53030000)
        d.put32(RADIO+0x20c,1);d.uc.mem_write(RX_STATE+0x189,bytes([1]));d.uc.mem_write(RX_STATE+8,bytes(1))
        d.setreg('r4',RADIO);d.ends.add(ADDRESS_END);d.run(ADDRESS_ENTRY,0)
        assert (R_TIMER+0x54,1) in trace and (DPPI+0x508,4) in trace
        assert trace.index((R_TIMER+0x54,1))<trace.index((DPPI+0x508,4))
        # Use the prospective hook as a callable in emulator RAM; run it
        # separately so neither production HEX nor stock RAM is changed.
        d.uc.mem_write(HELPER,helper_code())
        for origin in (32,0xfffffff0,0,0x12345678):
         for elapsed in (0,5,16,32,33):
          for bracket in (0,1,2,3):
           for fault in ('none','clock','publish','clear','channel','prescaler'):
            d.put32(RADIO+0x30c,0 if fault=='publish' else 0x80000002)
            d.put32(R_TIMER+0x8c,0 if fault=='clear' else 0x80000002)
            d.put32(DPPI+0x500,0 if fault=='channel' else 4)
            d.put32(R_TIMER+0x510,4 if fault=='prescaler' else 5)
            clock.update(elapsed=elapsed,after=bracket,invalid=0xc0000000 if fault=='clock' else 0)
            d.put32(GRTC,(origin+elapsed)&0xffffffff);d.put32(GRTC+4,0)
            d.uc.mem_write(OUT,bytes(8));trace.clear()
            d.run(HELPER,17,19,1,R_TIMER)
            assert (d.reg('r0'),d.reg('r1'),d.reg('r2'),d.reg('r3'))==(17,19,1,R_TIMER)
            assert trace==[(R_TIMER+0x54,1)],trace
            good=elapsed<=32 and bracket<=2 and fault=='none'
            assert bool(d.u32(OUT+4))==good
            if good:assert d.u32(OUT)==origin;cases+=1
            else:rejected+=1
    # Pair a provisional address estimate with the CRC result of the same
    # receive operation. These are host model tests, not a stock CRC cookie.
    class Pending:
        stamp=None
        key=None
        def address(self,key,stamp):self.key,self.stamp=key,stamp
        def crc(self,key,now,crcok):
            s,k=self.stamp,self.key;self.stamp=self.key=None
            return s if crcok and s is not None and k==key and ((now-s)&0xffffffff)<125 else None
    c=Pending();crc_cases=0
    for k in (0,1,255):
     for s in (0,0xfffffff0,1000):
      for age in (0,32,124,125,126):
       for crcok in (False,True):
        for same in (False,True):
         c.address(k,s)
         v=c.crc(k if same else k+1,(s+age)&0xffffffff,crcok)
         assert v==(s if same and crcok and age<125 else None)
         assert c.crc(k,(s+age)&0xffffffff,True) is None;crc_cases+=1
    return dict(native_address_setup=True,native_capture_before_channel_release=True,
                reconstructed_address_cases=cases,rejected_cases=rejected,
                modeled_crc_pairing_cases=crc_cases,additional_peripheral_writes=0,
                native_hook_differential_cases=native_hook_paths(im),state6_and_crc=state6_native_hook_paths(im),actual_hardware_tested=False,firmware_generated=False)
if __name__=='__main__':print(json.dumps(run(),indent=2))
