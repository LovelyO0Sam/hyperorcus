"""CPURAD 0.0.1.9 rate decoder, SOF route and radio compare tests."""
import struct
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from superlamzu.common import assemble
from superlamzu.emulation import Arm
from superlamzu.verify import patched_image
from . import receiver

RATE, DECODE, GATE = 0x23004443, 0x0E0B2B78, 0x23001CD4
PERIOD, RADIO = 0x2300456E, 0x53028000
ORIGINAL = bytes.fromhex(
    '124b187808280fd8f8b10138072807d8dfe800f0081606040606061420207047'
    '002070470820704720280bd040280bd0a0f1100358425841c000704740207047'
    '10207047042070470220704743440023')


def install(builder):
    if builder.image.get(DECODE,len(ORIGINAL)) != ORIGINAL:
        raise ValueError('Unexpected Crystal rate decoder')
    # Keep the address literal and entry loads. The original sparse
    # encoding accepts powers of two only, with a discontinuity at 16.
    site = DECODE + 4
    code = assemble([
        'cmp r0,#32', 'beq four', 'blo low',
        'cmp r0,#64', 'beq two',
        'zero:', 'movs r0,#0', 'bx lr',
        'low:', 'cmp r0,#16', 'beq eight',
        'subs r3,r0,#1', 'tst r3,r0', 'bne zero',
        'lsls r0,r0,#3', 'bx lr',
        'eight:', 'movs r0,#8', 'bx lr',
        'four:', 'movs r0,#4', 'bx lr',
        'two:', 'movs r0,#2', 'bx lr'], site)
    if len(code) > len(ORIGINAL)-8:
        raise ValueError('Rate branch exceeds stock block')
    builder.edit(site,code,'Shorten direct 8K route without changing divider values')


def verify(builder):
    counts = []
    with Arm(builder.image,layout=receiver.LAYOUT) as stock, Arm(
            patched_image(builder),layout=receiver.LAYOUT) as patched:
        for arm in (stock,patched):
            arm.ends.update([0x230019fe,0x23001a88])
            for rate in range(256):
                arm.uc.mem_write(RATE,bytes([rate]))
                expected = {1:8,2:16,4:32,8:64,16:8,32:4,64:2}.get(rate,0)
                if arm.run(DECODE) != expected or arm.run(GATE) != bool(expected):
                    raise ValueError(f'Crystal route mismatch {rate}')
                arm.setreg('r4',0x23022000)
                arm.setreg('r7',8)
                arm.run(0x230019f2)
                if expected:
                    if arm.reg('pc') != 0x230019fe or arm.reg('r0') != 0x23022006:
                        raise ValueError('Wrong ring delivery')
                elif (arm.reg('pc'),arm.reg('r0'),arm.reg('r1'),arm.reg('r2')) != (
                        0x23001a88,2,0x23022006,8):
                    raise ValueError('Wrong USB delivery')
            trace = []
            arm.add_hook(UC_HOOK_CODE,lambda uc,pc,size,data: trace.append(pc))
            samples = {}
            for rate in (16,32,64,128):
                trace.clear()
                arm.uc.mem_write(RATE,bytes([rate]))
                arm.run(GATE)
                samples[rate] = len(trace)
            counts.append({str(k):v for k,v in samples.items()})
        if counts[1]['128'] >= counts[0]['128'] or any(counts[1][k] > counts[0][k] for k in counts[0]):
            raise ValueError('8K path did not shorten')
        startup = sof_startup(patched)
        cases = radio_checks(patched)
    return dict(rate_cases=256,gate_instructions=counts,compare_cases=cases,sof_startup=startup)


def radio_checks(cpu):
    # Execute stock state 6 with a controlled CC0 and capture-5 clock.
    # Stop before the channel-enable write. No radio hardware is involved.
    cpu.uc.mem_map(RADIO,4096)
    cpu.ends.add(0x23002BD2)
    writes = []
    def timer(uc,access,address,size,value,data):
        writes.append((address-RADIO,value))
        if address == RADIO+0x54:
            cpu.put32(RADIO+0x554,now)
    cpu.add_hook(UC_HOOK_MEM_WRITE,timer,begin=RADIO,end=RADIO+4095)
    cases = 0
    for rate,period,divider in ((16,250,8),(32,250,4),(64,250,2),(128,125,1)):
        cpu.run(0x230029AC,rate)
        if (bytes(cpu.uc.mem_read(PERIOD,4)) != struct.pack('<HH',period,2*period)
                or cpu.byte(0x23004445) != divider):
            raise ValueError('Unexpected RF period pair')
        for capture in (0,16,17,19,21,22,period-1):
            base = period if 17 <= capture <= 21 else 2*period
            for now in (0,base-40,base-39,base-38):
                cpu.put32(RADIO+0x540,capture)
                cpu.setreg('r5',1)
                writes.clear()
                cpu.run(0x23002C12,0,0,6)
                expected = [(0x54,1)]
                if now < base-39:
                    expected += [(0x54c,base-19),(0x548,base-39)]
                if writes != expected:
                    raise ValueError((rate,capture,now,writes,expected))
                cases += 1
    return cases


def mouse_probe(builder):
    from . import sensor
    for image in (builder.image,patched_image(builder)):
        with Arm(image,layout=sensor.LAYOUT) as cpu:
            gpio = 0x5f938000
            cpu.uc.mem_map(gpio,4096)
            outputs = []
            def record(uc,access,address,size,value,data):
                outputs.append((address-gpio,value))
            cpu.add_hook(UC_HOOK_MEM_WRITE,record,begin=gpio,end=gpio+4095)
            # Replay pin selection and the reset sequence up to the first SPI write.
            cpu.ends.update([0x0e07f1ec,0x0e07f0cc])
            cpu.stub(0xe087d62)
            cpu.run(0xe07f1dc,0xe089fa7)
            cpu.run(0xe07f078)
            if outputs != [(offset,1<<pin) for pin in (7,4) for offset in (4,8,4)]:
                raise ValueError(f'Sensor GPIO sequence changed {outputs}')
            cpu.ends.clear()
            # Decoder gets RX+1. Exercise every possible motion/status byte.
            cpu.stub(0xe087d88)
            cpu.put32(0x2300df70,0)
            cpu.uc.mem_write(0x2300f382,b'\x01')
            for status in range(256):
                cpu.uc.mem_write(0x23022000,bytes([status,0xa5,1,2,3,4]))
                cpu.run(0xe07eee0,0x23022000,6)
                fields = bytes(cpu.uc.mem_read(0x2300e04e,6))
                if (fields != bytes([status>>7,status>>3&1,1,2,3,4])
                        or cpu.byte(0x2300f377) != 0xa5
                        or cpu.byte(0x2300f378) != (1 ^ (status>>5&1))):
                    raise ValueError('Unexpected motion burst decoding')
    counts = capture_counts(patched_image(builder))
    if counts != [21,16]:
        raise ValueError(f'Unexpected wired capture instruction counts {counts}')
    return dict(status_cases=256, output_pins=[7,4], usb_spi_capture_instructions=counts)


def capture_counts(image):
    from . import mouse as M, wired as W, sensor
    counts = []
    with Arm(image,layout=sensor.LAYOUT) as cpu:
        spi = 0x5f9a5000
        cpu.uc.mem_map(spi,4096)
        cpu.uc.mem_map(M.TIMER,4096)
        cpu.ends.update([W.SPI+6,W.USB+4])
        cpu.uc.mem_write(M.STATE+W.OFFSET,b'\x30')
        cpu.uc.mem_write(M.STATE+W.OFFSET+19,b'\x08')
        cpu.uc.mem_write(M.TIMER_READY,b'\x01')
        cpu.uc.mem_write(M.native_lock.TRANSPORT,b'\x00')
        cpu.setreg('r5',1)
        trace = []
        cpu.add_hook(UC_HOOK_CODE,lambda uc,pc,size,data: trace.append(pc))
        def timestamp(uc,access,address,size,value,data):
            counts.append(len(trace))
        cpu.add_hook(UC_HOOK_MEM_WRITE,timestamp,begin=M.TIMER+0x48,end=M.TIMER+0x4c)
        cpu.run(W.USB,0,0,0x23022000,8)
        trace.clear()
        cpu.run(W.SPI,0,0,0,spi)
        if len(counts) != 2:
            raise ValueError('Missing wired timestamp')
    return counts


def sof_startup(cpu):
    # Exercise the init and start functions separately. Never infer that
    # an actual device reaches START solely from the presence of the routine.
    timer = receiver.TIMER
    cpu.uc.mem_map(timer,4096)
    cpu.uc.mem_write(receiver.STATE-4,bytes(20))
    cpu.run(0xe0b1b50)
    if (cpu.u32(timer+4),cpu.u32(timer),cpu.byte(receiver.ENABLE)) != (1,0,1):
        raise ValueError('Unexpected receiver timer initial state')
    for _ in range(80):
        cpu.run(receiver.VENEER)
    if cpu.byte(receiver.STATE) or cpu.u32(timer):
        raise ValueError('Unarmed SOF callback unexpectedly started timer')
    cpu.run(0xe0b1b90)
    if (cpu.byte(receiver.STATE),cpu.u32(timer)) != (1,1):
        raise ValueError('Receiver start path changed')
    for _ in range(65):
        cpu.run(receiver.VENEER)
    if cpu.byte(receiver.STATE) != 2:
        raise ValueError('Receiver acquisition threshold changed')
    cpu.put32(timer+0x540,125)
    cpu.run(receiver.VENEER)
    if cpu.byte(receiver.STATE) != 3 or cpu.u32(timer+0x54c) != 250:
        raise ValueError('Synthetic 125 tick reference not accepted')
    return dict(unarmed_callbacks=80,explicit_start_acquires=True)
