import sys,csv,struct,json
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'W63-CAPTURE-FOLLOWUP'))
from route import Arm,im,S,UC_HOOK_MEM_WRITE
from unicorn import UC_HOOK_CODE
from capstone import *
ok=0xbad0000
mask=(0x230074e4,0x230074e0,0x23006bec,0x230074d0,0x230074d4,0x230074dc)
dst=0x23020000
snapshots=[struct.unpack_from('<12I',bytes.fromhex(r['report_hex']),17) for f in sorted((ROOT/'W64-WIRED').glob('2026*.csv')) for r in csv.DictReader(f.open())]
def dump(a,n):
 for i in Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS).disasm(im.get(a,n),a):print(hex(i.address),i.mnemonic,i.op_str)
