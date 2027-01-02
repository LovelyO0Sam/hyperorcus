"""Index verification for EXISTING ORCUS firmware/recovery files, offline.
No updater execute/extraction, HID, device discovery, firmware modification,
build, or network. Reuses the previously pinned W141 strict file verifier.
"""
from pathlib import Path
import argparse, csv, hashlib, io, json, stat, sys, types
HERE=Path(__file__).absolute().parent
ROOT=HERE.parent
PROJECT=ROOT.parent
W141_SHA='e0821cb2224e5ab119dad93f1995f7978faebca21bed714381f1bbf26e752c2b'
R30_SHA='96235dd2ea65ccbcbc5a6e7e840b44e67c0e2809b2b91e9bc2a03f67636099d4'
R31_SHA='5abde64a6af6bd92716e4c372974ed29f858d2e4ad10ab5c8c141f0fd0c8cf21'
R38_SHA='a8d59e2754f4683492038bd2ac345ab80227dcd8521f3629e890074126940e15'
STOCK_R_SHA='7df3f49778a5bc0a0290b6686222636931570a3a5c85e0bfd246d40ff10f8a93'
EVIDENCE={
 'W134-LAB/HARDWARE-RESULT.md':'9e8c018f001527135dac1fc3f7bcac40c61b362072735c7d06cc9a5f2df07e9c',
 'W134-LAB/installed.log':'8b9686419daff64ccfb1b957abdfbc20d76dc3b6ea1ca5841553834ff72ff5a7',
 'W131-LAB/HARDWARE-RESULT.md':'b5b21dcb1f670c5259fe1a17b998c4f74f722817119036cd7f8e81e17bf335ba',
 'W131-LAB/installed.log':'8a04aa7a76417cf1f0b1add135d8fb1b914cd6a5f65faa5ebf168ece33727212',
 'W81-R31-FAST-DIAG-LAB/postflash-receiver.csv':'78fdbd56f6bfdaf8f4dab7feb4d29d068a736132f754316f341001969081ddca',
 'W81-R31-FAST-DIAG-LAB/postflash-mouse-final.csv':'ea44b99cbbe05c5cc719ec126169ad1e59c8bb90a107583030bd6bf664f943fd',
 'W81-R31-FAST-DIAG-LAB/wireless-batch.csv':'a9023335a8b43fd506ca26996d9044a805f38b6a82295b64d9b40d086463d86b',
 'W81-R31-FAST-DIAG-LAB/wireless-postflight.csv':'db031e7c9e1d3fc29d18fd130c1885c1dcaec38c8a0018f27e5f2cf889d84015',
 'W134-LAB/motion.json':'fa754ca24945b5f5ba6e854b18a993a5a48824eccb063b60c734c8d28ed5b2a0',
 'W134-LAB/usb.json':'0f5cddfbc67de43e663d9c8c6267cc8375587abdf87cef69e819462d8234cc60',
 'W158-LAB/REPORT.md':'16b2e7906d2899bb08d78d060312444a7bf3354c48df2afc7d335de9c88fa517',
}
def load_verified_file_verifier():
    p=ROOT/'W141-RELEASE-CHECK/verify_release_files.py'
    def ordinary(s):return not stat.S_ISLNK(s.st_mode) and not (getattr(s,'st_file_attributes',0)&0x400) and not getattr(s,'st_reparse_tag',0)
    for parent in p.parents:
        s=parent.lstat()
        if not ordinary(s) or not stat.S_ISDIR(s.st_mode):raise RuntimeError('verifier parent is not ordinary directory')
    s=p.lstat()
    if not ordinary(s) or not stat.S_ISREG(s.st_mode) or s.st_nlink!=1 or not 0<s.st_size<=65536:raise RuntimeError('verifier is not expected ordinary file')
    content=p.read_bytes()
    if hashlib.sha256(content).hexdigest()!=W141_SHA:
        raise RuntimeError('W141 verifier differs from reviewed pinned file; no code executed')
    # Execute only exactly the already-reviewed read-only verifier bytes.
    # Avoid importing arbitrary project modules or executing changed files.
    m=types.ModuleType('pinned_w141');m.__file__=str(p);sys.modules[m.__name__]=m
    exec(compile(content,str(p),'exec'),m.__dict__)
    return m
def verify():
    v=load_verified_file_verifier()
    v.root_check(ROOT)
    messages=[]
    count=v.verify_all(ROOT,emit=messages.append)
    extra_specs=(
      v.FolderSpec('W81-R31-DIAGNOSTIC',15,'b86d66c49e99b29c64b8d256cde213fb93cae62f10501bb418d74cdb28077e4f'),
      v.FolderSpec('W81-R31-RECOVERY',5,'73fba5a2284ea72ad6984c04c9b25603f8f9ee17a94e19ecc1cdda77acf500fb'),
      v.FolderSpec('W80-R30-DIAGNOSTIC',11,'dd9e7ed8cdd8a22366fc5af341191255681972708256a1ec3947cbadc28c9a65'),
      v.FolderSpec('W88-R38-DIAGNOSTIC',24,'c083483e2728f5ab10378630f69c98d5889d243c4400b44f8aacb587aaac9b4f'))
    verified={}
    for s in extra_specs:
        verified[s.name]=v.verify_folder(ROOT,s)
        messages.append(f'FILES MATCH: {s.name} ({s.count} files + pinned SHA256SUMS.txt)')
    def receiver(folder,exe,sha,model_only=False):
        data=folder.metadata
        v.require(data is not None,'missing receiver release metadata')
        m=json.loads(data.decode('utf-8-sig'),object_pairs_hook=v.unique_pairs)
        r=m['receiver']
        v.require(r.get('file')==exe and r.get('sha256')==sha and folder.hashes.get(exe)==sha,'wrong receiver updater')
        v.require(r.get('app_usb_id')=='37B0:0036' and r.get('bootloader_usb_id')=='37B0:0037','wrong receiver role')
        v.require(r.get('images_in_order')==['receiver_cpuapp','receiver_cpurad'],'wrong receiver component inventory')
        v.require(r.get('original_sha256')==STOCK_R_SHA,'wrong stock receiver reference')
        v.require(m.get('hardware_tested')is False and m.get('automatic_flash')is False,'original release snapshot changed')
        if model_only:v.require(m.get('model_only')is True,'experimental receiver must remain labeled model-only')
    r31=verified['W81-R31-DIAGNOSTIC'];r30=verified['W80-R30-DIAGNOSTIC']
    rollback=verified['W81-R31-RECOVERY'];r38=verified['W88-R38-DIAGNOSTIC']
    receiver(r31,'CRYSTAL-8K-R31-RECEIVER-ONLY.exe',R31_SHA)
    receiver(r30,'CRYSTAL-8K-R30-RECEIVER-ONLY.exe',R30_SHA)
    receiver(r38,'CRYSTAL-8K-R38-RECEIVER-ONLY.exe',R38_SHA,True)
    v.require(rollback.hashes.get('CRYSTAL-8K-R30-RECEIVER-ONLY.exe')==r30.hashes.get('CRYSTAL-8K-R30-RECEIVER-ONLY.exe')==R30_SHA,
              'historical receiver rollback differs')
    v.require(rollback.hashes.get('STOCK-receiver.exe')==STOCK_R_SHA,'stock receiver fallback differs')
    v.require(rollback.hashes.get('STOCK-mouse.exe')==v.FACTORY_SHA,'mouse fallback reference differs')
    v.root_check(ROOT)
    for s in extra_specs:
        v.require(v.inventory(ROOT/s.name)==verified[s.name].directory_inventory,'release folder changed during checks')
    # Verify historical records by exact hashes, only capture fields needed.
    # Do not print installed.log contents or device serial/instance identifiers.
    research=PROJECT/'research';v.root_check(research)
    selected={}
    for name,expected in EVIDENCE.items():
        path=research/name;v.root_check(path.parent)
        st=path.lstat();got,data=v.read_file(path,v.fingerprint(st),limit=128*1024,capture=name in (
          'W134-LAB/installed.log','W81-R31-FAST-DIAG-LAB/wireless-batch.csv','W134-LAB/motion.json'))
        v.require(got==expected,'historical evidence differs: '+name)
        if data is not None:selected[name]=data
    status=selected['W134-LAB/installed.log'].decode('utf-8-sig')
    v.require('0x0134 map OK' in status and 'rate 8000' in status,'missing W134 recorded installed readback')
    batch=list(csv.DictReader(io.StringIO(selected['W81-R31-FAST-DIAG-LAB/wireless-batch.csv'].decode('utf-8-sig'))))
    v.require(len(batch)==18 and all(x['samples']=='63' and x['auto_stopped']=='true'for x in batch),
              'historical R31 lab trial record changed')
    motion=json.loads(selected['W134-LAB/motion.json'].decode('utf-8-sig'))
    v.require(motion.get('offline')is True and (motion['ordinary'],motion['wake'],motion['late'],len(motion['nested']))==(576,64,192,6),
              'W134 previous offline ordinary tests differ')
    messages.append('MATCH: historical W134 installation readback (0x0134, 8000 Hz), W131 rollback evidence, old W81/R31 lab logs; no current device query.')
    total=count+sum(x.count for x in extra_specs)
    messages.append(f'PASS FILE SET: {total} packaged files + 9 pinned checksum manifests; 11 historical evidence file hashes.')
    messages.append('No file changed or updater executed. R31 is historical only; R38 is excluded experimental. No present receiver version, platform signature, wireless combination, hardware latency or brick-safety certification.')
    return dict(messages=messages,file_count=total,checksum_manifests=9,historical_evidence_hashes=EVIDENCE,
       mouse=dict(file='W134-FIFO-WIRED/'+v.W134_EXE,sha256=v.W134_SHA,app_id='37B0:0042',
           hardware_record='2026-12-28 09:18 UTC+8 installed/readback 0x0134, 8000 Hz',
           prior_offline_ordinary={'input':576,'wake':64,'late':192,'nested':6}),
       mouse_recovery=dict(file='W134-RECOVERY/'+v.W131_EXE,sha256=v.W131_SHA,stock='W134-RECOVERY/STOCK-mouse.exe',stock_sha256=v.FACTORY_SHA),
       receiver_historical=dict(file='W81-R31-DIAGNOSTIC/CRYSTAL-8K-R31-RECEIVER-ONLY.exe',sha256=R31_SHA,
          app_id='37B0:0036',bootloader_id='37B0:0037',current_installed_version='unknown',
          historical_W81_R31_trial_groups=18,hardware_combination_W134_R31='not established'),
       receiver_recovery=dict(file='W81-R31-RECOVERY/CRYSTAL-8K-R30-RECEIVER-ONLY.exe',sha256=R30_SHA,
          stock='W81-R31-RECOVERY/STOCK-receiver.exe',stock_sha256=STOCK_R_SHA),
       excluded=dict(file='W88-R38-DIAGNOSTIC/CRYSTAL-8K-R38-RECEIVER-ONLY.exe',sha256=R38_SHA,reason='model_only; original manifest hardware_tested=false; not recommended as verified receiver'),
       current_device_access=False,updater_executed=False,firmware_generated=False,package_is_existing_file_index=True)
def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--json',action='store_true');args=parser.parse_args()
    try:d=verify()
    except Exception as e:
        print('FAIL / do not treat as verified existing files: '+str(e),file=sys.stderr)
        return 1
    print(json.dumps(d,indent=2,sort_keys=True)if args.json else '\n'.join(d['messages']))
    return 0
if __name__=='__main__':raise SystemExit(main())

