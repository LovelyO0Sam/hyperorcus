"""Package W206 mouse-only feed firmware (deferred IRQ418) into release/W206-R38-EXPERIMENTAL."""
import sys,json,hashlib,tempfile
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB))
from firmware import *
from ORCUS import package as P
import pair
ROOT=pair.ROOT; T=pair.T; PACKAGES=P.PACKAGES; SEVEN=pair.SEVEN
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    assert __debug__
    b,im=build()
    hexp=LAB/'W206.hex'
    assert Image(hexp).mem==im.mem
    assert json.loads((LAB/'test206.json').read_text())['sha256']==hashlib.sha256(b.output_image()).hexdigest()
    dst=ROOT/'release/W206-R38-EXPERIMENTAL'
    files={}
    files['Mouse/W206-CPURAD.hex']=hexp.read_bytes()
    files['Tools/w167_diag.py']=(LAB/'w167_diag.py').read_bytes()
    files['Evidence/test206.json']=(LAB/'test206.json').read_bytes()
    prev=ROOT/'release/W204-R38-EXPERIMENTAL/Mouse'
    assert sha(prev/'W204-CPURAD.hex')=='03edcd25a99049ac61510f4616bd2a188cd4904c77efbfb680a4b4ab858dd5cc'
    for name in ['ORCUS-H20-W204-MOUSE-ONLY.exe','W204-CPURAD.hex']:
        files['Recovery/'+name]=(prev/name).read_bytes()
    evidence=LAB/'hardware202.json'
    measured=evidence.exists() and json.loads(evidence.read_text())['hex_sha256']==sha(hexp)
    if measured:
        files['Evidence/hardware202.json']=evidence.read_bytes()
        reports=json.loads((dst/'Evidence/updaters.json').read_text())
        assert reports['artifacts']['mouse']['sha256']==sha(hexp)
        exe=reports['mouse']['file']
        assert sha(dst/'Mouse'/exe)==reports['mouse']['sha256']==json.loads(evidence.read_text())['exe_sha256']
        files['Mouse/'+exe]=(dst/'Mouse'/exe).read_bytes()
        reports['hardware_tested']=True
    else:
        reports={'artifacts':{},'automatic_flash':False,'hardware_tested':measured}
        with tempfile.TemporaryDirectory(dir=LAB) as td:
            tmp=Path(td);fact=T.IMAGES['mouse']
            (tmp/fact.filename).write_bytes(hexp.read_bytes())
            reports['artifacts']['mouse']=dict(file=fact.filename,sha256=sha(hexp))
            spec=dict(PACKAGES['mouse'],name='ORCUS-H20-W206-MOUSE-ONLY.exe',title='ORCUS-H20-W206 AUTO 7B')
            src,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
            reports['mouse']=P._package(src,P._sfx_prefix(src.read_bytes()),spec,tmp,reports,SEVEN,tmp)
            files['Mouse/ORCUS-H20-W206-MOUSE-ONLY.exe']=(tmp/'ORCUS-H20-W206-MOUSE-ONLY.exe').read_bytes()
            assert hashlib.sha256(files['Mouse/ORCUS-H20-W206-MOUSE-ONLY.exe']).hexdigest()==reports['mouse']['sha256']
    exe_sha=hashlib.sha256(files['Mouse/ORCUS-H20-W206-MOUSE-ONLY.exe']).hexdigest()
    readme=(LAB/'W206-README.md').read_text(encoding='utf-8').replace('__EXE_SHA__',exe_sha).replace('__HEX_SHA__',sha(hexp))
    files['README.md']=readme.encode('utf-8')
    files['Evidence/updaters.json']=json.dumps(reports,indent=2).encode()
    w180=ROOT/'release/W180-R38-EXPERIMENTAL'
    for rel in ['Recovery/ORCUS-H20-W134-FIFO-MOUSE.exe','Recovery/W134-RELEASE.hex','Recovery/ORCUS-H20-W165-MOUSE-ONLY.exe','Recovery/W165-CPURAD.hex','Recovery/STOCK-mouse.exe','Recovery/STOCK-receiver.exe']:
        src=w180/rel;assert src.exists();files[rel]=src.read_bytes()
    for rel in ['Panel/OrcusFactory166.exe','Panel/OrcusFactory166.exe.config','Panel/ReadOnly.exe']:
        src=w180/rel;assert src.exists();files[rel]=src.read_bytes()
    files['Recovery/README.md']=(LAB/'W206-Recovery.md').read_bytes()
    manifest=dict(mouse='W206',based_on='W205',sensorlock_default=True,auto_delay_us=3000000,auto_after_callbacks=1,auto_busy_retries=255,auto_retry_callbacks=250,auto_boot_timestamp=False,auto_retry_statuses='0x10,0x12,0x13,0x17',mode2_interrupt_guard=True,wireless_hardware_sensorlock=True,lift_pause=True,receiver='R38 unchanged/optional',hardware_frame_enabled=True,
                  hardware_frame_requires_3_dppic133_channels=True,hardware_tested=measured,exposure_lock=False,
                  dppic133_granted=True,timer131_granted=True,feed_tx_dummy='0x00',
                  feed_read_bytes=7,feed_amount_check='0x0707',phase_lengths=[2,2,2,7,2],timer131_cc=[32,352,2000,992,672,1536],cs_delay_loops=32,realign_bank07=True,active_publishers_per_phase=[0,1,4,3,5],feed_decode_data_gate=True,
                  feed_control_writes='C0_41_then_C0_40',feed_bank_switch='FF00_read_FF07',sync_config='written_bank07',
                  sync_restore='stock_replay_0xE07F311',per_frame_sync_pulse=True,
                  cs_mode='gpio_software',tx_pointers_word_aligned=True,stock_timer130_paused_during_feed=False,
                  stop_timer130_restart_after_replay=True,stock_poll_suppressed=True,poll_gate_before_sync=True,partial_sync_rollback=True,
                  deferred_decode_irq=418,debug_page=True, dma_buffers="stock",
                  sha256={k:hashlib.sha256(v).hexdigest() for k,v in files.items()})
    files['manifest.json']=json.dumps(manifest,indent=2).encode()
    files['SHA256SUMS.txt']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n' for k,v in sorted(files.items())).encode()
    for f,data in files.items():
        p=dst/f;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    assert all(sha(dst/f)==hashlib.sha256(v).hexdigest() for f,v in files.items())
    print('PASS',dst,len(files))
if __name__=='__main__':main()

