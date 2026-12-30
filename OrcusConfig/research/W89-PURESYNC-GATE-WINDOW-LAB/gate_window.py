"""Plain wired gate timing variants, native Thumb replay only.
Never generates a flashable image. Underlying W63 branch is historical, not W88.
"""
from pathlib import Path
import sys, types, json,itertools
LAB=Path(__file__).resolve().parent
BASE=LAB.parent/"W63-V3-DPLL-LAB"
sys.path.insert(0,str(BASE))
import mouse23 as original
import replay as r
from replay import S,Arm,FLAG,TIMER,init,ref,trigger,complete,stop
def candidate(close):
    src=(BASE/"mouse23.py").read_text(encoding="utf-8")
    assert close in (50,54,56)
    if close!=50:
        key="    return super().code(name,s)"
        assert src.count(key)==1
        src=src.replace(key,
            "    if name=='w16_split_timer_step':\n"+
            "        swap(s,['movs r7,#50'],['movs r7,#"+str(close)+"'])\n"+
            "        swap(s,['.byte 46,50,91,96,106,56,74,84'],['.byte 46,"+str(close)+",91,96,106,56,74,84'])\n"+key)
    mod=types.ModuleType("gate_b_"+str(close));mod.__file__=str(BASE/"mouse23.py")
    exec(compile(src,mod.__file__,"exec"),mod.__dict__)
    return mod.mouse()
def cycle(m,st,fn,close):
    for t,e,n in ((46,48,2),(close,close+2,2),(91,92,1),(96,104,8)):
        assert m.u32(TIMER+0x544)==t,(close,t,m.u32(TIMER+0x544))
        trigger(m,fn["irq"],st,t);complete(m,st,e,n)
    trigger(m,fn["irq"],st,106)
    assert st["starts"][-4:]==["c041","c040","16","ff"*8]
    st["now"]=0;m.put32(TIMER+0x140,1);m.run(fn["irq"]);m.put32(TIMER+0x140,0)
def main():
    out={}
    for close in (50,54,56):
        b,im,fn,_=candidate(close)
        samples=[]
        with Arm(im,layout=S.LAYOUT) as m:
            st,sensor=init(m,im,fn,1)
            for i in range(1,25):
                ref(m,st,fn,1,i)
                cycle(m,st,fn,close)
            samples=[x.hex() for x in st["samples"]]
            stop(m,fn,sensor)
        faults=0
        for missing in (close,91):
            with Arm(im,layout=S.LAYOUT) as m:
                st,sensor=init(m,im,fn,1)
                ref(m,st,fn,1,1)
                for t in (46,close,91):
                    if t==missing:
                        trigger(m,fn["irq"],st,t+3);break
                    trigger(m,fn["irq"],st,t)
                    if t<91:complete(m,st,t+2,2)
                assert m.byte(FLAG+16) and not m.byte(FLAG+12)
                m.run(fn["service"]);m.put32(TIMER+0x304,0x10000);m.run(fn["worker"])
                assert sensor.reg==sensor.initial and not m.byte(FLAG+2)
                faults+=1
        out[str(close)]=dict(plain_wired_frames=24,gate_a=46,gate_b=close,gate_width=close-46,
                             b_to_spi_start=91-close,samples=samples,faults_restored=faults)
    assert out["50"]["samples"]==out["54"]["samples"]==out["56"]["samples"]
    (LAB/"gate-window-native.json").write_text(json.dumps(dict(model_only=True,hardware_tested=False,flashable=False,variants=out),indent=2))
    print("PASS 72 native gated frames + 6 late-stage restore cases; 41 / 37 / 35 us B-to-SPI compare windows")
if __name__=="__main__":main()