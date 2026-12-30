"""Instruction-byte budget audit, without writing firmware or MMIO.
Candidate only fragments; not a build. Reuses R37 verified regions as constraints.
"""
import sys,json
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/"W87-R37-DOT-REVIEWED"))
import receiver37 as r
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
def asm(ops,addr):
    code=r.assemble(ops,addr)
    return len(code),[x.mnemonic+" "+x.op_str for x in Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS).disasm(code,addr)]
# Existing SOF callback pre-clears PHASE; the new state update is protected
# with PRIMASK, preserves saved registers and does not publish after expiry.
# Count is high byte, state active bit7. This fragment does not touch peripherals.
soffrag=[
 ".hword 0xf3ef,0x8010","cpsid i","ldrh.w r6,[r1,#640]",
 "lsls r7,r6,#24","bpl publish","cbz r5,expired",
 "adds.w r6,r6,#256","lsrs r7,r6,#8","cmp r7,#255","bne save",
 "expired:","bic r6,r6,#128","movs r5,#0","save:","strh.w r6,[r1,#640]",
 "publish:",".hword 0xf380,0x8810","strb r5,[r1,#-1]","pop {r0-r7,pc}"
]
n,dis=asm(soffrag,r.SERVICE)
s,a,g,h,c,t=r.plan()
# Replace old 6-byte store/pop ending with the larger fragment.
old_ending,_=asm(["strb r5,[r1,#-1]","pop {r0-r7,pc}"],r.SERVICE)
# RF tail no longer increments count or uses sample budget to disarm.
# Active is rechecked with PRIMASK already asserted. It keeps phase and count.
old_tail_ops=["lsrs r6,#8","adds r6,#1","orr.w r3,r2,r6,lsl #8","cmp r6,#255","it lo","addlo r3,#128","strh r3,[r0]"]
new_tail_ops=["lsrs r6,#8","orr.w r3,r2,r6,lsl #8","orr r3,r3,#128","strh r3,[r0]"]
saved=asm(old_tail_ops,r.EPOCH_TAIL)[0]-asm(new_tail_ops,r.EPOCH_TAIL)[0]
sizes=dict(old_sof=len(s),old_tag=len(g),old_host=len(h),old_head=len(c),old_tail=len(t),
    added_sof_fragment_bytes=n-old_ending,tail_savings_bytes=saved,
    proposed_service_bytes=len(s)+len(g)+len(h)+2+n-old_ending,
    verified_service_capacity=208,verified_head_capacity=88,verified_tail_capacity=78,
    disassembly=dis,model_only=True,flashable=False,hardware_tested=False)
sizes["total_budget_deficit_bytes"]=max(0,sizes["proposed_service_bytes"]-208-saved)
assert sizes["total_budget_deficit_bytes"]>0
print(json.dumps(sizes,indent=2))
(LAB/"native-budget.json").write_text(json.dumps(sizes,indent=2))