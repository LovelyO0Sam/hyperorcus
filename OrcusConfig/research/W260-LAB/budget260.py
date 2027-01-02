"""Count executed Thumb instructions before each DMA publisher is armed.
This is an instruction count only, not a CPU cycle or bus latency measurement.
"""
from fixture260 import *
import json
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE

def main():
    b,im=B.build()
    results=[]
    for radio,base in ((0,90),(1,90),(0,218),(1,218)):
        with Arm(im,layout=S.LAYOUT) as m:
            start(m,radio,20,base,2,8)
            counts={0:[],1:[],2:[],3:[]}
            n=0
            def insn(u,addr,size,d):
                nonlocal n
                n+=1
            def publish(u,access,addr,size,value,d):
                nonlocal n
                if value==0x80000000:
                    counts[m.byte(HW+1)].append(n)
                    n=0
            m.add_hook(UC_HOOK_CODE,insn)
            m.add_hook(UC_HOOK_MEM_WRITE,publish,begin=TIMER+0x1c0,end=TIMER+0x1d4)
            for i in range(48):
                m.put32(e1.GRTC,10020)
                m.put32(TIMER+0x554,169)
                m.put32(HW+20,10000)
                m.put32(HW+24,10000)
                m.uc.mem_write(HW+37,bytes([radio+1]*2))
                m.uc.mem_write(rx,struct.pack('<BBBhh',255,36 if i%16==15 else 164,191,5,-3))
                for j in range(8):
                    phase=m.byte(HW+1)
                    if j and not phase: break
                    if base>127 and phase:
                        channel=(0,1,4,3)[phase]
                        m.put32(TIMER+0x554,m.u32(TIMER+0x540+4*channel)+57)
                    size=7 if not phase else 1 if base>127 and phase>1 else 2
                    if phase==3 and base>127:
                        m.uc.mem_write(rx,bytes([190+(i+int(bool(m.byte(HW+121))))%12]))
                    m.put32(SPIM+0x70c,size)
                    m.put32(SPIM+0x744,size)
                    m.put32(SPIM+0x108,1)
                    n=0
                    m.run(b.symbols['hw_isr'])
                    drain(m,b)
            # Conservatively charge a full 2-byte time for each split byte.
            bounds=((0,352-169),(1,864-720-57),(2,224-57),(3,min(720-576,1296-1088,1991+32-1792)-57)) if base>127 else ((0,216-169),(2,304-216-57),(3,1991+32-369-57))
            for phase,ticks in bounds:
                if base>127:
                    assert len(counts[phase])>=1 if phase==1 else len(counts[phase])==(48 if phase==0 else 144)
                else:
                    assert len(counts[phase])==(37 if phase==2 else 48)
                assert max(counts[phase])*3<ticks*20
                results.append(dict(radio=radio,adaptive=base>127,phase=phase,min_ticks=ticks,
                    max_instructions_to_publish=max(counts[phase]),nominal_cpu_cycles=ticks*20))
            stop(m)
    print(results)
    (B.LAB/'budget260.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__':main()
