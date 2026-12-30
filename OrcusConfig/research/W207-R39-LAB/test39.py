"""R39 receiver offline checks: CRCOK setup guards and tail hardware capture."""
import sys,struct
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from receiver39 import *
from unicorn import Uc,UC_ARCH_ARM,UC_MODE_THUMB,UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
from unicorn.arm_const import *
from capstone import *

DPPI=0x53022000; RADIO=0x5302c000; TIMER=0x53028000; FREE=0x230040c0; FLAG=0x2300479d

def setup_run(bitmap=8,chen=0,crcok=0,sub7=0,sub6=0,inten=0,mode=8,presc=5,pub6=0,pub7=0):
    old,new,layout=build39()
    u=setup_code()
    m=Uc(UC_ARCH_ARM,UC_MODE_THUMB)
    for base,size in ((0x53020000,0x20000),(0x23000000,0x10000),(0x0e000000,0x100000)):
        m.mem_map(base,size)
    m.mem_write(FREE,struct.pack('<I',bitmap))
    m.mem_write(DPPI+0x500,struct.pack('<I',chen))
    m.mem_write(RADIO+0x32c,struct.pack('<I',crcok))
    m.mem_write(TIMER+0xdc,struct.pack('<I',sub7))
    m.mem_write(TIMER+0xd8,struct.pack('<I',sub6))
    m.mem_write(TIMER+0x304,struct.pack('<I',inten))
    m.mem_write(TIMER+0x200,struct.pack('<I',mode))
    m.mem_write(TIMER+0x510,struct.pack('<I',presc))
    m.mem_write(TIMER+0x1d8,struct.pack('<I',pub6))
    m.mem_write(TIMER+0x1dc,struct.pack('<I',pub7))
    m.reg_write(UC_ARM_REG_SP,0x23008000)
    m.reg_write(UC_ARM_REG_LR,(SETUP+len(u))|1)
    # Unicorn 2.1.4 lacks ARMv8-M MRS/MSR decoding; NOP them in this test copy.
    u2=u.replace(bytes.fromhex('eff31086'),b'\x00\xbf\x00\xbf').replace(bytes.fromhex('86f31088'),b'\x00\xbf\x00\xbf')
    m.mem_write(SETUP,u2+b'\x00\xbf'*4)
    m.emu_start(SETUP|1,SETUP+len(u)+2,count=10000)
    return dict(bitmap=m.mem_read(FREE,4)[0],chen=struct.unpack('<I',m.mem_read(DPPI+0x504,4))[0],
                crcok=struct.unpack('<I',m.mem_read(RADIO+0x32c,4))[0],
                sub7=struct.unpack('<I',m.mem_read(TIMER+0xdc,4))[0],
                flag=m.mem_read(FLAG,1)[0])

def main():
    ok=setup_run()
    assert ok==dict(bitmap=0,chen=8,crcok=0x80000003,sub7=0x80000003,flag=8),ok
    for kw in [dict(chen=8),dict(crcok=1),dict(sub7=1),dict(sub6=1),dict(inten=0xc00000),dict(mode=1),dict(presc=4),dict(pub6=1),dict(pub7=1),dict(bitmap=0)]:
        r=setup_run(**kw)
        assert r['crcok']==kw.get('crcok',0) and r['sub7']==kw.get('sub7',0) and r['flag']==0 and r['chen']==0,r
    old,new,layout=build39()
    # setup placed at old TIMER131 init and tail uses CC7 hardware capture, not TASKS_CAPTURE[5]/CC5.
    assert new.get(SETUP,len(setup_code()))==setup_code()
    tail=new.get(R.flash_source(EPOCH_TAIL),78)
    md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
    ins=[(i.mnemonic,i.op_str) for i in md.disasm(tail,EPOCH_TAIL)]
    assert any(a=='ldr.w' and '0x55c' in b for a,b in ins),ins[:12]
    assert any(a=='str.w' and '0x55c' in b for a,b in ins)
    assert not any('0x554' in b or b=='[r1, #0x54]' for a,b in ins),ins
    print('PASS R39 CRCOK setup guards + tail CC7 hardware capture')

if __name__=='__main__':main()
