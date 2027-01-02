"""W252 lift regression: producer liveness across lift->land, all modes.
Gate/adaptive use start() (which sets gate mode correctly)."""
import sys,struct,json
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB))
from test_gate252 import *
import phase_obs_firmware as e1
from test210 import q

def seq_status(b,im,radio,mode,cycle=cycle):
    out={}
    with Arm(im,layout=S.LAYOUT) as m:
        if mode==0:
            init_hw(m,0x07)
            m.stub(0xe07ef18,value=0)
            cfg=bytearray(setpkt(0x7f58));cfg[14:19]=bytes([20,90,1,0,0])
            if radio:
                m.uc.mem_write(e1.TRANSPORT,bytes([radio]))
                m.uc.mem_write(0x2300e707,bytes([radio]))
            assert call(m,bytes(cfg))[0]==160
            assert call(m,setpkt(0x7f5a))[0]==160
        else:
            start(m,radio,20,{1:90,2:218}[mode],1,8)
        fed=[]
        def grab(c):
            fed.append(bytes(c.uc.mem_read(c.reg('r0'),6)).hex())
            return 0
        m.stub(0xe07ef18,effect=grab)
        seq=[((5,-3),164,'move1'),((0,0),172,'lift'),((0,0),36,'lift2'),
             ((7,7),164,'land'),((8,8),164,'move2'),((9,9),164,'move3')]
        for xy,status,tag in seq:
            n0=len(fed)
            if mode==0: frame(m,b,status,xy=xy)
            elif mode==1: gate_cycle(m,b,status,xy=xy)
            else: cycle(m,b,status,xy=xy)
            out[tag]={'produced':fed[n0:],'pause':m.byte(HW+106),
                      'queue_depth':m.u32(0x2300de70+0x20)}
        assert out['move3']['produced'], (radio,mode,out['move3'])
        assert out['move2']['produced'], (radio,mode,out['move2'])
        assert out['lift']['pause']==1 and out['lift2']['pause']==1, out
        assert out['land']['pause']==0 and out['move3']['pause']==0, out
        stop(m)
    return out

def main():
    b,im=B.build()
    res={}
    for radio in (0,1):
        for mode in (0,1,2):
            res[f'radio{radio}_mode{mode}']=seq_status(b,im,radio,mode)
            print(f'radio{radio} mode{mode} OK',flush=True)
    (LAB/'lift_regression252.json').write_text(json.dumps(res,indent=2))
    print('PASS producer liveness and pause tracking across lift on all links/modes')

if __name__=='__main__': main()
