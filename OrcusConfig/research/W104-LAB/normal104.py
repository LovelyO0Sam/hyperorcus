import ctypes,itertools,json
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from prep104 import module as f,build,packet,LAB
from start_observer import BASE
from unicorn import UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_PC
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
D=f.D;S=f.S;Arm=f.Arm;e1=f.e1;b,im=build()
dec=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);ipsr={}
for name in ('prep_entry104','prep_start104'):
 a=b.symbols[name];n=next(x['bytes'] for x in b.allocations if x['name']==name)
 for i in dec.disasm(im.get(a,n),a):
  if i.mnemonic=='mrs' and 'ipsr' in i.op_str:ipsr[i.address]=i.op_str.split(', ')[0]
def inject(c):
 def hook(u,a,z,d):
  if a in ipsr:c.setreg(ipsr[a],31);c.uc.reg_write(UC_ARM_REG_PC,(a+4)|1)
 c.uc.hook_add(UC_HOOK_CODE,hook)
# Use original native callback audit with original input payloads; no new callback hook.
ns=dict(f.__dict__);s=(BASE/'actual_callback_audit.py').read_text(encoding='utf-8-sig').replace('from firmware import *','')
s=s.replace("c.put32(D,63 if sampled else 0);c.put32(D+28,63 if sampled else 0)","c.put32(D+36,16384 if armed else 0);inject(c)")
old="if patched:assert c.u32(D+4)==int(sampled) and c.u32(D+28)==(63 if sampled else 0)+int(n==6) and c.u32(D+32)==int(n==8)"
assert s.count(old)==1;s=s.replace(old,"if patched:assert c.u32(D+36)==(16383 if armed else 0) and (c.u32(D+24)>>16)==int(armed and not wireless) and c.u32(D+56)==0")
ns.update(__name__='callback104',inject=inject);exec(compile(s,'callback104','exec'),ns)
callbacks=0
for w,n,status,seed,armed in itertools.product((0,1),(6,8),(0,1,128,255),(0,127),(0,1)):
 ns['armed']=armed
 a=ns['run'](b,b.image,False,w,n,status,seed,False);z=ns['run'](b,im,True,w,n,status,seed,False)
 assert a['samples']==z['samples'] and a['sample_state']==z['sample_state'] and a['depth']==z['depth']
 callbacks+=1
ns=dict(globals());ns['__name__']='control104'
s=(LAB.parent/'W99-PASSIVE-REARM-LAB'/'verify_bounded.py').read_text(encoding='utf-8-sig')
s=s[s.index('from unicorn import UC_HOOK_MEM_READ'):s.index("for mask in (0,1):\n with Arm(im,layout=S.LAYOUT) as m:")]
exec(compile(s,'control104','exec'),ns)
setup104=ns['setup'];rpc=ns['rpc'];good=ns['good'];bad=ns['bad']
for mask in (0,1):
 with Arm(im,layout=S.LAYOUT) as m:
  setup104(m);assert m.u32(D+36)==0 and good(rpc(m,packet(),mask))
  assert good(rpc(m,packet(0x16,1),mask)) and m.u32(D+36)==16384
  m.uc.mem_write(e1.TRANSPORT,b'\1');m.uc.mem_write(e1.SENSOR_READY,b'\0')
  assert good(rpc(m,packet(0x16,2),mask)) and m.u32(D+36)==0 and m.u32(D+56)==0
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
assert not any(0xe06d7a0<=p<0xe06d804 for p in b.changes)
print(json.dumps(dict(model_only=True,physical_tested=False,callback_cases=callbacks,callback_bytes_unchanged=True,invalid_control_cases=bad,lifecycle_cases=2,fallback_cases=fallback,ring=r['ring'],native_rate=r['native_rate'],recipes=r['checks65']),indent=2))

