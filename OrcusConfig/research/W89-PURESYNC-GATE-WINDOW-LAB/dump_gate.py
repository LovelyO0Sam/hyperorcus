"""Separate W63-based wired-only bounded two-write candidate. Native emulator only.
No flashing, sensor permission changes, or exposure claims."""
from pathlib import Path
import sys,types,json,inspect,itertools
LAB=Path(__file__).resolve().parent
BASE=LAB.parent/"W63-V3-DPLL-LAB";sys.path.insert(0,str(BASE))
import replay as r
from replay import S,Arm,FLAG,TIMER,ref,trigger,complete,stop,command
from gate_window import cycle
def make(close):
 src=(BASE/"mouse23.py").read_text(encoding="utf-8")
 key="    return super().code(name,s)"
 insertion=f"""    if name=='w16_request_mode':
        i=s.index('movs r3,#0')
        assert s[i+1]=='cmp r5,#11'
        j=s.index('known:',i)+1
        s[i:j]=['movs r3,#0','movs r7,#64','cmp r5,#1','bls known','cmp r5,#11','bne.w no','movs r3,#1','movs r5,#1','known:']
    if name=='w16_split_timer_step':
        swap(s,['movs r7,#50'],['movs r7,#{close}'])
        swap(s,['.byte 46,50,91,96,106,56,74,84'],['.byte 46,{close},91,96,106,56,74,84'])
        swap(s,['ldr r0,[r4,#48]','adds r0,#1','str r0,[r4,#48]'],['ldr r0,[r4,#48]','adds r0,#1','str r0,[r4,#48]','cmp r0,#32','bhs.w stop'])
    if name=='w16_split_timer_step':
        from pathlib import Path
        (Path.cwd()/'gate-handler-assembly.txt').write_text(chr(10).join(s))
    if name=='w16_group1_control':
        swap(s,['movs r0,#63','strb r0,[r4,#24]'],['movs r0,#89','strb r0,[r4,#24]'])
"""
 assert src.count(key)==1
 src=src.replace(key,insertion+key)
 mod=types.ModuleType("bounded_gate_"+str(close));mod.__file__=str(BASE/"mouse23.py")
 exec(compile(src,mod.__file__,"exec"),mod.__dict__)
 return mod.mouse()
def fresh_init(m,im,fn,mode=1):
 # Same original setup but version-gated for the separate optical experiment.
 init_src=inspect.getsource(r.init).replace("==63","==89")
 ns=dict(r.__dict__);exec(init_src,ns)
 return ns["init"](m,im,fn,mode)
def main():
 results={}
 for close in (54,56):
    b,im,fn,_=make(close)
    # The compiled candidate ID is deliberately distinct from W63.
    with Arm(im,layout=S.LAYOUT) as m:
        st,sensor=fresh_init(m,im,fn)
        for i in range(1,32):
            ref(m,st,fn,1,i);cycle(m,st,fn,close)
        ref(m,st,fn,1,32)
        for t,e,n in ((46,48,2),(close,close+2,2),(91,92,1),(96,104,8)):
            trigger(m,fn["irq"],st,t);complete(m,st,e,n)
        trigger(m,fn["irq"],st,106)
        assert not m.byte(FLAG+12),(m.byte(FLAG+12),m.u32(FLAG+48))
        m.run(fn["service"]);m.put32(TIMER+0x304,0x10000);m.run(fn["worker"])
        assert sensor.reg==sensor.initial and not m.byte(FLAG+2)
        assert m.u32(TIMER+0x540)==115
        count=len(st["samples"])
    rejected=0
    with Arm(im,layout=S.LAYOUT) as m:
        st,sensor=fresh_init(m,im,fn);stop(m,fn,sensor)
        for mode in (m for m in range(2,256) if m!=11):
            out=command(m,fn,mode,3)
            assert out[0]!=0xa0,(close,mode,out.hex())
            assert not m.byte(FLAG+2)
            rejected+=1
    with Arm(im,layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5f938000,4096)
        st,sensor=fresh_init(m,im,fn,11)
        for i in range(1,33):
            ref(m,st,fn,1,i)
            pattern=(i-1)%4
            m.put32(0x5f93800c,(pattern>>1)<<8)
            for t,e,n in ((46,48,2),(close,close+2,2),(91,92,1),(96,104,8)):
                trigger(m,fn["irq"],st,t);complete(m,st,e,n)
            m.put32(0x5f93800c,(pattern&1)<<8)
            trigger(m,fn["irq"],st,106)
            if i<32:
                st["now"]=0;m.put32(TIMER+0x140,1);m.run(fn["irq"]);m.put32(TIMER+0x140,0)
        # Model knows the four GPIO patterns were injected equally.
        before=command(m,fn)
        m.run(fn["service"]);m.put32(TIMER+0x304,0x10000);m.run(fn["worker"])
        after=command(m,fn)
        assert sensor.reg==sensor.initial and not m.byte(FLAG+2) and m.u32(TIMER+0x540)==115
        histogram_before=[int.from_bytes(before[i:i+2],"little") for i in (48,50,52,54)]
        histogram_after=[int.from_bytes(after[i:i+2],"little") for i in (48,50,52,54)]
        assert histogram_before==[8,8,8,8],(close,before.hex(),histogram_before)
    results[str(close)]=dict(gate_b=close,b_to_spi_start=91-close,max_frames=32,
         rejected_non_plain_modes=rejected,motion_samples=count,restore_verified=True,sense_gpio_histogram=histogram_before,post_restore_histogram=histogram_after)
 print(results)
 (LAB/"bounded-gate-native.json").write_text(json.dumps(dict(model_only=True,flashable=False,hardware_tested=False,results=results),indent=2))
if __name__=="__main__":main()