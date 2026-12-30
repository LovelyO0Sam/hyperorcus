"""Explicit, in-memory experiment for the existing opt-in wired SOF control.

No production source is staged, no HEX is written, no device is opened.
The result is a candidate Thumb sequence plus instruction-level regression,
NOT a SensorLock implementation or a flashable release.
"""
from contextlib import contextmanager
from pathlib import Path
import hashlib
import json
import sys

ROOT = Path(__file__).resolve().parent
STAGED = ROOT / 'bin' / 'source'

# Match the *existing* ZERO beta10 implementation, not arbitrary firmware.
OLD = ['eors r1,r0', 'lsrs r0,r1,#16', 'beq nospi',
       'uxth r1,r1', 'cbz r1,missing']
NEW = [
    # Snapshot was already copied to consumed counters. Compute two modular
    # deltas independently; a carry/borrow in the low half must never leak
    # into the upper half. r3 is the existing nominal period, preserved here.
    'push {r3}', 'lsrs r3,r1,#16', 'sub.w r3,r3,r0,lsr #16',
    'uxth r3,r3', 'cmp r3,#1', 'pop {r3}', 'bne nospi',
    'subs r1,r1,r0', 'uxth r1,r1', 'cmp r1,#1', 'bne missing',
]


def transform_trim(source):
    data = list(source)
    offsets = [i for i in range(len(data)) if data[i:i+len(OLD)] == OLD]
    if len(offsets) != 1:
        raise ValueError('Unexpected staged SOF trim code: re-audit newest sources')
    i = offsets[0]
    return data[:i] + NEW + data[i+len(OLD):]


@contextmanager
def isolated_patch(builder_type):
    original = builder_type.code
    hits = []
    def code(self, name, source):
        if name == 'zero_sof_trim':
            hits.append(name)
            source = transform_trim(source)
        return original(self, name, source)
    builder_type.code = code
    try:
        yield hits
    finally:
        builder_type.code = original


def probe(image, cases, M, W, sensor, Arm):
    state, timer = M.STATE + W.OFFSET, M.TIMER
    results = []
    with Arm(image, layout=sensor.LAYOUT) as cpu:
        cpu.ends.add(W.POST+4)
        cpu.uc.mem_map(timer, 4096)
        for ticks, old_sof, old_spi, ds, dp, enable, transport in cases:
            period = 1000 // ticks
            stock = 115 if ticks == 8 else period
            cpu.uc.mem_write(state, bytes(W.SIZE))
            cpu.uc.mem_write(timer, bytes(4096))
            for addr, value in ((state, 48 if enable else 0), (M.TIMER_READY, 1),
                                (M.TICKS, ticks), (M.DIVIDER, 1),
                                (M.native_lock.TRANSPORT, transport)):
                cpu.uc.mem_write(addr, bytes([value]))
            cpu.put32(timer+0x200, 1)
            cpu.put32(timer+0x540, period if enable else stock)
            cpu.put32(timer+0x54c, 9)
            def half(addr, n):
                cpu.uc.mem_write(addr, n.to_bytes(2, 'little'))
            half(M.STATE+44, stock)
            half(state+16, stock if enable else 0)
            half(state+2, 20)
            half(state+4, 6)
            for offset,val in ((8,(old_sof+ds)&65535),(10,(old_spi+dp)&65535),
                               (12,old_sof),(14,old_spi)):
                half(state+offset,val)
            for i in range(8):
                cpu.setreg(f'r{i}', 0x12345000+i)
            cpu.run(W.POST)
            assert cpu.reg('sp') == sensor.LAYOUT.stack
            assert cpu.reg('r1') == M.TICKS and cpu.reg('r2') == M.TICKS+1
            assert all(cpu.reg(f'r{i}') == 0x12345000+i for i in (0,3,4,5,6,7))
            snapshot = bytes(cpu.uc.mem_read(state,W.SIZE))
            results.append(dict(status=snapshot[1],
                                observed=int.from_bytes(snapshot[6:8],'little'),
                                interval=cpu.u32(timer+0x540),
                                data=snapshot, mmio=bytes(cpu.uc.mem_read(timer,4096))))
    return results


def run():
    if not STAGED.is_dir():
        raise ValueError('Need verified staged beta10 source, without staging over an active build')
    sys.path.insert(0, str(STAGED))
    from ORCUS import build, target, mouse as M, sensor, wired as W
    from superlamzu.common import Builder
    from superlamzu.emulation import Arm
    from superlamzu.hexfile import Image
    from superlamzu.verify import patched_image
    if target.RELEASE != 'ZERO-beta10':
        raise ValueError(f'Unexpected source profile: {target.RELEASE}')

    manifest = json.loads((ROOT/'release'/'beta10'/'installers.json').read_text(encoding='utf8'))
    baseline = {}
    for role, name in build.FILENAMES.items():
        path = build.OUTPUT / name
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != manifest['firmware'][role]['sha256']:
            raise ValueError(f'{role} staged HEX does not match the beta10 release')
        baseline[role] = Image(path)

    # Prove this staged source still reproduces the three *current* verified
    # images before generating the experimental variant.
    builders, _ = build._candidate()
    for role,b in builders.items():
        if (patched_image(b).mem != baseline[role].mem
                or b.image.entry != baseline[role].entry):
            raise ValueError(f'{role} staged source no longer reproduces beta10')

    # Generate and run the existing full verification before extra tests.
    with isolated_patch(Builder) as hits:
        builders, report = build._candidate()
    if hits != ['zero_sof_trim']:
        raise ValueError(f'Unexpected experimental patch count: {hits}')
    candidate = {role: patched_image(b) for role,b in builders.items()}
    for role in ('receiver_cpuapp','receiver_cpurad'):
        assert candidate[role].mem == baseline[role].mem
        assert candidate[role].entry == baseline[role].entry

    cases = [(ticks,x,y,ds,dp,True,0)
             for ticks in (1,2,4,8)
             for x,y in ((0,0),(65535,65535),(65534,65535),(0,65535))
             for ds in (0,1,2,7)
             for dp in (0,1,2,7)]
    cases += [(ticks,65535,65535,ds,dp,enable,transport)
              for ticks in (1,2,4,8)
              for ds,dp in ((1,1),(2,1),(1,2),(0,0))
              for enable,transport in ((False,0),(True,1))]
    old = probe(baseline['mouse'],cases,M,W,sensor,Arm)
    new = probe(candidate['mouse'],cases,M,W,sensor,Arm)
    legacy_false_accepts = matched = rejected = 0
    for case,a,b in zip(cases,old,new):
        ticks,_,_,ds,dp,enable,transport = case
        if not enable or transport or dp == 0 or (dp == 1 and ds in (0,1)):
            if a != b:
                raise ValueError(f'Unintended path change {case}')
            matched += 1
        else:
            # A multiple event count is inherently ambiguous with only one
            # timestamp field per source. No phase correction from that pair.
            wanted = 3 if dp != 1 else 1
            assert b['status'] == wanted and b['observed'] == 0, (case,b['status'],b['observed'])
            legacy_false_accepts += int(a['status'] in (2,6))
            rejected += 1
    assert legacy_false_accepts > 0
    free = [end-start for start,end in builders['mouse'].pools]
    return dict(experiment='opt-in wired SOF modulo-counter freshness guard',
                flash_written=False, hardware_measured=False,
                receiver_images_unchanged=True, cases=len(cases),
                unchanged_cases=matched, ambiguous_cases_rejected=rejected,
                legacy_false_accepts=legacy_false_accepts,
                proven_flash_pool_remaining_bytes=sum(free),
                largest_contiguous_free_bytes=max(free),
                existing_verification=report['verification'])


if __name__ == '__main__':
    print(json.dumps(run(), indent=2))
