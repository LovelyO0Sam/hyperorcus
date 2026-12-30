"""Separate W63-based wired-only bounded two-write candidate. Native emulator only.
No flashing, sensor permission changes, or exposure claims."""
from pathlib import Path
import sys,types,json,inspect,itertools
LAB=Path(__file__).resolve().parent
BASE=LAB.parent/"W63-V3-DPLL-LAB";sys.path.insert(0,str(BASE))
import replay as r
from replay import S,Arm,FLAG,TIMER,ref,trigger,complete,stop,command
sys.path.insert(0,str(LAB.parent/"W89-PURESYNC-GATE-WINDOW-LAB"))
from gate_window import cycle
def make(close):
 src=(BASE/"mouse23.py").read_text(encoding="utf-8")
 key="    return super().code(name,s)"
 insertion=f"""    if name=='w16_request_mode':
        i=s.index('movs r3,#0')
        assert s[i+1]=='cmp r5,#11'
        j=s.index('known:',i)+1
        s[i:j]=['movs r3,#0','movs r7,#54','cmp r5,#1','bls known','cmp r5,#11','beq sense_mode','cmp r5,#13','bne.w no','movs r7,#56','sense_mode:','movs r3,#1','movs r5,#1','known:']
    if name=='w16_split_timer_step':
        swap(s,['movs r7,#50'],['ldrb r7,[r4,#80]','cmp r7,#54','beq gate_close_ok','cmp r7,#56','bne.w stop','gate_close_ok:'])
        swap(s,['ldrb r2,[r2,r0]','ldr.w r0,[r5,#0x544]'],['ldrb r2,[r2,r0]','cmp r6,#2','bne gate_expected','ldrb r2,[r4,#80]','cmp r2,#54','beq gate_expected','cmp r2,#56','bne.w near_stop','gate_expected:','ldr.w r0,[r5,#0x544]'])
        swap(s,['.byte 46,50,91,96,106,56,74,84'],['.byte 46,54,91,96,106,56,74,84'])
        swap(s,['ldr r0,[r4,#48]','adds r0,#1','str r0,[r4,#48]'],['ldr r0,[r4,#48]','adds r0,#1','str r0,[r4,#48]','cmp r0,#32','bhs.w stop'])
    if name=='w16_split_timer_step':
        # Move the first sense read from address stage to immediately before B.
        begin=s.index('addr:')+1
        end=s.index('movw r0,#0x1616',begin)
        pre=s[begin:end]
        assert pre[0]=='ldrb r0,[r4,#86]' and pre[-1]=='no_pre:'
        del s[begin:end]
        i=s.index('second:')+1
        s[i:i]=pre
        # Count the second GPIO state before the motion burst, not at wrap.
        # Extended Track is unreachable under this bench's mode allowlist.
        a=s.index('wrap:')+1
        z=s.index('no_post:',a)+1
        count=s.index('count:',a)
        assert 'bl read_motion' in s[a:count] and s[z-1]=='no_post:'
        hist=s[count+1:z]
        del s[a:z]
        i=s.index('movw r0,#0x1616')
        s[i:i]=['ldrb r0,[r4,#86]','cbz r0,no_post','bl read_motion']+hist
    if name=='w16_group1_control':
        swap(s,['movs r0,#63','strb r0,[r4,#24]'],['movs r0,#90','strb r0,[r4,#24]'])
"""
 assert src.count(key)==1
 src=src.replace(key,insertion+key)
 mod=types.ModuleType("bounded_gate_"+str(close));mod.__file__=str(BASE/"mouse23.py")
 exec(compile(src,mod.__file__,"exec"),mod.__dict__)
 return mod.mouse()
def fresh_init(m,im,fn,mode=1):
 # Same original setup but version-gated for the separate optical experiment.
 init_src=inspect.getsource(r.init).replace("==63","==90")
 ns=dict(r.__dict__);exec(init_src,ns)
 return ns["init"](m,im,fn,mode)
def main():
    from unicorn import UC_HOOK_MEM_READ
    out={}
    b,im,fn,_=make(54)
    for mode,close in ((11,54),(13,56)):
        with Arm(im,layout=S.LAYOUT) as m:
            m.uc.mem_map(0x5f938000,4096)
            st,sensor=fresh_init(m,im,fn,mode)
            assert m.byte(FLAG+80)==close and m.byte(FLAG+86)==1
            reads=[]
            hook=m.uc.hook_add(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(st["now"]),begin=0x5f93800c,end=0x5f93800f)
            for i in range(1,33):
                ref(m,st,fn,1,i)
                for t,e,n in ((46,48,2),(close,close+2,2),(91,92,1),(96,104,8)):
                    # Before B always low; before motion read alternating low/high.
                    m.put32(0x5f93800c,(int(t==91 and i%2==0))<<8)
                    trigger(m,fn["irq"],st,t);complete(m,st,e,n)
                # After motion read deliberately HIGH even if pre-read LOW.
                m.put32(0x5f93800c,1<<8)
                trigger(m,fn["irq"],st,106)
                if i<32:
                    st["now"]=0;m.put32(TIMER+0x140,1);m.run(fn["irq"]);m.put32(TIMER+0x140,0)
            m.uc.hook_del(hook)
            p=command(m,fn)
            hist=[int.from_bytes(p[i:i+2],"little") for i in (48,50,52,54)]
            assert reads==[close,91]*32,(close,reads)
            assert hist==[16,16,0,0],(close,hist)
            m.run(fn["service"]);m.put32(TIMER+0x304,0x10000);m.run(fn["worker"])
            assert sensor.reg==sensor.initial and not m.byte(FLAG+2) and m.u32(TIMER+0x540)==115
            out[str(close)]=dict(mode=mode,gpio_reads=len(reads),only_slots=[close,91],histogram=hist,restore=True)
    with Arm(im,layout=S.LAYOUT) as m:
        st,sensor=fresh_init(m,im,fn,1);stop(m,fn,sensor)
        refused=0
        for mode in (i for i in range(2,256) if i not in (11,13)):
            assert command(m,fn,mode,3)[0]!=0xa0; refused+=1
        out["mode_refused"]=refused
    print(out)
    (LAB/"preburst-native.json").write_text(json.dumps(dict(model_only=True,physical_tested=False,flashable=False,variants=out),indent=2))
if __name__=="__main__":main()