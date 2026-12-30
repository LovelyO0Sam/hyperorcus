"""Verify release inputs on disk only. No HID or updater access."""
from release134 import *
def verify_folders():
 assert __debug__
 for folder in ['W134-FIFO-WIRED','W134-RECOVERY','W135-FACTORY-WIRED','W136-INPUT-CHECK']:
  src=ROOT/'release'/folder
  data={f.name:f.read_bytes()for f in src.iterdir()if f.name!='SHA256SUMS.txt'}
  assert sums(data)==(src/'SHA256SUMS.txt').read_bytes()
  print(folder,len(data))
 h='345e7f4c8359bb689df257109a282a0c5b4edbb2323d905c3e79ef5aeb606620'
 dst=ROOT/'release/W134-FIFO-WIRED'
 assert sha(dst/'W134-RELEASE.hex')==h==sha(LAB/'W134-OFFLINE.hex')
 assert sha(dst/'ORCUS-H20-W134-FIFO-MOUSE.exe')=='351544a2c213d2b4c9c719a487008cd76f7058fc6d5c37f4e5b39008b3fac745'
 assert sha(ROOT/'release/W134-RECOVERY/ORCUS-H20-W131-PEEK16-MOUSE.exe')=='4d02efd9e9410393be0d37ae2f849d13fcbdb2c389dd75f3c549f2751707308d'
 assert build()[1].mem==Image(dst/'W134-RELEASE.hex').mem
if __name__=='__main__':verify_folders()
