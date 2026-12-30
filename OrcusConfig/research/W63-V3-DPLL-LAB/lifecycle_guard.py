"""W49 native Thumb timer, completion, RF invalidation, worker and status replay."""
from sof_preempt_guard import *
from wired_period_guard import tick

def check(c):
 b,im,fn,_=c
 cases=faults=0
 for mode,u,budget,loss in itertools.product((15,16),(24,26),range(4),(0,50,52,58,106)):
  with Arm(im,layout=S.LAYOUT) as m:
   m.uc.mem_map(0x5f938000,4096)
   st,sensor=init(m,im,fn,mode)
   assert sensor.reg[7,0x42]==25 and sensor.initial[7,0x42]!=25
   for i,states in enumerate(((u,128,129,130,131),(131,132,133,134,25),(25,25,25,25,25))):
    ref(m,st,fn,1 if mode==15 else 3,i+1)
    if i==0:
     for k,v in {91:u,90:budget*32+u,77:1,63:0,62:0,85:1,76:64,80:64}.items():byte(m,FLAG+k,v)
    elif i==1:
     for k,v in {77:0,63:16,62:20,85:0,35:1}.items():byte(m,FLAG+k,v)
     m.put32(TIMER+0x540,126)
    else:
     byte(m,FLAG+35,0);m.put32(TIMER+0x540,125)
    if i<2:byte(m,FLAG+89,15)
    pos=len(st['starts']);samples=len(st['samples'])
    def observe(t,expected):
     if t==loss and mode==16:
      m.setreg('r4',FLAG);m.run(b.symbols['w29_rf_invalidate'])
     assert m.byte(FLAG+91)==expected,(mode,i,t,states,m.byte(FLAG+91))
    trigger(m,fn['irq'],st,46);complete(m,st,48,2);observe(48,states[0])
    trigger(m,fn['irq'],st,50);observe(50,states[1])
    complete(m,st,52,2);observe(52,states[2])
    for t,e,n in [(56,58,2 if i<2 else 0),(74,0,0),(84,0,0),(91,92,1),(96,104,8),(106,0,0)]:
     m.put32(0x5f93800c,int(t in (56,74,106))<<8)
     trigger(m,fn['irq'],st,t)
     if n:complete(m,st,e,n)
     if t==56:observe(58,states[3])
    observe(106,states[4])
    assert not m.byte(FLAG+16) and len(st['samples'])==samples+1
    assert st['starts'][pos:]==['c041']+(['c2%02x'%(u if i==0 else 25)] if i<2 else [])+['c040','16','ff'*8]
    status=command(m,fn)
    assert status[51]==states[4] and status[50]>>5==budget+1 and status[49]==0,(mode,i,status[48:])
    if i==2:assert status[50]&31==int(mode==15)
    assert status[52:]==bytes([int(u==24),0,int(u==26),0])
    tick(m,st,fn)
   stop(m,fn,sensor);cases+=1
 for mode,u,restore,mask in itertools.product((15,16),(24,26),(False,True),(0,1)):
  for t,kind in [(t,k) for t in (46,50,56) for k in ('missing','short','reject','late')]+[(106,'late')]:
   with Arm(im,layout=S.LAYOUT) as m:
    m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,mode)
    ref(m,st,fn,1 if mode==15 else 3,1)
    for k,v in {91:131 if restore else u,90:u,77:1,63:0,62:0,85:1,76:64,80:64}.items():byte(m,FLAG+k,v)
    m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
    # Model the worst case: even an unacknowledged U write can take effect.
    if restore:sensor.reg[7,0x42]=u
    for now,e,n in [(46,48,2),(50,52,2),(56,58,2),(74,0,0),(84,0,0),(91,92,1),(96,104,8),(106,0,0)]:
     if now==t and kind=='reject':m.stub(0xe06dc34,value=0)
     trigger(m,fn['irq'],st,now+3 if now==t and kind=='late' else now)
     if m.byte(FLAG+16):break
     if now==50:sensor.reg[7,0x42]=25 if restore else u
     if n and not(now==t and kind=='missing'):complete(m,st,e,n-1 if now==t and kind=='short' else n)
     if m.byte(FLAG+16):break
    if m.byte(FLAG+12):trigger(m,fn['irq'],st,m.u32(TIMER+0x544))
    assert m.byte(FLAG+16) and not m.byte(FLAG+12),(t,kind)
    if kind=='missing':complete(m,st,st['now']+1,2)
    finish(m,st,fn,sensor,t,False)
    assert sensor.bank==0 and not m.byte(FLAG) and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
    faults+=1
 return dict(three_frame_cycles=cases,snapshot_faults=faults,physical_verified=False)
if __name__=='__main__':print(check(mouse()))
