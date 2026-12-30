import ctypes,sys,json
ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(),0x4000)
sys.path.insert(0,r'D:\code\ViperV4Pro-OpenConfig\OrcusConfig\research\W98-A-SPLIT-PREFLIGHT-LAB')
from split98 import make,init,trigger
from replay import S,Arm,FLAG,TIMER,ref,complete,command
b,im,fn,_=make();out=[]
for t in (0,33,34,35,36,37,38):
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,19);st['now']=t;m.run(fn['sof'],1)
  armed=m.byte(FLAG+12)==1;assert armed==(t<35),(t,armed);assert m.u32(TIMER+0x544)==(38 if armed else 0);out.append(dict(captured=t,armed=armed))
with Arm(im,layout=S.LAYOUT) as m:
 m.uc.mem_map(0x5f938000,4096);st,sensor=init(m,im,fn,19);targets=[]
 for i in range(1,3):
  ref(m,st,fn,1,i);targets.append(m.u32(TIMER+0x544));assert targets[-1]==38
  for t,e,n in ((46,48,2),(54,56,2),(64,0,0),(74,0,0),(84,0,0),(91,92,1),(96,104,8)):
   trigger(m,fn['irq'],st,t)
   if n:complete(m,st,e,n)
  trigger(m,fn['irq'],st,106);assert m.u32(TIMER+0x544)==38
  st['now']=0;m.put32(TIMER+0x140,1);m.run(fn['irq']);m.put32(TIMER+0x140,0)
 assert st['starts']==['c041','c040','16','ff'*8]*2
print(json.dumps(dict(model_only=True,arm_cases=out,rollover_compare=targets),indent=2))


