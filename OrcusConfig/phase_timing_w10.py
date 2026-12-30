"""W10/R9: offline wired phase response and receiver USB staging."""
import json
import itertools
import phase_usb_submit_lifecycle as usb
import phase_timing_w9 as prev
from phase_timing_w9 import spi, rf, hid, T, assemble, replace, compare_timing

BASE = ('fce7594bdce9cbca6c3abb21b7e6434d31b15f01d6ebb4f9c616d62933c2727f',
        '9154814e33cf6c4de16d00eff4d0a4fe3afeb05cbfa5f95e720b5dae700dd9b4')
START = prev.TRIM - 22
FIRST, NEXT = 0x23001a22, 0x23001874


def mouse(im):
    # Shorten the subtract to free two bytes. The copied block is PC
    # independent. For |e| <= 500, logical shift of 3e yields 3 for
    # negative inputs and 0 otherwise, rounding 3e/4 toward zero.
    assert im.get(START,4)==assemble(['subs.w r0,r0,r5'],START)
    sub=assemble(['subs r0,r0,r5'],START)
    code=sub+im.get(START+4,18)+assemble(
        ['add.w r0,r0,r0,lsl #1','add.w r0,r0,r0,lsr #30','asrs r0,r0,#2'],prev.TRIM-2)
    assert len(code)==30
    return replace(im,[(START,code)])


def receiver(im):
    # The peek buffer is unaligned. Preserve both independent word loads.
    # Only the persistent aligned destination can use a doubleword store.
    f=rf.R.flash_source
    edits=[]
    for a,src,dest,offset,ptr in [(FIRST,2,4,0,0x23001b94),(NEXT,7,6,4,0x230018b4)]:
        assert im.u32(f(ptr))==0x23006b10
        code=assemble([f'ldr r0,[r{src},#{offset}]',f'ldr r1,[r{src},#{offset+4}]',
                       f'strd r0,r1,[r{dest}]'],a)
        assert len(code)==8
        edits.append((f(a),code))
    return replace(im,edits)


def trim_checks(im):
    with spi.Arm(im,layout=spi.S.LAYOUT) as c:
        c.ends.add(prev.TRIM+12)
        checks=0
        for period in (125,250,500,1000):
            for lead in (16,35,48,54,110):
                c.setreg('r4',spi.M.STATE+spi.W.OFFSET)
                c.setreg('r5',lead)
                for phase in range(period):
                    e=phase-lead
                    if e>period//2:
                        e-=period
                    if e<-(period//2):
                        e+=period
                    actual=c.run(START,phase,0,0,period)
                    assert actual==(max(-8,min(7,int(3*e/4)))&0xffffffff)
                    checks+=1
        return checks


def staging(im):
    # Run both native call sites up to the USB class boundary. Intercept
    # only the hardware endpoint. The completion caller clears BUSY itself.
    rows=[]
    with spi.Arm(im,layout=rf.R.LAYOUT) as c:
        trace=[]
        offers=[]
        def endpoint(cpu):
            p=cpu.reg('r2')
            offers.append((p,cpu.reg('r1'),bytes(cpu.uc.mem_read(p,8))))
            return rc
        c.stub(0x230039a0,effect=endpoint)
        c.add_hook(spi.UC_HOOK_CODE,lambda u,pc,n,d: trace.append(pc))
        c.ends.update([0x23001a32,0x2300188a])
        for entry,source in [(0x23001a1e,0x23008b56),(0x23001872,0x23008b3d)]:
            for rc in (0,1,255):
                for k in range(32):
                    payload=bytes((k*83+i*37)&255 for i in range(8))
                    c.uc.mem_write(source,payload)
                    c.uc.mem_write(0x23006b0c,b'\xa5'*16)
                    c.put32(prev.BUSY,int(entry==0x23001872))
                    c.setreg('r5',prev.BUSY)
                    c.setreg('r7',0x23008b39)
                    trace.clear()
                    offers.clear()
                    assert c.run(entry)==rc
                    assert offers==[(0x23006b10,8,payload)]
                    assert bytes(c.uc.mem_read(0x23006b0c,16))==b'\xa5'*4+payload+b'\xa5'*4
                    assert c.u32(prev.BUSY)==int(not rc)
                    rows.append((tuple(offers),trace.index(0x230039a0)))
    return rows


def replay(m,w):
    summary={}
    for rate in (1,2,4,8):
        rows=[]
        for image in (m,w):
            trials=[compare_timing.wired(image,rate,seed=5400+rate+j*20) for j in range(6)]
            rows.append(dict(original_seed=trials[0],
                mean_abs_error_us=sum(v['mean_abs_error_us'] for v in trials)/6,
                mean_abs_trim_us=sum(v['mean_abs_trim_us'] for v in trials)/6,
                peak_error_us=max(v['peak_error_us'] for v in trials)))
        assert rows[1]['mean_abs_error_us']<rows[0]['mean_abs_error_us']
        assert rows[1]['peak_error_us']<=rows[0]['peak_error_us']
        summary[rate]=rows
    return summary


def verify():
    if not __debug__:
        raise RuntimeError('assertions required')
    builders,(m,r),_=prev.verify()
    result={}
    roles=(('mouse','mouse'),('receiver','receiver_cpurad'))
    for (key,role),im,digest in zip(roles,(m,r),BASE):
        assert hid.hash_image(im,T.IMAGES[role])==digest
        result[key]=dict(baseline_sha256=digest)
    prev.check_entries(m,spi.S.LAYOUT,[(START,START+30)])
    spans=[(a,a+8) for a in (FIRST,NEXT,rf.R.flash_source(FIRST),rf.R.flash_source(NEXT))]
    prev.check_entries(r,rf.R.LAYOUT,spans)
    w,rx=mouse(m),receiver(r)
    for (key,role),old,new in zip(roles,(m,r),(w,rx)):
        result[key].update(hex_sha256=hid.hash_image(new,T.IMAGES[role]),
                           changed_bytes=sum(new.mem[k]!=v for k,v in old.mem.items()))
    assert spi.matrix(m)==spi.matrix(w)
    assert spi.lifecycle(m)==spi.lifecycle(w)
    assert spi.interleavings(m,True)==spi.interleavings(w,True)
    assert usb.explore(m,True)==usb.explore(w,True)
    cases=list(itertools.product((1,2,4,8),(0,65535),(0,65535),(0,1,2),(0,1,2),(0,1),(0,1)))
    old,new=[prev.probe(i,cases,spi.M,spi.W,spi.S,spi.Arm) for i in (m,w)]
    for case,x,y in zip(cases,old,new):
        if case[3:]!=(1,1,1,0):
            assert x==y
    b=builders['mouse']
    result['mouse'].update(trim_cases=trim_checks(w),guard_cases=len(cases),
        stable_slot_spacing=prev.slot_test(w,b,32),native_lock_checks=prev.check_lock(b,w),
        synthetic_six_seeds=replay(m,w))
    old,new=staging(r),staging(rx)
    assert len(old)==len(new)==192
    assert all(x==y and a-b==1 for (x,a),(y,b) in zip(old,new))
    assert prev.submit_test(r,True)==prev.submit_test(rx,True)
    life=hid.receiver_life(r,hid.SPECS['receiver'])
    assert life==hid.receiver_life(rx,hid.SPECS['receiver'])
    assert hid.receiver_route(r)==hid.receiver_route(rx)
    flow=rf.rf_flow(r,m)
    assert flow==rf.rf_flow(rx,w)
    result['receiver'].update(staging_cases=len(new),lifecycle=len(life),rf_cases=len(flow))
    return builders,(w,rx),result


if __name__=='__main__':
    print(json.dumps(verify()[2],indent=2))
