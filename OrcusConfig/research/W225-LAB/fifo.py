"""Private motion-only Thumb paths. No edits to common kernel code."""
from pair import assemble
def patch(b,q,drain=False,slim277=False,reclaim_bytes=64):
 assert q.SAMPLE==0x2300e04c and q.Q==0x2300de70 and q.BUF==0x2300de98
 assert b.image.get(q.THREAD,36)==q.OLD_THREAD
 extra=set()
 def edit(p,n,ops):
  raw=assemble(ops,p)
  assert len(raw)==n,(hex(p),raw.hex(),n)
  b.edit(p,raw,'W134 motion snapshot')
  extra.update(range(p,p+n))
 def clone(name,start,end,ops):
  # Verbatim PC-independent stock prologue including the original lock.
  prefix=b.image.get(start,end-start)
  a=b.pools[0][0]
  assert not a%4
  addr=b.alloc(name,prefix+assemble(ops,a+len(prefix)),4)
  assert a==addr
  return addr
 # Sample[0] is a sticky handoff token, 0 invalid, 4..7 accepted, 128 resetting.
 # Sample[2:6] holds one nibble per aligned slot, indexed by low address bits.
 # Put's direct path resumes before native wait-list unlink and four-byte copy.
 latch=['ldr r1,=0x2300e04c','ldrb r2,[r1]','cmp r2,#128','beq blocked','strb r3,[r1]','blocked:']
 put=clone('putXY',0xe07d418,0xe07d438,[
   'cmp r1,#8','bne abnormal','cmp r0,r1','blo room','bhi abnormal',
   # Equal count and capacity: recycle exactly the oldest slot under BASEPRI.
   'ldr r2,[r4,#24]','ldr r3,[r4,#28]','cmp r2,r3','bne abnormal',
   # Full ring. Only merge into the immediately preceding active XY slot.
   # Both signed sums must fit before either axis is stored.
   'ldr r1,=0x2300de98','subs r3,r2,r1','cmp r3,#28','bhi abnormal',
   'tst r3,#3','bne abnormal','subs r3,#4','and r3,r3,#28','add r1,r3',
   'ldrb r3,[r6,#-4]','cmp r3,#5','bne recycle',
   'and r3,r1,#28','ldr r0,=0x2300e048','ldr r0,[r0]','lsrs r0,r3',
   'and r0,r0,#15','cmp r0,#5','bne recycle',
   'ldrsh r0,[r1]','ldrsh r3,[r6]','adds r0,r3','sxth r3,r0','cmp r0,r3','bne recycle',
   'ldrsh r5,[r1,#2]','ldrsh r3,[r6,#2]','adds r5,r3','sxth r3,r5','cmp r5,r3','bne recycle',
   'strh r0,[r1]','strh r5,[r1,#2]','b finish',
   'recycle:','movs r0,#8','adds r2,#4','ldr r3,[r4,#20]','cmp r2,r3','it eq','ldreq r2,[r4,#16]',
   'str r2,[r4,#24]','subs r0,#1','str r0,[r4,#32]','b ring',
   'abnormal:','finish:','movs r0,#0','b.w #0xe07d49a','room:','ldr r5,[r4]','cmp r5,r4','beq ring','cbz r5,ring',
   'ldrb r3,[r6,#-4]',*latch,'b.w #0xe07d442',
   'ring:','ldr r0,[r4,#28]','ldr r1,[r6]','str r1,[r0]',
   'and r0,r0,#28','ldr r1,=0x2300e048','ldr r2,[r1]',
   'movs r3,#15','lsls r3,r0','bics r2,r3','ldrb r3,[r6,#-4]',
   'lsls r3,r0','orrs r2,r3','str r2,[r1]','b.w #0xe07d480','.ltorg'])
 if drain:
  # W276 worker drain-merge: still under the stock BASEPRI lock,
  # after popping the first slot, merge contiguous same-token
  # backlog slots into the destination XY (ssat per axis, same
  # bound as the depth-2 merge) so a stalled worker emits one
  # report instead of a back-to-back burst. Armed only (HW state
  # 3); token/lift change stops; merged extras counted HW+140.
  # Read pointer is left on the last merged slot and count
  # decremented per extra, so the stock tail at 0xe07d4f2
  # advances past it and decrements once more, exactly as for a
  # single pop. r7 (queue+8, needed by the tail wake path) holds
  # the token-nibble base during the loop and is restored at
  # done; lr is scratch (return address is on the stack).
  # W277: latch through r7+4 (SAMPLE = nibble word + 4); r7 is
  # restored at done either way, so the extra early load is inert
  # on the disarmed path and saves the latch base load + literal.
  latch277=['ldrb r2,[r7,#4]','cmp r2,#128','beq blocked','strb r3,[r7,#4]','blocked:']
  get_ops=[
   'bne queued','b.w #0xe07d560','queued:','ldr r1,[r4,#24]','ldr r2,[r1]','str r2,[r0]',
   'and r1,r1,#28','ldr r7,=0x2300e048','ldr r3,[r7]','lsrs r3,r1','and r3,r3,#15',
   *(latch277 if slim277 else latch),
   'ldr r12,=0x23024000','ldrb r1,[r12]','cmp r1,#3','bne done',
   'drain:','ldr r1,[r4,#0x20]','cmp r1,#1','bls done',
   'ldr r1,[r4,#0x18]','adds r1,#4','ldr r2,[r4,#0x14]','cmp r1,r2',
   'it eq','ldreq r1,[r4,#0x10]',
   'and r2,r1,#28','ldr r5,[r7]','lsrs r5,r2','and r5,r5,#15','cmp r5,r3','bne done',
   'movs r2,#2',
   'axis:','ldrsh r5,[r0,r2]','ldrsh.w lr,[r1,r2]','adds r5,lr',
   'ssat r5,#16,r5','strh r5,[r0,r2]','subs r2,#2','bpl axis',
   'str r1,[r4,#0x18]','ldr r2,[r4,#0x20]','subs r2,#1','str r2,[r4,#0x20]',
   'ldrh.w r2,[r12,#140]','adds r2,#1','strh.w r2,[r12,#140]',
   'b drain',
   'done:','add.w r7,r4,#8','b.w #0xe07d4f2','.ltorg']
 else:
  get_ops=[
   'bne queued','b.w #0xe07d560','queued:','ldr r1,[r4,#24]','ldr r2,[r1]','str r2,[r0]',
   'and r1,r1,#28','ldr r3,=0x2300e048','ldr r3,[r3]','lsrs r3,r1','and r3,r3,#15',
   *latch,'b.w #0xe07d4f2','.ltorg']
 get=clone('getXY',0xe07d4cc,0xe07d4e8,get_ops)
 # Capture callback before the final token load. A subsequent producer cannot
 # change the in-flight XY or token until this worker waits again.
 # W223: force the sample lift byte passed to the native callback to 0. W2xx
 # handles lift pausing itself; feeding lift=1 to the stock callback enters its
 # lift state machine (0xE06A0A4, semaphore give / scheduler switch), which in
 # the custom worker path was observed to stop all further motion delivery while
 # button/wheel reporting continued. Lift state is still tracked in the token
 # nibble and HW+0x6a for pulse pausing; only the stock callback handoff is masked.
 dispatch=b.code('dispatch',['ldr r3,[r5]','cbz r3,done','ldr r1,=0x2300e04c','ldrb r2,[r1]',
    'lsrs r1,r2,#2','cmp r1,#1','bne done','and r1,r2,#1','strb r1,[r0]',
    'movs r2,#0','strb r2,[r0,#1]','ldr r1,=0x2302406c','ldr r2,[r1]','adds r2,#1','str r2,[r1]','bx r3','done:','bx lr','.ltorg'])
 for p,name,ops in [(0xe07f834,'block',['movs r3,#128','strb r3,[r2]','ldr.w r3,[r0,#9]']),
                    (0xe07f8b2,'clear',['movs r3,#0','strb r3,[r2]','movs r1,#64','movs r0,#91'])]:
  a=b.code(name,['ldr r2,=0x2300e04c',*ops,'bx lr','.ltorg'])
  edit(p,4,[f'bl #{a:#x}'])
  if name=='block':
   edit(0xe07f1e2,4,[f'bl #{a:#x}'])
 # Boot or fresh queue initialization also invalidates any prior handoff.
 boot=b.code('boot',['movs r6,#0','movs r7,#0','ldr r2,=0x2300e04c','strb r6,[r2]','bx lr','.ltorg'])
 edit(0xe07f24a,4,[f'bl #{boot:#x}'])
 # Use the original 8 local bytes; leave the callback check and retry intact.
 edit(0xe07ef42,30,['lsrs r1,r2,#7','ubfx r2,r2,#3,#1','orr.w r1,r1,r2,lsl #1',
    'adds r1,#4','str r1,[sp]','ldrh r1,[r4,#2]','ldrh r2,[r4,#4]',
    'orr.w r1,r1,r2,lsl #16','str r1,[sp,#4]','ldr r3,[pc,#0x38]','ldr r3,[r3]','cbz r3,#0xe07ef72'])

 edit(0xe07ef62,2,['nop'])
 edit(0xe07ef6c,4,[f'bl #{put:#x}'])
 edit(q.THREAD,28,['push {r0,r1,r4,r5,r6,lr}','ldr r6,[pc,#0x20]','ldr r5,[pc,#0x20]','wait:',
    'mov.w r3,#-1','mov r2,r3','mov r0,r6','add r1,sp,#4',f'bl #{get:#x}',
    'cmp r0,#0','bne wait','add.w r0,sp,#2', ])
 # W202 installs the worker callback wrapper at +28 after allocating the SPI routines.
 edit(q.THREAD+32,4,['nop',f'b #{q.THREAD+6:#x}'])
 if drain:
  # Reserve contiguous fragments for hw_start (46B) and
  # hw167_body (48B); install_hw releases each slice first.
  b.body_reserve276=b.alloc('body_reserve276',bytes(94),2)
  for _a in range(b.body_reserve276,b.body_reserve276+94):
   b.changes.pop(_a,None); b.reasons.pop(_a,None)
 if slim277:
  # W277 reclaim reserve: held until after the last allocation
  # (firmware87 releases it) so reclaimed space stays contiguous.
  b.reclaim_bytes277=reclaim_bytes
  b.reclaim_reserve277=b.alloc('reclaim_reserve277',
                              bytes(b.reclaim_bytes277),2)
  for _a in range(b.reclaim_reserve277,
                  b.reclaim_reserve277+b.reclaim_bytes277):
   b.changes.pop(_a,None); b.reasons.pop(_a,None)
 return extra


