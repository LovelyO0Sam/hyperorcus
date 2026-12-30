"""W115 terminal poll native differential; no hardware and no updater."""
from firmware import *
import itertools,ctypes
from collections import Counter
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
from unicorn.arm_const import UC_ARM_REG_BASEPRI,UC_ARM_REG_PRIMASK
from phase_spi_tx_init_candidate import setup,spi,rx
k=ctypes.windll.kernel32;k.SetPriorityClass.argtypes=(ctypes.c_void_p,ctypes.c_uint);assert k.SetPriorityClass(ctypes.c_void_p(-1),0x4000)
A=0xe07f0f2;E=0xe07f11e;T=0xe07f182
CAL=0xe07f078
CFG=0xe089fa7
RESTORE=(0xe07ee04,0xe07edcc,0xe07ed94,0xe07ed24,0xe07ecec,0xe07ed5c,0xe07ecb4,0xe07ee48)
def baseline():
 p=LAB.parent/'W113-LAB'/'W113-RELEASE.hex'
 assert sha(p)=='78f588d4780a3f8f0378079b4fffb200c4db71834b3ef9c4b36761fb12b97137'
 return Image(p)
def static(old,new):
 x=Image(LAB.parent/'W112-LAB'/'W112-RELEASE.hex')
 assert x.get(CAL,0x10c)==old.get(CAL,0x10c)
 assert old.mem.keys()==new.mem.keys() and old.entry==new.entry
 changed={p for p in old.mem if old.mem[p]!=new.mem[p]}
 assert changed and changed<=set(range(A,E))|set(range(T,T+2))
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 refs=[];ptr=[];callers=[]
 for base,data in [(old.base,old.data)]+[(dst,old.get(src,n))for src,dst,n in S.LAYOUT.copies]:
  for j in range(len(data)-3):
   t=int.from_bytes(data[j:j+4],'little')&~1
   if A<=t<E:ptr.append((base+j,t))
  for j in range(0,len(data)-3,2):
   h=data[j]|data[j+1]<<8
   if h&0xf800 not in (0xe000,0xf000)and h&0xf000!=0xd000 and h&0xf500!=0xb100:continue
   z=next(d.disasm(data[j:j+4],base+j,1),None)
   if z and z.mnemonic.startswith(('b','cb'))and '#'in z.op_str:
    try:t=int(z.op_str.split('#')[-1],0)&~1
    except ValueError:continue
    if A<=t<E and not A<=z.address<E:refs.append((z.address,t))
    if t==CAL:callers.append(z.address)
 assert not ptr and refs==[(T,0xe07f112)] and callers==[0xe07f278,0xe07f312]
 assert all(new.get(p,2)==old.get(p,2)for p in (0xe07f0de,0xe07f0e6,0xe07f0ee,0xe07f11e))
 return dict(changed_bytes=len(changed),span=[hex(A),hex(E)],success_branch=hex(T),patched_branch_target='0x0e07f11a',native_callers=[hex(p)for p in callers],native_read_helper=hex(S.READ),same_wait_loop=True)
def read_contract(im):
 # Exercise the actual native synchronous SPI read. The two physical bus
 # transactions are stubs; locks, original CS helper calls, return and output
 # mutation are native code. Read failures preserve the caller's byte.
 rows=[]
 for ready,legs in itertools.product(((0,0),(0,1),(1,0),(1,1)),((0,0),(0,1),(1,0),(1,1))):
  with Arm(im,layout=S.LAYOUT)as m:
   setup(m);m.stub(0xe080412,value=0)
   m.put32(0x2300bb80,ready[0]);m.put32(0x2300bb84,ready[1]);out=0x23020000;m.uc.mem_write(out,b'\xa5')
   qs=[]
   def bus(c):
    i=len(qs);qs.append((c.reg('r0'),c.reg('r1'),c.reg('r2')))
    if i==1 and legs[i]:c.uc.mem_write(rx,b'\x80')
    return legs[i]
   m.stub(0xe06da7c,effect=bus)
   result=m.run(S.READ,0x6c,out)
   want=int(bool(all(ready)and all(legs)))
   assert result==want and m.byte(out)==(0x80 if want else 0xa5)
   rows.append((ready,legs,result,len(qs),m.byte(out)))
 return rows
def trial(im,ready=47,terminal=0x80,failed=(),dirty_fail=False,normal=0,boot=False):
 with Arm(im,layout=S.LAYOUT)as m:
  ops=[];wait=[];poll=[];calls=[]
  # Original native regulator/board boundaries are isolated, not actual devices.
  for a in (0xe07eb1c,0xe07ef94,0xe07e2c0,0xe06e6e0,0xe07dc50,0xe0859ec,0xe07e31c):m.stub(a,1)
  def delay(c):wait.append(c.reg('r0'))
  def read(c):
   r=c.reg('r0');a=c.reg('r1')
   if r==108:
    j=len(poll)+1;v=terminal if j==ready else normal
    ok=int(j not in failed)
    before=c.byte(a)
    if ok or dirty_fail:c.uc.mem_write(a,bytes([v]))
    poll.append((j,v,ok,before,c.byte(a)))
   else:
    v=183 if r==21 else 0;ok=1;c.uc.mem_write(a,bytes([v]))
   ops.append(('r',r,c.byte(a),ok))
   return ok
  def write(c):ops.append(('w',c.reg('r0'),c.reg('r1'),1));return 1
  m.stub(0xe087d62,effect=delay);m.stub(S.READ,effect=read);m.stub(S.WRITE,effect=write)
  for i in range(4,12):m.setreg('r'+str(i),0x76540000+i)
  m.uc.reg_write(UC_ARM_REG_BASEPRI,0x20);m.uc.reg_write(UC_ARM_REG_PRIMASK,1)
  result=m.run(0xe07f190,CFG,count=100000)if boot else m.run(CAL,count=100000)
  assert m.reg('sp')==S.LAYOUT.stack and all(m.reg('r'+str(i))==0x76540000+i for i in range(4,12))
  assert m.uc.reg_read(UC_ARM_REG_BASEPRI)==0x20 and m.uc.reg_read(UC_ARM_REG_PRIMASK)==1
  n=len(poll);assert n<=46 and wait.count(1000)==n
  post=[x for x in ops[next(i for i in range(len(ops)-1,-1,-1)if ops[i][:2]==('r',108))+1:]]
  if result:
   assert post[:4]==[('w',34,0,1),('w',85,0,1),('w',64,0,1),('w',104,1,1)]
  else:assert post==[('w',127,20,1),('w',108,0,1),('w',127,0,1)]
  if boot:assert m.byte(0x2300f382)==result
  return dict(status=result,polls=tuple(poll),waits=tuple(wait),ops=tuple(ops),boot_ready=m.byte(0x2300f382)if boot else None)
def chain(im,first,second,plan,modern):
 with Arm(im,layout=S.LAYOUT)as m:
  for p in (0x2300df60,0x2300df64,0x2300df68,0x2300df6c,0x2300df70,0x2300df74,0x2300df78,0x2300df7c,0x2300df80):m.put32(p,0)
  m.uc.mem_write(0x2300f382,b'\1');data=0x23020000;m.uc.mem_write(data,bytes([first,second,1,2,3,4]))
  pending=[];requests=[];bursts=[];polls=[];wait=[];delivered=[]
  def enqueue(c):
   assert c.reg('r0')==0x2300deb8;pending.append(c.u32(c.reg('r1')));return 0
  def dequeue(c):
   delivered.append(pending.pop(0));c.put32(c.reg('r1'),delivered[-1]);return 0
  m.stub(0xe087d84,effect=enqueue);m.stub(0xe07d494,effect=dequeue)
  for a in (0xe07eb1c,0xe07ef94,0xe07e2c0,S.WRITE):m.stub(a,1)
  m.stub(0xe087d62,effect=lambda c:wait.append(c.reg('r0')))
  def rd(c):
   r=c.reg('r0')
   if r==108:polls.append(1)
   c.uc.mem_write(c.reg('r1'),bytes([128 if r==108 and (len(polls)-1)%46+1==plan[len(delivered)-1]else 183 if r==21 else 0]));return 1
  m.stub(S.READ,effect=rd)
  m.stub(0xe06dc34,1,effect=lambda c:bursts.append((c.reg('r0'),c.reg('r1'))))
  for a in RESTORE:m.stub(a,effect=lambda c,fn=a:requests.append(fn))
  m.ends.update([0xe07eaf8,0xe07f4f0]);m.run(0xe07eee0,data,6);m.run(0xe07efbc)
  if first&32 and second in (0xb7,0xbf):
   assert bursts==[(22,6)]and not pending;return dict(result='normal',polls=0,attempts=0)
  assert not bursts and pending==[10]and not m.byte(0x2300f382)
  for i in range(3):
   assert pending==[10];m.run(0xe07f3b0,count=100000)
   if not pending:break
  assert not pending and delivered==[10]*len(delivered)
  threshold=46 if modern else 45
  success=next((i for i,n in enumerate(plan)if n<=threshold),None)
  if success is not None:
   assert len(delivered)==success+1 and m.u32(0x2300df74)==0
   assert tuple(requests)==RESTORE and len(polls)==46*success+plan[success]and m.byte(0x2300f382)
   assert m.reg('pc')==0xe07f4f0;return dict(result='restore',polls=len(polls),attempts=len(delivered),waits=wait.count(1000))
  assert len(delivered)==3 and len(polls)==138 and m.reg('pc')==0xe07eaf8 and not requests
  return dict(result='original_reset_branch',polls=len(polls),attempts=3,waits=wait.count(1000))
def main():
 assert __debug__
 old=baseline();b,new=build()
 rep=static(old,new)
 ro=read_contract(old);rn=read_contract(new);assert ro==rn and len(ro)==16
 # Exact original ordinary 1..45 poll traces, final/over-limit, boot caller.
 n_equal=0;last=[];old_status=[];new_status=[]
 for i in range(1,49):
  a=trial(old,i);c=trial(new,i)
  assert a['status']==int(i<46)and c['status']==int(i<=46)
  if i==46:
   assert a['polls']==c['polls']and a['waits']==c['waits']and len(a['polls'])==46
   last=[a,c]
  else:assert a==c;n_equal+=1
  a=trial(old,i,boot=True);c=trial(new,i,boot=True)
  if i==46:assert a['status']==0 and c['status']==1 and a['waits']==c['waits']and a['polls']==c['polls']
  else:assert a==c
 # Last poll value exhaustive. Exact 0x80 only, all other values remain timeout.
 term=0
 for status in range(256):
  a=trial(old,46,terminal=status);c=trial(new,46,terminal=status)
  assert a['status']==0 and c['status']==int(status==128)and a['waits']==c['waits']and a['polls']==c['polls']
  if status!=128:assert a==c
  term+=1
 # Real READ return0 retains previous byte. Initial/middle/final failed
 # reads and previous invalid output never convert to success.
 failed=0
 for idx,normal,status in itertools.product((1,2,23,45,46),(0,0x7f,0x81,0xff),(0,0x80,0xff)):
  a=trial(old,idx,terminal=status,failed=(idx,),normal=normal);c=trial(new,idx,terminal=status,failed=(idx,),normal=normal)
  assert a==c and c['status']==0 and len(c['polls'])==46
  row=c['polls'][idx-1];assert row[-1]==row[-2] and row[2]==0
  failed+=1
 # Contract-inconsistent diagnostic adversarial data: a failure does not
 # write data in the native implementation. Verify candidate's guard
 # anyway; don't claim this is a stock-reachable stale-success case.
 defensive=trial(new,46,failed=(46,),dirty_fail=True)
 assert defensive['status']==0 and defensive['polls'][-1][-1]==0x80
 # Actual recovery worker & scheduler chain, existing model boundaries.
 counts=Counter();improved=[]
 for plan in itertools.product((1,24,45,46,47),repeat=3):
  a=chain(old,0,0,plan,False);c=chain(new,0,0,plan,True)
  assert c['polls']<=a['polls'] and c['attempts']<=a['attempts']
  counts[(a['result'],c['result'])]+=1
  if a!=c:improved.append(dict(plan=plan,old=a,new=c))
 normal=0
 for first,second in itertools.product((0,32,160,128),(183,191,0,255)):
  p=(24,24,24);a=chain(old,first,second,p,False);c=chain(new,first,second,p,True);assert a==c
  normal+=1
 assert len(improved)>0
 rep.update(native_read_contract_cases=len(ro),single_poll_cases=48,unchanged_single_poll_cases=n_equal,boot_caller_cases=48,terminal_status_cases=term,failed_read_cases=failed,dirty_fail_guard=True,recovery_plans=125,normal_trigger_cases=normal,recovery_outcomes={'->'.join(k):v for k,v in counts.items()},changed_recovery_plans=improved,final_poll=dict(old_state=last[0]['status'],new_state=last[1]['status'],polls=46,nominal_wait_calls=46,original_failure_cleanup=last[0]['ops'][-3:],stock_success_cleanup=last[1]['ops'][-11:]),physical_latency_measured=False,physical_deadline_verified=False,model_only=True,flash=False,device_access=False)
 path=LAB/'W115-OFFLINE-CANDIDATE.hex';b.write(path);chk=Image(path);assert chk.mem==new.mem and chk.entry==old.entry
 rep['candidate_sha256']=sha(path);rep['parent_sha256']=sha(LAB.parent/'W113-LAB'/'W113-RELEASE.hex')
 (LAB/'regression.json').write_text(json.dumps(rep,indent=2)+'\n','utf-8')
 print(json.dumps({k:v for k,v in rep.items()if k!='changed_recovery_plans'},indent=2))
 print('changed full recovery plans',len(improved))
if __name__=='__main__':main()
