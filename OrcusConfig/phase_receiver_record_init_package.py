"""Create receiver-only R4 independent offline release after full verification.

Run without --package for read-only verification. Explicit --package uses
existing project packaging entry point, not a firmware updater invocation.
No device access; previous releases and source inputs preserved.
"""
import argparse,hashlib,json,shutil,tempfile,zipfile
from pathlib import Path
from phase_receiver_record_init_candidate import ROOT,verify,T,build,HEX
from superlamzu.hexfile import Image
from superlamzu.verify import patched_image
DIR='LOW-LATENCY-R4'
EXE='CRYSTAL-8K-R4-RECEIVER-ONLY.exe'
TITLE='CRYSTAL 8K R4 - RECEIVER ONLY LAB'
R3_SHA='21f957b8eacad3ec1b0fda6c4e8f700b27e1bc4e1ea3548b1005b19487397743'
W4_SHA='76160f74ca2f06d74e4f49ef65c73f1bf9c8d4352168e402ec05375aa2d89eb9'
DIGEST='62587d6ccdd8dc207bea00d638dc69ad48c29d613a5785040a7f821d60c2e342'
ROLES=('receiver_cpuapp','receiver_cpurad')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

README="""# Crystal 8K R4 — 独立接收器候选

基线 W4 鼠标 / R3 接收器。R4 仅更新接收器的 CPURAD；鼠标 W4 与
接收器 CPUAPP 完全不变。仅在 RF 解码后的 24 字节内部私有报告记录中，
以对齐写入初始化相同的18字节（在现有分配器、原ABS/FIFO发布之前）。
不修改 RF 协议、队列策略、USB 报告内容、回报率、DPI/LOD、按钮、时钟、
中断归属、睡眠/唤醒、资源分配或 SensorLock 执行机制。不增加硬件资源。

离线真实 Thumb 对照：成功生成一个记录由319–385条执行指令降为
241–307条，每个减少78条。8k、每次一个记录时相当于每秒减少624000条
执行指令；不是实测延迟，不保证每个报告恰好一个记录。3456组记录、
254个真实分配器耗尽及回收、72组受控抢占、88组实际RF解析到FIFO与USB
路径、2304组后续USB报告、24组失败/完成生命周期、96组后续抢占、
208个普通ACK、200丢包与200重复模拟、78项单元测试，均通过。
详细证据见 R4-manifest.json。硬件端到端延迟、RF实际干扰与实刷未验证，
不能宣称达到XBAB或原生SensorLock。

## 安全手动更新（仅接收器，实验候选）
1. 确认设备是 Crystal 8K（APP 37B0:0036，BL 0037）且原厂版本为
   0.0.1.9。其他型号不要刷。不要同时更新两端。
2. 完整解压，用 SHA256SUMS.txt 核对 EXE。先连接稳定USB口并退出鼠标
   管理/更新软件；避免升级期间断电。鼠标 W4 不用重新刷。
3. 接收器单独连接，运行 CRYSTAL-8K-R4-RECEIVER-ONLY.exe。
   确认其显示正确身份后，手动点击 Update；等待 PASS，按提示重插。
   不识别或失败时停止，不反复盲刷，不动 bootloader。
4. 正常移动、按键、滚轮、无线及连接/睡醒和各回报率档仍须实机确认。
   无需执行采样工具。升级前用户自行保留当前配置和原厂恢复路径。

## 恢复
recovery-r3 为原来已校验的接收器 R3 完整手动安装器；
recovery-r2、recovery-beta10 与 recovery-beta7 为旧版；
recovery-stock 为完全未修改原厂归档（可能为厂测/自动开始模式，
只有确实需要恢复、确认正确目标时使用，依照官方说明）。
现有 LOW-LATENCY-W4-R3、原厂文件和所有历史包仍保留原位置。
不保证实际降级/恢复成功，未执行实体刷写。
"""

def package(builders,validation):
    from ORCUS import package as P
    release=(ROOT/'release').resolve();binroot=(ROOT/'bin').resolve()
    assert release.parent==binroot.parent==ROOT
    out=release/DIR;bundle=release/(DIR+'.zip');checksum=release/(bundle.name+'.sha256')
    assert not any(p.exists() for p in (out,bundle,checksum))
    seven=Path(r'C:\Program Files\7-Zip\7z.exe');assert seven.is_file()
    protected={}
    olddirs=(release/'LOW-LATENCY-W4-R3',release/'LOW-LATENCY-W1-M1-W2-W3',release/'USB-QUEUE-GUARD-R2',
        release/'LOW-LATENCY-W1-M1-W2',release/'LOW-LATENCY-W1-M1-R1',release/'WIRED-SOF-GUARD-W1',
        release/'MOTION-OBS-E1',release/'RESOURCE-AUDIT-E2')
    for folder in olddirs:
        for line in (folder/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
            digest,rel=line.split('  ',1);f=(folder/rel).resolve()
            assert f.is_relative_to(folder.resolve());protected[f]=digest
        protected[folder/'SHA256SUMS.txt']=sha(folder/'SHA256SUMS.txt')
    for fact in T.IMAGES.values():protected[fact.path]=fact.sha256
    for role,spec in P.PACKAGES.items():
        f=[p for p in (binroot/'stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
        assert len(f)==1
        protected[f[0]]=spec['stock_sha256']
        if role=='receiver':stock=f[0]
    versions={}
    for version in ('beta7','beta10'):
        d=json.loads((release/version/'installers.json').read_text(encoding='utf8'));versions[version]=d
        for item in d['installers'].values():protected[release/version/item['file']]=item['sha256']
        if version=='beta10':
            for role,item in d['firmware'].items():protected[build.OUTPUT/build.FILENAMES[role]]=item['sha256']
    prev=json.loads((olddirs[0]/'W4-R3-manifest.json').read_text(encoding='utf8'))
    r3=olddirs[0]/prev['installers']['receiver']['file']
    w4=olddirs[0]/prev['installers']['mouse']['file']
    assert sha(r3)==R3_SHA and sha(w4)==W4_SHA
    assert all(prev['firmware'][k]['sha256']==h for k,h in HEX.items())
    oldr2=json.loads((olddirs[2]/'R2-manifest.json').read_text(encoding='utf8'))
    r2=olddirs[2]/oldr2['installer']['file']
    assert sha(r2)==oldr2['installer']['sha256']
    def check():
        for p,h in protected.items():assert sha(p)==h,('protected file changed',str(p))
    check()
    with tempfile.TemporaryDirectory(dir=binroot,prefix='r4-record-lab-') as path:
        tmp=Path(path).resolve();assert tmp.parent==binroot
        stage=tmp/DIR;preview=tmp/'preview';stage.mkdir();preview.mkdir()
        spec=dict(P.PACKAGES['receiver'],name=EXE,title=TITLE)
        hashes={'receiver_cpuapp':HEX['receiver_cpuapp'],'receiver_cpurad':DIGEST}
        artifacts={}
        for role in ROLES:
            b=builders[role];p=preview/(role+'.hex');b.write(p);im=Image(p)
            assert sha(p)==hashes[role] and im.mem==patched_image(b).mem and im.entry==b.image.entry
            artifacts[role]=dict(file=p.name,sha256=sha(p),stock_sha256=T.IMAGES[role].sha256,changed_bytes=len(b.changes))
        def verify_installer(f,expected,title=None):
            required={*P.SUPPORT_FILES,*(T.IMAGES[r].filename for r in ROLES)}
            data=P._payload(P._run(seven,'x','-so',str(f),P.PAYLOAD,cwd=tmp),required)
            assert all(P._sha256(data[T.IMAGES[r].filename])==h for r,h in expected.items())
            if title is not None:P._config(data[P.CONFIG],dict(spec,title=title),manual=True)
            assert P._sha256(P._run(seven,'x','-so',str(f),P.UPDATER,cwd=tmp))==P.UPDATER_HASH
            P._run(seven,'t',str(f),cwd=tmp)
            assert P._sfx_prefix(f.read_bytes())==P._sfx_prefix(stock.read_bytes())
        item=P._package(stock,P._sfx_prefix(stock.read_bytes()),spec,preview,dict(artifacts=artifacts),seven,tmp)
        f=tmp/item['file'];assert sha(f)==item['sha256']
        verify_installer(f,hashes,TITLE)
        shutil.copyfile(f,stage/f.name);assert sha(stage/f.name)==sha(f)
        recoveries={}
        def recover(folder,source,expected,title):
            verify_installer(source,expected,title)
            dest=stage/folder;dest.mkdir();dest=dest/source.name
            shutil.copyfile(source,dest);assert sha(source)==sha(dest)
            recoveries[folder]=dict(file=dest.relative_to(stage).as_posix(),sha256=sha(dest),embedded_hex_sha256=expected,actual_downgrade_tested=False)
        recover('recovery-r3',r3,{r:HEX[r] for r in ROLES},'CRYSTAL 8K R3 - RECEIVER ONLY LAB')
        recover('recovery-r2',r2,{r:oldr2['firmware'][r]['sha256'] for r in ROLES},'CRYSTAL 8K R2 USB QUEUE GUARD - RECEIVER ONLY LAB')
        for version,d in versions.items():
            f=release/version/d['installers']['receiver']['file']
            recover('recovery-'+version,f,{r:d['firmware'][r]['sha256'] for r in ROLES},'SuperLamzu Crystal 8K Receiver SUPER RC1')
        recover('recovery-stock',stock,{r:T.IMAGES[r].sha256 for r in ROLES},None)
        for name in ('LICENSE','NOTICE.md'):
            f=Path('D:/SuperLamzu')/name
            if f.is_file():shutil.copyfile(f,stage/('SuperLamzu-'+name))
        (stage/'README-READ-FIRST.md').write_text(README,encoding='utf8')
        meta=dict(release=DIR,experimental=True,manual_only=True,hardware_flash_tested=False,physical_latency_measured=False,
            native_sensorlock=False,protocol_changed=False,new_hardware_resources=False,m2_included=False,receiver_cpuapp_stock=True,
            mouse_unchanged=dict(version='W4',installer=str(w4.relative_to(release)),installer_sha256=sha(w4),hex_sha256=HEX['mouse']),
            firmware=artifacts,installer=item,recoveries=recoveries,validation=validation,protected_files=len(protected),
            source={f:sha(ROOT/f) for f in ('phase_receiver_record_init_candidate.py',Path(__file__).name)})
        (stage/'R4-manifest.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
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
    return dict(directory=str(out),bundle=str(bundle),bundle_sha256=sha(bundle),bundle_size=bundle.stat().st_size,installer=item,
                protected_files=len(protected))
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--package',action='store_true');args=parser.parse_args()
    b,v=verify()
    print(json.dumps(package(b,v) if args.package else v,indent=2,ensure_ascii=False))

