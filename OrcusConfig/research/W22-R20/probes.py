from replay import *
def probes(candidate):
 _,im,fn,_=candidate
 results=[]
 for mode in (13,14,15,16):
    with Arm(im,layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5f938000,4096)
        st,sensor=init(m,im,fn,mode)
        assert m.byte(FLAG+86)==(2 if mode<15 else 3)
        assert m.byte(FLAG+57)=={13:1,14:2,15:1,16:3}[mode]
        seq=[]
        for i,bits in enumerate([4]*7+[6]+[4]*8+[6,6]+[7]*8+[6,6,0,5,7,7]+[4]*48+[6,6]+[7]*8+[6]):
            ref(m,st,fn,1 if mode%2 else 3,i+1)
            for t,e,n in [(46,48,2),(50,52,2),(56,58,2),(74,0,0),(84,0,0),(91,92,1),(96,104,8),(106,0,0)]:
                lv={56:bits>>2,74:(bits>>1)&1,84:bits&1,91:0,106:1}.get(t,0)
                m.put32(0x5f93800c,lv<<8)
                assert m.u32(TIMER+0x544)==t,(t,st['starts'],bytes(m.uc.mem_read(FLAG,96)).hex())
                trigger(m,fn['irq'],st,t)
                if n:complete(m,st,e,n)
            assert not m.byte(FLAG+16)
            seq.append(st['starts'][-4])
            assert st['starts'][-5:]==['c041',seq[-1],'c040','16','ff'*8],st['starts'][-6:]
            st['now']=0;m.put32(TIMER+0x140,1);m.run(fn['irq']);m.put32(TIMER+0x140,0)

        assert seq==[('c21a' if i in (16,40,48,56,64) else 'c218') if mode==15 and i in (16,26,40,48,56,64,90) else 'c219' for i in range(len(seq))]
        assert command(m,fn)[52:]==(bytes(4) if mode==16 else bytes([2,0,5 if mode==15 else 7,0]))
        stop(m,fn,sensor)
        results.append(dict(mode=mode,cycles=len(seq),nominal=seq.count('c219'),slow=seq.count('c21a'),fast=seq.count('c218')))
 return results
if __name__=='__main__':probes(mouse())


def late(candidate):
 _,im,fn,_=candidate
 for missing in (50,56,74,84):
    with Arm(im,layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5f938000,4096)
        st,sensor=init(m,im,fn,15)
        ref(m,st,fn,1,1)
        for t in (46,50,56,74,84):
            if t==missing:
                trigger(m,fn['irq'],st,t+3)
                break
            trigger(m,fn['irq'],st,t)
            if t<=56:complete(m,st,t+2,2)
        assert m.byte(FLAG+16) and not m.byte(FLAG+12)
        m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker'])
        assert sensor.reg==sensor.initial and not m.byte(FLAG+2)
 return 4

def jitter(r):
 with Arm(r,layout=R.LAYOUT) as d:
    d.uc.mem_map(GRTC&~4095,4096)
    writes=[]
    d.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,z,p,n,v,d:writes.append(p),begin=0x53000000,end=0x53030000)
    def tick(i,t):
        d.put32(GRTC,t&0xffffffff)
        d.run(SERVICE,0,0,0x23021000,i&16383)
        return d.u32(STAMP)&65535
    errors=[];base=0xfffffc00
    for i in range(129):
        now=base+125*i
        raw=tick(i-5,now+[0,1,3,7,2,0,4,5][i%8])
        if i:
            assert raw&32768
            errors.append((raw-now)&32767)
    assert max(errors)<=1 and not writes
    assert not tick(123,now+125)&32768
    assert not tick(126,now+250)&32768
    assert not tick(127,now+400)&32768
    return dict(frames=len(errors),max_simulated_irq_delay_us=7,max_estimate_error_us=max(errors),peripheral_writes=len(writes))

def sof_reacquire(r):
 # A bad SYSCOUNTER resets the timestamp to zero. Before the fix a valid
 # counter exactly 125 us later could mark this zero as a real SOF.
 with Arm(r,layout=R.LAYOUT) as d:
    d.uc.mem_map(GRTC&~4095,4096)
    def tick(frame,t,invalid=0):
        d.put32(GRTC,t&0xffffffff);d.put32(GRTC+4,invalid)
        d.run(SERVICE,0,0,0x23021000,frame&16383)
        return d.u32(STAMP)&65535
    count=0
    for seed in (0,125,120,130,32768,32768+125,0xffff8000,0xffff807d):
        for start in (0,16382,16383):
            assert not tick(start,seed-125,0xc0000000)&32768
            assert not tick(start+1,seed)&32768,(start,seed,'bad seed')
            if seed&32767:
                assert tick(start+2,seed+125)&32768
            else:
                assert not tick(start+2,seed+125)&32768
                assert tick(start+3,seed+250)&32768
            assert not tick(start+5,seed+500)&32768
            assert tick(start+6,seed+625)&32768
            count+=1
    return {'invalid_clock_reacquire_cases':count,'requires_two_valid_nonzero_samples':True}

def stalls(candidate):
 _,im,fn,_=candidate
 from split_timer_replay import spi,rx
 results=[]
 for mode,level,idle in [(15,0,False),(16,1,False),(15,1,True),(16,0,True)]:
    with Arm(im,layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5f938000,4096)
        st,sensor=init(m,im,fn,mode)
        m.put32(0x5f93800c,level<<8)
        for i in range(20 if idle else 16):
            ref(m,st,fn,1 if mode==15 else 3,i+1)
            for t,e,n in [(46,48,2),(50,52,2),(56,58,2),(74,0,0),(84,0,0),(91,92,1),(96,104,8),(106,0,0)]:
                trigger(m,fn['irq'],st,t)
                if n==8 and idle:
                    st['now']=e;m.put32(spi+0x70c,8);m.put32(spi+0x744,8)
                    m.uc.mem_write(rx+4,bytes([4,0xb7,0,0,0,0,100+i,0]))
                    m.put32(spi+0x108,1);m.run(0xe06d7a0)
                elif n:complete(m,st,e,n)
            if i==15 and not idle:break
            assert not m.byte(FLAG+16)
            st['now']=0;m.put32(TIMER+0x140,1);m.run(fn['irq']);m.put32(TIMER+0x140,0)
        if idle:
            assert not m.byte(FLAG+89)
            stop(m,fn,sensor)
        else:
            assert m.byte(FLAG+16) and not m.byte(FLAG+12)
            m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker'])
            assert sensor.reg==sensor.initial and not m.byte(FLAG+2) and not m.byte(FLAG) and m.u32(TIMER+0x540)==115
        results.append(dict(mode=mode,level=level,idle=idle,frames=i+1,auto_restore=not idle))
 return results
