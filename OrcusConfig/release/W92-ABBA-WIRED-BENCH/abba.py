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
        s[i:j]=['movs r3,#0','movs r7,#54','cmp r5,#1','bls known','cmp r5,#11','beq sense_mode','cmp r5,#13','beq sense35','cmp r5,#15','beq triplet','cmp r5,#17','beq triplet35','cmp r5,#19','bne.w no','movs r3,#4','b normalize_wired','triplet35:','movs r7,#56','triplet:','movs r3,#2','b normalize_wired','sense35:','movs r7,#56','sense_mode:','movs r3,#1','normalize_wired:','movs r5,#1','known:']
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
    if name=='w16_split_timer_step':
        # The prior extended U-write path is unreachable and replaced by a
        # two-write gate plus three GPIO observations, no sensor mutation.
        a=s.index('second:');z=s.index('first:',a)
        s[a:z]=['second:','ldrb r0,[r4,#86]','cmp r0,#1','bne skip_hist_pre',
           'ldr r0,=0x5f93800c','ldr r0,[r0]','ubfx r0,r0,#8,#1','strb r0,[r4,#87]',
           'skip_hist_pre:','ldrb r0,[r4,#86]','cmp r0,#2','beq triple_gate','cmp r0,#4','beq triple_gate',
           'movw r0,#0x40c0','movs r1,#1','movs r7,#91','b launch',
           'triple_gate:','movs r0,#0','strb r0,[r4,#88]','movw r0,#0x40c0','movs r1,#1','movs r7,#64','movs r6,#5','b launch']
        a=s.index('ldrb r7,[r4,#86]',s.index('after_near_stop:'));z=s.index('addr:',a)
        s[a:z]=['ldrb r7,[r4,#86]','cmp r7,#2','beq triple_sample','cmp r7,#4','bne.w stop','triple_sample:',
           'ldr r0,=0x5f93800c','ldr r0,[r0]','ubfx r0,r0,#8,#1',
           'ldrb r1,[r4,#88]','cmp r1,#3','bhi.w stop','add r0,r0,r1,lsl #1','strb r0,[r4,#88]',
           'cmp r6,#6','beq third64','cmp r6,#7','beq third74',
           'cmp r6,#8','bne.w stop','add.w r1,r4,#64','ldrb r2,[r1,r0]','cmp r2,#255','it lo','addlo r2,#1','strb r2,[r1,r0]',
           'movs r6,#2','movs r7,#91','b.w rearm','third64:','movs r7,#74','b.w rearm','third74:','movs r7,#84','b.w rearm']
        # Preserve W90 simple sense bracket, but skip it for detector2.
        swap(s,['addr:','ldrb r0,[r4,#86]','cbz r0,no_post'],['addr:','ldrb r0,[r4,#86]','cmp r0,#1','bne no_post'])
        swap(s,['.byte 46,54,91,96,106,56,74,84'],['.byte 46,54,91,96,106,64,74,84'])
    if name=='w16_split_timer_step':
        # Gate selection per 8-frame block: G37, G35, G35, G37.
        swap(s,['first:'],['first:','ldrb r0,[r4,#86]','cmp r0,#4','bne abba_ready',
           'ldr r0,[r4,#48]','lsrs r0,r0,#3','eor.w r0,r0,r0,lsr #1','lsls r0,r0,#31',
           'ite mi','movmi r7,#56','movpl r7,#54','strb r7,[r4,#80]','abba_ready:'])
        # Pattern index 0..7 already validated. Only mode4 can use the second
        # 8-byte region, containing otherwise inactive wired-only RF counters.
        swap(s,['add.w r1,r4,#64','ldrb r2,[r1,r0]'],['ldrb r2,[r4,#86]','cmp r2,#4','bne abba_bin',
           'ldrb r2,[r4,#80]','cmp r2,#56','it eq','addeq r0,#8','abba_bin:',
           'add.w r1,r4,#64','ldrb r2,[r1,r0]'])
    if name=='w16_group1_control':
        swap(s,['subs r5,#64','.hword 0xf386,0x8810'],['subs r5,#64','ldrb r0,[r5,#86]','cmp r0,#4','bne abba_reply_end',
           'ldrd r0,r1,[r5,#64]','strd r0,r1,[r4,#28]','ldrd r0,r1,[r5,#72]','strd r0,r1,[r4,#36]','abba_reply_end:','.hword 0xf386,0x8810'])
    if name=='w16_group1_control':
        swap(s,['movs r0,#63','strb r0,[r4,#24]'],['movs r0,#92','strb r0,[r4,#24]'])
"""
 assert src.count(key)==1
 src=src.replace(key,insertion+key)
 mod=types.ModuleType("bounded_gate_"+str(close));mod.__file__=str(BASE/"mouse23.py")
 exec(compile(src,mod.__file__,"exec"),mod.__dict__)
 return mod.mouse()
def fresh_init(m,im,fn,mode=1):
 # Same original setup but version-gated for the separate optical experiment.
 init_src=inspect.getsource(r.init).replace("==63","==92").replace("(1,11,13,15)","(1,11,13,15,17,19)")
 ns=dict(r.__dict__);exec(init_src,ns)
 return ns["init"](m,im,fn,mode)
def main():
    from unicorn import UC_HOOK_MEM_READ
    b,im,fn,_=make(54)
    with Arm(im,layout=S.LAYOUT) as m:
        m.uc.mem_map(0x5f938000,4096);st,sensor=fresh_init(m,im,fn,19)
        assert m.byte(FLAG+86)==4
        reads=[];h=m.uc.hook_add(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.append(st["now"]),begin=0x5f93800c,end=0x5f93800f)
        schedule=[]
        for i in range(1,33):
            ref(m,st,fn,1,i)
            j=(i-1)//8;close=54 if j in (0,3) else 56
            pattern=0 if close==54 else 7
            for t,e,n in ((46,48,2),(close,close+2,2),(64,0,0),(74,0,0),(84,0,0),(91,92,1),(96,104,8)):
                if t in (64,74,84):m.put32(0x5f93800c,((pattern>>(2 if t==64 else 1 if t==74 else 0))&1)<<8)
                trigger(m,fn["irq"],st,t)
                if t==46:assert m.byte(FLAG+80)==close; schedule.append(close)
                if n:complete(m,st,e,n)
            trigger(m,fn["irq"],st,106)
            if i<32:
                st["now"]=0;m.put32(TIMER+0x140,1);m.run(fn["irq"]);m.put32(TIMER+0x140,0)
        m.uc.hook_del(h)
        p=command(m,fn);hist=list(m.uc.mem_read(FLAG+64,16))
        assert schedule==[54]*8+[56]*16+[54]*8
        assert reads==[64,74,84]*32 and st["starts"]==["c041","c040","16","ff"*8]*32
        assert hist==[16]+[0]*14+[16],hist
        assert list(p[28:44])==hist,(p.hex(),hist)
        m.run(fn["service"]);m.put32(TIMER+0x304,0x10000);m.run(fn["worker"])
        assert sensor.reg==sensor.initial and not m.byte(FLAG+2) and list(command(m,fn)[28:44])==hist
    out=dict(model_only=True,physical_tested=False,flashable=False,frames=32,schedule=schedule,histogram=hist,reads=len(reads),restored=True)
    print(out);(LAB/"abba-native.json").write_text(json.dumps(out,indent=2))
if __name__=="__main__":main()