"""Bounded W99 native ordinary callback equivalence, phase gate, and stock fallback."""
import ctypes,itertools,json
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from bounded_observer import module as f,build,packet,LAB
from start_observer import BASE
D=f.D;S=f.S;Arm=f.Arm;b,im=build()
ns=dict(f.__dict__)
src=(BASE/'phase_checks.py').read_text(encoding='utf-8-sig').replace('from firmware import *','')
ns['__name__']='phase_checks99';exec(compile(src,'phase_checks99','exec'),ns)
p,v=ns['run_phase'](b,im)
ns=dict(f.__dict__)
src=(BASE/'actual_callback_audit.py').read_text(encoding='utf-8-sig').replace('from firmware import *','')
old="if patched:assert c.u32(D+4)==int(sampled) and c.u32(D+28)==(63 if sampled else 0)+int(n==6) and c.u32(D+32)==int(n==8)"
assert src.count(old)==1
src=src.replace(old,"if patched:assert c.u32(D+4)==int(sampled and armed) and c.u32(D+28)==(63 if sampled else 0)+int(n==6 and armed) and c.u32(D+32)==int(n==8 and armed)")
src=src.replace("if patched:\n   c.stub","if patched:\n   c.stub").replace("for p in (e1.SENSOR_READY,e1.TIMER_READY):c.uc.mem_write(p,b'\\1')","for p in (e1.SENSOR_READY,e1.TIMER_READY):c.uc.mem_write(p,b'\\1')\n   c.put32(D+36,16384 if armed else 0)")
assert 'c.put32(D+36,16384 if armed else 0)' in src
ns['__name__']='callback99';exec(compile(src,'callback99','exec'),ns)
cases=[]
for w,length,status,seed,sampled,armed in itertools.product((0,1),(6,8),(0,1,0x80,0xff),(0,127),(0,1),(0,1)):
 ns['armed']=armed
 a=ns['run'](b,b.image,False,w,length,status,seed,False)
 z=ns['run'](b,im,True,w,length,status,seed,sampled)
 assert a['samples']==z['samples'] and a['sample_state']==z['sample_state'],(w,length,status,seed,sampled,armed,a,z)
 cases.append(dict(wireless=w,length=length,status=status,seed=seed,sampled=sampled,armed=armed,stock_stack=a['depth'],candidate_stack=z['depth']))
fallback=0
with Arm(im,layout=S.LAYOUT) as m:
 m.ends.add(f.M.GROUP1+4)
 for op,cmd in itertools.chain(((0x79,x) for x in range(256) if x not in (0x16,0x96)),((i,0x96) for i in range(256) if i!=0x79)):
  q=bytearray(packet(cmd,0));q[7]=op;m.uc.mem_write(f.M.PACKET,bytes(q))
  for i in range(13):m.setreg('r'+str(i),i+400)
  m.run(f.M.GROUP1)
  assert m.reg('pc')==f.M.GROUP1+4 and m.reg('sp')==S.LAYOUT.stack-24
  assert all(m.reg('r'+str(k))==400+k for k in range(13)),(op,cmd)
  fallback+=1
ns=dict(f.__dict__)
src=(BASE/'checks65.py').read_text(encoding='utf-8-sig').replace('from firmware import *','');ns['__name__']='recipes99';exec(compile(src,'recipes99','exec'),ns)
recipes=ns['recipes'](b,im)
print(json.dumps(dict(model_only=True,physical_tested=False,phase_cases=p,phase_accepted=v,callback_cases=len(cases),max_stock_stack=max(x['stock_stack'] for x in cases),max_default_off_stack=max(x['candidate_stack'] for x in cases if not x['armed']),max_armed_stack=max(x['candidate_stack'] for x in cases if x['armed']),fallback_cases=fallback,recipes=recipes),indent=2))
