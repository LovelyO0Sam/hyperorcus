"""Build independent manual W6/R5, W7/R6, W8/R7, W9/R8, W10/R9, W11/R10, W12/R11, W13/R12, W14/R13 or W15/R14 packages after offline verification."""
import argparse
import hashlib
import json
import shutil
import tempfile
import zipfile
from pathlib import Path

import phase_hid_fused as fused
import phase_hid_record_init_candidate as hid
from phase_spi_tx_init_candidate import ROOT, T

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def write_candidate(builders, role, image, destination):
    base = builders[role]
    output = hid.Builder(base.source, target=base.target)
    for addr, value in image.mem.items():
        if output.image.mem[addr] != value:
            output.edit(addr, bytes((value,)), 'Verified HID candidate')
    output.write(destination)
    return destination


def package(*, paired=False, transport=False, timing=False, response=False, slot=False, queue=False, dispatch=False, handoff=False, bridge=False):
    from ORCUS import package as P, build
    assert __debug__
    if bridge:
        import phase_bridge_w15 as impl
        m, r = 'W15', 'R14'
    elif handoff:
        import phase_handoff_w14 as impl
        m, r = 'W14', 'R13'
    elif dispatch:
        import phase_dispatch_w13 as impl
        m, r = 'W13', 'R12'
    elif queue:
        import phase_queue_w12 as impl
        m, r = 'W12', 'R11'
    elif slot:
        import phase_slot_w11 as impl
        m, r = 'W11', 'R10'
    elif response:
        import phase_timing_w10 as impl
        m, r = 'W10', 'R9'
    elif timing:
        import phase_timing_w9 as impl
        m, r = 'W9', 'R8'
    elif transport:
        import phase_transport_w8 as impl
        m, r = 'W8', 'R7'
    elif paired:
        import phase_hid_pair as impl
        m, r, saved = 'W7', 'R6', 1
    else:
        impl = fused
        m, r, saved = 'W6', 'R5', 3
    DIR = f'LOW-LATENCY-{m}-{r}'
    mouse_name = f'ORCUS-H20-8K-{m}-MOUSE-ONLY.exe'
    receiver_name = f'CRYSTAL-8K-{r}-RECEIVER-ONLY.exe'
    mouse_title = f'ORCUS H20 8K {m} - MOUSE ONLY LAB'
    receiver_title = f'CRYSTAL 8K {r} - RECEIVER ONLY LAB'
    release = (ROOT / 'release').resolve()
    out = release / DIR
    bundle = release / (DIR + '.zip')
    assert not out.exists() and not bundle.exists() and not Path(str(bundle) + '.sha256').exists()
    builders, images, results = impl.verify()
    seven = Path(r'C:\Program Files\7-Zip\7z.exe')
    assert seven.is_file()
    stock = {}
    for role, spec in P.PACKAGES.items():
        matches = [p for p in (ROOT / 'bin/stock').glob('*.exe') if sha(p) == spec['stock_sha256']]
        assert len(matches) == 1
        stock[role] = matches[0]
    protected = {}
    for folder, names in (('LOW-LATENCY-W5', ('ORCUS-H20-8K-W5-MOUSE-ONLY.exe', 'W5-manifest.json')),
                          ('LOW-LATENCY-R4', ('CRYSTAL-8K-R4-RECEIVER-ONLY.exe', 'R4-manifest.json'))):
        for name in names:
            p = release / folder / name
            protected[p] = sha(p)
    with tempfile.TemporaryDirectory(dir=ROOT / 'bin', prefix='w6r5-package-') as path:
        tmp = Path(path).resolve()
        preview = tmp / 'preview'
        preview.mkdir()
        all_hashes = {}
        artifacts_by_role = {}
        for role, image, key in (('mouse', images[0], 'mouse'), ('receiver_cpurad', images[1], 'receiver')):
            fact = T.IMAGES[role]
            dest = write_candidate(builders, role, image, preview / fact.filename)
            digest = sha(dest)
            all_hashes[role] = digest
            artifacts_by_role[role] = dict(file=fact.filename, sha256=digest,
                                           stock_sha256=fact.sha256, changed_bytes=None)
            assert digest == results[key]['hex_sha256']
        app_role = 'receiver_cpuapp'
        app_fact = T.IMAGES[app_role]
        app_path = builders[app_role].write(preview / app_fact.filename)
        all_hashes[app_role] = sha(app_path)
        assert all_hashes[app_role] == app_fact.sha256
        artifacts_by_role[app_role] = dict(file=app_fact.filename, sha256=all_hashes[app_role],
                                           stock_sha256=app_fact.sha256, changed_bytes=0)
        mouse_spec = dict(P.PACKAGES['mouse'], name=mouse_name, title=mouse_title)
        receiver_spec = dict(P.PACKAGES['receiver'], name=receiver_name, title=receiver_title)
        mouse = P._package(stock['mouse'], P._sfx_prefix(stock['mouse'].read_bytes()), mouse_spec,
                           preview, dict(artifacts={'mouse': artifacts_by_role['mouse']}), seven, tmp)
        receiver = P._package(stock['receiver'], P._sfx_prefix(stock['receiver'].read_bytes()), receiver_spec,
                              preview, dict(artifacts={k: artifacts_by_role[k] for k in
                                                       ('receiver_cpuapp', 'receiver_cpurad')}), seven, tmp)
        stage = tmp / DIR
        stage.mkdir()
        for src, name in ((tmp / mouse['file'], mouse_name), (tmp / receiver['file'], receiver_name)):
            shutil.copyfile(src, stage / name)
            assert sha(stage / name) == sha(src)
        (stage / 'recovery-w5').mkdir()
        shutil.copyfile(release / 'LOW-LATENCY-W5/ORCUS-H20-8K-W5-MOUSE-ONLY.exe',
                        stage / 'recovery-w5/ORCUS-H20-8K-W5-MOUSE-ONLY.exe')
        (stage / 'recovery-r4').mkdir()
        shutil.copyfile(release / 'LOW-LATENCY-R4/CRYSTAL-8K-R4-RECEIVER-ONLY.exe',
                        stage / 'recovery-r4/CRYSTAL-8K-R4-RECEIVER-ONLY.exe')
        shutil.copyfile(ROOT / f'{m}-{r}.md', stage / f'README-{m}-{r}.md')
        if bridge or handoff or dispatch or queue or slot or response or timing or transport:
            shutil.copyfile(ROOT / f'{m}-{r}.md', stage / 'README-READ-FIRST.md')
        else:
            (stage / 'README-READ-FIRST.md').write_text(
                f'# {m} / {r} 独立实机安装候选\n\n'
                f'只有已离线验证的鼠标 {m} 与接收器 {r}，均为手动更新，安装器不会自动开始。\n\n'
                f'- 鼠标改变固定 HID 报告组装，每次少 {saved} 条执行指令；只用于 ORCUS H20 8K 37B0:0042。\n'
                f'- 接收器改变固定无线报告组装，每次少 {saved} 条执行指令；只用于 Crystal 8K 37B0:0036。\n'
                '- 没有实测物理延迟，没有 Native SensorLock，没有更改 RF、USB 参数或回报率。\n'
                '- 建议分别连接目标设备更新，确认安装器窗口与目标一致后手动点击 Update，等待 PASS。\n'
                '- 可恢复为 W5 鼠标 / R4 接收器（包内 recovery-w5 / recovery-r4）。\n'
                '- 不兼容型号勿刷；不要在升级中断电；失败时不要盲目重试。\n', encoding='utf8')
        meta = dict(release=DIR, experimental=True, manual_only=True, hardware_flash_tested=False,
                    physical_latency_measured=False, native_sensorlock=False,
                    firmware={k: dict(file=v['file'], sha256=v['sha256']) for k, v in artifacts_by_role.items()},
                    mouse_installer=mouse, receiver_installer=receiver,
                    recoveries={'w5_mouse': {'sha256': protected[release / 'LOW-LATENCY-W5/ORCUS-H20-8K-W5-MOUSE-ONLY.exe']},
                                'r4_receiver': {'sha256': protected[release / 'LOW-LATENCY-R4/CRYSTAL-8K-R4-RECEIVER-ONLY.exe']}},
                    validation=results)
        if bridge or handoff or dispatch or queue or slot or response or timing:
            old_m, old_r, mouse_hash, receiver_hash = {
                'W15': ('W14','R13','297780cf4b44148bc8be02c334c03f1cf723a974d70d031c8c3f3475e14e2d57',
                         'fef784e939ccdcca22444a6c169335a7994588aa52a194297fd928a3be17fc15'),
                'W14': ('W13','R12','d156dc20d66ea67312433636a29e6e073fc6e356362e413afd194499487787e9',
                         'fe059bdf8f25e28c84ff2ab26e276cb64f0b892362ac8dd58cb51f2f77557696'),
                'W13': ('W12','R11','342c9ffe23e6d65666404f9c5d94a44864184faf34e7ea1af71ef528dda411ae',
                         '79fcc7e74a4e68975a6590a27b990635f20941f3f124ac80f4b0922f471b60f0'),
                'W12': ('W11','R10','5ab5ef1c7e2a859d5bf5f2b0f85bbfa4f7cf3647d05536782e3f6bb3785f70a2',
                         'ebe8a0a0c8c3103209b10b24ddd28f19478fd78fd56ec5d9a5cd148db246b208'),
                'W11': ('W10','R9','7885954542f2406b0825557b06fd1f7de468cf5d4cfab6b1ee6b85c86e168821',
                         '9ee324120f282bcb4e564da85d3240daafc8a089b9114c08d2cf5a27b188ccca'),
                'W10': ('W9','R8','51c137d1071c8a2a18b6530de46063cd98dcf49a862d12408b54923b354d4ddd',
                         '4b8819e15173d5afbfe62c21197ada8a114cbd5be6ba1fbdfdf992f190d4cdd2'),
                'W9': ('W8','R7','95b5343d8abd10c93ac35ef82499913c8d91292b1d748f5aa0f9eeba5f18758c',
                        '03c919e58cc93ab6d27526ed76886eb4d515ac86a66486aa76948bc5770696de')
            }[m]
            previous = release / f'LOW-LATENCY-{old_m}-{old_r}'
            recovery = stage / f'recovery-{old_m}-{old_r}'.lower()
            recovery.mkdir()
            for key,name,digest in (
                    (old_m.lower()+'_mouse',f'ORCUS-H20-8K-{old_m}-MOUSE-ONLY.exe',mouse_hash),
                    (old_r.lower()+'_receiver',f'CRYSTAL-8K-{old_r}-RECEIVER-ONLY.exe',receiver_hash)):
                assert sha(previous / name)==digest
                shutil.copyfile(previous / name, recovery / name)
                assert sha(recovery / name)==digest
                meta['recoveries'][key]=dict(sha256=digest)
        (stage / f'{m}-{r}-manifest.json').write_text(json.dumps(meta, indent=2) + '\n', encoding='utf8')
        files = sorted(p for p in stage.rglob('*') if p.is_file())
        (stage / 'SHA256SUMS.txt').write_text(
            '\n'.join(sha(p) + '  ' + p.relative_to(stage).as_posix() for p in files) + '\n', encoding='ascii')
        shutil.copytree(stage, out)
        with zipfile.ZipFile(bundle, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
            for p in sorted(out.rglob('*')):
                if p.is_file():
                    z.write(p, arcname=DIR + '/' + p.relative_to(out).as_posix())
        with zipfile.ZipFile(bundle) as z:
            assert z.testzip() is None
        Path(str(bundle) + '.sha256').write_text(sha(bundle) + '  ' + bundle.name + '\n', encoding='ascii')
    assert all(sha(p) == digest for p, digest in protected.items())
    return dict(directory=str(out), bundle=str(bundle), bundle_sha256=sha(bundle),
                mouse_installer=mouse, receiver_installer=receiver)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--package', action='store_true')
    group = p.add_mutually_exclusive_group()
    group.add_argument('--bridge', action='store_true', help='Build W15/R14')
    group.add_argument('--handoff', action='store_true', help='Build W14/R13')
    group.add_argument('--dispatch', action='store_true', help='Build W13/R12')
    group.add_argument('--queue', action='store_true', help='Build W12/R11')
    group.add_argument('--slot', action='store_true', help='Build W11/R10')
    group.add_argument('--response', action='store_true', help='Build W10/R9')
    group.add_argument('--timing', action='store_true', help='Build W9/R8')
    group.add_argument('--transport', action='store_true', help='Build W8/R7')
    group.add_argument('--paired', action='store_true', help='Build W7/R6')
    a = p.parse_args()
    if a.package:
        print(json.dumps(package(paired=a.paired, transport=a.transport, timing=a.timing, response=a.response, slot=a.slot, queue=a.queue, dispatch=a.dispatch, handoff=a.handoff, bridge=a.bridge), indent=2))
    else:
        if a.bridge:
            import phase_bridge_w15 as fused
        elif a.handoff:
            import phase_handoff_w14 as fused
        elif a.dispatch:
            import phase_dispatch_w13 as fused
        elif a.queue:
            import phase_queue_w12 as fused
        elif a.slot:
            import phase_slot_w11 as fused
        elif a.response:
            import phase_timing_w10 as fused
        elif a.timing:
            import phase_timing_w9 as fused
        elif a.transport:
            import phase_transport_w8 as fused
        elif a.paired:
            import phase_hid_pair as fused
        _, _, results = fused.verify()
        print(json.dumps(results, indent=2))
