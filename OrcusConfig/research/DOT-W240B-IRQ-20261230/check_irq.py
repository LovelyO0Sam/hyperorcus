"""Offline only. Run in a fresh Python process with the project dependencies."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'W240-LAB'))
import test240 as t, tempfile,hashlib
from pathlib import Path
b,im=t.B.build()
with tempfile.TemporaryDirectory() as td:
    f=Path(td)/'check.hex'
    b.write(f)
    assert f.read_bytes()==(t.B.LAB.parent/'W240B-LAB/W240B.hex').read_bytes()
    print(hashlib.sha256(f.read_bytes()).hexdigest())
for initial in (0,1):
 for ret in (0,1,0x100,0xffffffff):
    with t.Arm(im,layout=t.S.LAYOUT) as m:
        t.init_hw(m)
        seen=[]
        def save(c):
            seen.append(c.uc.reg_read(t.UC_ARM_REG_PRIMASK))
            c.setreg('r3',0xe1a72ef)
            return ret
        m.stub(0xe0735e0,effect=save)
        cfg=bytearray(t.setpkt(0x7f58))
        cfg[14:19]=bytes([20,90,1,0x64,2])
        m.uc.reg_write(t.UC_ARM_REG_PRIMASK,initial)
        resp=t.call(m,bytes(cfg))[0]
        print(initial,ret,seen,resp,m.uc.reg_read(t.UC_ARM_REG_PRIMASK))
        assert seen==[1] and m.uc.reg_read(t.UC_ARM_REG_PRIMASK)==initial and (resp==160)==(ret==0)
print(t.legacy_test(b,im), t.real_pipeline(b,im),t.route_order(b,im))
