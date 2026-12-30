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
            for t,e,n in [(46,48,2),(50,52,2),(56,58,0 if m.byte(FLAG+91)==25 or mode<15 else 2),(74,0,0),(84,0,0),(91,92,1),(96,104,8),(106,0,0)]:
                lv={56:bits>>2,74:(bits>>1)&1,84:bits&1,91:0,106:1}.get(t,0)
                m.put32(0x5f93800c,lv<<8)
                assert m.u32(TIMER+0x544)==t,(t,st['starts'],bytes(m.uc.mem_read(FLAG,96)).hex())
                trigger(m,fn['irq'],st,t)
                if n:complete(m,st,e,n)
            assert not m.byte(FLAG+16)
            if st['starts'][-4]=='c041':
                seq.append('passive' if mode<15 else 'nominal');assert st['starts'][-4:]==['c041','c040','16','ff'*8]
            else:
                seq.append(st['starts'][-4]);assert st['starts'][-5:]==['c041',seq[-1],'c040','16','ff'*8],st['starts'][-6:]
            st['now']=0;m.put32(TIMER+0x140,1);m.run(fn['irq']);m.put32(TIMER+0x140,0)

        expected=['passive' if mode<15 else 'nominal']*91
        if mode==15:
            for i in (16,50,90):
                expected[i]='c218' if i in (26,90) else 'c21a'
                if i+1<len(expected):expected[i+1]='c219'
        assert seq==expected,(mode,len(seq),seq)
        assert command(m,fn)[52:]==(bytes(4) if mode==16 else bytes([1,0,2,0]) if mode==15 else bytes([2,0,7,0]))
        stop(m,fn,sensor)
        results.append(dict(mode=mode,cycles=len(seq),passive=seq.count('passive'),nominal=seq.count('nominal'),restores=seq.count('c219'),slow=seq.count('c21a'),fast=seq.count('c218')))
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
            if t<56:complete(m,st,t+2,2)
        assert m.byte(FLAG+16) and not m.byte(FLAG+12)
        m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker'])
        assert sensor.reg==sensor.initial and not m.byte(FLAG+2)
 return 4

def jitter_short(r):
 with Arm(r,layout=R.LAYOUT) as d:
    d.uc.mem_map(GRTC&~4095,4096)
    writes=[]
    d.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,z,p,n,v,d:writes.append(p),begin=0x53000000,end=0x53030000)
    def tick(i,t):
        d.put32(GRTC,t&0xffffffff)
        d.run(SERVICE,0,0,0x23021000,i&16383)
        return d.u32(STAMP)&0xffffff
    errors=[];base=0xfffffc00
    for i in range(129):
        now=base+125*i
        raw=tick(i-5,now+[0,1,3,7,2,0,4,5][i%8])
        if i:
            assert raw&0x800000
            errors.append((raw-now)&0x7fffff)
    assert max(errors)<=1 and not writes
    assert not tick(123,now+125)&0x800000
    assert not tick(126,now+250)&0x800000
    assert not tick(127,now+400)&0x800000
    return dict(frames=len(errors),max_simulated_irq_delay_us=7,max_estimate_error_us=max(errors),peripheral_writes=len(writes))

def sof_reacquire_short(r):
 # A bad SYSCOUNTER resets the timestamp to zero. Before the fix a valid
 # counter exactly 125 us later could mark this zero as a real SOF.
 with Arm(r,layout=R.LAYOUT) as d:
    d.uc.mem_map(GRTC&~4095,4096)
    def tick(frame,t,invalid=0):
        d.put32(GRTC,t&0xffffffff);d.put32(GRTC+4,invalid)
        d.run(SERVICE,0,0,0x23021000,frame&16383)
        return d.u32(STAMP)&0xffffff
    count=0
    for seed in (0,125,120,130,8388608,8388608+125,0xff800000,0xff80007d):
        for start in (0,16382,16383):
            assert not tick(start,seed-125,0xc0000000)&0x800000
            assert not tick(start+1,seed)&0x800000,(start,seed,'bad seed')
            if seed&0x7fffff:
                assert tick(start+2,seed+125)&0x800000
            else:
                assert not tick(start+2,seed+125)&0x800000
                assert tick(start+3,seed+250)&0x800000
            assert not tick(start+5,seed+500)&0x800000
            assert tick(start+6,seed+625)&0x800000
            count+=1
    return {'invalid_clock_reacquire_cases':count,'requires_two_valid_nonzero_samples':True}

def epoch(d):
    meta=int.from_bytes(d.uc.mem_read(EPOCH_META,2),'little')
    high=(meta&15)<<16|int.from_bytes(d.uc.mem_read(EPOCH_HI16,2),'little')
    return (high<<32)|d.u32(STAMP),bool(meta&0x1000)

def jitter(r):
 with Arm(r,layout=R.LAYOUT) as d:
    d.uc.mem_map(GRTC&~4095,4096);writes=[]
    d.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,z,p,n,v,d:writes.append(p),begin=0x53000000,end=0x53030000)
    def tick(i,t):
        d.put32(GRTC,t&0xffffffff);d.put32(GRTC+4,(t>>32)&0xfffff)
        d.run(SERVICE,0,0,0x23021000,i&16383)
        return epoch(d)
    errors=[];base=0xfffffc00
    for i in range(129):
        now=base+125*i
        raw,valid=tick(i-5,now+[0,1,3,7,2,0,4,5][i%8])
        if i:
            assert valid
            errors.append(raw-now)
    assert min(errors)>=0 and max(errors)<=1 and not writes,errors
    assert not tick(123,now+125)[1]
    assert not tick(126,now+250)[1]
    assert not tick(127,now+400)[1]
    return dict(frames=len(errors),max_simulated_irq_delay_us=7,max_estimate_error_us=max(errors),peripheral_writes=0,full_epoch=True)

def sof_reacquire(r):
 with Arm(r,layout=R.LAYOUT) as d:
    d.uc.mem_map(GRTC&~4095,4096)
    def tick(frame,t,invalid=0):
        d.put32(GRTC,t&0xffffffff);d.put32(GRTC+4,invalid or ((t>>32)&0xfffff))
        d.run(SERVICE,0,0,0x23021000,frame&16383)
        return epoch(d)[1]
    count=0
    for seed in (0,125,120,130,8388608,8388608+125,0x100000000,0x10000007d):
        for start in (0,16382,16383):
            assert not tick(start,seed-125,0xc0000000)
            assert not tick(start+1,seed),(start,seed,'bad seed')
            if seed&0xffffffff:
                assert tick(start+2,seed+125)
            else:
                assert not tick(start+2,seed+125)
                assert tick(start+3,seed+250)
            assert not tick(start+5,seed+500)
            assert tick(start+6,seed+625)
            count+=1
    return {'invalid_clock_reacquire_cases':count,'requires_two_valid_nonzero_samples':True,'full_epoch':True}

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
            for t,e,n in [(46,48,2),(50,52,2),(56,58,0 if m.byte(FLAG+91)==25 or mode<15 else 2),(74,0,0),(84,0,0),(91,92,1),(96,104,8),(106,0,0)]:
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


def airtime_and_cascade(candidate,r,old):
 b,im,fn,_=candidate
 results=[]
 # Real ACK builder, simulated packet-end times. Same 64-us reference;
 # 11-byte packet is eight microseconds later at 4 Mbit/s.
 import importlib.util
 # Avoid importing another version's pair module; old R20 receiver code is
 # reconstructed from its unchanged source with an isolated module namespace.
 other=HERE.parent/'W22-R20'/'pair.py'
 spec=importlib.util.spec_from_file_location('pair22_legacy',other);p22=importlib.util.module_from_spec(spec);spec.loader.exec_module(p22)
 r20=p22.receiver(old)
 for label,image in [('R20',r20),('R24',r)]:
    with Arm(image,layout=R.LAYOUT) as d:
        d.uc.mem_map(GRTC&~4095,4096);d.uc.mem_map(RADIO,4096);d.uc.mem_map(R_TIMER,4096)
        writes=[]
        d.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,z,p,n,v,x:writes.append(p),begin=RADIO,end=RADIO+4095)
        byte(d,0x23004443,128)
        d.ends.add(R.LAYOUT.copies[0][1]+(0x0e0c5498-R.LAYOUT.copies[0][0]))
        d.uc.mem_write(R_SEQ,bytes(2));d.uc.mem_write(QUEUE,bytes([0,1,0,0,25]))
        d.uc.mem_write(0x2300456b,bytes(1))
        for i,t in [(3,875),(4,1000)]:
            d.put32(GRTC,t);d.run(SERVICE,0,0,0x23021000,i)
        def send(length,phase,mode=9):
            d.put32(RADIO+0x500,mode);d.put32(GRTC,1000+phase);d.put32(R_TIMER+0x554,24+(8 if length==11 else 0))
            d.uc.mem_write(RX_STATE+0x109,bytes([length,0,0xe2])+bytes(13))
            d.setreg('r2',0);d.setreg('r4',RX_STATE);d.setreg('r5',0);d.setreg('r7',1);d.setreg('r8',R_SEQ+1)
            d.run(phase_start)
            return bytes(d.uc.mem_read(RX_ACK,7))
        phase_start=R.LAYOUT.copies[0][1]+(0x0e0c5460-R.LAYOUT.copies[0][0])
        # Capture only writes performed by firmware, not synthetic input writes.
        def measured(length,phase,mode=9):
            snapshot=len(writes);pkt=send(length,phase,mode)
            assert len(writes)==snapshot
            return pkt
        a=measured(7,64);z=measured(11,72)
        assert a[0]==z[0]==6
        assert (a[4],z[4])==((64,72) if label=='R20' else (48,48)),(label,a,z)
        if label=='R24':
            assert measured(11,7)[0]==2
            assert measured(11,24)[4]==0
        results.append(dict(receiver=label,short_phase=a[4],long_phase=z[4]))
 # Actual detector routine, not a Python substitute. Eight early-side votes
 # reach the same intended command; only the settled RF reference can emit it.
 addr=int(next(x['address'] for x in b.allocations if x['name']=='w23_window'),16)
 cases=0
 with Arm(im,layout=S.LAYOUT) as m:
    for lead in (0,1):
      for cool in (0,1,48):
       for delta in (-3,-2,0,2,3):
        for age in (0,8,9):
         for fresh in (0,1):
          m.uc.mem_write(FLAG,bytes(96))
          for off,v in [(12,1),(56,1),(57,3),(63,age),(76,64+delta),(77,fresh),(80,64),(85,lead),(86,3),(87,0),(88,4),(89,7),(90,26),(62,cool)]:byte(m,FLAG+off,v)
          m.setreg('r4',FLAG);m.run(addr,1)
          ok=lead and not cool and abs(delta)<=2 and age<=8 and fresh
          assert m.byte(FLAG+91)==(26 if ok else 25),(lead,cool,delta,age,fresh)
          cases+=1
 return {'packet_length_comparison':results,'cascade_gate_cases':cases,'radio_register_writes_by_firmware':0}
