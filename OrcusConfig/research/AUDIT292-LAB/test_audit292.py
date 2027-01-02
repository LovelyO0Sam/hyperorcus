"""AUDIT292 primask/basepri pairing + branch/push-pop scans."""
import sys
from pathlib import Path

LAB = Path(__file__).resolve().parent
sys.path.insert(0, str(LAB.parent / "W225-LAB"))
sys.path.insert(0, str(LAB.parent.parent / "bin" / "source"))
import firmware87


def main():
    b, im = firmware87.build(extended=292)
    free = [(a, z - a) for a, z in b.pools if z > a]
    assert (sum(n for _, n in free), max(n for _, n in free)) == (37, 8)
    from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
    md = Cs(CS_ARCH_ARM, CS_MODE_THUMB | CS_MODE_MCLASS)
    conds = {'beq', 'bne', 'bhs', 'blo', 'bmi', 'bpl', 'bvs', 'bvc',
             'bhi', 'bls', 'bge', 'blt', 'bgt', 'ble', 'cbz', 'cbnz'}
    allow_mid = {'hw_sync_enter', 'hw_sensor_reinit'}
    flagged = []
    for a in b.allocations:
        addr = int(a['address'], 16)
        n = a['bytes']
        ins = list(md.disasm(im.get(addr, n), addr))
        by = {i.address for i in ins}
        mrs_primask = set()
        mrs_basepri = False
        for i in ins:
            if i.mnemonic == 'mrs' and i.op_str.endswith(', primask'):
                mrs_primask.add(i.op_str.split(',')[0])
            if i.mnemonic == 'mrs' and i.op_str.endswith(', basepri'):
                mrs_basepri = True
            if i.mnemonic == 'msr' and i.op_str.startswith('primask,'):
                reg = i.op_str.split(',')[1].strip()
                if reg not in mrs_primask:
                    flagged.append((a['name'], hex(i.address),
                                    'msr primask unpaired', reg))
            if i.mnemonic == 'msr' and 'basepri' in i.op_str \
                    and not mrs_basepri:
                flagged.append((a['name'], hex(i.address),
                                'msr basepri unpaired', i.op_str))
            if i.mnemonic in conds and '#' in i.op_str:
                t = int(i.op_str.split('#')[1], 16)
                if addr <= t < addr + n and t not in by \
                        and a['name'] not in allow_mid:
                    flagged.append((a['name'], hex(i.address),
                                    i.mnemonic, hex(t)))
        pushes = [i.op_str for i in ins if i.mnemonic.startswith('push')]
        pops = [i.op_str for i in ins if i.mnemonic.startswith('pop')]
        if pushes and pops:
            def regs(s):
                return set(s.strip('{}').replace(' ', '').split(','))
            first = regs(pushes[0])
            nested = [regs(x) for x in pushes[1:]]
            for p in pops:
                pr = regs(p)
                if pr in nested:
                    continue
                norm = (pr - {'pc'}) | ({'lr'} if 'pc' in pr else set())
                if norm != first and 'lr' not in pr:
                    flagged.append((a['name'], 'pushpop', pushes[0], p))
    assert not flagged, flagged
    print('PASS primask/basepri pairing + branch-target + '
          'push/pop scans on W292, pools 37B/8B')


if __name__ == '__main__':
    main()
