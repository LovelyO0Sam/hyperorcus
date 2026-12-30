"""Package W192 mouse-only feed firmware (TIMER130 paused) into release/W192-R38-EXPERIMENTAL."""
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
    hexp=LAB/'W192.hex'
    assert Image(hexp).mem==im.mem
    dst=ROOT/'release/W192-R38-EXPERIMENTAL'
    files={}
    files['Mouse/W192-CPURAD.hex']=hexp.read_bytes()
    files['Tools/w167_diag.py']=(LAB/'w167_diag.py').read_bytes()
    files['Tools/W167Panel.cs']=(LAB/'W167Panel.cs').read_bytes()
    files['Tools/W167-windows-forms-README.md']=(LAB/'W167-windows-forms-README.md').read_bytes()
    files['Evidence/test192.json']=(LAB/'test192.json').read_bytes()
    files['RECEIVER-HW-SENSORLOCK.md']=(LAB/'RECEIVER-HW-SENSORLOCK.md').read_bytes()
    files['BUGFIX-W168.md']=(LAB/'BUGFIX-W168.md').read_bytes()
    reports={'artifacts':{},'automatic_flash':False,'hardware_tested':False}
    with tempfile.TemporaryDirectory(dir=LAB) as td:
        tmp=Path(td);fact=T.IMAGES['mouse']
        (tmp/fact.filename).write_bytes(hexp.read_bytes())
        reports['artifacts']['mouse']=dict(file=fact.filename,sha256=sha(hexp))
        spec=dict(PACKAGES['mouse'],name='ORCUS-H20-W192-MOUSE-ONLY.exe',title='ORCUS-H20-W192 FEED 9B FIX')
        src,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
        reports['mouse']=P._package(src,P._sfx_prefix(src.read_bytes()),spec,tmp,reports,SEVEN,tmp)
        files['Mouse/ORCUS-H20-W192-MOUSE-ONLY.exe']=(tmp/'ORCUS-H20-W192-MOUSE-ONLY.exe').read_bytes()
        assert hashlib.sha256(files['Mouse/ORCUS-H20-W192-MOUSE-ONLY.exe']).hexdigest()==reports['mouse']['sha256']
    exe_sha=hashlib.sha256(files['Mouse/ORCUS-H20-W192-MOUSE-ONLY.exe']).hexdigest()
    readme=(LAB/'W192-README.md').read_text(encoding='utf-8').replace('__EXE_SHA__',exe_sha)
    files['README.md']=readme.encode('utf-8')
    files['Evidence/updaters.json']=json.dumps(reports,indent=2).encode()
    w180=ROOT/'release/W180-R38-EXPERIMENTAL'
    for rel in ['Recovery/ORCUS-H20-W134-FIFO-MOUSE.exe','Recovery/W134-RELEASE.hex','Recovery/ORCUS-H20-W165-MOUSE-ONLY.exe','Recovery/W165-CPURAD.hex','Recovery/STOCK-mouse.exe','Recovery/STOCK-receiver.exe']:
        src=w180/rel;assert src.exists();files[rel]=src.read_bytes()
    for rel in ['Panel/OrcusFactory166.exe','Panel/OrcusFactory166.exe.config','Panel/ReadOnly.exe']:
        src=w180/rel;assert src.exists();files[rel]=src.read_bytes()
    files['Recovery/README.md']=(LAB/'W192-Recovery.md').read_bytes()
    manifest=dict(mouse='W192',based_on='W191',receiver='R38 unchanged/optional',hardware_frame_enabled=True,
                  hardware_frame_requires_3_dppic133_channels=True,hardware_tested=False,exposure_lock=False,
                  dppic133_granted=True,timer131_granted=True,feed_tx_dummy='0x00',
                  feed_read_bytes=7,feed_amount_check='0x0707',feed_decode_data_gate=True,
                  feed_control_writes='none',feed_bank_switch='none',sync_config='disabled_for_isolation',
                  cs_mode='gpio_software',tx_pointers_word_aligned=True,stock_timer130_paused_during_feed=True,
                  stop_timer130_restart_after_replay=True,stock_poll_suppressed=True,
                  usb_tail_once_per_frame=True,debug_page=False,
                  sha256={k:hashlib.sha256(v).hexdigest() for k,v in files.items()})
    files['manifest.json']=json.dumps(manifest,indent=2).encode()
    files['SHA256SUMS.txt']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n' for k,v in sorted(files.items())).encode()
    for f,data in files.items():
        p=dst/f;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    assert all(sha(dst/f)==hashlib.sha256(v).hexdigest() for f,v in files.items())
    print('PASS',dst,len(files))
if __name__=='__main__':main()
