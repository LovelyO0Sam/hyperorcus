"""Package W200 mouse-only feed firmware (TIMER130 paused) into release/W200-R38-EXPERIMENTAL."""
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
    hexp=LAB/'W200.hex'
    assert Image(hexp).mem==im.mem
    assert json.loads((LAB/'test200.json').read_text())['sha256']==hashlib.sha256(b.output_image()).hexdigest()
    dst=ROOT/'release/W200-R38-EXPERIMENTAL'
    files={}
    files['Mouse/W200-CPURAD.hex']=hexp.read_bytes()
    files['Tools/w167_diag.py']=(LAB/'w167_diag.py').read_bytes()
    files['Evidence/test200.json']=(LAB/'test200.json').read_bytes()
    files['Tools/repeat200.py']=(LAB/'repeat200.py').read_bytes()
    measured=json.loads((LAB/'hardware200-summary.json').read_bytes())['hex_sha256']==sha(hexp)
    if measured:
        for log in ('hardware200-retest.jsonl','hardware200-summary.json'):
            files['Evidence/'+log]=(LAB/log).read_bytes()
    reports={'artifacts':{},'automatic_flash':False,'hardware_tested':measured}
    with tempfile.TemporaryDirectory(dir=LAB) as td:
        tmp=Path(td);fact=T.IMAGES['mouse']
        (tmp/fact.filename).write_bytes(hexp.read_bytes())
        reports['artifacts']['mouse']=dict(file=fact.filename,sha256=sha(hexp))
        spec=dict(PACKAGES['mouse'],name='ORCUS-H20-W200-MOUSE-ONLY.exe',title='ORCUS-H20-W200 DMA 7B')
        src,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
        reports['mouse']=P._package(src,P._sfx_prefix(src.read_bytes()),spec,tmp,reports,SEVEN,tmp)
        files['Mouse/ORCUS-H20-W200-MOUSE-ONLY.exe']=(tmp/'ORCUS-H20-W200-MOUSE-ONLY.exe').read_bytes()
        assert hashlib.sha256(files['Mouse/ORCUS-H20-W200-MOUSE-ONLY.exe']).hexdigest()==reports['mouse']['sha256']
    exe_sha=hashlib.sha256(files['Mouse/ORCUS-H20-W200-MOUSE-ONLY.exe']).hexdigest()
    readme=(LAB/'W200-README.md').read_text(encoding='utf-8').replace('__EXE_SHA__',exe_sha).replace('__HEX_SHA__',sha(hexp))
    files['README.md']=readme.encode('utf-8')
    files['Evidence/updaters.json']=json.dumps(reports,indent=2).encode()
    w180=ROOT/'release/W180-R38-EXPERIMENTAL'
    for rel in ['Recovery/ORCUS-H20-W134-FIFO-MOUSE.exe','Recovery/W134-RELEASE.hex','Recovery/ORCUS-H20-W165-MOUSE-ONLY.exe','Recovery/W165-CPURAD.hex','Recovery/STOCK-mouse.exe','Recovery/STOCK-receiver.exe']:
        src=w180/rel;assert src.exists();files[rel]=src.read_bytes()
    for rel in ['Panel/OrcusFactory166.exe','Panel/OrcusFactory166.exe.config','Panel/ReadOnly.exe']:
        src=w180/rel;assert src.exists();files[rel]=src.read_bytes()
    files['Recovery/README.md']=(LAB/'W200-Recovery.md').read_bytes()
    manifest=dict(mouse='W200',based_on='W199',receiver='R38 unchanged/optional',hardware_frame_enabled=True,
                  hardware_frame_requires_3_dppic133_channels=True,hardware_tested=measured,exposure_lock=False,
                  dppic133_granted=True,timer131_granted=True,feed_tx_dummy='0x00',
                  feed_read_bytes=7,feed_amount_check='0x0707',phase_lengths=[2,2,2,7,2],timer131_cc=[32,352,2000,992,672,1536],cs_delay_loops=32,realign_bank07=True,active_publishers_per_phase=[0,1,4,3,5],feed_decode_data_gate=True,
                  feed_control_writes='C0_41_then_C0_40',feed_bank_switch='FF00_read_FF07',sync_config='written_bank07',
                  sync_restore='stock_replay_0xE07F311',per_frame_sync_pulse=True,
                  cs_mode='gpio_software',tx_pointers_word_aligned=True,stock_timer130_paused_during_feed=True,
                  stop_timer130_restart_after_replay=True,stock_poll_suppressed=True,poll_gate_before_sync=True,partial_sync_rollback=True,
                  usb_tail_once_per_frame=True,debug_page=True, dma_buffers="stock",
                  sha256={k:hashlib.sha256(v).hexdigest() for k,v in files.items()})
    files['manifest.json']=json.dumps(manifest,indent=2).encode()
    files['SHA256SUMS.txt']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n' for k,v in sorted(files.items())).encode()
    for f,data in files.items():
        p=dst/f;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    assert all(sha(dst/f)==hashlib.sha256(v).hexdigest() for f,v in files.items())
    print('PASS',dst,len(files))
if __name__=='__main__':main()
