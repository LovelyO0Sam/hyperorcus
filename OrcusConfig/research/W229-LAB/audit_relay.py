"""Audit the Crystal CPUAPP relay trim from the stock/R45 CPURAD images."""
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
import hashlib

ROOT = Path(__file__).resolve().parents[3]
R43 = ROOT / 'OrcusConfig/research/W225-LAB/rx/R43.hex'
R45 = ROOT / 'OrcusConfig/research/W225-LAB/rx/R45.hex'


def load(path):
    mem, base = {}, 0
    for line in path.read_text().splitlines():
        if not line.startswith(':'):
            continue
        b = bytes.fromhex(line[1:]); n = b[0]
        addr = (b[1] << 8) | b[2]; kind = b[3]; data = b[4:4 + n]
        if kind == 4:
            base = int.from_bytes(data, 'big') << 16
        elif kind == 0:
            for i, value in enumerate(data):
                mem[base + addr + i] = value
    return mem


def code(mem, address, size):
    raw = bytes(mem.get(address + i, 0) for i in range(size))
    return list(Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS).disasm(raw, address))


def main():
    a, b = load(R43), load(R45)
    assert bytes(a.get(0x0e0b3130 + i, 0) for i in range(0x70)) == \
           bytes(b.get(0x0e0b3130 + i, 0) for i in range(0x70))
    ins = code(a, 0x0e0b3130, 0x70)
    text = [(i.address, i.mnemonic, i.op_str) for i in ins]
    # Stable native checks: target byte, link-ready status 8, request length
    # byte q[4], last-nonzero scan byte, and copy-length = index + 6.
    wanted = [
        (0x0e0b3146, 'ldrb', 'r3, [r4, #2]'),
        (0x0e0b3148, 'cmp', 'r3, #2'),
        (0x0e0b3150, 'cmp', 'r0, #8'),
        (0x0e0b315a, 'ldrb', 'r0, [r4, #3]'),
        (0x0e0b3160, 'bne', '#0xe0b318a'),
        (0x0e0b3162, 'adds', 'r5, r2, #6'),
        (0x0e0b318a, 'ldrb', 'r5, [r1, #1]!'),
        (0x0e0b315e, 'cmp', 'r0, r3'),
    ]
    for item in wanted:
        assert item in text, item
    print('PASS relay bytes identical in R43/R45; native trim at 0x0E0B3130 verified')
    print('R43', hashlib.sha256(R43.read_bytes()).hexdigest())
    print('R45', hashlib.sha256(R45.read_bytes()).hexdigest())


if __name__ == '__main__':
    main()
