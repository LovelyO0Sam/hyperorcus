"""Read-only cross-package verification. No updater execution."""
from bundle import *
def verify():
 hashes=(release/'W63-R27-SHA256SUMS.txt').read_text().splitlines()
 assert len(hashes)==4 and len({row[66:] for row in hashes})==4
 for row in hashes:
  p=release/row[66:]
  assert sha(p.read_bytes())==row[:64]
  checked(p)
 base=release/'W62-R27-MOTION-SNAPSHOT-LAB.zip'
 assert sha(base.read_bytes())=='ae94cc70ec44b24e325b4e1d007fa7a7003b95848776c86ae2f01c662ddc354d'
 old=checked(base)
 lab=checked(release/'W63-R27-V3-DPLL-LAB.zip')
 studio=checked(release/'W63-R27-V3-DPLL-STUDIO.zip')
 panel=checked(release/'ORCUS-CTRL-STUDIO-W63-V4.40.zip')
 back=checked(release/'W63-R27-RECOVERY.zip')
 assert all(studio[k]==v for k,v in panel.items())
 assert all(studio[k]==v for k,v in lab.items() if k!='manifest.json')
 for d in (studio,lab):
  m=json.loads(d['manifest.json'])
  assert m['files']=={k:sha(v) for k,v in d.items() if k!='manifest.json'}
  assert not any(m[k] for k in ('hardware_tested','automatic_flash','enabled_by_default','physical_validation','exposure_verified'))
 original=json.loads(old['manifest.json'])
 for k in ('receiver_cpurad','receiver_cpuapp'):assert m['artifacts'][k]==original['artifacts'][k]
 assert m['artifacts']['mouse']!=original['artifacts']['mouse']
 for n in ['W62-Control.exe','ORCUS-H20-W62-MOUSE-ONLY.exe','CRYSTAL-8K-R27-RECEIVER-ONLY.exe']:assert back[n]==old[n]
 tests=json.loads(lab['offline.json'])
 assert set(json.loads(old['offline.json']))<=set(tests)
 assert all(t['auto_restore'] for t in tests['stall_recovery'] if not t['idle'])
 print(json.dumps(dict(groups=len(tests),cooldown=tests['w63_cooldown'],lifecycle=tests['u_native'],
  stationary=tests['stationary_recovery_guard'],artifacts=m['artifacts'],w62_archive_unchanged=True,
  recovery_matches=True,all_archives_verified=True),indent=2))
if __name__=='__main__':
 if not __debug__:raise RuntimeError('assertions required')
 verify()
