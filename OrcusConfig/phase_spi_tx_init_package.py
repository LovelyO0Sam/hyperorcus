"""Independent W5 mouse-only ordinary SPI data initialization release.

Default read-only full offline validation. --package builds only into new W5
directory. Never executes an updater or connects a device. Existing package
identity and updater checks, recovery, W4/R4 hashes are retained.
"""
import argparse,hashlib,json,shutil,tempfile,zipfile
from pathlib import Path
from phase_spi_tx_init_candidate import ROOT,verify,T,build,HEX,DIGEST,R4_DIGEST
from superlamzu.hexfile import Image
from superlamzu.verify import patched_image
DIR='LOW-LATENCY-W5'
EXE='ORCUS-H20-8K-W5-MOUSE-ONLY.exe'
TITLE='ORCUS H20 8K W5 - MOUSE ONLY LAB'
W4_SHA='76160f74ca2f06d74e4f49ef65c73f1bf9c8d4352168e402ec05375aa2d89eb9'
R4_SHA='aa840b4dd147d82b410df1bd2aaa8842dc234fe5c8c7cae3a11d1429f81ec809'
W4_ZIP='299008ffbda68f5b679b33f3fa271439efdbbb05d4ddbd66fb250c5b619d3d62'
R4_ZIP='fb695af78bfa108072f8ca66e86523d7e69ac554c4ac0ecd2b48fabf2b8bf3e8'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

README="""# ORCUS W5 — 鼠标独立低开销候选

基线 W4 鼠标与 R4 接收器；本次只更新鼠标。W5在原厂SPI启动的
私有TX缓冲初始化处，针对实际正常7字节传输（1命令+6填充）使用
3次原厂已对齐的普通内存写入，保持相同7字节；其它长度走保留的
原厂逐字节路径。保留真实busy/ready、原厂原子访问、BASEPRI、
SPI寄存器操作次序、DMA所有权、片选、END处理、数据及队列。
不会改变SPI频率、无线协议、回报率、时钟、中断、DPI、LOD或配置协议。
传感器Motion Sync原厂布尔选择及恢复行为不变，不自动开启任何设置。

## 验证和收益
真实Thumb离线每次正常启动少29条执行指令；8K每次一读时相当于
每秒少232000条执行指令。其余长度原行为不变（通用回退多2条），
失败/忙路径零新增指令。这是执行指令数，不是实际延迟。
仅修改26个HEX字节，包括14B既有代码池，未增加新资源。
12096组正常/回退/拒绝路径、32组×3个真实SPI初始化及模拟DMA END
生命周期、36组受控抢占、360组原厂Motion Sync配置、36组MS开关时
同样输入的启动/解码、现有USB/RF/相位与全工程离线回归通过。
接收器R4及stock CPUAPP完全原样。没有开启硬件捕获、采样或刷写。
实机稳定性/端到端延迟尚未验收，不能声称达到XBAB或最低物理延迟，
也不能消除Motion Sync的传感器内部缓冲。非原生SensorLock。

## 手动升级（仅正确ORCUS鼠标，实验候选）
1. 仅适配 ORCUS H20 8K（APP 37B0:0042、BL 0043，原厂0.0.1.9）。
   其他型号禁止使用。保存原设置、确保已有正确的恢复路径。
2. 解压目录，用 Get-FileHash -Algorithm SHA256 核对 SHA256SUMS.txt。
   鼠标直接用稳定USB线连接，拔掉接收器以明确目标，退出驱动/升级软件。
3. 仅运行 ORCUS-H20-8K-W5-MOUSE-ONLY.exe，确认身份后手动点击 Update。
   等待 PASS，按提示重插。不识别或失败时停止，不盲目重试，不改bootloader。
4. 检查移动、按键、滚轮、有线/无线、普通设置和连接/休眠唤醒稳定性，
   不要求启动采样程序。接收器保持 R4，无需重复刷写或更改配对协议。

## Motion Sync 与现有相位选项
原厂Motion Sync的V3开关继续可用（默认/当前选择保持），8K是最短支持
报告间隔125µs，但实际内部延迟未测。若已经使用有线SOF（16–110µs）
或无线8K LOCK（16–54µs）实验选项，原配置不变。越晚读取越可能
错过下一报告截止点，不保证最小合法值最快，不自动改默认值。
详见项目 MOTION_SYNC_NATIVE_EVIDENCE.md。

## 恢复
recovery-w4 为当前已验证W4鼠标原手动安装器；recovery-w3、
recovery-beta10、recovery-beta7 为此前相应版本；
recovery-stock 为完全未修改原厂归档（可能为厂测/自动开始方式，
仅确实需要恢复、确认正确目标并依照官方流程时使用）。
原LOW-LATENCY-W4-R3及LOW-LATENCY-R4目录和全部旧历史保留。
没有进行实体降级测试，不保证实机恢复结果。
"""

def package(builders,validation):
    from ORCUS import package as P
    release=(ROOT/'release').resolve();binroot=(ROOT/'bin').resolve()
    assert release.parent==binroot.parent==ROOT
    out=release/DIR;bundle=release/(DIR+'.zip');checksum=release/(bundle.name+'.sha256')
    assert not any(p.exists() for p in (out,bundle,checksum))
    seven=Path(r'C:\Program Files\7-Zip\7z.exe');assert seven.is_file()
    protected={}
    olddirs=(release/'LOW-LATENCY-W4-R3',release/'LOW-LATENCY-R4',release/'LOW-LATENCY-W1-M1-W2-W3',
       release/'USB-QUEUE-GUARD-R2',release/'LOW-LATENCY-W1-M1-W2',release/'LOW-LATENCY-W1-M1-R1',
       release/'WIRED-SOF-GUARD-W1',release/'MOTION-OBS-E1',release/'RESOURCE-AUDIT-E2')
    for folder in olddirs:
        for line in (folder/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
            digest,rel=line.split('  ',1);f=(folder/rel).resolve()
            assert f.is_relative_to(folder.resolve());protected[f]=digest
        protected[folder/'SHA256SUMS.txt']=sha(folder/'SHA256SUMS.txt')
    protected[release/'LOW-LATENCY-W4-R3.zip']=W4_ZIP;protected[release/'LOW-LATENCY-R4.zip']=R4_ZIP
    for fact in T.IMAGES.values():protected[fact.path]=fact.sha256
    for role,spec in P.PACKAGES.items():
        f=[p for p in (binroot/'stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
        assert len(f)==1
        protected[f[0]]=spec['stock_sha256']
        if role=='mouse':stock=f[0]
    versions={}
    for version in ('beta7','beta10'):
        d=json.loads((release/version/'installers.json').read_text(encoding='utf8'));versions[version]=d
        for item in d['installers'].values():protected[release/version/item['file']]=item['sha256']
        if version=='beta10':
            for role,item in d['firmware'].items():protected[build.OUTPUT/build.FILENAMES[role]]=item['sha256']
    prev=json.loads((olddirs[0]/'W4-R3-manifest.json').read_text(encoding='utf8'))
    r4=json.loads((olddirs[1]/'R4-manifest.json').read_text(encoding='utf8'))
    w4=olddirs[0]/prev['installers']['mouse']['file']
    rx4=olddirs[1]/r4['installer']['file']
    assert sha(w4)==W4_SHA and sha(rx4)==R4_SHA
    assert prev['firmware']['mouse']['sha256']==HEX['mouse']
    assert r4['firmware']['receiver_cpurad']['sha256']==R4_DIGEST
    w3m=json.loads((olddirs[2]/'W3-manifest.json').read_text(encoding='utf8'))
    w3=olddirs[2]/w3m['installer']['file'];assert sha(w3)==w3m['installer']['sha256']
    def check():
        for p,h in protected.items():assert sha(p)==h,('protected file changed',str(p))
    check()
    with tempfile.TemporaryDirectory(dir=binroot,prefix='w5-spi-lab-') as path:
        tmp=Path(path).resolve();assert tmp.parent==binroot
        stage=tmp/DIR;preview=tmp/'preview';stage.mkdir();preview.mkdir()
        spec=dict(P.PACKAGES['mouse'],name=EXE,title=TITLE)
        role='mouse';b=builders[role];p=preview/'mouse.hex';b.write(p);im=Image(p)
        assert sha(p)==DIGEST and im.mem==patched_image(b).mem and im.entry==b.image.entry
        artifacts={role:dict(file=p.name,sha256=sha(p),stock_sha256=T.IMAGES[role].sha256,changed_bytes=len(b.changes))}
        def verify_installer(f,expected,title=None):
            required={*P.SUPPORT_FILES,T.IMAGES[role].filename}
            data=P._payload(P._run(seven,'x','-so',str(f),P.PAYLOAD,cwd=tmp),required)
            assert P._sha256(data[T.IMAGES[role].filename])==expected
            if title is not None:P._config(data[P.CONFIG],dict(spec,title=title),manual=True)
            assert P._sha256(P._run(seven,'x','-so',str(f),P.UPDATER,cwd=tmp))==P.UPDATER_HASH
            P._run(seven,'t',str(f),cwd=tmp)
            assert P._sfx_prefix(f.read_bytes())==P._sfx_prefix(stock.read_bytes())
        item=P._package(stock,P._sfx_prefix(stock.read_bytes()),spec,preview,dict(artifacts=artifacts),seven,tmp)
        f=tmp/item['file'];assert sha(f)==item['sha256']
        verify_installer(f,DIGEST,TITLE);shutil.copyfile(f,stage/f.name);assert sha(stage/f.name)==sha(f)
        recovery={}
        def recover(folder,source,expected,title):
            verify_installer(source,expected,title)
            dest=stage/folder;dest.mkdir();dest=dest/source.name
            shutil.copyfile(source,dest);assert sha(source)==sha(dest)
            recovery[folder]=dict(file=dest.relative_to(stage).as_posix(),sha256=sha(dest),embedded_hex_sha256=expected,actual_downgrade_tested=False)
        recover('recovery-w4',w4,HEX['mouse'],'ORCUS H20 8K W4 - MOUSE ONLY LAB')
        recover('recovery-w3',w3,w3m['firmware']['mouse']['sha256'],'ORCUS H20 8K W1 M1 W2 W3 - MOUSE ONLY LAB')
        for version,d in versions.items():
            f=release/version/d['installers']['mouse']['file']
            recover('recovery-'+version,f,d['firmware']['mouse']['sha256'],'SuperLamzu ORCUS H20 8K Mouse ZERO '+version)
        recover('recovery-stock',stock,T.IMAGES['mouse'].sha256,None)
        for name in ('LICENSE','NOTICE.md'):
            f=Path('D:/SuperLamzu')/name
            if f.is_file():shutil.copyfile(f,stage/('SuperLamzu-'+name))
        (stage/'README-READ-FIRST.md').write_text(README,encoding='utf8')
        meta=dict(release=DIR,experimental=True,manual_only=True,hardware_flash_tested=False,physical_latency_measured=False,
            native_sensorlock=False,motion_sync_algorithm_unchanged=True,protocol_changed=False,new_hardware_resources=False,
            m2_included=False,receiver_unchanged=dict(version='R4',installer=str(rx4.relative_to(release)),
                installer_sha256=sha(rx4),hex_sha256=R4_DIGEST),
            firmware=artifacts,installer=item,recoveries=recovery,validation=validation,protected_files=len(protected),
            source={f:sha(ROOT/f) for f in ('phase_spi_tx_init_candidate.py',Path(__file__).name)})
        (stage/'W5-manifest.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
        files=sorted(f for f in stage.rglob('*') if f.is_file())
        (stage/'SHA256SUMS.txt').write_text('\n'.join(sha(f)+'  '+f.relative_to(stage).as_posix() for f in files)+'\n',encoding='ascii')
        ztmp=tmp/bundle.name
        with zipfile.ZipFile(ztmp,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
            for f in stage.rglob('*'):
                if f.is_file():z.write(f,arcname=DIR+'/'+f.relative_to(stage).as_posix())
        with zipfile.ZipFile(ztmp) as z:
            assert z.testzip() is None
            assert all(hashlib.sha256(z.read(DIR+'/'+f.relative_to(stage).as_posix())).hexdigest()==sha(f) for f in stage.rglob('*') if f.is_file())
        check();assert not any(p.exists() for p in (out,bundle,checksum))
        shutil.copytree(stage,out)
        with bundle.open('xb') as f:f.write(ztmp.read_bytes())
        with checksum.open('x',encoding='ascii') as f:f.write(sha(bundle)+'  '+bundle.name+'\n')
        assert sha(bundle)==sha(ztmp) and all(sha(out/f.relative_to(stage))==sha(f) for f in stage.rglob('*') if f.is_file())
    check()
    return dict(directory=str(out),bundle=str(bundle),bundle_sha256=sha(bundle),bundle_size=bundle.stat().st_size,installer=item,protected_files=len(protected))
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--package',action='store_true');a=p.parse_args()
    b,v=verify();print(json.dumps(package(b,v) if a.package else v,indent=2,ensure_ascii=False))

