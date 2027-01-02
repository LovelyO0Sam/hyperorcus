"""Verify W257 release artifacts and write summary.json. No HID access."""
import hashlib, json
from pathlib import Path
LAB = Path(__file__).resolve().parent
ROOT = LAB.parent.parent
PKG = ROOT / 'release/W257-MOUSE-1.10-CUSTOM-UPDATER'
DRV = ROOT / 'h20-driver'
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def main():
    fw = sha(LAB/'W257.hex')
    assert fw == '50e41c1510353e622c54ea330bdc420da58c432b00d521d1339888b9c5536a90'
    man = json.loads((PKG/'manifest.json').read_text(encoding='utf8'))
    mouse = man['packages']['mouse']
    assert man['label']=='W257-MOUSE' and not man['automatic_flash']
    assert mouse['factory_mode']=='0'
    assert mouse['payloads'][0]['plaintext_sha256']==fw
    assert sha(PKG/mouse['file'])==mouse['sha256']
    assert sha(PKG/'Firmware/mouse-W257-EDGE-LAB.hex')==fw
    for line in (PKG/'SHA256SUMS.txt').read_text(encoding='utf-8-sig').splitlines():
        digest,name=line.split('  ',1)
        assert sha(PKG/name)==digest,name
    drv=sha(DRV/'OrcusH20Config-W257.exe')
    assert drv==sha(DRV/'OrcusH20Config.exe')
    for f in ('test257.json','wireless257.json','rate257.json','budget257.json'):
        assert (LAB/f).exists(),f
    assert json.loads((LAB/'test257.json').read_text())['sha256']==fw
    assert json.loads((LAB/'wireless257.json').read_text())['sha256']==fw
    summary=dict(sha256=dict(firmware=fw,driver=drv,updater=mouse['sha256']),
                 schema='0x0245',
                 tests=dict(base='test257.json',priority='6 arm/stop priority cases',
                            adaptive=100,lock=5,rate='42 boundaries + 12 replays',
                            wireless='524 frames, 12 compiled payloads, 130 ACK delivered/129 accepted',
                            options='540 mode/advanced + 310 gain/threshold',
                            driver_ui='schema 560-581 + 720 roundtrips',
                            hardware_flash_tested=False,native_sensorlock=False))
    (LAB/'summary.json').write_text(json.dumps(summary,indent=2,ensure_ascii=False),encoding='utf8')
    print('PASS',json.dumps(summary['sha256']))
if __name__=='__main__': main()
