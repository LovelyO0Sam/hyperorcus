"""W6/R5 offline HID record candidates. No HID, updater or device operations."""
import argparse, hashlib, tempfile, zipfile
from pathlib import Path
import copy
import json
from phase_spi_tx_init_candidate import (
    ROOT, DIGEST, R4_DIGEST, T, baselines, candidate as mouse_w5, assemble,
)
from phase_receiver_record_init_candidate import candidate as receiver_r4, rf_flow
import phase_hid_record_init_candidate as hid


def patch(image, spec):
    # Word 0 includes both type and reserved byte. Bytes 4..7 are always
    # overwritten by the native payload stores before the first publish.
    # Keep the load order and the original byte-14 store (including flags).
    addr = spec['site']
    flash = spec['translate'](addr)
    prefix = assemble([
        'mov.w r3,#3', 'str.w r3,[sp]', 'movs.w r3,#0',
        'str.w r3,[sp,#8]', 'str r3,[sp,#12]',
    ], addr)
    assert len(prefix) == 18
    if spec['typ'] == 2:
        # Relocate only the six position-independent instructions ahead
        # of the now redundant type store. Preserve the call site and LR.
        body = assemble([
            'ldr r3,[r6]', 'movs r2,#16', 'str.w r3,[sp,#2]',
            'ldr r3,[r6,#4]', 'mov r1,sp', 'str.w r3,[sp,#6]',
        ], addr + 18)
        assert len(body) == 16 and body == image.get(flash+12,16)
        prefix += body
    new = copy.copy(image)
    new.mem = image.mem.copy()
    new.mem.update(enumerate(prefix, flash))
    new.__dict__.pop('data', None)
    audit = hid.static(image, new, spec, span=len(prefix))
    return new, audit


def verify():
    if not __debug__:
        raise RuntimeError('Verification requires Python assertions')
    builders, m, r, _ = baselines()
    assert not builders["receiver_cpuapp"].changes
    old = [mouse_w5(m), receiver_r4(r)]
    images = []
    results = {}
    for label, source, digest, lifecycle in zip(
        ('mouse','receiver'), old, (DIGEST,R4_DIGEST), (hid.mouse_life,hid.receiver_life)
    ):
        p = hid.SPECS[label]
        fact = T.IMAGES[p['role']]
        assert hid.hash_image(source, fact) == digest
        new, audit = patch(source, p)
        x, cx = hid.matrix(source, p)
        y, cy = hid.matrix(new, p)
        assert cx == cy and len(x) == len(y) == 2304
        assert all(a[:5] == b[:5] and a[5]-b[5] == 3 for a,b in zip(x,y))
        life = lifecycle(source,p)
        assert life == lifecycle(new,p)
        nested = hid.interleave(source,p,True)
        assert nested == hid.interleave(new,p,True)
        results[label] = dict(audit, baseline_sha256=digest,
            hex_sha256=hid.hash_image(new,fact), cases=len(x), saved_instructions=3,
            lifecycle=len(life), nested=len(nested))
        images.append(new)
    assert hid.receiver_route(old[1]) == hid.receiver_route(images[1])
    flow = rf_flow(old[1],old[0])
    assert flow == rf_flow(images[1],images[0])
    results['rf_cases'] = len(flow)
    return builders, images, results



def package(builders, images, results):
    dest = ROOT/'measurements'/'W6-R5-offline.zip'
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        payload = {}
        for label, filename, im in zip(('mouse','receiver'),
                ('W6-mouse-lab.hex','R5-receiver-cpurad-lab.hex'), images):
            base = builders[hid.SPECS[label]['role']]
            output = hid.Builder(base.source, target=base.target)
            assert im.mem.keys() == output.image.mem.keys()
            for addr, value in im.mem.items():
                if output.image.mem[addr] != value:
                    output.edit(addr, bytes([value]), 'Verified W6/R5 lab candidate')
            path = output.write(folder/filename)
            data = path.read_bytes()
            assert hashlib.sha256(data).hexdigest() == results[label]['hex_sha256']
            payload[filename] = data
        payload['verification.json'] = json.dumps(results,indent=2).encode()
        payload['README.md'] = (ROOT/'W6-R5.md').read_bytes()
        archive = folder/dest.name
        with zipfile.ZipFile(archive,'w') as z:
            for name, data in payload.items():
                z.writestr(zipfile.ZipInfo(name),data,compress_type=zipfile.ZIP_DEFLATED)
        with zipfile.ZipFile(archive) as z:
            assert all(z.read(k)==v for k,v in payload.items())
        with dest.open('xb') as f:
            f.write(archive.read_bytes())


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--package',action='store_true')
    args = parser.parse_args()
    builders, images, results = verify()
    print(json.dumps(results,indent=2))
    if args.package:
        package(builders,images,results)
