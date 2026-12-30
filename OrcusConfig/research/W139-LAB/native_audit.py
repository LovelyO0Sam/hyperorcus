import sys,struct,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'W134-LAB'))
from test134 import *
from unicorn import UC_HOOK_CODE
im=Image(LAB/'W134-OFFLINE.hex')
from contextlib import contextmanager
ROOT=Path(__file__).resolve().parent.parent
class Fixture:
 def __init__(self,m,radio=False):
  self.m=m;self.radio=radio;self.fail=False;self.failwheel=False;self.fifo=[];self.attempts=[];self.ctx='main'
  w.configure(m,int(radio),0,1)
  for a in (0xe068c0c,0xe06a0a4,0xe06a0dc,0xe075858,0xe075398,0xe0692dc,0xe06c2c8,0xe06d678):m.stub(a,value=0)
  m.stub(0xe06ffc8,value=int(radio));m.stub(0xe088848,value=0)
  for lit,val in [(0xe072d44,0),(0xe072c3c,1),(0xe06dd70,1),(0xe072c38,0)]:m.uc.mem_write(im.u32(lit),bytes([val]))
  m.put32(0x2300d390,0);m.put32(0x2300d394,0)
  for p,v in ((0x2300e70d,1),(0x2300e6fd,2),(0x2300e711,0),(0x2300e2ac,0),(0x2300e1bb,1)):m.uc.mem_write(p,bytes([v]))
  m.put32(0x2300d3ac,0);m.put32(0x2300d2d0,0);m.put32(0x2300bb8c,0)
  m.put32(0x2300e048,0)
  assert m.u32(0x230069ac)==0xe06bfb5;m.stub(0xe06bfb4,value=0)
  m.run(0xe0855fc,0x2300ba74,0x2300ba9c,10,8)
  self.timer=im.u32(0xe06dd68);m.uc.mem_map(self.timer&~4095,4096)
  def alloc(c):
   ok=not self.fail;self.attempts.append((self.ctx,ok));return 0x23022080+len(self.attempts)*0x40 if ok else 0
  def post(c):
   a=c.reg('r1');assert c.byte(a+4)==8 and c.byte(a+5)==3
   self.fifo.append((3,bytes(c.uc.mem_read(a+6,8))));return 0
  def send(c):
   typ=c.reg('r0');assert typ in (8,9);ok=not self.fail and not(self.failwheel and typ==8)
   self.attempts.append((self.ctx,typ,ok))
   if ok:self.fifo.append((typ,bytes(c.uc.mem_read(c.reg('r1'),8))))
   return int(ok)
  if radio:m.stub(0xe088808,effect=send)
  else:m.stub(0xe07ea68,effect=alloc);m.stub(0xe0857d0,effect=post)
 def call(self,pc,stack,args=(),stop_at=None):
  m=self.m;m.setreg('sp',stack);m.setreg('lr',m.stop|1)
  for i,v in enumerate(args):m.setreg('r'+str(i),v)
  h=None
  if stop_at:
   h=m.uc.hook_add(UC_HOOK_CODE,lambda u,p,n,d:u.emu_stop(),begin=stop_at,end=stop_at)
  m.uc.emu_start(pc|1,m.stop,count=20000)
  if h:m.uc.hook_del(h)
  assert m.reg('pc')==(stop_at or m.stop),hex(m.reg('pc'))
 def wheel_dispatch(self,delta):
  m=self.m; assert abs(delta)==1
  self.ctx='wheel producer'
  m.uc.mem_write(0x23022500,bytes([0x10 if delta>0 else 0x11,0,0,0,0]))
  self.call(0x230027f0,S.LAYOUT.stack-0x24000,(1,1,0,0x23022500))
  assert m.u32(0x2300ba74+32)==1
  dest=m.u32(0x2300ba74+24)
  assert bytes(m.uc.mem_read(dest,10))==bytes([1,1,0,0,0x10 if delta>0 else 0x11,0,0,0,0,0])
 def wheel_run(self,stop_before=None):
  m=self.m;self.ctx='wheel thread'
  if stop_before:self.call(0xe06b18c,S.LAYOUT.stack-0x18000,stop_at=stop_before);return
  seen=[0]
  def hook(u,p,n,d):
   seen[0]+=1
   if seen[0]==2:u.emu_stop()
  h=m.uc.hook_add(UC_HOOK_CODE,hook,begin=0xe06b196,end=0xe06b196)
  m.setreg('sp',S.LAYOUT.stack-0x18000);m.setreg('lr',m.stop|1)
  m.uc.emu_start(0xe06b18d,m.stop,count=20000);m.uc.hook_del(h)
  assert m.reg('pc')==0xe06b196 and m.u32(0x2300ba74+32)==0
 def wheel_finish(self,pc):
  m=self.m;self.ctx='wheel thread'
  h=m.uc.hook_add(UC_HOOK_CODE,lambda u,p,n,d:u.emu_stop(),begin=0xe06b196,end=0xe06b196)
  m.uc.emu_start(pc|1,m.stop,count=20000);m.uc.hook_del(h)
  assert m.reg('pc')==0xe06b196
 def irq(self):
  self.ctx='timer'
  self.m.put32(self.timer+0x140,1)
  self.call(0xe06dce8,S.LAYOUT.stack-0x10000)
 def info(self):
  s=sum((v[3]if self.radio else v[1]) if (v[3]if self.radio else v[1])<128 else (v[3]if self.radio else v[1])-256 for k,v in self.fifo if not self.radio or k==8)
  pending=self.m.byte(0x2300e711);pending=pending if pending<128 else pending-256
  return s,pending,self.m.u32(0x2300d3ac),[(k,v.hex())for k,v in self.fifo],self.attempts
def case(report=True,radio=False,d=(1,1),fail=False,early=False):
 with Arm(im,layout=S.LAYOUT)as m:
  f=Fixture(m,radio);f.wheel_dispatch(d[0]);f.wheel_run()
  assert f.info()[1:3]==(d[0],2)
  if report:
   q.produce(m,bytes([0xa0,0xb7])+struct.pack('<hh',5,7))
   point=(0xe072f5c if early else 0xe072f6e)if radio else (0xe07301c if early else 0xe073042)
   f.ctx='motion'
   f.call(q.THREAD,S.LAYOUT.stack,stop_at=point)
   assert m.uc.reg_read(UC_ARM_REG_BASEPRI)==0 and m.uc.reg_read(UC_ARM_REG_PRIMASK)==0
   ctx=m.uc.context_save();f.wheel_dispatch(d[1]);f.wheel_run();m.uc.context_restore(ctx)
   f.ctx='motion';f.fail=fail and not radio;f.failwheel=fail and radio
   m.ends.add(w.END)
   m.uc.emu_start(point|1,m.stop,count=20000)
   assert m.reg('pc')==w.END
   f.fail=f.failwheel=False
   f.irq()
  else:
   # Timer interrupts real wheel thread between load and increment.
   f.wheel_dispatch(d[1]);point=0xe06b22e if d[1]>0 else 0xe06b24e
   f.wheel_run(point)
   assert m.uc.reg_read(UC_ARM_REG_BASEPRI)==0 and m.uc.reg_read(UC_ARM_REG_PRIMASK)==0
   ctx=m.uc.context_save();f.irq();m.uc.context_restore(ctx);f.wheel_finish(point);f.irq()
  total,pending,flag,records,attempts=f.info()
  expected=sum(d)
  known=(expected if fail or early else d[0]) if report else expected+d[0]
  assert total==known and pending==0 and flag&2==0
  return dict(report=report,wireless=radio,delta=d,failed_first_report=fail,before_snapshot=early,
    expected=expected,accepted_total=total,pending=pending,flags=flag,
    published_records=records,accepted_attempts=attempts,synthetic_point=hex(point))
def priority():
 rows=[]
 for name,start,tcb,entry,want in [('wheel/button event',0xe06c174,0x2300a400,0xe06b18d,2),('macro',0xe06fec0,0x2300a7f8,0xe06fea5,6),('motion',0xe07f244,0x2300b808,0xe07ef65,6)]:
  with Arm(im,layout=S.LAYOUT)as m:
   created=[]
   def hook(u,p,n,d):
    if p==0xe07dbd0:created.append((m.reg('r0'),m.reg('r3'),m.u32(m.reg('sp')+0xc)))
   m.add_hook(UC_HOOK_CODE,hook);m.ends.add(0xe07dbfa)
   m.run(start)
   assert created==[(tcb,entry,want)] and m.byte(tcb+14)==want
   rows.append(dict(name=name,tcb=hex(tcb),entry=hex(entry),priority=m.byte(tcb+14)))
 return rows
def button_fixture(radio):
 from phase_hid_record_init_candidate import reset_queue,SPECS
 with Arm(im,layout=S.LAYOUT)as m:
  f=Fixture(m,radio);m.put32(0x2300d3a8,0);m.put32(0x2300d2cc,0)
  reset_queue(m,SPECS['mouse']['queue'],0,0,25,3)
  packets=[]
  def direct(c):
   if radio:n=c.reg('r0');p=c.reg('r1');count=8
   else:p=c.reg('r0');n=c.reg('r1');count=n
   packets.append(('direct',n,bytes(c.uc.mem_read(p,count)).hex()));return 1
  def queued(c):
   a=c.reg('r1');n,k=m.byte(a+4),m.byte(a+5);packets.append(('queued',k,bytes(c.uc.mem_read(a+6,n)).hex()));return 0
  m.stub(0xe0857d0,effect=queued)
  if radio:m.stub(0x23003fd0,effect=direct);m.stub(0x23003f48,value=0)
  else:m.stub(0xe06ea84,effect=direct)
  rows=[]
  for k in range(1,6):
   for v in (1,0):
    m.uc.mem_write(0x23022500,bytes([k,0,0,0,0]))
    f.call(0x230027f0,S.LAYOUT.stack-0x24000,(1,v,k,0x23022500))
    mask=(1<<(k-1)) if v else 0
    assert m.u32(0x2300d3a8)==mask
    path,kind,raw=packets[-1];data=bytes.fromhex(raw)
    if radio:assert path=='direct' and kind==7 and data[2]==mask
    elif v:assert path=='direct' and kind==8 and data[0]==mask
    else:assert path=='queued' and kind==2 and data==b'\0'
    rows.append(dict(wireless=radio,key=k,pressed=bool(v),native_state=mask,path=path,report_kind=kind))
  return rows
def token_reset():
 # Evaluate only current W134 RAM token semantics. Proposed extra bit is
 # a synthetic marker, not a real owner or request to modify W134.
 rows=[]
 for p,after in ((0xe07f1aa,128),(0xe07f212,0),(0xe07f7fc,128),(0xe07f87a,0)):
  with Arm(im,layout=S.LAYOUT)as m:
   m.ends.add(p+4)
   m.uc.mem_write(q.SAMPLE,b'\x44\x62')
   m.run(p,0xe089fa7)
   assert m.byte(q.SAMPLE)==after and m.byte(q.SAMPLE+1)==0x62
   rows.append(dict(existing_reset_hook=hex(p),before=0x44,after=after,adjacent_byte_unchanged=True))
 return rows
def main():
 import json,hashlib
 out=Path(__file__).resolve().parent
 assert hashlib.sha256((out.parent/'W134-LAB'/'W134-OFFLINE.hex').read_bytes()).hexdigest()=='345e7f4c8359bb689df257109a282a0c5b4edbb2323d905c3e79ef5aeb606620'
 assert im.u32(0xe0676c8)==0xe06dce9
 rows=[]
 for radio in (False,True):
  for d in ((1,1),(1,-1),(-1,-1),(-1,1)):
   for report,fail,early in ((True,False,False),(True,False,True),(True,True,False),(False,False,False)):
    rows.append(case(report,radio,d,fail,early))
 result={'offline_only':True,'physical_device_access':False,'firmware_generated':False,
  'actual_measured_irq_timing':False,'native_priorities':priority(),'wheel_cases':rows,
  'button_dispatch':button_fixture(False)+button_fixture(True),'token_reset':token_reset(),
  'counts':{'native_wheel_cases':len(rows),'lost_after_snapshot':sum(x['report'] and x['expected']!=x['accepted_total'] for x in rows),
            'stale_increment_duplicate':sum(not x['report'] and x['expected']!=x['accepted_total']for x in rows),
            'other_success_controls':sum(x['expected']==x['accepted_total']for x in rows),
            'native_button_transitions':20,'token_reset_paths':4},
  'limitations':['synthetic event mapping, no physical encoder sampling','forced nested IRQ and preemption, not measured incidence',
     'wired alloc/FIFO and direct USB submit mocked; actual normal packet creation and wheel event queue native',
     'wireless accept mocked; receiver/host/ACK not measured','token high bit test does not assert reset can preempt worker']}
 print(json.dumps(result['counts'],indent=2));print(result['native_priorities'])
 if '--save' in sys.argv:(out/'native-results.json').write_text(json.dumps(result,indent=2),encoding='utf8')
if __name__=='__main__':main()
