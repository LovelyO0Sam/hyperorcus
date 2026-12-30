"""Minimal offline Thumb replay harness for the ORCUS 0.0.1.9 CPURAD image.
Only synthetic RAM and synthetic MMIO pages are mapped; no device I/O.
"""
from __future__ import annotations
import struct
from unicorn import Uc, UC_ARCH_ARM, UC_MODE_THUMB, UC_MODE_MCLASS, UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_LR, UC_ARM_REG_SP, UC_ARM_REG_R0
from hexmap import Image

RAM = (0x23000000, 0x40000)
STOP = 0x2303F000


class ArmReplay:
    def __init__(self, image: Image, mmio: tuple[tuple[int, int], ...] = ()):
        self.image = image
        self.uc = Uc(UC_ARCH_ARM, UC_MODE_THUMB | UC_MODE_MCLASS)
        base = image.base & ~0xFFF
        end = (image.end + 0xFFF) & ~0xFFF
        self.uc.mem_map(base, end - base)
        self.uc.mem_write(image.base, image.blob)
        self.uc.mem_map(RAM[0], RAM[1])
        self.uc.reg_write(UC_ARM_REG_SP, 0x23030000)
        for addr, size in mmio:
            self.uc.mem_map(addr & ~0xFFF, ((addr + size + 0xFFF) & ~0xFFF) - (addr & ~0xFFF))
        self.stubs: dict[int, int] = {}
        self.calls: list[int] = []
        self.stop = STOP
        self.uc.hook_add(UC_HOOK_CODE, self._hook)

    def _hook(self, uc, pc, size, _user):
        if pc == self.stop:
            uc.emu_stop()
            return
        if pc in self.stubs:
            lr = uc.reg_read(UC_ARM_REG_LR)
            self.calls.append(pc)
            val = self.stubs[pc]
            if callable(val):
                val(uc)
            else:
                uc.reg_write(UC_ARM_REG_R0, val)
            uc.reg_write(UC_ARM_REG_PC, lr | 1)

    def stub(self, addr: int, value=0):
        self.stubs[addr] = value

    def put32(self, addr: int, value: int):
        self.uc.mem_write(addr, struct.pack('<I', value & 0xFFFFFFFF))

    def u32(self, addr: int) -> int:
        return struct.unpack('<I', self.uc.mem_read(addr, 4))[0]

    def byte(self, addr: int) -> int:
        return self.uc.mem_read(addr, 1)[0]

    def run(self, entry: int, *args) -> int:
        for idx, val in enumerate(args[:4]):
            self.uc.reg_write(idx, val)
        self.uc.reg_write(UC_ARM_REG_LR, self.stop)
        self.uc.reg_write(UC_ARM_REG_PC, entry | 1)
        self.uc.emu_start(entry | 1, self.stop, count=200000)
        return self.uc.reg_read(UC_ARM_REG_R0)

    def read_mmio_writes(self, lo: int, hi: int) -> list[tuple[int, int, int]]:
        from unicorn import UC_HOOK_MEM_WRITE
        out = []
        self.uc.hook_add(UC_HOOK_MEM_WRITE,
                         lambda u, access, addr, size, val, data: out.append((addr, size, val)),
                         begin=lo, end=hi)
        return out
