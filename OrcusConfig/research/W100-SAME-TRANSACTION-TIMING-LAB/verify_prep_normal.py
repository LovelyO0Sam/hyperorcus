import ctypes,json,itertools,struct
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from preparation_only import module as f,build,LAB
from start_observer import BASE
D=f.D;S=f.S;Arm=f.Arm;b,im=build()
# Control parser exact schema/magic, shared bounds; no peripheral reads/writes.
def packet(op=0x96,action=0,nonce=0x12345678):
 return bytes([0,0,0,8,1,op,0,f.OP])+struct.pack('<IH',nonce,f.MAGIC+action)+bytes(50)
ns=dict(globals());ns['__name__']='control100'
old=(LAB.parent/'W99-PASSIVE-REARM-LAB'/'verify_bounded.py').read_text(encoding='utf-8-sig')
# Reuse ABI tests up to the lifecycle fixture; the old direct START fixture has no W100 stack local.
s=old[old.index('from unicorn import UC_HOOK_MEM_READ'):old.index("for mask in (0,1):\n with Arm(im,layout=S.LAYOUT) as m:")]
exec(compile(s,'control100','exec'),ns)
assert ns['bad']==32
# Stock SPI callback is literally unchanged, yet exercise actual normal input path after patched launch.
ns=dict(f.__dict__);s=(BASE/'actual_callback_audit.py').read_text(encoding='utf-8-sig').replace('from firmware import *','')
s=s.replace("c.put32(D,63 if sampled else 0);c.put32(D+28,63 if sampled else 0)","c.put32(D+36,16384 if armed else 0)")
before="if patched:assert c.u32(D+4)==int(sampled) and c.u32(D+28)==(63 if sampled else 0)+int(n==6) and c.u32(D+32)==int(n==8)"
after="if patched:assert c.u32(D+36)==(16383 if armed else 0) and c.u32(D+28)==int(n==6 and armed) and c.u32(D+32)==int(n==8 and armed) and (c.u32(D+24)>>16)==int(armed and not wireless)"
assert s.count(before)==1;s=s.replace(before,after)
ns['__name__']='callback100';exec(compile(s,'callback100','exec'),ns)
out=[]
for w,n,status,seed,armed in itertools.product((0,1),(6,8),(0,1,128,255),(0,127),(0,1)):
 ns['armed']=armed
 a=ns['run'](b,b.image,False,w,n,status,seed,False)
 z=ns['run'](b,im,True,w,n,status,seed,False)
 assert a['samples']==z['samples'] and a['sample_state']==z['sample_state'],(w,n,status,seed,armed)
 out.append(dict(w=w,n=n,armed=armed,stock=a['depth'],candidate=z['depth']))
# Verify stock IRQ/callback bytes unchanged.
assert not any(0xe06d7a0<=p<0xe06d804 for p in b.changes)
r={}
for name in ('ring','native_rate','checks65'):
 ns=dict(f.__dict__);ns['__name__']='native_'+name
 s=(BASE/(name+'.py')).read_text(encoding='utf-8-sig').replace('from firmware import *','')
 exec(compile(s,name,'exec'),ns)
 r[name]=ns['recipes' if name=='checks65' else name](b,im)
print(json.dumps(dict(model_only=True,physical_tested=False,callback_cases=len(out),unchanged_stock_callback_bytes=True,invalid_control_cases=32,queue=r['ring'],native_rate=r['native_rate'],recipes=r['checks65'],max_callback_stack=max(x['candidate'] for x in out)),indent=2))
