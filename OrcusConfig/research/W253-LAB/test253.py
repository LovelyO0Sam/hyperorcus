"""W253 integration, including the stock reset and signed motion paths."""
import json, hashlib, tempfile
from pathlib import Path
from fixture253 import *
from firmware87 import recipe_events
import test_lift252
import factory_check

SYNC=[(127,6),(83,1),(98,1),(109,143),(110,112),(127,7),(66,25),
      (127,0),(127,7),(64,64),(127,0),(91,64),(127,7)]


def takeover(b,im):
    for addr,value,status in ((0x2300df78,1,0x16),(0x2300bb80,0,0x13),
                               (0x2300bb84,0,0x13),(0x2300ded8,1,0x13),
                               (old.BUSY,1,0x17)):
        with Arm(im,layout=S.LAYOUT) as m:
            init_hw(m)
            m.uc.mem_write(addr,bytes([value]))
            assert call(m,setpkt(0x7f5a))[0]==163 and m.byte(HW+3)==status
            assert not m.fake_sensor.writes and not m.byte(HW)
            assert m.u32(0x2300df78)==(addr==0x2300df78)
    for n in range(1,len(SYNC)+1):
        with Arm(im,layout=S.LAYOUT) as m:
            init_hw(m)
            writes=[]
            def wr(c):
                assert c.u32(0x2300df78)==1 and not c.byte(old.BUSY)
                assert c.uc.reg_read(old.UC_ARM_REG_PRIMASK)==0
                writes.append((c.reg('r0'),c.reg('r1')))
                return 0 if len(writes)==n else c.fake_sensor.wr(c)
            m.stub(0xe06dae0,effect=wr)
            ok=call(m,setpkt(0x7f5a))[0]==160
            assert writes[:n]==SYNC[:n]
            if n in (11,12):
                assert ok and m.fake_sensor.regs[0,91]==64
                stop(m)
            else:
                assert not ok and m.byte(HW+3)==(0x12 if n==1 else 0x14)
                assert not m.u32(0x2300df78) and not m.byte(HW) and m.fake_sensor.bank==0
    return len(SYNC)+5


def axis(b,im):
    # Execute both actual call sites, including the token clear veneer.
    cases=0
    for site in (0xe07f1a8,0xe07f8b2):
        with Arm(im,layout=S.LAYOUT) as m:
            init_hw(m)
            m.fake_sensor.regs[0,91]=0x60
            m.ends.add(site+8)
            m.run(site)
            assert m.fake_sensor.reads==[(0,91,64)]
            assert m.fake_sensor.regs[0,91]==64
            cases+=1
    for rf in (0,1):
        for kind in ('drop','read_error','mismatch','bank_error'):
            for permanent in (False,True):
                with Arm(im,layout=S.LAYOUT) as m:
                    init_hw(m)
                    m.uc.mem_write(e1.TRANSPORT,bytes([rf]))
                    m.fake_sensor.regs[0,91]=0x60
                    attempts=[]
                    def fail():
                        attempts.append(1)
                        return permanent or len(attempts)==1
                    def wr(c):
                        a,v=c.reg('r0'),c.reg('r1')
                        if kind=='bank_error' and (a,v)==(127,0) and len(c.fake_sensor.writes)>=10 and fail():
                            return 0
                        if a==91:
                            assert c.fake_sensor.bank==0
                            if kind=='drop' and fail():
                                return 1  # transfer accepted but sensor didn't latch
                        return c.fake_sensor.wr(c)
                    def rd(c):
                        assert c.reg('r0')==91
                        v=c.fake_sensor.rd(91)
                        if kind in ('read_error','mismatch') and fail():
                            if kind=='read_error': return 0
                            v=0x60
                        c.uc.mem_write(c.reg('r1'),bytes([v]))
                        return 1
                    m.stub(0xe06dae0,effect=wr)
                    m.stub(0xe06db50,effect=rd)
                    answer=remote(m,10,True) if rf else call(m,setpkt(0x7f5a))
                    if permanent:
                        assert answer[0]==163 and not m.byte(HW)
                        assert not m.u32(0x2300df78) and not m.u32(TIMER+0x1c0)
                        assert m.byte(HW+3)==(0x15 if kind=='bank_error' else 0x14)
                    else:
                        assert answer[0]==160 and m.fake_sensor.regs[0,91]==64
                        assert m.fake_sensor.bank==7 and len(attempts)==2
                        stop(m)
                    cases+=1
        for active in (False,True):
            with Arm(im,layout=S.LAYOUT) as m:
                start(m,rf)
                if not active: stop(m)
                saved=m.u32(HW+124)
                resets=[]
                m.stub(0xe07f348,effect=lambda c:resets.append(1) or 1)
                answer=remote(m,15,True) if rf else call(m,setpkt(0x7f5f))
                assert answer[0]==160 and resets==[1] and not m.byte(HW)
                assert m.u32(HW+124)==saved and m.fake_sensor.bank==0
                if active:
                    assert (remote(m,10,True) if rf else call(m,setpkt(0x7f5a)))[0]==160
                    cycle(m,b)
                    stop(m)
                cases+=1
    return cases


def motion(b,im):
    # USB queue record and RF payload, after the native callback arithmetic.
    def clamp(v): return max(-32768,min(32767,v))
    checks=0
    for rf in (0,1):
        for mode in (0,1,2):
            with Arm(im,layout=S.LAYOUT) as m:
                if mode==0:
                    init_hw(m)
                    m.uc.mem_write(e1.TRANSPORT,bytes([rf]))
                    assert (remote(m,10,True) if rf else call(m,setpkt(0x7f5a)))[0]==160
                    sent=install_worker(m,rf)
                else:
                    sent=start(m,rf,base=219 if mode==2 else 91,worker=True)
                for x in (1,-1,127,-128,255,-256,32000,-32000,32767,-32768):
                    y=clamp(-x)
                    for carry in ((0,1000,-1000) if rf else (0,)):
                        if carry:
                            m.put32(0x2300d2d0,32)
                            m.uc.mem_write(0x2300e03e,struct.pack('<hh',-carry,carry))
                        n=len(sent)
                        if mode==0: frame(m,b,164,xy=(x,y))
                        elif mode==1:
                            # W268: the gate-only config walks the plain
                            # continuous controller; the 41/40 pause pair is
                            # unreachable, so the beat is one motion END plus
                            # the U write when the dither moved U.
                            import fixture253 as _F
                            if getattr(_F,'W268',False):
                                assert descriptor(m,0,0,b'\x16'+bytes(6))==32
                                m.uc.mem_write(rx,struct.pack('<BBBhh',255,164,191,x,y))
                                dynamic.end(m,b,7)
                                if m.byte(HW+1)==1:
                                    assert descriptor(m,1,1,bytes([194,m.byte(HW+80)]))==800
                                    dynamic.end(m,b,2)
                                assert m.byte(HW+1)==0
                            else:
                                gate_cycle(m,b,164,xy=(x,y))
                        else: cycle(m,b,164,xy=(x,y),markers=(190,191))
                        m.run(q.THREAD)
                        assert sent[n:]==[(clamp(x+carry),clamp(y-carry))],(rf,mode,x,carry,sent[n:])
                        checks+=1
                stop(m)
    return checks


def recipes(b,im):
    for entry in S.RECIPES.FLASH_RECIPES:
        def trace(image):
            return recipe_events(image,entry,target=S.RECIPES,runner=S.run)
        assert trace(im)==trace(b.image)
    return len(S.RECIPES.FLASH_RECIPES)


def main(B=B):
    b,im=B.build()
    with tempfile.TemporaryDirectory() as folder:
        for lab in (old.B,B):
            candidate=Path(folder)/(lab.LAB.name.split('-')[0]+'.hex')
            lab.build()[0].write(candidate)
            assert candidate.read_bytes()==(lab.LAB/candidate.name).read_bytes()
    old.sync.SYNC_WRITES[:]=SYNC
    results={}
    for fn in (recipes,axis,motion,takeover,old.feedback,old.failures,old.sync.legacy_test,
               old.manual_boot,old.sync.register_guards239,dynamic.repeated_stop,
               dynamic.wrap_stats,dynamic.realign,dynamic.route_order,dynamic.watchdog,
               old.hw_feed,dynamic.real_pipeline,old.sync.bench,old.sync.diagnostics240,old.test):
        results[fn.__name__]=fn(b,im,cycle) if fn is old.test else fn(b,im)
        print(fn.__name__,results[fn.__name__],flush=True)
    for rf in (0,1):
        for mode in range(3):
            case=test_lift252.seq_status(b,im,rf,mode,cycle)
            assert case['lift']['produced']==['a4bf00000000']
    results['lift']=6
    path=B.LAB/(B.LAB.name.split('-')[0]+'.hex')
    baseline=factory_check.run_image(b.source)
    assert len(baseline)==192 and factory_check.run_image(path)==baseline
    results['factory_equal']=len(baseline)
    results['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
    (B.LAB/('test'+path.stem[1:]+'.json')).write_text(json.dumps(results,indent=2))
    print('PASS',results)

if __name__=='__main__': main()
