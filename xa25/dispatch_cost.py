"""Offline Unicorn/Thumb experiment: SPI transaction count of the beta7 recipe dispatcher.

Runs the *built* mouse HEX's real dispatcher (pointer at 0x0E07F6A8 -> 0x0E0865E0)
with stubbed SPI write/read, under: (a) stock settings, (b) non-default FPS + fine
register mode, (c) injected readback failure (stock-recipe replay fallback).
This measures ordered SPI events, not physical time or latency.
"""
import sys
from pathlib import Path
sys.path.insert(0, r'D:\code\ViperV4Pro-OpenConfig\OrcusConfig\bin\source')

from ORCUS import mouse as M, sensor, target as T, build
from superlamzu.emulation import Arm
from superlamzu.hexfile import Image
from superlamzu.verify import request

path = build.OUTPUT / build.FILENAMES['mouse']

def experiment(fps_id, smoothing, fail_after=None):
    with Arm(Image(path), layout=sensor.LAYOUT) as arm:
        rec = bytearray(16); regs = {(0,16):16}; page=[0]; log=[]
        def wr(cpu):
            r,v = cpu.reg('r0')&255, cpu.reg('r1')&255
            if r==127: page[0]=v
            else: regs[page[0],r]=v; log.append(('W',page[0],r,v))
            return 1
        def rd(cpu):
            r = cpu.reg('r0')&255
            val = regs.get((page[0],r),0)
            if fail_after is not None and len([e for e in log if e[0]=='R'])>=fail_after:
                return 0                       # SPI read failure -> fallback path
            cpu.uc.mem_write(cpu.reg('r1'),bytes([val]))
            log.append(('R',page[0],r,val)); return 1
        def tr(cpu,w):
            if w: rec[:]=cpu.uc.mem_read(cpu.reg('r1'),16)
            else: cpu.uc.mem_write(cpu.reg('r1'),bytes(rec))
            return 0
        arm.stub(M.NVM_WRITE,effect=lambda c:tr(c,True))
        arm.stub(M.NVM_READ,effect=lambda c:tr(c,False))
        arm.stub(M.SCHEDULE_SAVE); arm.stub(M.RELOAD_DB); arm.stub(M.SET_SENSOR_MODE)
        arm.uc.mem_map(M.TIMER,4096); arm.stub(0x0E084544,value=0xFFFFFFEA)
        for d in sensor.LAYOUT.delays: arm.stub(d,value=1)
        arm.stub(sensor.WRITE,effect=wr); arm.stub(sensor.READ,effect=rd)
        arm.uc.mem_write(M.SENSOR_MODE,bytes([4])); arm.uc.mem_write(M.TICKS,bytes([8]))
        arm.stub(M.SENSOR_POST,value=0); arm.uc.mem_write(M.SENSOR_READY,bytes([1]))
        arm.uc.mem_write(M.STATE+3, bytes([fps_id]))              # requested FPS preset
        arm.uc.mem_write(M.STATE+M.SMOOTHING, bytes([smoothing])) # requested smoothing / fine mode
        disp = arm.u32(M.RECIPE_PTR)&~1
        arm.run(disp, 2, 1, count=200000)
        w=[e for e in log if e[0]=='W']; r=[e for e in log if e[0]=='R']
        return dict(dispatcher=hex(disp), fps=fps_id, smoothing=smoothing,
                    fail_after=fail_after, writes=len(w), reads=len(r),
                    page_selects=sum(1 for e in w if e[2]==127),
                    last_writes=[('%02X:%02X'% (e[1],e[2]),hex(e[3])) for e in w[-8:]],
                    applied=dict(U=regs.get((7,0x42)),slow=regs.get((6,0x53)),fast=regs.get((6,0x62))))

if __name__ == '__main__':
    for name, kwargs in (
        ('stock settings', dict(fps_id=0, smoothing=0)),
        ('FPS preset 13 (8k) only', dict(fps_id=13, smoothing=0)),
        ('FPS preset 13 + ZERO preset 3', dict(fps_id=13, smoothing=(128|16|3))),
        ('FPS preset 13 + fine mode', dict(fps_id=13, smoothing=(128|16|7))),
        ('readback failure at first read', dict(fps_id=13, smoothing=(128|16|3), fail_after=0)),
    ):
        try:
            print(name, experiment(**kwargs))
        except Exception as e:
            print(name, 'ERROR', type(e).__name__, str(e)[:200])
