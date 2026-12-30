"""Alternative compact expiry at absolute low-eight-bit SOF wrap, no new RAM.
Only byte-budget/semantic modeling, never produces firmware."""
import sys,json
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/"W87-R37-DOT-REVIEWED"))
import receiver37 as r
from capstone import *
def sof():
 return r.assemble(['strh.w r3,[r2,#0x368]','push {r0-r7,lr}',f'ldr r0,={r.GRTC:#x}','ldrd r2,r4,[r0]',
  f'ldr r0,={r.STAMP:#x}',f'ldr r1,={r.PHASE-1:#x}','ldr r5,[r0]','ldrh r6,[r1,#2]',
  'ldrb.w r7,[r1,#641]','strb.w r3,[r1,#641]','adds r7,#1','uxtb r3,r3','subs r3,r3,r7',
  'lsrs r7,r4,#16','it ne','movne r2,#0',
  'movs r7,#0','strb r7,[r1,#1]','str r2,[r0]','strh r4,[r1,#2]',
  'cbz r5,invalid','subs r5,r2,r5','sbcs r4,r6','bne invalid','cbnz r3,invalid',
  'subs r6,r5,#120','cmp r6,#10','bls ok',
  'invalid:','movs r5,#0','movs r7,#127','strb.w r7,[r1,#642]',
  'ok:','strb r5,[r1,#1]','pop {r0-r7,pc}','.ltorg'],r.SERVICE)
s,a,g,h,c,t=r.plan()
new=sof()
cs=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
out=dict(model_only=True,original_sof_bytes=len(s),compact_sof_bytes=len(new),service_bytes=2+len(new)+len(g)+len(h),capacity=208,flashable=False,
         semantics="expire at low8 wrap or SOF gap; last phase invalid sentinel on expiry; can expire almost immediately after ARM; no new memory",
         instructions=[str(x.mnemonic)+" "+str(x.op_str) for x in cs.disasm(new,r.SERVICE)])
# Explicit no-modular-wrap difference: exact 0..254 increment succeeds; 255->0 fails.
for old in range(256):
 for cur in range(256):
  assert (cur-(old+1)==0)==(old<255 and cur==old+1)
out["index_transition_cases"]=65536
out["deficit"]=max(0,out["service_bytes"]-208)
print(json.dumps({k:v for k,v in out.items() if k!="instructions"},indent=2))
(LAB/"compact-budget.json").write_text(json.dumps(out,indent=2))