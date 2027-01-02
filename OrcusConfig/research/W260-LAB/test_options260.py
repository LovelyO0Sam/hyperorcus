"""WinForms selections -> HID framing -> mouse Thumb -> checked SPI writes."""
from test_wireless260 import *

def main():
    driver=B.LAB.parent.parent/'h20-driver'
    output=subprocess.check_output(['powershell','-NoProfile','-File','test_r1_w260.ps1','-Packets'],cwd=driver)
    packets=[base64.b64decode(line) for line in output.splitlines()]
    assert len(packets)==540
    b,im=B.build()
    for i,raw in enumerate(packets):
        index,mode=divmod(i,3)
        radio=index>=90
        assert raw[3:5]==(bytes([2,16]) if radio else bytes([0,8]))
        ds,smooth,dead,high=index%90//30,index%30//15,index%15//5,index%5
        with Arm(im,layout=S.LAYOUT) as m:
            init_hw(m)
            # Seed the two actual profile values. The sensor setup must
            # preserve Motion Sync, and follow Ripple unless overridden.
            m.fake_sensor.regs[13,0x48]=0xfc+(i%2)
            ripple=0x80+2*((i//2)%2)
            m.fake_sensor.regs[13,0x4f]=ripple
            def command(page):
                return remote(m,page,True) if radio else call(m,setpkt(0x7f50+page))
            assert call(m,relay(raw[1:]) if radio else raw[1:])[0]==160
            assert command(10)[0]==160
            assert m.fake_sensor.regs[7,66]==(90 if mode==2 else 25)
            response=remote(m,8) if radio else call(m,getpkt(8))
            assert response[14:16]==b'\x48\x02' and response[60:62]==raw[18:20]
            assert response[17:19]==bytes([(20,148,148)[mode],(90,90,218)[mode]])
            m.stub(0xe07ef18,value=0)
            if mode==0:
                assert frame(m,b,164)==90
            elif mode==1:
                assert gate_cycle(m,b,164)[1]==324
            else:
                assert cycle(m,b,164)[:2]==(89 if raw[17]&7 else 90,90)
            regs=m.fake_sensor.regs
            assert regs.get((0,0x4e))==(3 if ds==1 else None)
            assert regs.get((5,0x44))==(0x45 if ds==2 else None)
            assert regs.get((12,0x4d))==(2 if smooth else None)
            assert regs.get((24,0x54))==(2 if smooth else None)
            assert regs.get((6,0x6b))==[None,0,63][dead]
            assert regs.get((13,0x4f))==[ripple,0,128,129,130][high]
            assert regs[13,0x48]==0xfc+(i%2)
            assert regs[0,91]==64
            assert regs.get((0,0x47))==(1 if high else None)
            assert m.fake_sensor.bank==7 and command(9)[0]==160 and m.fake_sensor.bank==0
    timing=subprocess.check_output(['powershell','-NoProfile','-File','test_r1_w260.ps1','-TimingPackets'],cwd=driver)
    packets=[base64.b64decode(line) for line in timing.splitlines()]
    assert len(packets)==310
    for i,raw in enumerate(packets):
        radio,code=divmod(i,155)
        gain,idx=divmod(code,31)
        threshold=8*(idx+1)
        # Initial U 90. Five unit votes, then four points per vote.
        crossing=5+(threshold-5+3)//4
        with Arm(im,layout=S.LAYOUT) as m:
            init_hw(m)
            assert call(m,relay(raw[1:]) if radio else raw[1:])[0]==160
            assert (remote(m,10,True) if radio else call(m,setpkt(0x7f5a)))[0]==160
            m.stub(0xe07ef18,value=0)
            for tick in range(crossing+2):
                u,center,_=cycle(m,b,markers=(100+tick,101+tick))
                votes=max(0,tick-1)
                assert center==90+int(gain>0 and votes>=crossing)
                assert u==(89 if gain and tick<3 else center+(max(1,gain-int(votes<=2)) if gain and votes else 0))
            assert m.u32(HW+76)==crossing
            assert (remote(m,9,True) if radio else call(m,setpkt(0x7f59)))[0]==160
    print('PASS 310 UI gain/threshold pairs -> actual U and center transitions')
    print('PASS 270 wired + 270 relayed UI -> register combinations')

if __name__=='__main__': main()
