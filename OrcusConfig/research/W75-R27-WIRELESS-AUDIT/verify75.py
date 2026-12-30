"""W75 passive RF telemetry Thumb verification (offline only)."""
from firmware75 import *
from itertools import product
from rf_tap import SITE
from phase_rf_closedloop import PACKET,M_SEQ,R_TIMER,NativeHarness
from unicorn.arm_const import UC_ARM_REG_PRIMASK
from audit import load
from pair import R
from phase_rf_ack_lifecycle import ordinary
from checks65 import recipes
from superlamzu.emulation import Arm as Core
RF=D+76

def words(a):return struct.unpack('<12I',a.uc.mem_read(RF,48))
def req(a,key):
    a.uc.mem_write(M.PACKET,packet(kind=key));a.run(M.GROUP1)
    return bytes(a.uc.mem_read(M.PACKET,64))
def boot(a,b):
    a.stub(0xe0745bc,value=17);a.run(b.symbols["init65"],2)
    assert a.u32(D+48)==TAG and words(a)==(0,)*12
    a.uc.mem_write(e1.TRANSPORT,b'\1')
    a.uc.mem_write(M.RADIO_STATE+1,b'\1\1')
    a.uc.mem_write(M.RADIO_STATE+0x186,b'\x08')
    a.uc.mem_write(M.TICKS,b'\x08')
    a.uc.mem_write(M.DIVIDER,b'\1')
    a.ends.update([0x230038ae,0x230039a0])
def send(a,p,mask=0):
    a.uc.mem_write(PACKET+0x146,p)
    a.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
    for r in ('r0','r1','r2','r5','r6','r7','r8','r9','r10','r11','r12'):a.setreg(r,0x800+int(r[1:]))
    a.setreg('r4',PACKET)
    original=tuple(a.reg('r'+str(i)) for i in range(13));sp=a.reg('sp')
    a.run(SITE)
    assert a.reg('pc')==(0x230038ae if p[2]==0xa8 else 0x230039a0)
    assert a.uc.reg_read(UC_ARM_REG_PRIMASK)==mask and a.reg('sp')==sp
    assert all(a.reg('r'+str(i))==v for i,v in enumerate(original) if i!=3)
    assert a.reg('r3')==p[2]
def pkt(stamp,phase=64,marker=0xde,tail=0x5c,n=6,kind=0xa8):return bytes([n,0,kind,marker,phase,stamp,tail])
def verify():
    b,im=build();results=recipes(b,im)
    cases=0
    with Arm(im,layout=S.LAYOUT) as a:
        boot(a,b);send(a,pkt(2));assert words(a)==(0,)*12
        assert req(a,'rfarm')[0]==0xa0 and words(a)[0]==1
        for stamp in (254,0,2,2,4,28,30,31,32):
            send(a,pkt(stamp));cases+=1
        w=words(a);assert w[:6]==(1,5,1,1,0x14020,1),w
        q=req(a,'rfstats');assert q[0]==0xa0 and q[3]==58 and q[16:64]==a.uc.mem_read(RF,48)
        # Stop retains counters and disables writes.
        assert req(a,'rfstop')[0]==0xa0;old=words(a);send(a,pkt(34));assert words(a)==old and old[0]==0
        for flag in (0,1):
            a.uc.reg_write(UC_ARM_REG_PRIMASK,flag)
            assert req(a,'rfarm')[0]==0xa0 and a.uc.reg_read(UC_ARM_REG_PRIMASK)==flag
            assert words(a)==(1,0,0,0,0,0,8192,0,0,0,0,0)
            for field,values in ((e1.TRANSPORT,(0,2)),(M.RADIO_STATE+1,(0,)),(M.RADIO_STATE+2,(0,)),(M.RADIO_STATE+0x186,(0,4)),(M.TICKS,(1,2,4)),(M.DIVIDER,(0,2))):
                v=a.byte(field)
                for val in values:
                    a.uc.mem_write(field,bytes([val]));send(a,pkt(2),flag);assert words(a)[1:6]==(0,)*5 and words(a)[6]==8192,(hex(field),val,flag,words(a))
                    cases+=1
                a.uc.mem_write(field,bytes([v]))
            for n,kind,marker,phase,stamp,tail in product((2,6),(0xa8,0xaa,0x31),(0xde,0xdb,0),(0,124,125,255),(0,1,254,255),(0x5c,0)):
                # Fresh seed for each case; tests no prior stale vote.
                a.uc.mem_write(RF+4,bytes(44))
                before=words(a)
                send(a,bytes([n,0,kind,marker,phase,stamp,tail]),flag)
                w=words(a)
                if n==6 and kind==0xa8 and marker==0xde:
                    if phase<125 and stamp%2==0 and tail==0x5c:assert w[4]==0x10000|(phase<<8)|stamp and w[3]==0
                    else:assert w[3]==1 and w[4]==0
                else:assert before==w
                cases+=1
            assert a.uc.reg_read(UC_ARM_REG_PRIMASK)==flag
        # No ARM while native wired PLL owns or has a lease.
        a.put32(D+20,1);assert req(a,'rfarm')[0]==0xa3;a.put32(D+20,0)
        a.put32(D+24,115);assert req(a,'rfarm')[0]==0xa3;a.put32(D+24,0)
        a.put32(D+48,0);assert req(a,'rfstats')[0]==0xa3 and req(a,'rfarm')[0]==0xa3
    # W75 retained W74 wired path; extra fifth recipe ABI explicitly checked using real native traces.
    fifth=S.RECIPES.FLASH_RECIPES[4]
    def abi(image,ok,ret,entry):
        with Core(image,layout=S.LAYOUT) as m:
            trace=[]
            def write(c):trace.append((c.reg('r0'),c.reg('r1'),c.reg('sp')));return ret
            def read(c):
                if ok:c.uc.mem_write(c.reg('r1'),b'\xd7')
                return int(ok)
            m.stub(S.WRITE,effect=write);m.stub(S.READ,effect=read)
            for k in range(4,12):m.setreg('r'+str(k),k+123)
            value=m.run(entry)
            return trace,value,m.reg('sp'),[m.reg('r'+str(k)) for k in range(4,12)]
    for ok,ret,entry in product((True,False),(0,1,0x76543210),(fifth,S.RECIPES.FLASH_RECIPES[6])):assert abi(b.image,ok,ret,entry)==abi(im,ok,ret,entry)
    old=load()
    assert ordinary(old['receiver_cpurad'],old['mouse'],R,S,Arm)==ordinary(old['receiver_cpurad'],im,R,S,Arm)
    from paired75 import check_pair
    results.update(check_pair(b,im,old['receiver_cpurad']))
    results.update(rf_tap_cases=cases,extra_recipe_abi_cases=12,ordinary_ack_scenarios=8,ordinary_acknowledged=208,hardware_tested=False,mmio_accesses=0)
    return results
if __name__=='__main__':
    r=verify();(LAB/'w75-tap-evidence.json').write_text(json.dumps(r,indent=2),encoding='utf-8');print(r)



