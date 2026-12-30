"""Exercise the actual Thumb entry points with simulated SPI and IPC."""
from test_smooth import *
import recipe226
import clock320
import test210


def clocks(image, base, spec):
    clock320.verify_patched(image, spec)
    request = spec['request']
    assert image.get(request, 48) == base.get(request, 48)
    original = bytearray(base.get(spec['init'], 124))
    original[spec['boot'] - spec['init']] = 0
    assert image.get(spec['init'], 124) == original
    ipc = int(clock320._disasm(image, request + 28, 4)[0].op_str[1:], 0)
    for ready, mask in itertools.product((0, 1), repeat=2):
        with Arm(image, layout=S.LAYOUT) as m:
            m.uc.mem_write(image.u32(request + 44) + 4, bytes([ready]))
            packets = []
            def send(cpu):
                packets.append(bytes(cpu.uc.mem_read(cpu.reg('r0'), cpu.reg('r1'))))
                return 0
            m.stub(ipc, effect=send)
            m.setreg('r5', 0x23025000)
            m.setreg('primask', mask)
            m.ends.add(spec['boot'] + 6)
            m.run(spec['boot'] - 2)
            assert packets == [struct.pack('<HIB', 0x901, 0x23025000, 0)] * ready
            assert m.reg('r0') == 1-ready and m.reg('primask') == mask and m.reg('sp') == S.LAYOUT.stack


def sensor(im,schema=0x226):
    for dead, high, fps in itertools.product(range(3), range(5), range(13)):
        with Arm(im, layout=S.LAYOUT) as m:
            init_hw(m)
            flags = (dead << 6) | (0x26 if fps else 0)
            packed = fps | high << 4
            r = call(m, setpkt8([flags, packed]))
            assert r[0] == 0xa0 and r[14:16] == struct.pack('<H',schema)
            assert words(m)[:3] == (flags | packed << 8, 8000 + fps*1000, 40000)
            assert call(m, setpkt(0x7f5a))[0] == 0xa0
            fs = m.fake_sensor
            assert fs.bank == 7
            assert fs.regs.get((6,107)) == (None,0,63)[dead]
            assert fs.regs.get((13,79)) == (None,0,128,129,130)[high]
            assert fs.regs.get((0,71)) == (1 if high else None)
            if fps:
                assert fs.regs[7,66] == [20,22,20,36,33,31,29,27,25,24,22,21,20][fps]
    for reg in [(6,107),(13,79)]:
        with Arm(im,layout=S.LAYOUT) as m:
            init_hw(m)
            replay = []
            m.stub(0xe07f348,effect=lambda c: replay.append(True) or 1)
            fs = m.fake_sensor
            read = fs.rd
            fs.rd = lambda r: 17 if (fs.bank,r)==reg else read(r)
            assert call(m,setpkt8([64,32]))[0]==0xa0
            assert call(m,setpkt(0x7f5a))[0]==0xa3 and replay==[True] and m.byte(HW)==0
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        for bad in ([192,0],[12,0],[0,80],[0,13],[0,79],[255,255]):
            assert call(m,setpkt8(bad))[0]==0xa3 and words(m)[0]==0


if __name__ == '__main__':
    b, im = recipe226.build()
    here = Path(__file__).parent
    from pair import Image
    assert Image(here/'W226.hex').mem == im.mem
    clocks(im, Image(here/'previous/W222.hex'), clock320.MOUSE)
    clocks(Image(here/'rx/R43.hex'), Image(here/'previous/R42.hex'), clock320.RECEIVER)
    with Arm(im,layout=S.LAYOUT) as m:
        init_hw(m)
        assert call(m,setpkt8([0xa6,0x4c]))[0]==0xa0
        assert call(m,setpkt(0x7f5a))[0]==0xa0
        m.uc.mem_write(HW+124,bytes([255]))
        m.put32(TIMER,0)
        for _ in range(16):
            m.run(b.symbols['hw_deferred'])
        assert m.byte(HW+124)==0 and words(m)[0]&65535==0x4ca6
        assert call(m,setpkt(0x7f59))[0]==0xa0
        assert words(m)[0]&65535==0x4ca6
    sensor(im)
    for fn in (stock_apply,smooth_apply,combined_apply,smooth_fail):
        fn(b,im)
    print('PASS clock IPC, 195 recipe combinations, rejection and rollback')
    test210.main(recipe226.build,'W226.hex','test226.json')
