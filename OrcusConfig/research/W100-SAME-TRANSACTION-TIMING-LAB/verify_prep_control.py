import ctypes,json,struct
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
from preparation_only import module as f,build,LAB
D=f.D;S=f.S;Arm=f.Arm;b,im=build()
def packet(op=0x96,action=0,nonce=0x12345678):
 return bytes([0,0,0,8,1,op,0,f.OP])+struct.pack('<IH',nonce,f.MAGIC+action)+bytes(50)
ns=dict(globals());ns['__name__']='control100'
s=(LAB.parent/'W99-PASSIVE-REARM-LAB'/'verify_bounded.py').read_text(encoding='utf-8-sig')
s=s[s.index('from unicorn import UC_HOOK_MEM_READ'):s.index("for mask in (0,1):\n with Arm(im,layout=S.LAYOUT) as m:")]
exec(compile(s,'control100','exec'),ns)
setup=ns['setup'];rpc=ns['rpc'];good=ns['good']
for mask in (0,1):
 with Arm(im,layout=S.LAYOUT) as m:
  setup(m);assert m.u32(D+36)==0 and good(rpc(m,packet(),mask))
  assert good(rpc(m,packet(0x16,1),mask)) and m.u32(D+36)==16384
  m.uc.mem_write(f.e1.TRANSPORT,b'\1');m.uc.mem_write(f.e1.SENSOR_READY,b'\0')
  assert good(rpc(m,packet(0x16,2),mask)) and m.u32(D+36)==0
fallback=0
with Arm(im,layout=S.LAYOUT) as m:
 m.ends.add(f.M.GROUP1+4)
 for op,cmd in list((0x79,x) for x in range(256) if x not in (0x16,0x96))+list((i,0x96) for i in range(256) if i!=0x79):
  q=bytearray(packet(cmd,0));q[7]=op;m.uc.mem_write(f.M.PACKET,bytes(q))
  for i in range(13):m.setreg('r'+str(i),i+400)
  m.run(f.M.GROUP1)
  assert m.reg('pc')==f.M.GROUP1+4 and m.reg('sp')==S.LAYOUT.stack-24
  assert all(m.reg('r'+str(k))==400+k for k in range(13))
  fallback+=1
print(json.dumps(dict(model_only=True,valid_lifecycle_cases=2,invalid_control_cases=ns['bad'],fallback=fallback,no_control_mmio=True),indent=2))
