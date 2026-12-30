"""Offline native mode-exit accounting. No device backend."""
from replay import *
from split_timer_replay import spi,rx

def check(candidate):
 _,im,fn,_=candidate;cases=posted=0
 for mode in (1,11,12,13,14,15,16):
  for label,mot,obs,q,amount,expected in [
    ('valid_b7',0x80,0xb7,100,8,True),('valid_bf',0x80,0xbf,255,8,True),
    ('late_valid',0x80,0xb7,95,8,True),('lifted',0x88,0xb7,100,8,False),
    ('quality',0x80,0xb7,94,8,False),('bad_obs',0x80,0,100,8,False),
    ('short',0x80,0xb7,100,7,False),('stationary',0,0xb7,100,8,False)]:
   with Arm(im,layout=S.LAYOUT) as m:
    if mode>=11:m.uc.mem_map(0x5f938000,4096)
    st,sensor=init(m,im,fn,mode);ref(m,st,fn,1 if mode%2 else 3,1)
    steps=[(46,48,2),(50,52,2),(91,92,1)]
    if mode>=13:steps=steps[:2]+[(56,58,0 if (fn.get('conditional_track') or fn.get('passive_probe') and mode in (13,14)) else 2),(74,0,0),(84,0,0)]+steps[2:]
    for t,e,n in steps:
     trigger(m,fn['irq'],st,t)
     if n:complete(m,st,e,n)
    trigger(m,fn['irq'],st,96)
    st['now']=107 if label=='late_valid' else 104
    if label=='late_valid':m.put32(TIMER+0x144,1)
    m.put32(spi+0x70c,amount);m.put32(spi+0x744,amount)
    m.uc.mem_write(rx+4,bytes([mot,obs,0x12,0,0xf0,0xff,q,1]))
    m.put32(spi+0x108,1);m.run(0xe06d7a0)
    want=[bytes.fromhex('01001200f0ff')] if expected else []
    assert st['samples']==want and m.byte(FLAG+16)==1,(mode,label,st['samples'])
    m.run(0xe06d7a0);assert st['samples']==want
    trigger(m,fn['irq'],st,106)
    m.run(fn['service']);m.put32(TIMER+0x304,0x10000);m.run(fn['worker'])
    assert sensor.reg==sensor.initial and not m.byte(FLAG+2) and st['samples']==want,(mode,label)
    posted+=int(expected);cases+=1
 return dict(native_cases=cases,valid_mode_exit_reports=posted,rejected_or_stationary=cases-posted,duplicate_end_replayed=False,all_restored=True,hardware_tested=False)
if __name__=='__main__': print(check(mouse()))
