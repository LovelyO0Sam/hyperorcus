"""Create independent ORCUS observation mouse-only manual updater, never launch it.

Requires local registered vendor updater and verified current beta10 source.
No receiver, bootloader, device, GUI control or default-release changes.
Only build after complete verification; independent packager verifies both
selected embedded HEX and the existing beta7 restore installer byte-for-byte.
"""
import argparse,hashlib,json,shutil,sys,tempfile,zipfile
from pathlib import Path
from phase_obs_firmware import ROOT

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def prepare(*,burst=False,e5=False,e6=False,e7=False,e8=False):
    if not __debug__:
        raise RuntimeError('Packaging requires verification with assertions enabled')
    if sum((burst,e5,e6,e7,e8))>1:
        raise ValueError('Select one observation version')
    from phase_obs_firmware import RELEASE,build_verified
    version='E1'
    if e8:
        from phase_burst_e8 import RELEASE,build_verified
        version='E8'
    elif e7:
        from phase_burst_e7 import RELEASE,build_verified
        version='E7'
    elif e6:
        from phase_burst_e6 import RELEASE,build_verified
        version='E6'
    elif e5:
        from phase_burst_e5 import RELEASE,build_verified
        version='E5'
    elif burst:
        from phase_burst_e4 import RELEASE,build_verified
        version='E4'
    ID='ORCUS-H20-8K-MOTION-OBS-'+version+'-MOUSE-ONLY'
    DIR='MOTION-OBS-'+version
    sys.path.insert(0,str(ROOT/'bin/source'))
    from ORCUS import target as T,build,package as P
    from superlamzu.hexfile import Image
    from superlamzu.verify import patched_image
    root=ROOT.resolve()
    release=(root/'release').resolve()
    if release.parent!=root:raise ValueError('unexpected release directory')
    out=release/DIR
    bundle=release/(ID+'.zip')
    if out.exists() or bundle.exists():raise FileExistsError(version+' output already exists; never overwrite')
    stock=root/'bin/stock'
    if stock.resolve().parent.parent!=root:raise ValueError('unexpected stock source')
    expected={P.PACKAGES['mouse']['stock_sha256']}
    candidates=[p for p in stock.glob('*.exe') if sha(p) in expected]
    if len(candidates)!=1:raise ValueError('exact original mouse updater missing')
    source=candidates[0]
    seven=Path(r'C:\Program Files\7-Zip\7z.exe')
    if not seven.is_file():raise FileNotFoundError('7-Zip required')
    # Verify the existing beta7 recovery package before making anything.
    beta7=root/'release/beta7'
    rev=json.loads((beta7/'installers.json').read_text(encoding='utf8'))
    rec=rev['installers']['mouse']
    recover=beta7/rec['file']
    assert sha(recover)==rec['sha256']
    spec_recover=dict(P.PACKAGES['mouse'],title='SuperLamzu ORCUS H20 8K Mouse ZERO beta7')
    base_beta10={role:sha(build.OUTPUT/name) for role,name in build.FILENAMES.items()}
    # Complete new candidate verification, then sparse emit only mouse.
    builders,report,summary=build_verified()
    b=builders['mouse']
    expected_cases=20 if e8 else 42 if e5 or e6 else 18 if e7 else 39 if burst else 29
    assert summary['checks']['cases']==expected_cases and summary['receiver_unchanged']
    assert summary['checks']['zero_mmio_writes'] and summary['checks']['ram_tail_unchanged']
    spec=dict(P.PACKAGES['mouse'],name=ID+'.exe',
              title='ORCUS H20 8K MOTION OBS '+version+' - MOUSE ONLY LAB')
    binroot=(root/'bin').resolve()
    if binroot.parent!=root:raise ValueError('unexpected bin directory')
    with tempfile.TemporaryDirectory(dir=binroot,prefix='obs-e1-pack-') as tmp:
        tmp=Path(tmp).resolve()
        if tmp.parent!=binroot:raise ValueError('unexpected temporary target')
        preview=tmp/'preview';preview.mkdir()
        encoded=preview/(version+'_MOUSE.hex')
        b.write(encoded)
        assert Image(encoded).mem==patched_image(b).mem
        assert Image(encoded).entry==b.image.entry
        report=dict(report,artifacts={'mouse':dict(file=encoded.name,sha256=sha(encoded),
                    changed_bytes=len(b.changes),stock_sha256=T.IMAGES['mouse'].sha256)})
        recovery_raw=P._run(seven,'x','-so',str(recover),P.PAYLOAD,cwd=tmp)
        recovery_files=P._payload(recovery_raw,{*P.SUPPORT_FILES,T.IMAGES['mouse'].filename})
        assert P._sha256(recovery_files[T.IMAGES['mouse'].filename])==rev['firmware']['mouse']['sha256']
        P._config(recovery_files[P.CONFIG],spec_recover,manual=True)
        assert P._sha256(P._run(seven,'x','-so',str(recover),P.UPDATER,cwd=tmp))==P.UPDATER_HASH
        P._sfx_prefix(recover.read_bytes())
        recovery_test=P._run(seven,'t',str(recover),cwd=tmp)
        result=P._package(source,P._sfx_prefix(source.read_bytes()),spec,preview,report,seven,tmp)
        installer=tmp/spec['name']
        assert sha(installer)==result['sha256']
        # Confirm original release is untouched before publishing this separate folder.
        assert all(sha(build.OUTPUT/name)==base_beta10[role] for role,name in build.FILENAMES.items())
        out.mkdir()
        (out/'recovery-beta7').mkdir()
        tools=out/'read-only-tool';tools.mkdir()
        shutil.copyfile(installer,out/installer.name)
        recovery_out=out/'recovery-beta7'/recover.name
        shutil.copyfile(recover,recovery_out)
        assert sha(recovery_out)==rec['sha256']
        assert sha(out/installer.name)==result['sha256']
        readers = ('obs_e4_reader.py','phase_burst_e4.py') if burst else ('obs_e1_reader.py',)
        if e5:readers=('obs_e5_reader.py','phase_burst_e5.py','phase_burst_e4.py')
        if e6:readers=('obs_e6_reader.py','phase_burst_e6.py','phase_burst_e4.py')
        if e8:readers=('obs_e8_reader.py','phase_burst_e8.py','phase_burst_e7.py')
        if e7:readers=('obs_e7_reader.py','phase_burst_e7.py','phase_e7_series.py')
        for n in (*readers,'phase_gpio_live.py','phase_gpio.py','phase_obs_firmware.py'):
            shutil.copyfile(root/n,tools/n)
        shutil.copyfile(root/(DIR+'-README.md'),out/'README-READ-FIRST.md')
        for n in ('LICENSE','NOTICE.md'):
            src=Path('D:/SuperLamzu')/n
            if src.exists():shutil.copyfile(src,out/('SuperLamzu-'+n))
        meta=dict(release=RELEASE,mouse_only=True,manual_update_mode=True,
                  automatic_update_or_flash=False,hardware_flash_tested=False,
                  native_usb_id='37B0:0042',bootloader_usb_id='37B0:0043',
                  installer=result,firmware=report['artifacts'],
                  recovery_beta7=dict(file='recovery-beta7/'+recover.name,
                                     sha256=rec['sha256'],embedded_hex_sha256=rev['firmware']['mouse']['sha256'],
                                     registered_manual_package_verified=True,archive_test=True),
                  original_stock_updater=dict(file=source.name,sha256=sha(source),
                                              factory_mode_caution=True),
                  baseline_beta10_unchanged=base_beta10,
                  vendor_updater_sha256=P.UPDATER_HASH,
                  offline_verification=summary,
                  important='Experimental observation-only mouse package; not SensorLock; actual device not flashed.' if not e7 else
                            'Experimental E7 transition-log package; read-only GET, transport-gated, not SensorLock; independent hardware result is recorded separately.')
        (out/(version+'-manifest.json')).write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
        files=sorted(p for p in out.rglob('*') if p.is_file())
        (out/'SHA256SUMS.txt').write_text('\n'.join(sha(p)+'  '+p.relative_to(out).as_posix() for p in files)+'\n',encoding='utf8')
        with zipfile.ZipFile(bundle,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for file in sorted(out.rglob('*')):
                if file.is_file():z.write(file,arcname=DIR+'/'+file.relative_to(out).as_posix())
        with zipfile.ZipFile(bundle) as z:
            assert z.testzip() is None
            for file in sorted(out.rglob('*')):
                if not file.is_file():continue
                archive_name=DIR+'/'+file.relative_to(out).as_posix()
                assert hashlib.sha256(z.read(archive_name)).hexdigest()==sha(file)
        (release/(bundle.name+'.sha256')).write_text(sha(bundle)+'  '+bundle.name+'\n',encoding='ascii')
    # No permanent experimental HEX kept by design; installer embeds verified payload.
    return dict(folder=str(out),installer=installer.name,installer_sha256=result['sha256'],
                embedded_hex_sha256=report['artifacts']['mouse']['sha256'],
                recovery_sha256=rec['sha256'],bundle=str(bundle),bundle_sha256=sha(bundle),
                bundled_receiver_count=0,approved_manual_update_only=True,hardware_flash_tested=False,
                baseline_beta10_unchanged=True,verification_cases=summary['checks']['cases'])

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--e4',dest='burst',action='store_true')
    group.add_argument('--e5',action='store_true')
    group.add_argument('--e6',action='store_true')
    group.add_argument('--e7',action='store_true')
    group.add_argument('--e8',action='store_true')
    args=parser.parse_args()
    print(json.dumps(prepare(**vars(args)),indent=2))
