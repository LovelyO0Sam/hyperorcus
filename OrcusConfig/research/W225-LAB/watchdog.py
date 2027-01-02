"""W166. Motion-only watchdog, no polling loops, no change to IRQ enables or priority."""
def install(b,slim277=False,slim280=False,slim281=False,slim284=False):
 assert b.image.u32(0xe067000+4*(16+421))==0xe06d7c5
 assert b.image.get(0xe07f06a,4).hex()=='0f4b1070'
 assert b.image.get(0xe06d7f6,4).hex()=='2bb10e4a'
 # ISR after CS high. A STOP may raise END even when the packet is partial.
 # Never dispatch a truncated recovery sample. Use the native release tail.
 done=b.code('motion_completion',([
 # W277: HW base stays in r2 (r0 is scratch here); suppress reuses it.
 'ldr r12,=0x57313637','ldr r2,=0x23024000','ldr r0,[r2,#0x30]','cmp r0,r12','bne normal_cb',
 'ldrb r0,[r2,#0x20]','cbnz r0,suppress',
 'normal_cb:','cbz r3,skip'] if slim277 else [
 'ldr r12,=0x57313637','ldr r2,=0x23024000','ldr r2,[r2,#0x30]','cmp r2,r12','bne normal_cb',
 'ldr r2,=0x23024000','ldrb r2,[r2,#0x20]','cmp r2,#0','bne suppress',
 'normal_cb:','cbz r3,skip']) + [
 'ldr r2,=0xe07ef19','cmp r3,r2','bne deliver','ldr r2,=0x5f9a5000',
 # Validate the native 6/8-byte motion callback on every END. Include the command byte.
 'ldrb r0,[r4,#-1]','cmp r0,#6','beq check','cmp r0,#8','bne deliver',
 'check:','adds r0,#1','ldr.w r1,[r2,#0x70c]','cmp r1,r0','bne discard',
 'ldr.w r1,[r2,#0x744]','cmp r1,r0','bne discard',
 'deliver:','ldr r2,=0x2300bb78','b.w #0xe06d7fa',
 'discard:','ldr r0,=0x2300df7c','movs r1,#0','bl #0xe087df4',
 'skip:','b.w #0xe06d804',
 'suppress:'] + ([] if slim277 else ['ldr r2,=0x23024000']) + ['movs r3,#0','strb r3,[r2,#0x20]','b discard','.ltorg'])
 b.branch(0xe06d7f6,done,'recovery length check')
 # W167 hard reset helper: r6=driver state ptr, r4=failure count ptr. Returns r0=1.
 hard=b.code('motion_hard',[
 'push {lr}','ldr r2,=0x5f9a5000','movs r1,#1','str.w r1,[r2,#0x004]',
 'movs r1,#0'] + (['add.w r3,r2,#0x100','stmia r3!,{r1}','stmia r3!,{r1}','stmia r3!,{r1}']
   if slim277 else ['str.w r1,[r2,#0x100]','str.w r1,[r2,#0x104]','str.w r1,[r2,#0x108]']) + [
 'str.w r1,[r2,#0x500]',
 'dsb sy','ldr r3,=0xe000e2b4','movs r1,#32','str r1,[r3]',
 'ldr r3,=0x5f938008','movs r1,#0x80','str r1,[r3]'] + (
 ['mov.w r1,#-1'] if slim277 else ['ldr r1,=0xffffffff']) + [
 'str.w r1,[r2,#0x610]'] + (
 # W281 pool reclaim: eleven of the thirteen SPIM register
 # writes below become a table loop (0x304/0x500 stay explicit
 # at the tail, in order). Table pairs are (signed word offset
 # from SPIM+0x580, value byte) in the original write order;
 # same addresses, values and order. r0/r1/r3/r12/lr are dead
 # here (lr is stacked, r1 is re-zeroed for the stmia zeros).
 ['add.w r3,r2,#0x580','adr r12,hard_tab281','movs r0,#11',
  'hard_loop281:','ldrsb r1,[r12],#1','ldrb lr,[r12],#1',
  'str lr,[r3,r1,lsl #2]','subs r0,#1','bne hard_loop281',
  'movs r1,#4','str.w r1,[r2,#0x304]',
  'movs r1,#7','str.w r1,[r2,#0x500]','movs r1,#0']
 if slim281 else
 ['movs r1,#6','str.w r1,[r2,#0x608]','str.w r1,[r2,#0x554]',
 'movs r1,#5','str.w r1,[r2,#0x604]','movs r1,#3','str.w r1,[r2,#0x600]',
 'movs r1,#0xff','str.w r1,[r2,#0x5c0]','movs r1,#2','str.w r1,[r2,#0x52c]','str.w r1,[r2,#0x5b0]',
 'movs r1,#1','str.w r1,[r2,#0x5ac]','movs r1,#0','str.w r1,[r2,#0x5b8]',
 'str.w r1,[r2,#0x740]','str.w r1,[r2,#0x708]','movs r1,#4','str.w r1,[r2,#0x304]',
 'movs r1,#7','str.w r1,[r2,#0x500]','movs r1,#0']) + (
 ['add.w r3,r2,#0x100','stmia r3!,{r1}','stmia r3!,{r1}','stmia r3!,{r1}']
 if slim277 else ['str.w r1,[r2,#0x100]','str.w r1,[r2,#0x104]','str.w r1,[r2,#0x108]']) + [
 'ldr r3,=0x23024000','movs r1,#1','strb r1,[r3,#0x20]',
 'movs r1,#0','strb r1,[r6,#1]','strb r1,[r4]',
 'movs r0,#7','bl #0xe08047e','ldr r0,=0x2300bb84','movs r1,#1','bl #0xe0804da','movs r0,#1','pop {pc}','.ltorg'] + (
 # Table after .ltorg so the slim279 sequence verifier, which
 # stops at .ltorg, does not decode table bytes as code.
 ['hard_tab281:','.byte 34,6, -11,6, 33,5, 32,3, 16,255, -21,2, 12,2, 11,1, 14,0, 112,0, 98,0']
 if slim281 else []))
 # r2=failure byte, r3=incremented miss count. Save native callee state.
 # Success at 0xe07f036 resets the counter. Do not touch foreign transactions.
 guard_ops=[
 'push {r4-r7,r8,lr}','mov r4,r2','mov r5,r3',
 '.hword 0xf3ef,0x8710','cpsid i',
 'ldr r0,=0x23024000','ldr r1,[r0,#0x30]','ldr r2,=0x57313637','cmp r1,r2','bne.w hw_not_bench',
 'ldrb r0,[r0]','cmp r0,#0','bne.w exit',
 'hw_not_bench:','ldr r6,=0x2300e1eb','ldrb r0,[r6]','cmp r0,#6','bne.w stock','ldrb r0,[r6,#1]','cmp r0,#1','bne.w stock',
 'ldr r0,=0x2300bb78','ldr r1,=0x2fc0e800','ldr r2,[r0,#4]','cmp r1,r2','bne.w stock',
 'ldrb r2,[r1]','cmp r2,#0x16','bne.w stock','ldr r2,[r0]','adds r1,#20','cmp r1,r2','bne.w stock',
 'ldr r1,[r0,#8]','cmp r1,#1','bne.w stock','ldr r1,[r0,#12]','cbnz r1,foreign',
 'ldr r0,=0x2300d390','ldr r0,[r0]','cbz r0,foreign','ldr.w r0,[r0,#71]','ldr r1,=0xe07ef19','cmp r0,r1','bne foreign',
 'cmp r5,#32','bhs inspect','strb r5,[r4]','b exit',
 'foreign:','b stock',
 'inspect:','ldr r0,=0x23006d04','ldr r0,[r0]','ldr r2,=0x5f9a5000','cmp r0,r2','bne stock',
 'ldr.w r1,[r2,#0x500]','cmp r1,#7','bne stock','ldr.w r1,[r2,#0x304]','cmp r1,#4','bne stock',
 'ldr.w r1,[r2,#0x73c]','ldr r0,=0x2fc0e800','cmp r1,r0','bne stock',
 'ldr.w r1,[r2,#0x704]','adds r0,#20','cmp r1,r0','bne stock',
 'ldr.w r1,[r2,#0x708]','cmp r1,#7','bne stock','ldr.w r1,[r2,#0x740]','cmp r1,#7','bne stock',
 'ldr r0,=0xe000e134','ldr r1,[r0]','tst r1,#32','beq exit',
 'ldr.w r1,[r0,#0x200]','tst r1,#32','bne exit',
 'ldr.w r1,[r2,#0x108]','cbnz r1,pend',
 'cmp r5,#32','bne wait_stopped',
 'movs r1,#0','str.w r1,[r2,#0x104]','dsb sy','ldr.w r1,[r2,#0x108]','cbnz r1,pend',
 'strb r5,[r4]','movs r1,#1','str r1,[r2,#4]','b exit',
 # STOP ages 32..191. Never clear a delayed STOPPED at retry.
 # An END seen earlier may be cleared before IRQ delivery. W165 wedged here.
 # Restart the STOP handshake, never accept a preexisting STOPPED in this state.
 'wait_stopped:','cmp r5,#192','bls stopping','movs r5,#31','strb r5,[r4]','b exit','stopping:','ldr.w r1,[r2,#0x104]','cbnz r1,stopped',
 # Keep probing late recovery every 128 opportunities. No blind busy release.
 'cmp r5,#192','bne advance','movs r5,#64','strb r5,[r4]','b retry',
 'advance:','strb r5,[r4]','cmp r5,#48','beq retry','cmp r5,#64','bne exit',f'bl #{hard:#x}','b release',
 'retry:','dsb sy','ldr.w r1,[r2,#0x108]','cbnz r1,pend',
 'ldr.w r1,[r2,#0x104]','cbnz r1,stopped','movs r1,#1','str r1,[r2,#4]','b exit',
 'stopped:',
 'dsb sy','ldr.w r1,[r2,#0x108]','cbnz r1,pend',
 'movs r0,#7','bl #0xe08047e','movs r1,#0','strb r1,[r6,#1]','strb r1,[r4]',
 'ldr r0,=0x2300bb84','movs r1,#1','bl #0xe0804da','b release',
 'pend:','cmp r5,#192','bls initial','cmp r5,#240','it hs','movhs r5,#208','cmp r5,#208',
 'strb r5,[r4]','bne exit','b request',
 'initial:','movs r1,#192','strb r1,[r4]',
 'request:','ldr.w r1,[r0,#0x100]','tst r1,#32','bne exit',
 'movs r1,#32','str.w r1,[r0,#0x100]','dsb sy','b exit',
 'stock:','.hword 0xf387,0x8810','mov r2,r4','pop.w {r4-r7,r8,lr}',
 'movs r0,#0','ldr r3,=0x2300df68','strb r0,[r2]','b.w #0xe07f06e',
 'release:','.hword 0xf387,0x8810','pop.w {r4-r7,r8,lr}','b.w #0xe07f07c',
 'exit:','.hword 0xf387,0x8810','pop.w {r4-r7,r8,lr}','b.w #0xe07f068','.ltorg']
 if slim284:
  # W284 pool reclaim (equivalent): the two stock-state bytes at
  # 0x2300e1eb must be exactly 6,1; one halfword compare covers
  # both (r0 dead after, flags consumed by the branch). The
  # foreign tail branches through the W280 narrow trampoline.
  i=guard_ops.index('hw_not_bench:')
  assert guard_ops[i:i+5]==['hw_not_bench:','ldr r6,=0x2300e1eb','ldrb r0,[r6]','cmp r0,#6','bne.w stock']
  assert guard_ops[i+5:i+8]==['ldrb r0,[r6,#1]','cmp r0,#1','bne.w stock']
  guard_ops[i:i+8]=['hw_not_bench:','ldr r6,=0x2300e1eb','ldrh r0,[r6]',
                    'cmp.w r0,#0x106','bne.w stock']
  j=guard_ops.index('foreign:')
  assert guard_ops[j:j+2]==['foreign:','b stock']
  guard_ops[j+1]='b stock280'
 if slim280:
  # W280 pool reclaim: the six wide conditional branches to the
  # stock tail all sit before 'foreign:', so route them through
  # a narrow trampoline in the dead spot after its unconditional
  # branch. Same destinations, flags and registers.
  guard_ops=[op.replace('bne.w stock','bne stock280') for op in guard_ops]
  i=guard_ops.index('inspect:')
  guard_ops[i:i]=['stock280:','b.w stock']
 guard=b.code('motion_watch',guard_ops)
 b.branch(0xe07f06a,guard,'motion watchdog')
