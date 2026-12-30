"""Package W177 mouse-only slot-158 grant writer into release/W177-R38-EXPERIMENTAL."""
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
    hexp=LAB/'W177.hex'
    assert Image(hexp).mem==im.mem
    dst=ROOT/'release/W177-R38-EXPERIMENTAL'
    assert not dst.exists()
    files={}
    files['Mouse/W177-CPURAD.hex']=hexp.read_bytes()
    files['Tools/w167_diag.py']=(LAB/'w167_diag.py').read_bytes()
    files['Tools/W167Panel.cs']=(LAB/'W167Panel.cs').read_bytes()
    files['Tools/W167-windows-forms-README.md']=(LAB/'W167-windows-forms-README.md').read_bytes()
    files['Evidence/test177.json']=(LAB/'test177.json').read_bytes()
    files['README.md']=(LAB/'W177-README.md').read_bytes()
    files['RECEIVER-HW-SENSORLOCK.md']=(LAB/'RECEIVER-HW-SENSORLOCK.md').read_bytes()
    files['BUGFIX-W168.md']=(LAB/'BUGFIX-W168.md').read_bytes()
    reports={'artifacts':{},'automatic_flash':False,'hardware_tested':False}
    with tempfile.TemporaryDirectory(dir=LAB) as td:
        tmp=Path(td);fact=T.IMAGES['mouse']
        (tmp/fact.filename).write_bytes(hexp.read_bytes())
        reports['artifacts']['mouse']=dict(file=fact.filename,sha256=sha(hexp))
        spec=dict(PACKAGES['mouse'],name='ORCUS-H20-W177-MOUSE-ONLY.exe',title='ORCUS-H20-W177 SLOT158 GRANT')
        src,=[p for p in (ROOT/'bin/stock').glob('*.exe') if sha(p)==spec['stock_sha256']]
        reports['mouse']=P._package(src,P._sfx_prefix(src.read_bytes()),spec,tmp,reports,SEVEN,tmp)
        files['Mouse/ORCUS-H20-W177-MOUSE-ONLY.exe']=(tmp/'ORCUS-H20-W177-MOUSE-ONLY.exe').read_bytes()
        assert hashlib.sha256(files['Mouse/ORCUS-H20-W177-MOUSE-ONLY.exe']).hexdigest()==reports['mouse']['sha256']
    files['Evidence/updaters.json']=json.dumps(reports,indent=2).encode()
    w176=ROOT/'release/W176-R38-EXPERIMENTAL'
    for rel in ['Recovery/ORCUS-H20-W134-FIFO-MOUSE.exe','Recovery/W134-RELEASE.hex','Recovery/ORCUS-H20-W165-MOUSE-ONLY.exe','Recovery/W165-CPURAD.hex','Recovery/STOCK-mouse.exe','Recovery/STOCK-receiver.exe']:
        src=w176/rel;assert src.exists();files[rel]=src.read_bytes()
    for rel in ['Panel/OrcusFactory166.exe','Panel/OrcusFactory166.exe.config','Panel/ReadOnly.exe']:
        src=w176/rel;assert src.exists();files[rel]=src.read_bytes()
    files['Recovery/README.md']=(LAB/'W177-Recovery.md').read_bytes()
    manifest=dict(mouse='W177',based_on='W176',receiver='R38 unchanged/optional',hardware_frame_enabled=False,
                  hardware_frame_requires_3_dppic133_channels=True,hardware_tested=False,exposure_lock=False,
                  spi_hard_recovery_threshold=64,sync_config_handshake=False,cc3_offset=None,
                  grant_only=True,periphconf_writer=True,periphconf_readback=True,grant_phases=3,
                  grant_line_bytes=16,grant_irq_masked=True,grant_table_base='0x0E1FF800',
                  grant_table_max='0x100',vendor_entries=158,grant_slot_index=158,
                  grant_slot_addr='0x0E1FFCF0',old_slot_cleanup='0x0E1FFD70..0x0E1FFD8F',
                  grant_gate_fnv='0xB6C86AD5',
                  sha256={k:hashlib.sha256(v).hexdigest() for k,v in files.items()})
    files['manifest.json']=json.dumps(manifest,indent=2).encode()
    files['SHA256SUMS.txt']=''.join(hashlib.sha256(v).hexdigest()+'  '+k+'\n' for k,v in sorted(files.items())).encode()
    for f,data in files.items():
        p=dst/f;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    assert all(sha(dst/f)==hashlib.sha256(v).hexdigest() for f,v in files.items())
    print('PASS',dst,len(files))
if __name__=='__main__':main()
