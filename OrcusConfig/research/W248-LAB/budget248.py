"""Count executed Thumb instructions before each DMA publisher is armed.
This is an instruction count only, not a CPU cycle or bus latency measurement.
"""
from test_gate248 import *
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE

def main():
    b,im=B.build()
    results=[]
    for radio in (0,1):
        with Arm(im,layout=S.LAYOUT) as m:
            start(m,radio,20,218,2,8)
            counts={0:[],2:[],3:[]}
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
                for size in (7,2,2):
                    m.put32(SPIM+0x70c,size)
                    m.put32(SPIM+0x744,size)
                    m.put32(SPIM+0x108,1)
                    n=0
                    m.run(b.symbols['hw_isr'])
                    drain(m,b)
            for phase,ticks in ((0,43),(2,42*16-57),(3,42)):
                assert len(counts[phase])==48
                if phase==0: assert max(counts[phase])<200
                results.append(dict(radio=radio,phase=phase,min_ticks=ticks,
                    max_instructions_to_publish=max(counts[phase]),nominal_cpu_cycles=ticks*20))
            stop(m)
    print(results)
    (B.LAB/'budget248.json').write_text(json.dumps(results,indent=2))
if __name__=='__main__':main()
