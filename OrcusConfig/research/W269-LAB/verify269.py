"""Rebuild the actual images, verify shipped files and cross-check evidence."""
from pathlib import Path
import hashlib
import json
import tempfile
import build269 as B

LAB = B.LAB
ROOT = LAB.parent.parent
PACKAGE = ROOT / 'release/W269-MOUSE-1.10-CUSTOM-UPDATER'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def result(name):
    path = LAB / (name + '.json')
    assert path.stat().st_mtime_ns >= (LAB / 'W269.hex').stat().st_mtime_ns, name
    return json.loads(path.read_text())


def verify():
    driver = sha(ROOT / 'h20-driver/OrcusH20Config-W269.exe')
    assert driver == sha(ROOT / 'h20-driver/OrcusH20Config.exe')
    assert driver == sha(ROOT / 'release/H20-DRIVER-ENDGAME-UI/OrcusH20Config.exe')
    with tempfile.TemporaryDirectory() as tmp:
        for ver in [*range(253, 261), 262, 263, 264, 265, 266, 267, 268, 269]:
            path = Path(tmp) / f'W{ver}.hex'
            b, im = B.firmware87.build(extended=ver)
            b.write(path)
            assert sha(path) == sha(LAB.parent / f'W{ver}-LAB' / path.name), ver
    # W269: the elastic slider and its abort blob are gone (no abort path);
    # the queue uses the shared enqueue267 and the deadline blob is deadline269.
    assert all(k in b.symbols for k in ('rescue266', 'enqueue267', 'dequeue266', 'deadline269'))
    assert 'elastic266' not in b.symbols and 'abort263' in b.symbols
    assert bytes.fromhex('08208446') in im.get(b.symbols['deadline269'], 32)  # 8 capture polls
    assert im.get(b.symbols['abort263'], 2) == bytes.fromhex('7047')  # legacy name is a stub
    assert im.u32(0xe067000 + 4 * (16 + 421)) == b.symbols['hw_isr'] | 1
    manifest = json.loads((PACKAGE / 'manifest.json').read_text(encoding='utf-8'))
    assert not manifest['automatic_flash'] and list(manifest['packages']) == ['mouse']
    mouse = manifest['packages']['mouse']
    assert mouse['factory_mode'] == '0' and not mouse['automatic_flash']
    assert len(mouse['payloads']) == 1 and manifest['sources'][0]['stock_layout_equal']
    firmware = sha(LAB / 'W269.hex')
    assert firmware == sha(PACKAGE / 'Firmware/mouse-W269-EDGE-LAB.hex')
    assert firmware == mouse['payloads'][0]['plaintext_sha256']
    assert sha(PACKAGE / mouse['file']) == mouse['sha256']
    for line in (PACKAGE / 'SHA256SUMS.txt').read_text(encoding='utf-8-sig').splitlines():
        digest, name = line.split('  ', 1)
        assert sha(PACKAGE / name) == digest, name
    assert firmware == result('test269')['sha256'] == result('wireless269')['sha256']
    assert result('test269')['factory_equal'] == 192 and result('wireless269')['frames'] == 524
    assert all(r['max_instructions_to_publish'] * 3 < r['nominal_cpu_cycles']
               for r in result('budget269'))
    events = result('events')
    assert len(events) == 24
    for r in events:
        assert r['beats'] == 128 and r['reads'] == 128 and r['holes'] == 0
    delivery = result('delivery')
    assert len(delivery) == 8
    for row in delivery[:2]:
        assert row['beats'] == row['submitted'] == 256
    for row in delivery[2:4]:
        assert row['reads'] == row['submitted'] == 64
    for row in delivery[4:6]:
        assert row['skips'] == 0
    for row in delivery[6:]:
        assert row['spare_retained']
    summary = dict(firmware=firmware, driver=driver, updater=mouse['sha256'],
                   schema='0x0251', hardware_validated=False, stub_submissions=0, model={})
    for name in 'independent stress24 stress40 nominal long abrupt transient mixed holdout fixed'.split():
        rows = result(name)
        assert rows and all(r['version'] == 269 for r in rows)
        if name in ('independent', 'stress24', 'stress40', 'nominal', 'long'):
            assert all(r['empty'] == r['multi'] == 0 for r in rows)
        elif name != 'fixed':
            assert all((r['last_slip'] or 0) < 800 for r in rows)
        summary['model'][name] = dict(cases=len(rows), **{
            k: sum(r[k] for r in rows) for k in
            ('warm_samples', 'warm_empty', 'warm_multi', 'samples', 'empty', 'multi')})
    (LAB / 'summary.json').write_text(json.dumps(summary, indent=2))
    print('PASS W269, prior image identity, updater, driver, timing and model evidence')


if __name__ == '__main__':
    verify()
