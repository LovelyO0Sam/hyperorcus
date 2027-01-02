"""Rebuild the actual images, verify the shipped files and cross-check evidence."""
from pathlib import Path
import hashlib
import json
import tempfile
import build266 as B

LAB=B.LAB
ROOT=LAB.parent.parent
PACKAGE=ROOT/'release/W266-MOUSE-1.10-CUSTOM-UPDATER'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def result(name):
    path=LAB/(name+'.json')
    assert path.stat().st_mtime_ns >= (LAB/'W266.hex').stat().st_mtime_ns,name
    return json.loads(path.read_text())


def verify():
    driver=sha(ROOT/'h20-driver/OrcusH20Config-W266.exe')
    assert driver==sha(ROOT/'h20-driver/OrcusH20Config.exe')
    assert driver==sha(ROOT/'release/H20-DRIVER-ENDGAME-UI/OrcusH20Config.exe')
    with tempfile.TemporaryDirectory() as tmp:
        for ver in [*range(253,261),262,263,264,265,266]:
            path=Path(tmp)/f'W{ver}.hex'
            b,im=B.firmware87.build(extended=ver)
            b.write(path)
            assert sha(path)==sha(LAB.parent/f'W{ver}-LAB'/path.name),ver
    assert all(k in b.symbols for k in ('rescue266','elastic266','enqueue266','dequeue266'))
    assert bytes.fromhex('bff34f8f') in im.get(b.symbols['deadline256'],32)  # dsb sy
    assert im.u32(0xe067000+4*(16+421))==b.symbols['hw_isr']|1
    manifest=json.loads((PACKAGE/'manifest.json').read_text(encoding='utf-8'))
    assert not manifest['automatic_flash'] and list(manifest['packages'])==['mouse']
    mouse=manifest['packages']['mouse']
    assert mouse['factory_mode']=='0' and not mouse['automatic_flash']
    assert len(mouse['payloads'])==1 and manifest['sources'][0]['stock_layout_equal']
    firmware=sha(LAB/'W266.hex')
    assert firmware==sha(PACKAGE/'Firmware/mouse-W266-EDGE-LAB.hex')
    assert firmware==mouse['payloads'][0]['plaintext_sha256']
    assert sha(PACKAGE/mouse['file'])==mouse['sha256']
    for line in (PACKAGE/'SHA256SUMS.txt').read_text(encoding='utf-8-sig').splitlines():
        digest,name=line.split('  ',1)
        assert sha(PACKAGE/name)==digest,name
    assert firmware==result('test266')['sha256']==result('wireless266')['sha256']
    assert result('test266')['factory_equal']==192 and result('wireless266')['frames']==524
    timing=result('timing')
    assert len(timing)==6 and all(r['submitted']==r['reads']==512 and r['votes'] for r in timing)
    assert all(r['max_instructions_to_publish']*3<r['nominal_cpu_cycles'] for r in result('budget266'))
    events=result('events')
    assert len(events)==24
    for r in events:
        assert r['beats']==128
        if r['version']==266:
            assert r['holes']==0
            if r['scenario'] in ('delay','near','normal'):
                assert r['votes']==126 and not r['skips']
        elif r['scenario'] in ('near','wrap'):
            assert r['holes']==64
    for r in result('delivery')['profiles']:
        good=r['version']==266 or r['delay']<=130
        assert r['skips']==(0 if good else 128) and r['votes']==(126 if good else 0)
    summary=dict(firmware=firmware,driver=driver,updater=mouse['sha256'],schema='0x024e',
                 hardware_validated=False,stub_submissions=sum(r['submitted'] for r in timing),model={})
    for name in 'independent stress24 stress40 nominal long abrupt transient mixed holdout fixed'.split():
        rows=result(name)
        assert rows and all(r['version']==266 for r in rows)
        if name in ('independent','stress24','stress40','nominal','long'):
            assert all(r['empty']==r['multi']==0 for r in rows)
        elif name!='fixed':
            assert all((r['last_slip'] or 0)<800 for r in rows)
        summary['model'][name]=dict(cases=len(rows),**{
            k:sum(r[k] for r in rows) for k in
            ('warm_samples','warm_empty','warm_multi','samples','empty','multi')})
    (LAB/'summary.json').write_text(json.dumps(summary,indent=2))
    print('PASS W266, prior image identity, updater, driver, timing and model evidence')


if __name__=='__main__':
    verify()

