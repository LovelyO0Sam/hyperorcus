"""superoyrein-style native global HSFLL boot request for ORCUS H20 / Crystal 8K.

Both CPURAD images contain the stock 64/128/256/320 MHz table and a native
clock init/request/release lifecycle. The boot call passes argument 3 (the
lowest 64 MHz choice); argument 0 selects the 320 MHz entry. Only the low
byte of that one ``movs r0,#3`` instruction changes. The table, init mutex
setup, IPC request wrapper and every other byte stay untouched.
"""
import struct
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS

TABLE = struct.pack('<4I', 64000000, 128000000, 256000000, 320000000)
MOUSE = dict(role='mouse', boot=0xe079134, table=0xe089ad8, request=0xe07cab0,
             init=0xe0790fc)
RECEIVER = dict(role='receiver', boot=0xe0b84a4, table=0xe0c33d0, request=0xe0bac5c,
                init=0xe0b8430)


def _disasm(image, address, size):
    return list(Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS).disasm(
        image.get(address, size), address))


def check_original(image, spec):
    """Assert the exact stock preimage: table, selector, request call, r1 setup."""
    assert image.get(spec['table'], 16) == TABLE, (spec['role'], 'clock table changed')
    assert image.get(spec['boot'], 2) == b'\x03\x20', (spec['role'], 'boot selector changed')
    assert image.get(spec['boot'] - 2, 2) == b'\x29\x46', (spec['role'], 'mov r1,r5 missing')
    rows = _disasm(image, spec["boot"], 6)
    assert len(rows) == 2 and rows[0].mnemonic == 'movs' and rows[0].op_str == 'r0, #3', rows
    assert rows[1].mnemonic == 'bl' and int(rows[1].op_str[1:], 0) == spec['request'], rows


def verify_patched(image, spec):
    """Assert the one-byte selection and unchanged table/request contract."""
    assert image.get(spec['table'], 16) == TABLE, (spec['role'], 'clock table changed')
    assert image.get(spec['boot'], 2) == b'\x00\x20', (spec['role'], 'boot selector not patched')
    assert image.get(spec['boot'] - 2, 2) == b'\x29\x46', (spec['role'], 'mov r1,r5 missing')
    rows = _disasm(image, spec["boot"], 6)
    assert len(rows) == 2 and rows[0].mnemonic == 'movs' and rows[0].op_str == 'r0, #0', rows
    assert rows[1].mnemonic == 'bl' and int(rows[1].op_str[1:], 0) == spec['request'], rows


def install_mouse(builder, spec=MOUSE):
    check_original(builder.image, spec)
    builder.edit(spec['boot'], b'\x00', 'global HSFLL boot request 320MHz')
    from superlamzu.verify import patched_image
    verify_patched(patched_image(builder), spec)


def patch_image(image, replace, spec=RECEIVER):
    check_original(image, spec)
    out = replace(image, [(spec['boot'], b'\x00')])
    verify_patched(out, spec)
    return out
