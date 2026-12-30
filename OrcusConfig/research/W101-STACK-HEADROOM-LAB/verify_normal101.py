"""Verify stock actual launch/callback equivalence and control on W101.
Core register values injected; no device access."""
import ctypes,itertools,json,struct
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from stack_probe101 import module as f,build,packet,LAB
from start_observer import BASE
from unicorn import UC_HOOK_CODE,UC_HOOK_MEM_WRITE
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
from minimal_build_replay import setup,spi,rx,tx,motion
D=f.D;S=f.S;Arm=f.Arm;e1=f.e1;b,im=build()
address=b.symbols['stack_entry101'];size=next(x['bytes'] for x in b.allocations if x['name']=='stack_entry101')
dec=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
special={}
for i in dec.disasm(im.get(address,size),address):
 if i.mnemonic=='mrs':
  reg,kind=i.op_str.split(', ')
  if kind in ('ipsr','control','msplim','psplim'):special[i.address]=(reg,kind)
from unicorn.arm_const import UC_ARM_REG_PC
def injected(c,ctx):
 limit=S.LAYOUT.stack-816
 values={'ipsr':31 if ctx==1 else 0,'control':2 if ctx==4 else 0,'msplim':limit,'psplim':limit}
 def hook(u,a,z,d):
  if a in special:
   reg,kind=special[a];c.setreg(reg,values[kind]);c.uc.reg_write(UC_ARM_REG_PC,(a+4)|1)
 return c.uc.hook_add(UC_HOOK_CODE,hook)
def trial(image,patched,n,budget,wireless,busy,ctx):
 with Arm(image,layout=S.LAYOUT) as c:
  setup(c,init=True);assert c.run(0xe06d820)==1
  c.uc.mem_write(motion.TRANSPORT,bytes([wireless]));c.uc.mem_write(0x2300e1f1,bytes([busy]))
  if patched:
   c.stub(0xe0745bc,1);c.run(b.symbols['init65'],2);c.put32(D+36,budget);injected(c,ctx)
  trace=[];stack=[]
  c.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:trace.append((p,z,v)) if 0x40000000<=p<0x60000000 else None)
  c.uc.hook_add(UC_HOOK_CODE,lambda u,a,z,d:stack.append(c.reg('sp')))
  regs={f'r{k}':0x900+k for k in range(4,12)}
  for k,v in regs.items():c.setreg(k,v)
  ret=c.run(0xe06dc34,0x16,n)
  assert c.reg('sp')==S.LAYOUT.stack and all(c.reg(k)==v for k,v in regs.items())
  if patched:
   assert c.u32(D+36)==budget-int(bool(budget))
   assert c.u32(D+4)==int(budget==16)
   if budget==16:assert c.u32(D+40)==784
  return ret,trace,S.LAYOUT.stack-min(stack)
out=[]
for n,budget,w,busy,ctx in itertools.product((6,8),(0,15,16),(0,1),(0,1),(1,2,4)):
 a=trial(b.image,False,n,budget,w,busy,ctx);z=trial(im,True,n,budget,w,busy,ctx)
 assert a==z,(n,budget,w,busy,ctx,a,z)
 out.append(a)
# Preserve true native callback output, exercise actual patched launch under armed state.
ns=dict(f.__dict__);s=(BASE/'actual_callback_audit.py').read_text(encoding='utf-8-sig').replace('from firmware import *','')
s=s.replace("c.put32(D,63 if sampled else 0);c.put32(D+28,63 if sampled else 0)","c.put32(D+36,16 if armed else 0);injected(c,1)")
old="if patched:assert c.u32(D+4)==int(sampled) and c.u32(D+28)==(63 if sampled else 0)+int(n==6) and c.u32(D+32)==int(n==8)"
assert s.count(old)==1;s=s.replace(old,"if patched:assert c.u32(D+4)==int(armed) and c.u32(D+36)==(15 if armed else 0)")
ns.update(__name__='callback101',injected=injected);exec(compile(s,'callback101','exec'),ns)
callbacks=0
for w,n,status,seed,armed in itertools.product((0,1),(6,8),(0,1,128,255),(0,127),(0,1)):
 ns['armed']=armed
 a=ns['run'](b,b.image,False,w,n,status,seed,False);z=ns['run'](b,im,True,w,n,status,seed,False)
 assert a['samples']==z['samples'] and a['sample_state']==z['sample_state'] and a['depth']==z['depth']
 callbacks+=1
# Existing control/RAM-only tests adapted to exact schema.
ns=dict(globals());ns['__name__']='control101'
s=(LAB.parent/'W99-PASSIVE-REARM-LAB'/'verify_bounded.py').read_text(encoding='utf-8-sig')
s=s[s.index('from unicorn import UC_HOOK_MEM_READ'):s.index("for mask in (0,1):\n with Arm(im,layout=S.LAYOUT) as m:")]
exec(compile(s,'control101','exec'),ns)
setup101=ns['setup'];rpc=ns['rpc'];good=ns['good'];bad=ns['bad']
for mask in (0,1):
 with Arm(im,layout=S.LAYOUT) as m:
  setup101(m);assert m.u32(D+36)==0 and good(rpc(m,packet(),mask))
  assert good(rpc(m,packet(0x16,1),mask)) and m.u32(D+36)==16384
  m.uc.mem_write(e1.TRANSPORT,b'\1');m.uc.mem_write(e1.SENSOR_READY,b'\0')
  assert good(rpc(m,packet(0x16,2),mask)) and m.u32(D+36)==0
fallback=0
with Arm(im,layout=S.LAYOUT) as m:
 m.ends.add(f.M.GROUP1+4)
 for op,cmd in list((0x79,x) for x in range(256) if x not in (0x16,0x96))+list((i,0x96) for i in range(256) if i!=0x79):
  q=bytearray(packet(cmd,0));q[7]=op;m.uc.mem_write(f.M.PACKET,bytes(q))
  for i in range(13):m.setreg('r'+str(i),i+400)
  m.run(f.M.GROUP1)
  assert m.reg('pc')==f.M.GROUP1+4 and m.reg('sp')==S.LAYOUT.stack-24
  assert all(m.reg('r'+str(k))==400+k for k in range(13));fallback+=1
r={}
for name in ('ring','native_rate','checks65'):
 ns=dict(f.__dict__);ns['__name__']='native_'+name
 s=(BASE/(name+'.py')).read_text(encoding='utf-8-sig').replace('from firmware import *','')
 exec(compile(s,name,'exec'),ns)
 r[name]=ns['recipes' if name=='checks65' else name](b,im)
assert not any(0xe06d7a0<=p<0xe06d804 or 0xe06dcb8<=p<0xe06dcbe for p in b.changes)
print(json.dumps(dict(model_only=True,physical_tested=False,core_register_values_injected=True,launch_cases=len(out),stack_equal_at_launch=True,max_stack=max(v[2] for v in out),native_mmio_equal=True,callback_cases=callbacks,invalid_control_cases=bad,lifecycle_cases=2,fallback_cases=fallback,ring=r['ring'],native_rate=r['native_rate'],recipes=r['checks65']),indent=2))
