"""W252: compiled UI -> relay crop -> mouse Thumb. Crystal R45 ACK -> mouse Thumb."""
from test252 import *
sys.path.insert(0,str(B.LAB.parent/'W237-LAB'))
import base64,subprocess,rf237
sys.path.insert(0,str(B.LAB.parent/'W225-LAB'/'rx'))
import test45 as crystal
from test_wireless_cfg import relay

def packets():
    body=r"""
$ErrorActionPreference='Stop'
$a=[Reflection.Assembly]::LoadFile((Resolve-Path ../../h20-driver/OrcusH20Config-W252.exe).Path)
$c=$a.GetType('OrcusH20Config.SensorCfg')
$d=$a.GetType('OrcusH20Config.OrcusDevice')
foreach ($schema in 560,561,562,563,564,565,566,567,568,569,570,571,572,573,574,575,576) {
    foreach ($run in 0,8,40,64,248) {
        if (($schema -eq 560) -ne ($run -eq 0)) { continue }
        foreach ($gain in 0,1,4) {
            $p=$c::PackR1Ex($schema,20,90,$gain,$run,0,0)
            $word=([int]$p[0] -shl 8) -bor ([int]$p[1] -shl 16) -bor ([int]$p[2] -shl 24)
            $cfg=$c::ParseR1($schema,[int[]]@($word,3,0,0,0,0,0,0,0,0,0,0))
            if ($cfg.Phase -ne 20 -or $cfg.Period -ne 90 -or $cfg.Run -ne $run -or $cfg.Gain -ne $gain -or $cfg.Mode -ne 3) {throw 'bad parse'}
            if ($schema -eq 576) {
                [Convert]::ToBase64String($d::DiagRequest(2,8,$true,$p,1,$true))
            }
        }
    }
}
"""
    output=subprocess.check_output(['powershell','-NoProfile','-Command',body],cwd=B.LAB)
    return [base64.b64decode(x) for x in output.splitlines()]

def legacy_packet():
    body=r"""
$ErrorActionPreference='Stop'
$a=[Reflection.Assembly]::LoadFile((Resolve-Path ../../h20-driver/OrcusH20Config-W252.exe).Path)
$c=$a.GetType('OrcusH20Config.SensorCfg')
$d=$a.GetType('OrcusH20Config.OrcusDevice')
$p=$c::PackR1Ex(576,20,90,1,40,0xA4,3)
if ($p.Length -ne 5) { throw 'PackR1Ex length' }
[Convert]::ToBase64String($d::DiagRequest(2,8,$true,$p,1,$true))
"""
    output=subprocess.check_output(['powershell','-NoProfile','-Command',body],cwd=B.LAB)
    return base64.b64decode(output.splitlines()[0])

def remote(m,page,write=False,payload=b'',length=8):
    h=bytearray(setpkt(0x7f50+page) if write else getpkt(page))
    h[2:4]=bytes([2,length])
    h[14:14+len(payload)]=payload
    return call(m,relay(bytes(h)))

def descriptor(m,phase,channel,data):
    assert m.byte(HW+1)==phase
    assert [m.u32(TIMER+0x1c0+4*i) for i in range(6)]==[0x80000000 if i==channel else 0 for i in range(6)]
    assert m.u32(SPIM+0x740)==m.u32(SPIM+0x708)==len(data)
    assert bytes(m.uc.mem_read(m.u32(SPIM+0x73c),len(data)))==data
    return m.u32(TIMER+0x540+4*channel)

def gate_cycle(m,b,status,xy=(5,-3),gate=191):
    assert descriptor(m,0,0,bytes([22])+bytes(6))==32
    if getattr(__import__('fixture253'),'W268',False):
        # W268: the gate-only config walks the plain continuous controller
        # and the 41/40 pause pair is unreachable by construction. The beat
        # is one motion END plus the U write when the dither moved U; the
        # pause/release return slots carry no meaning here.
        m.uc.mem_write(rx,struct.pack('<BBBhh',255,status,gate,*xy))
        dynamic.end(m,b,7)
        if m.byte(HW+1)==1:
            assert descriptor(m,1,1,bytes([194,m.byte(HW+80)]))==800
            dynamic.end(m,b,2)
        assert m.byte(HW+1)==0
        return None,None,m.u32(TIMER+0x548)
    protected='abort263' in b.symbols
    if protected and m.u32(TIMER+0x554)==1616:
        m.put32(TIMER+0x554,169)
    before=m.u32(HW+116)
    good=(gate&247)==183 and (status&136)==128
    m.uc.mem_write(rx,struct.pack('<BBBhh',255,status,gate,*xy))
    dynamic.end(m,b,7)
    assert m.u32(HW+116)==(max(0,before-1) if good else 4)
    pause=None
    if good and not before:
        pause=descriptor(m,2,4,bytes([192,65]))
        assert pause==(448 if protected else 216)
        if protected: m.put32(TIMER+0x554,pause+57)
        dynamic.end(m,b,2)
    release=descriptor(m,3,3,bytes([192,64]))
    u=m.byte(HW+80)
    origin=576 if protected else 304
    assert release==origin+2*(u-80)
    assert origin<=release<=origin+65
    if protected: m.put32(TIMER+0x554,1616)
    dynamic.end(m,b,2)
    assert m.byte(HW+1)==0
    return pause,release,m.u32(TIMER+0x548)


def cycle(m,b,status,xy=(5,-3),gate=191,markers=(199,199)):
    assert descriptor(m,0,0,bytes([22])+bytes(6))==32
    prev=m.byte(HW+80)
    m.uc.mem_write(rx,struct.pack('<BBBhh',255,status,gate,*xy))
    dynamic.end(m,b,7)
    u=m.byte(HW+80)
    assert 80<=u<=105,u
    if prev!=u:
        assert descriptor(m,1,1,bytes([194,u]))==320
        dynamic.end(m,b,2)
    for a,d,v in zip((512,1512),(672,1672),markers):
        assert descriptor(m,2,4,b'\x07')==a
        m.uc.mem_write(rx,b'\xff')
        dynamic.end(m,b,1)
        assert descriptor(m,3,3,b'\0')==d
        m.uc.mem_write(rx,bytes([v]))
        dynamic.end(m,b,1)
    assert descriptor(m,0,0,bytes([22])+bytes(6))==32
    return u,m.byte(HW+81),m.u32(TIMER+0x548)


def main():
    b,im=B.build()
    ps=packets()
    assert len(ps)==12
    # rf237 parser field mapping on synthetic words (real Thumb replies below)
    w8=[7|(20<<8)|(90<<16)|(0x41<<24), 3|(0x11<<24), 100, 1, 2, 3, 4,
        0xfff0|(0x1234<<16), 90|(7<<8)|(2<<16)|(255<<24), 0x17<<24, 99, 0x0102<<8]
    p8=rf237.parse8(w8)
    assert (p8['watchdog'],p8['phase_us'],p8['base'],p8['run_min'],p8['gain'])==(7,20,90,64,1)
    assert (p8['mode'],p8['status'],p8['reads'],p8['errors'],p8['busy'])==(3,0x11,100,1,2)
    assert (p8['miss'],p8['hit'],p8['integral_q15'],p8['residue'])==(3,4,-16,0x1234)
    assert (p8['u'],p8['strong_run'],p8['boost'],p8['gap'],p8['weak'])==(90,7,2,255,True)
    assert (p8['end_us'],p8['decoded'],p8['overrun'])==(0x17,99,2)
    # W240 page 8 moves accepted to w3 and the legacy word to w11.
    p8240=rf237.parse8_240([0x015a1400,3,524,129,2,3,4,5,90,0x17<<24,99,0x03a4])
    assert (p8240['phase_us'],p8240['base'],p8240['gain'],p8240['reads'])==(20,90,1,524)
    assert (p8240['accepted'],p8240['legacy'],p8240['high_dpi'],p8240['errors'],p8240['overrun'])==(129,0x03a4,3,None,None)
    for page in (4,8):
        q=rf237.request(page,1)
        assert q[3]==2 and q[4]==8 and q[6]==0x96 and q[13:15]==(0x7f50+page).to_bytes(2,'little')
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        legacy=legacy_packet()
        assert len(legacy)==65 and legacy[3:5]==bytes([2,16])
        assert (legacy[18],legacy[19])==(0xA4,3)
        assert call(m,relay(legacy[1:]))[0]==160
        lw=struct.unpack('<12I',remote(m,8)[16:])
        assert (lw[11]&0xffff)==(0xA4|(3<<8)),hex(lw[11])
        for raw in ps:
            assert raw[3:5]==bytes([2,16])
            assert call(m,relay(raw[1:]))[0]==160
            assert remote(m,8)[17:20]==raw[15:18]
        saved=m.u32(HW+124)
        for n in (7,8,9,15,17):
            assert remote(m,8,True,b'\x01\x5a\x01',n)[0]==163
        for data in (bytes([125,90,1]),bytes([253,90,1]),bytes([20,218,1]),bytes([148,207,1]),bytes([148,234,1]),bytes([255,90,1]),bytes([20,79,1]),bytes([20,90,69])):
            assert remote(m,8,True,data,16)[0]==163
        assert m.u32(HW+124)==saved
        for page in (2,3,4,5,6,7,11):
            assert remote(m,page)[0]==163
        assert remote(m,8)[0]==160
        reply=remote(m,8)
        words=struct.unpack_from('<12I',reply,16)
        assert rf237.parse8_240(words)['raw']==list(words)
        req=rf237.request(8,1)
        reply2=bytearray(b'\0'+call(m,relay(req[1:])))
        reply2[1]=2
        assert rf237.parse(reply2,req)[0]==0x240
        reply2[9]^=1
        assert rf237.parse(reply2,req) is None
        assert remote(m,8,True,bytes([20,90,65]),16)[0]==160
        assert remote(m,10,True)[0]==160
        assert remote(m,8,True,bytes([20,90,1]),16)[0]==163
        assert remote(m,9,True)[0]==160 and m.fake_sensor.bank==0
    d=crystal.d
    with Arm(im,layout=S.LAYOUT) as m,crystal.device() as r:
        init_hw(m)
        m.ends.update((0x230038ae,0x230039a0))
        m.stub(0xe07ef18,value=0)
        m.uc.mem_write(e1.TRANSPORT,b'\1')
        m.uc.mem_write(0x2300e707,b'\1')
        assert remote(m,8,True,bytes([148,218,1,0,0]),16)[0]==160
        assert remote(m,10,True)[0]==160
        assert d.request(r,1)[0]==160
        pkt=0x23020000
        def receive(t,p):
            m.put32(e1.GRTC,t)
            m.uc.mem_write(pkt+0x146,p)
            m.setreg('r4',pkt)
            m.run(0x23003998)
            assert m.reg('pc')==0x230038ae and m.reg('r4')==pkt
        delivered=0
        for k in range(1,525):
            t=10000+125*k
            phase=124 if k%8==0 else 0
            d.sof(r,t,k)
            p=d.ack(r,t+phase,0)
            if k%4==0 and k!=32:
                assert p[2:6]==bytes([168,225,phase,k%256]),(k,p)
                receive(t+phase,p)
                assert m.u32(HW+24)==t
                receive(t+phase+1,p)
                assert m.u32(HW+20)==t+phase
                delivered+=1
            m.put32(e1.GRTC,t+phase+4)
            m.put32(TIMER+0x554,180)
            cycle(m,b,164 if k%20 else 36,markers=(190+(k-1)%12,190+k%12))
        w=struct.unpack('<12I',remote(m,8)[16:])
        assert w[7]==522 and w[0]>>8&255==148
        assert w[3]==delivered-1 and w[9]>>8&255==2 and w[2]==524,(delivered,w)
        assert (w[11]&0xffff)==0,(w[11],)
        for phase,seq in [(125,4),(0,3)]:
            receive(t+500,bytes([5,0,168,225,phase,seq,0]))
            assert m.byte(HW+38)==0
        assert remote(m,9,True)[0]==160 and m.byte(HW)==0
    result=dict(sha256=hashlib.sha256((B.LAB/'W252.hex').read_bytes()).hexdigest(),
                compiled_payloads=len(ps),legacy_payload=legacy.hex(),frames=w[2],early=w[7],
                delivered=delivered,accepted=w[3],legacy_word=w[11]&0xffff)
    print(result)
    (B.LAB/'wireless252.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
