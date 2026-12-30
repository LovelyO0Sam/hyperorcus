from pathlib import Path
import struct,capstone as c
raw=next(Path('D:/atk/ATK-PHANTOM-SYNC-RESEARCH').rglob('*1.1.9*.bin')).read_bytes()
u=lambda a:struct.unpack_from('<I',raw,a)[0]
d=c.Cs(c.CS_ARCH_ARM,c.CS_MODE_THUMB|c.CS_MODE_MCLASS)
base=0xfc00
def dump(a,n):
 for i in d.disasm(raw[a:a+n],base+a):print(hex(i.address-base),i.mnemonic,i.op_str)
if __name__=='__main__':
 print(hex(u(0xc00)),hex(u(0xc04)))
 for a in range(0x58684,0x586c8,4):print(hex(a),hex(u(a)))
 print([(hex(a),hex(u(a))) for a in range(0xc00,0x5e000,4) if 0x6f800<=u(a)<=0x70c00][:45])
 for a in range(0x60d80,0x60e90,16):print(hex(a),raw[a:a+16].hex())
