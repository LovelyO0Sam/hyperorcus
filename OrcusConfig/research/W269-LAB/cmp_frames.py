import sys, struct, importlib
LAB = 'W269-LAB'
W = sys.argv[1] if len(sys.argv)>1 else '269'
sys.path.insert(0, f'W{W}-LAB'); sys.path.insert(0,'W253-LAB'); sys.path.insert(0,'W252-LAB'); sys.path.insert(0,'W225-LAB')
import fixture253
fixture253.W267=True; fixture253.W268=True
fx = importlib.import_module(f'fixture{W}')
globals().update({k:getattr(fx,k) for k in dir(fx) if not k.startswith('_')})
import test240 as dynamic
from test240 import frame
b,im=B.build()
with Arm(im,layout=S.LAYOUT) as m:
    init_hw(m)
    m.uc.mem_write(e1.TRANSPORT,bytes([0]))
    assert call(m,setpkt(0x7f5a))[0]==160
    sent=install_worker(m,0)
    frame(m,b,164,xy=(1,-1))
    print(f'W{W} after frame0: HW+1',m.byte(HW+1),'73c',hex(m.u32(SPIM+0x73c)),'U',m.byte(HW+80),'HW+126',m.byte(HW+126))
