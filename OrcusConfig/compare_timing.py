"""Replay identical synthetic timing inputs on local mouse HEX files."""
from pathlib import Path
import hashlib
import json
import random
import sys

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root/'bin/source'))
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from superlamzu.emulation import Arm
from superlamzu.hexfile import Image
from ORCUS import mouse as M, sensor, wired as W


def radio(image):
    with Arm(image, layout=sensor.LAYOUT) as cpu:
        trace = []
        cpu.ends.add(M.SLOT+8)
        cpu.uc.mem_write(M.STATE+2, bytes([1]))
        cpu.uc.mem_write(M.TIMER_READY, bytes([1]))
        cpu.uc.mem_write(M.native_lock.TRANSPORT, bytes([1]))
        cpu.uc.mem_write(M.STATE+94, bytes([64, 3]))
        cpu.add_hook(UC_HOOK_CODE, lambda uc, pc, size, data: trace.append(pc))
        cpu.run(M.SLOT, 0)
        assert cpu.byte(M.STATE+94) == 63
        return len(trace)


def wired(image, ticks, *, seed=None):
    period = 1000 // ticks
    stock = 115 if ticks == 8 else period
    timer = M.TIMER
    spi = 0x5F9A5000
    with Arm(image, layout=sensor.LAYOUT) as cpu:
        cpu.ends.update([W.USB+4, W.SPI+6, W.POST+4])
        for base in (timer, spi):
            cpu.uc.mem_map(base, 4096)
        cpu.put32(timer+0x200, 1)
        cpu.put32(timer+0x540, stock)
        cpu.uc.mem_write(M.STATE+44, stock.to_bytes(2, 'little'))
        for addr, value in ((M.TIMER_READY,1), (M.TICKS,ticks), (M.DIVIDER,1),
                            (M.STATE+W.OFFSET,48), (M.native_lock.TRANSPORT,0)):
            cpu.uc.mem_write(addr, bytes([value]))

        def capture(uc, access, address, size, value, data):
            cpu.put32(address+0x500, counter)
        cpu.add_hook(UC_HOOK_MEM_WRITE, capture, begin=timer+0x48, end=timer+0x4c)
        rng = random.Random(5400+ticks if seed is None else seed)
        now, host, frame = 0, period//2, 0
        errors, trims = [], []
        for step in range(1100):
            counter = rng.randrange(5, 8)
            cpu.setreg('r8', 0)
            cpu.setreg('r5', 1)
            cpu.run(W.SPI, 1, 2, 3, spi)
            if step >= 100:
                errors.append(abs((host-now-counter)%period-48))
            counter = 10
            cpu.run(W.POST)
            gap = cpu.u32(timer+0x540)
            if step >= 100:
                trims.append(abs(gap-period))
            while host < now+gap:
                counter = host-now
                cpu.run(W.USB, 0, 0, 0x23022000, frame & 16383)
                host += period + rng.choice((0,0,0,1,-1))
                frame += 8//ticks
            now += gap
        return dict(adjusted=sum(bool(v) for v in trims), mean_abs_trim_us=sum(trims)/len(trims),
                    mean_abs_error_us=sum(errors)/len(errors), peak_error_us=max(errors))


if __name__ == '__main__':
    from ORCUS.schedule_checks import capture_counts
    for version in (sys.argv[1:] or ('beta9', 'beta10')):
        manifest = json.loads((root/'release'/version/'installers.json').read_text())
        path = root/f'bin/source/build/orcus/super/ORCUS_MOUSE_ZERO-{version}_0.0.1.9.hex'
        if hashlib.sha256(path.read_bytes()).hexdigest() != manifest['firmware']['mouse']['sha256']:
            raise ValueError(f'Unexpected {version} firmware')
        image = Image(path)
        print(version, 'USB/SPI capture instructions', capture_counts(image))
        print(version, 'radio instructions before stock continuation', radio(image))
        for ticks in (1,2,4,8):
            print(ticks, 'kHz', wired(image, ticks))
