"""ZERO beta7 regressions for the Crystal 8K receiver's SOF capture pair."""
import struct

from unicorn import UC_HOOK_MEM_WRITE

from superlamzu.emulation import Arm
from superlamzu.verify import patched_image

from . import receiver as R


def verify_sof_pair(builder):
    """Compare stock CC0 semantics with the patched CC1/CC2 IRQ path."""
    sequence = (100, 125, 126, 0, 37, 255, 37)
    with Arm(builder.image, layout=R.LAYOUT) as stock, \
            Arm(patched_image(builder), layout=R.LAYOUT) as patched:
        for arm in (stock, patched):
            arm.uc.mem_map(R.TIMER, 4096)
            arm.uc.mem_write(R.ENABLE, b'\x01')

        next_capture = {'value': 0}

        def stock_capture(uc, access, address, size, value, _):
            if value == 1:
                uc.mem_write(R.TIMER + 0x540, struct.pack('<I', next_capture['value']))

        def patched_capture(uc, access, address, size, value, _):
            if value == 1:
                uc.mem_write(R.TIMER + 0x544, struct.pack('<I', next_capture['value']))

        stock.add_hook(UC_HOOK_MEM_WRITE, stock_capture,
                       begin=R.TIMER + 0x40, end=R.TIMER + 0x40)
        patched.add_hook(UC_HOOK_MEM_WRITE, patched_capture,
                         begin=R.TIMER + 0x44, end=R.TIMER + 0x44)
        previous = 0x64
        for current in sequence:
            next_capture['value'] = current
            # Stock reference: its callback captures CC0 and stores
            # +13=current, +14=previous.
            stock.uc.mem_write(R.STATE - 4, struct.pack('<HBBBB', 0, 0, 0, 3, 0))
            stock.uc.mem_write(R.STATE + 13, bytes([previous & 0xFF]))
            stock.uc.mem_write(R.STATE + 14, b'\x00')
            stock.uc.mem_write(R.TIMER, bytes(4096))
            stock.run(R.VENEER)
            stock_pair = bytes(stock.uc.mem_read(R.STATE + 13, 2))

            # Patched end-to-end: USB ISR helper saves old CC1 in CC2 and
            # captures current CC1; the callback must preserve stock order:
            # +13=current (CC1), +14=previous (CC2).
            patched.uc.mem_write(R.STATE - 4, struct.pack('<HBBBB', 0, 0, 0, 3, 0))
            patched.uc.mem_write(R.STATE + 13, bytes([previous & 0xFF]))
            patched.uc.mem_write(R.STATE + 14, b'\x00')
            patched.uc.mem_write(R.TIMER, bytes(4096))
            patched.uc.mem_write(R.TIMER + 0x544, struct.pack('<I', previous))
            patched.setreg('r4', 0x23020000)
            patched.run(builder.symbols['sof_irq'])
            if (patched.u32(R.TIMER + 0x544), patched.u32(R.TIMER + 0x548)) != (current, previous):
                raise ValueError(
                    'ORCUS receiver SOF helper capture order regressed: '
                    f'{patched.u32(R.TIMER + 0x544)}, {patched.u32(R.TIMER + 0x548)}')
            patched.setreg('r4', 0x23020000)
            patched.run(R.VENEER)
            patched_pair = bytes(patched.uc.mem_read(R.STATE + 13, 2))
            expected = bytes([current & 0xFF, previous & 0xFF])
            if stock_pair != expected or patched_pair != expected:
                raise ValueError(
                    'ORCUS receiver SOF pair order differs: '
                    f'stock={stock_pair.hex()} patched={patched_pair.hex()} expected={expected.hex()}')
            previous = current & 0xFF
        return len(sequence)
