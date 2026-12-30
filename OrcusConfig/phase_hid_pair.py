"""Offline W7/R6 fixed-report experiment. Run with assertions enabled."""
import copy
import json
import phase_hid_fused as prev
from phase_hid_fused import hid, assemble, T, rf_flow

HASHES = (
    '0da0cda2bad6f3524c53c8d7b1c07732a423ba952d5d0423d6011a747b017298',
    '072e81782326363d59ed5f7eb71c51255538cbe12e080806017ca72ba97c82fd',
)


def patch(image, spec):
    # SP is 8-byte aligned. Both final zero words are in the private
    # record. No dependence on doubleword store atomicity.
    site = spec['site']
    flash = spec['translate'](site)
    ops = ['mov.w r3,#3', 'str.w r3,[sp]', 'movs.w r3,#0',
           'strd r3,r3,[sp,#8]']
    if spec['typ'] == 3:
        # Moving the literal load back two bytes keeps Align(PC,4).
        assert (site+24) & ~3 == (site+26) & ~3
        ops += ['ldr.w r3,[r6,#1]', 'ldr.w r5,[pc,#0x144]']
        span = 24
    else:
        ops += ['ldr.w r3,[r6]']
        span = 20
    code = assemble(ops, site)
    assert len(code) == span
    out = copy.copy(image)
    out.mem = image.mem.copy()
    out.mem.update(enumerate(code, flash))
    out.__dict__.pop('data', None)
    return out, hid.static(image, out, spec, span=span)


def verify():
    if not __debug__:
        raise RuntimeError('assertions required')
    builders, m, r, _ = prev.baselines()
    assert not builders['receiver_cpuapp'].changes
    old, new, results = [], [], {}
    for label, source, digest, lifecycle in zip(
            ('mouse', 'receiver'), (prev.mouse_w5(m), prev.receiver_r4(r)),
            HASHES, (hid.mouse_life, hid.receiver_life)):
        spec = hid.SPECS[label]
        fact = T.IMAGES[spec['role']]
        baseline, _ = prev.patch(source, spec)
        assert hid.hash_image(baseline, fact) == digest
        candidate, audit = patch(baseline, spec)
        a, ca = hid.matrix(baseline, spec)
        b, cb = hid.matrix(candidate, spec)
        assert ca == cb and len(a) == len(b) == 2304
        assert all(x[:5] == y[:5] and x[5] == y[5]+1 for x,y in zip(a,b))
        life = lifecycle(baseline, spec)
        nested = hid.interleave(baseline, spec, True)
        assert life == lifecycle(candidate, spec)
        assert nested == hid.interleave(candidate, spec, True)
        old.append(baseline)
        new.append(candidate)
        results[label] = dict(audit, baseline_sha256=digest,
            hex_sha256=hid.hash_image(candidate, fact), cases=len(a),
            saved_instructions=1, lifecycle=len(life), nested=len(nested))
    assert hid.receiver_route(old[1]) == hid.receiver_route(new[1])
    flow = rf_flow(old[1],old[0])
    assert flow == rf_flow(new[1],new[0])
    results['rf_cases'] = len(flow)
    return builders, new, results


if __name__ == '__main__':
    print(json.dumps(verify()[2], indent=2))
