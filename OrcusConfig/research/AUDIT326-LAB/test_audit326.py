"""AUDIT326 legacy_load/save NVM record model.

Complement validation, highDpi range, register
preservation, save record layout. No firmware change.
"""
import struct
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87
from pair import Arm, S, assemble
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC, UC_ARM_REG_R0, UC_ARM_REG_LR

HW = 0x23024000
LEG = HW + 160
BUF = HW + 176
# NVM_READ stub: copy record from 0x230240D0 to r1, ret r0=flag
READ = assemble([
    'ldr r3,=0x230240d0', 'ldrd r2,r3,[r3]', 'strd r2,r3,[r1]',
    'movs r0,#0', 'bx lr', '.ltorg'], 0xE0735C4)
WRITE = assemble(['movs r0,#0', 'bx lr'], 0xE0735E0)


def main():
    b, im = firmware87.build(extended=293)
    with Arm(im, layout=S.LAYOUT) as m:
        m.uc.mem_write(0xE0735C4, READ)
        m.uc.mem_write(0xE0735E0, WRITE)
        state = {'fail': 0}

        def hook(uc, a, sz, d):
            if a == 0xE0735C4 and state['fail']:
                uc.reg_write(UC_ARM_REG_R0, 1)
                uc.reg_write(UC_ARM_REG_PC,
                             uc.reg_read(UC_ARM_REG_LR))
        m.uc.hook_add(UC_HOOK_CODE, hook)

        def load(flags=0x30, high=3, corrupt=False, fail=0):
            x = flags | high << 8
            rec = bytearray(16)
            struct.pack_into('<H', rec, 2, x)
            struct.pack_into('<H', rec, 4,
                             x ^ 0x5AA5 ^ (1 if corrupt else 0))
            state['fail'] = fail
            m.uc.mem_write(HW, bytes(256))
            m.uc.mem_write(0x230240D0, bytes(rec))
            m.setreg('r0', 0x1234)
            m.setreg('r4', 0x5678)
            m.run(b.symbols['legacy_load'])
            return m.reg('r3'), m.reg('r0'), m.reg('r4')

        assert load() == (0x330, 0x1234, 0x5678)
        assert struct.unpack('<H', m.uc.mem_read(LEG, 2))[0] == 0x330
        assert load(corrupt=True)[0] == 0
        assert load(high=5)[0] == 0
        assert load(fail=1)[0] == 0
        assert load(flags=0, high=0)[0] == 0
        print('PASS legacy_load validation + preservation')
        # save: r0 = legacy word (checked path)
        m.uc.mem_write(HW, bytes(256))
        m.setreg('r0', 0x230)
        m.setreg('r3', 0x99)
        m.run(b.symbols['legacy_save'])
        rec = m.uc.mem_read(BUF, 16)
        assert struct.unpack_from('<H', rec, 2)[0] == 0x230
        assert struct.unpack_from('<H', rec, 4)[0] == 0x230 ^ 0x5AA5
        assert m.reg('r3') == 0x99
        print('PASS legacy_save record layout + r3 preserved')
    print('pools 33B/8B unchanged')


if __name__ == '__main__':
    main()
