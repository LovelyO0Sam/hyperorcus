"""Independent W4/R3 ordinary USB record initialization release.

Default: read-only offline validation. Explicit --package builds into a new
release directory; no physical device APIs, updater invocation, or secrets.
Preserves existing official updater checks and the registered target identity.
Source, prior releases, stock and shared GUI output are never overwritten.
"""
import argparse,hashlib,json,shutil,sys,tempfile,unittest,zipfile
from pathlib import Path
from contextlib import contextmanager
from phase_hid_record_init_candidate import (ROOT,baselines,SPECS,candidate,hash_image,static,matrix,mouse_life,receiver_life,interleave,receiver_route)
sys.path.insert(0,str(ROOT/'bin/source'))
from ORCUS import target as T,build,mouse as M,receiver as R,receiver_abs as RX,sensor as S,wired as W
from superlamzu.common import Builder
from superlamzu.emulation import Arm
from superlamzu.hexfile import Image
from superlamzu.verify import patched_image
from phase_guard import isolated_patch,probe
from phase_mouse_motion_candidate import isolated_mouse_motion
from phase_wired_stack_candidate import isolated_stack,cost
from phase_usb_submit_copy_candidate import candidate as w3_copy
from phase_usb_submit_lifecycle import explore as usb_lifecycle
from phase_receiver_idle_guard import isolated_receiver_guard,direct_cases as r1_direct
from phase_receiver_usb_guard import isolated_usb_guard
from phase_low_latency_package import full_mouse_irq
from phase_rf_ack_lifecycle import compare as rf_compare
DIR='LOW-LATENCY-W4-R3'
EXES={'mouse':'ORCUS-H20-8K-W4-MOUSE-ONLY.exe','receiver':'CRYSTAL-8K-R3-RECEIVER-ONLY.exe'}
TITLES={'mouse':'ORCUS H20 8K W4 - MOUSE ONLY LAB','receiver':'CRYSTAL 8K R3 - RECEIVER ONLY LAB'}
HEX={'mouse':'2ea61be1af5f2c5b3006c80d2bfc36ca454be03464bd9a084cf13b923799b3b9','receiver_cpurad':'2ca82bdd020d2317e85e35548673bae8734cf4101fe2526a542d5cd93925b81a','receiver_cpuapp':T.IMAGES['receiver_cpuapp'].sha256}
LAST_SHA={'mouse':'51d4c9122ea25af29d59eeb05d8cf775944de9c9a61850368d64eb8b76f92b4d','receiver':'3ec7ec750979f73c045c5207855a510f385112ae73a567071a6e7f798eec5e88'}

def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()

@contextmanager
def all_edits():
    original_m,original_r=M.install,RX.install
    hits=[]
    def m(builder):
        result=original_m(builder)
        before=patched_image(builder);after=w3_copy(before)
        for a,b in ((0x0e06e0ee,0x0e06e100),(0x23002c84,0x23002c9e)):
            f=S.flash_source(a);assert not any(x in builder.changes for x in range(f,f+b-a))
            builder.edit(a,after.get(f,b-a),'Preserve W3 normal native USB submission')
        p=SPECS['mouse'];im=patched_image(builder);f=p['translate'](p['site'])
        assert hash_image(im,T.IMAGES['mouse'])==p['digest']
        builder.edit(p['site'],candidate(im,p).get(f,12),'W4 fixed private USB report initialization')
        hits.append('mouse')
        return result
    def r(builder):
        result=original_r(builder)
        p=SPECS['receiver'];im=patched_image(builder);f=p['translate'](p['site'])
        builder.edit(p['site'],candidate(im,p).get(f,12),'R3 fixed private USB report initialization')
        hits.append('receiver')
        return result
    M.install=m;RX.install=r
    try:yield hits
    finally:M.install=original_m;RX.install=original_r

def verify():
    assert ROOT.resolve()==Path(r'D:\code\ViperV4Pro-OpenConfig\OrcusConfig') and T.RELEASE=='ZERO-beta10' and __debug__
    old,_=baselines()
    rxbase=Image(build.OUTPUT/build.FILENAMES['receiver_cpurad'])
    with isolated_patch(Builder),isolated_mouse_motion(),isolated_stack(Builder),isolated_receiver_guard(rxbase),isolated_usb_guard(),all_edits() as hits:
        builders,report=build._candidate()
    assert hits==['mouse','receiver']
    changes={}
    new={}
    for name,p in SPECS.items():
        im=patched_image(builders[p['role']]);new[name]=im
        assert im.mem==candidate(old[name],p).mem and im.entry==old[name].entry
        assert hash_image(im,T.IMAGES[p['role']])==HEX[p['role']]
        st=static(old[name],im,p)
        x,cx=matrix(old[name],p);y,cy=matrix(im,p)
        assert len(x)==len(y)==2304 and cx==cy and all(i[:5]==j[:5] and i[5]-j[5]==64 and i[6]==65 and j[6]==0 for i,j in zip(x,y))
        life=mouse_life if name=='mouse' else receiver_life
        u,v=life(old[name],p),life(im,p);assert u==v
        inter=interleave(old[name],p,False);assert inter==interleave(im,p,True)
        changes[name]=dict(static=st,cases_each=len(x),saved_instructions_each=64,lifecycle_cases_each=len(u),controlled_interleavings=len(inter),untouched_control_cases=[list(z[:2]) for z in cx],
                           old_instruction_range=[min(z[5] for z in x),max(z[5] for z in x)],new_instruction_range=[min(z[5] for z in y),max(z[5] for z in y)])
    assert patched_image(builders['receiver_cpuapp']).mem==builders['receiver_cpuapp'].image.mem and not builders['receiver_cpuapp'].changes
    rr=receiver_route(old['receiver']);assert rr==receiver_route(new['receiver'])
    cases=[(ticks,x,y,ds,dp,True,0) for ticks in (1,2,4,8) for x,y in ((0,0),(65535,65535),(65534,65535),(0,65535)) for ds in (0,1,2,7) for dp in (0,1,2,7)]
    cases += [(ticks,65535,65535,ds,dp,enable,transport) for ticks in (1,2,4,8) for ds,dp in ((1,1),(2,1),(1,2),(0,0)) for enable,transport in ((False,0),(True,1))]
    assert probe(old['mouse'],cases,M,W,S,Arm)==probe(new['mouse'],cases,M,W,S,Arm)
    wired=cost(old['mouse'],new['mouse'],M,W,S,Arm)
    assert all(s['instruction_savings_per_three']==[0,0] and s['stack_bytes_avoided_per_three']==[0,0] for s in wired['counts'].values())
    w3old=usb_lifecycle(old['mouse'],True);w3new=usb_lifecycle(new['mouse'],True);assert w3old==w3new
    # Existing R1 idle capture semantics retain exactly the original validated
    # warm path and no added resources. No new TIMER startup or AA ownership.
    r1=r1_direct(rxbase,new['receiver'],R,Arm)
    irq=full_mouse_irq(old['mouse'],new['mouse'],S,M,Arm)
    rf=rf_compare(old['receiver'],old['mouse'],new['receiver'],new['mouse'],R,S,Arm)
    loader=unittest.TestLoader()
    suite=unittest.TestSuite([loader.discover(str(ROOT),pattern='test_phase*.py'),loader.discover(str(ROOT),pattern='test_obs_e2_reader.py')])
    tests=unittest.TextTestRunner(stream=sys.stderr,verbosity=1).run(suite);assert tests.wasSuccessful() and tests.testsRun>=78
    meta=dict(changes=changes,existing_full_firmware=report['verification'],receiver_native_rate_cases=len(rr),w1_freshness_cases=len(cases),w2_hook_regression=wired,
              w3_driver_cases_each=len(w3new[0]),w3_reconnect_failure_chains_each=len(w3new[1]),w3_interleavings_each=len(w3new[2]),r1_capture=r1,
              mouse_irq=irq,rf_ordinary=rf,unit_tests=tests.testsRun,hardware_measured=False,physical_flash_tested=False)
    return builders,meta

README="""# ORCUS W4 / Crystal 8K R3 双端最小性能候选

本包仅在 W3 鼠标、R2 接收器基础上，将正常 USB HID 内部16字节本地
记录初始化由逐字节清零循环改为4个对齐的栈字写。鼠标10字节、接收器
CPURAD 11字节变化，接收器 CPUAPP 完全原厂。实际 Thumb 离线路径
每次少64条指令，8k每秒至多节省512000条相关指令/端；不是实测时间。
不改配置协议、传感器、DPI/LOD/回报率档位、原有无线LOCK、有线SOF、
按钮、滚轮、USB上报内容、RF序号、重传。低回报率接收器的原生运动ring
不变。默认实验相位配置不变，不包含M2、无新增硬件资源、没有原生
SensorLock，不能承诺绝对最低延迟或达到XBAB实测。

## 安装前（完全手动，候选未经真实刷写）
- 核对是 **ORCUS H20 8K** 37B0:0042（BL 0043）与 **Crystal 8K**
  37B0:0036（BL 0037）原厂0.0.1.9家族。其他型号禁止使用。保存现有
  设置、准备备用输入设备、稳定主板USB口，退出其他配置软件。
- 完整解压后使用 PowerShell Get-FileHash -Algorithm SHA256 对照
  SHA256SUMS.txt。无需同时更新，两端协议不变；建议一次一个端点。
- 鼠标有线直连，拔掉无关升级设备。打开
  ORCUS-H20-8K-W4-MOUSE-ONLY.exe，确认目标及 W4 字样后手动点击
  Update。PASS后核对移动、左右键、侧键、滚轮、有线/无线正常。
- 再独立更新接收器：仅插正确接收器，打开
  CRYSTAL-8K-R3-RECEIVER-ONLY.exe，确认目标和 R3 后手动点击
  Update。按升级器提示重插、确认配对、移动和按键滚轮、各回报率。
- 升级中不要断电；识别不符或错误立即停止，不反复刷。

## 回退
recovery-w3 和 recovery-r2 各为上一个已交付、哈希固定的对应端点
手动升级器。另含 recovery-beta10、recovery-beta7 的两个目标原版本，
以及 recovery-stock 的两份完全未修改的原厂归档（原厂升级器的界面和
自动操作方式以原厂说明为准，只在需要恢复且确认正确目标时使用）。
其他历史W2/M1/W1/E1/E2保留在原release目录。恢复路径与归档内容已
离线校验，但未实际降级；不升级bootloader，不更改原厂升级器检查。

完整测试和图像哈希见 W4-R3-manifest.json。驱动仍使用现有相同的
ORCUS协议和功能，未新增虚假的SensorLock开关。优先8k的已支持设置，
相位实验继续由用户决定，勿盲设最小提前量。真实曝帧标记和执行器、
跨域无线相位闭环尚未得到证实。
"""

def package(builders,validation):
    # The existing project packaging entry point preserves exact registered
    # original updater binary and target config checks; never run it.
    from ORCUS import package as P
    release=(ROOT/'release').resolve();binroot=(ROOT/'bin').resolve();assert release.parent==binroot.parent==ROOT
    out=release/DIR;bundle=release/(DIR+'.zip');checksum=release/(bundle.name+'.sha256')
    assert not any(p.exists() for p in (out,bundle,checksum))
    seven=Path(r'C:\Program Files\7-Zip\7z.exe');assert seven.is_file()
    protected={}
    olddirs=(release/'LOW-LATENCY-W1-M1-W2-W3',release/'USB-QUEUE-GUARD-R2',release/'LOW-LATENCY-W1-M1-W2',
        release/'LOW-LATENCY-W1-M1-R1',release/'WIRED-SOF-GUARD-W1',release/'MOTION-OBS-E1',release/'RESOURCE-AUDIT-E2')
    for folder in olddirs:
        for line in (folder/'SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
            digest,rel=line.split('  ',1);f=(folder/rel).resolve();assert f.is_relative_to(folder.resolve());protected[f]=digest
        protected[folder/'SHA256SUMS.txt']=sha(folder/'SHA256SUMS.txt')
    stock={}
    for role,spec in P.PACKAGES.items():
        matches=[p for p in (binroot/'stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
        assert len(matches)==1;stock[role]=matches[0];protected[matches[0]]=spec['stock_sha256']
    for fact in T.IMAGES.values():protected[fact.path]=fact.sha256
    prior={}
    for role,folder,manifest_file in (('mouse',olddirs[0],'W3-manifest.json'),('receiver',olddirs[1],'R2-manifest.json')):
        d=json.loads((folder/manifest_file).read_text(encoding='utf8'));item=d['installer'];f=folder/item['file']
        assert sha(f)==LAST_SHA[role] and item['sha256']==LAST_SHA[role]
        prior[role]=dict(file=f,hashes={k:v['sha256'] for k,v in d['firmware'].items()})
        protected[f]=LAST_SHA[role]
    versions={}
    for version in ('beta7','beta10'):
        d=json.loads((release/version/'installers.json').read_text(encoding='utf8'));versions[version]=d
        for item in d['installers'].values():protected[release/version/item['file']]=item['sha256']
        if version=='beta10':
            for role,item in d['firmware'].items():protected[build.OUTPUT/build.FILENAMES[role]]=item['sha256']
    def check():
        for p,h in protected.items():assert sha(p)==h,('protected file changed',str(p))
    check()
    with tempfile.TemporaryDirectory(dir=binroot,prefix='w4r3-hid-lab-') as path:
        tmp=Path(path).resolve();assert tmp.parent==binroot
        stage=tmp/DIR;preview=tmp/'preview';stage.mkdir();preview.mkdir()
        specs={role:dict(spec,name=EXES[role],title=TITLES[role]) for role,spec in P.PACKAGES.items()}
        artifacts={}
        for role,b in builders.items():
            f=preview/(role+'.hex');b.write(f);im=Image(f);assert sha(f)==HEX[role] and im.mem==patched_image(b).mem and im.entry==b.image.entry
            artifacts[role]=dict(file=f.name,sha256=sha(f),stock_sha256=T.IMAGES[role].sha256,changed_bytes=len(b.changes))
        def verify_installer(f,role,hashes,title=None):
            spec=specs[role]
            required={*P.SUPPORT_FILES,*(T.IMAGES[r].filename for r in spec['roles'])}
            data=P._payload(P._run(seven,'x','-so',str(f),P.PAYLOAD,cwd=tmp),required)
            assert all(P._sha256(data[T.IMAGES[r].filename])==h for r,h in hashes.items())
            if title is not None:P._config(data[P.CONFIG],dict(spec,title=title),manual=True)
            assert P._sha256(P._run(seven,'x','-so',str(f),P.UPDATER,cwd=tmp))==P.UPDATER_HASH
            P._run(seven,'t',str(f),cwd=tmp)
            assert P._sfx_prefix(f.read_bytes())==P._sfx_prefix(stock[role].read_bytes())
        installers={}
        for role,spec in specs.items():
            item=P._package(stock[role],P._sfx_prefix(stock[role].read_bytes()),spec,preview,dict(artifacts=artifacts),seven,tmp)
            f=tmp/item['file'];assert sha(f)==item['sha256']
            verify_installer(f,role,{r:HEX[r] for r in spec['roles']},TITLES[role])
            dest=stage/f.name;shutil.copyfile(f,dest);assert sha(dest)==item['sha256'];installers[role]=item
        recoveries={}
        def copy_recovery(folder,role,source,hashes,title):
            verify_installer(source,role,hashes,title)
            dest=(stage/folder);dest.mkdir(exist_ok=True);dest=dest/source.name;assert not dest.exists()
            shutil.copyfile(source,dest);assert sha(dest)==sha(source)
            recoveries[folder+'-'+role]=dict(file=dest.relative_to(stage).as_posix(),sha256=sha(dest),embedded_hex_sha256=hashes,actual_downgrade_tested=False)
        for role,d in prior.items():
            label='w3' if role=='mouse' else 'r2'
            copy_recovery('recovery-'+label,role,d['file'],d['hashes'],
                'ORCUS H20 8K W1 M1 W2 W3 - MOUSE ONLY LAB' if role=='mouse' else 'CRYSTAL 8K R2 USB QUEUE GUARD - RECEIVER ONLY LAB')
        for version,d in versions.items():
            for role,spec in specs.items():
                item=d['installers'][role];f=release/version/item['file']
                title=('SuperLamzu ORCUS H20 8K Mouse ZERO '+version) if role=='mouse' else 'SuperLamzu Crystal 8K Receiver SUPER RC1'
                copy_recovery('recovery-'+version,role,f,{r:d['firmware'][r]['sha256'] for r in spec['roles']},title)
        for role,spec in specs.items():
            copy_recovery('recovery-stock',role,stock[role],{r:T.IMAGES[r].sha256 for r in spec['roles']},None)
        for name in ('LICENSE','NOTICE.md'):
            f=Path('D:/SuperLamzu')/name
            if f.is_file():shutil.copyfile(f,stage/('SuperLamzu-'+name))
        (stage/'README-READ-FIRST.md').write_text(README,encoding='utf8')
        meta=dict(release=DIR,experimental=True,manual_only=True,hardware_flash_tested=False,physical_latency_measured=False,
            native_sensorlock=False,protocol_changed=False,new_hardware_resources=False,m2_included=False,receiver_cpuapp_stock=True,
            firmware=artifacts,installers=installers,recoveries=recoveries,validation=validation,
            protected_files=len(protected),source={f:sha(ROOT/f) for f in ('phase_hid_record_init_candidate.py',Path(__file__).name)})
        (stage/'W4-R3-manifest.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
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
    return dict(directory=str(out),bundle=str(bundle),bundle_sha256=sha(bundle),bundle_size=bundle.stat().st_size,**meta)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--package',action='store_true');args=parser.parse_args()
    builders,results=verify()
    print(json.dumps(package(builders,results) if args.package else results,indent=2,ensure_ascii=False))
