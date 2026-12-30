"""W119 host-only folder release; no device access, no firmware."""
from pathlib import Path
import hashlib,json
LAB=Path(__file__).resolve().parent
ROOT=LAB.parent.parent
def digest(b):return hashlib.sha256(b).hexdigest()
def sums(d):return ''.join(digest(v)+'  '+k+'\n'for k,v in sorted(d.items())).encode()
def main():
 dest=ROOT/'release'/'W119-READONLY-MONITOR'
 assert not dest.exists()
 names=['OrcusMonitor119.exe','Protocol.cs','WiredGetTransport.cs','FunctionalCheck.cs','MonitorForm.cs','SelfTests.cs','build.ps1','README.md','selftest.log','fixture-preview.png','functional-preview.png']
 for v in ('112','118'):
  for f in ('mock.bin','detail.bin','samples.bin'):
   n=f'W{v}-{f}';names.append(n)
   assert (LAB/n).read_bytes()==(LAB.parent/f'W{v}-LAB'/f).read_bytes() and (LAB/n).stat().st_size==64
 items={n:(LAB/n).read_bytes()for n in names}
 assert items['selftest.log'].decode('utf-8-sig').startswith('PASS 1149 assertions')
 assert len(items['fixture-preview.png'])>30000 and len(items['functional-preview.png'])>15000
 assert len([n for n in items if n.endswith('.exe')])==1
 meta=dict(title='ORCUS Monitor 119, read-only host application only',hardware_firmware_generated=False,physical_device_tested=False,HID_startup_access=False,device_configuration_writes=False,update_or_receiver_actions=False,compatible_schema=['0x0112','0x0118'],wired_usb_application='37B0:0042/MI_02',max_windows=8,max_slots=96,max_polls_per_GET=8,functional_local_test_seconds=15,sensorlock_claim=False,offline_assertions=1149,executable='OrcusMonitor119.exe',files={n:digest(x)for n,x in items.items()})
 items['manifest.json']=json.dumps(meta,indent=2,sort_keys=True).encode()
 dest.mkdir()
 for n,v in dict(items,**{'SHA256SUMS.txt':sums(items)}).items():
  assert Path(n).name==n
  with (dest/n).open('xb')as f:f.write(v)
  assert (dest/n).read_bytes()==v
 actual={p.name:p.read_bytes()for p in dest.iterdir()if p.is_file()}
 assert actual.pop('SHA256SUMS.txt')==sums(items)and actual==items
 print(json.dumps(dict(folder=str(dest),exe_SHA256=digest(items['OrcusMonitor119.exe']),manifest_SHA256=digest(items['manifest.json']),validated=len(items),firmware=False,flash=False),indent=2))
if __name__=='__main__':main()
