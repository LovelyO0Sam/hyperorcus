"""Experimental native W15 SPI byte preparation in Unicorn only.
The RAM trampoline is intentionally not placed into any device image.
No hardware access, no device firmware output.
"""
from pathlib import Path
import sys,struct,itertools,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'W16-WIRED-OFFLINE'))
from replay_w15 import load_baseline,Arm,S,setup,motion,spi,rx,tx,M
from superlamzu.common import assemble
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
SCR=0x23022000;GATE=0x23022300;CB=0x23022200;SITE=0xe06dc8c
# Explicit lab-only command selectors. Native read commands remain untouched.
RAW=assemble([f'ldr r0,={GATE:#x}','ldrb r0,[r0]','cbz r0,native',f'ldr r0,={motion.TRANSPORT:#x}','ldrb r0,[r0]','cbnz r0,native','cmp r4,#1','bne readtest','movw r0,#0x41c0','cmp r6,r0','beq ctrl','movw r0,#0x40c0','cmp r6,r0','bne native','ctrl:','strh r6,[r3]','ldr.w pc,=0xe06dc9d','readtest:','cmp r4,#8','bne native','movw r0,#0x1616','cmp r6,r0','bne native','movs r0,#0x16','strb r0,[r3]','movs r0,#0xff',*[f'strb r0,[r3,#{i}]' for i in range(1,9)],'ldr.w pc,=0xe06dc9d','native:','and r6,r6,#0x7f','cmp r4,#6','bne native_other','ldr.w pc,=0xe06dc97','native_other:','ldr.w pc,=0xe087d31','.ltorg'],SCR)
TRAMP=assemble(['ldr.w pc,[pc,#0]'],SITE)+struct.pack('<I',SCR|1)
GUARD=assemble(['cmp r1,#6','blo discard','ldr.w pc,=0xe07eee1','discard:','bx lr','.ltorg'],CB)
assert len(TRAMP)==8

def replay(im, enabled, wireless, adapted, commands, direct=False, ms=False, status=0xb7):
 out=[]
 with Arm(im,layout=S.LAYOUT) as c:
  setup(c,init=True)
  if adapted:
   c.uc.mem_write(SCR,RAW);c.uc.mem_write(CB,GUARD);c.uc.mem_write(SITE,TRAMP);c.uc.mem_write(GATE,bytes([enabled]))
  for stub in (0xe075858,0xe075398,0xe07d750,0xe087d88,0xe07eeb4):c.stub(stub,value=0)
  conf=0x23022100;c.put32(0x2300d390,conf);c.put32(conf+0x47,(CB|1) if adapted else 0xe07eee1)
  c.put32(motion.CALLBACK,motion.NATIVE_CALLBACK|1);c.put32(motion.QUEUE,0x2300b808);c.put32(motion.QUEUE+32,0);assert c.run(0xe06d820)==1
  c.uc.mem_write(0x2300f382,b'\x01');c.uc.mem_write(M.TICKS,b'\x01');c.uc.mem_write(motion.TRANSPORT,bytes([wireless]));c.uc.mem_write(M.MOTION_STATE,bytes([motion.DIRECT if direct else 0]));c.uc.mem_write(0x2300f37f,bytes([ms]));c.uc.mem_write(0x2300f377,bytes([status,0]));c.put32(0x2300df78,0);c.put32(0x2300df80,0);c.put32(0x2300df64,0)
  samples=[];c.stub(0xe087d84,effect=lambda a:samples.append(('thread',bytes(a.uc.mem_read(0x2300e04e,6)).hex())) or 0)
  c.stub(motion.NATIVE_CALLBACK,effect=lambda a:samples.append(('direct',bytes(a.uc.mem_read(a.reg('r0'),6)).hex())) or 0)
  for command,n in commands:
   launches=[];ins=[];before=len(samples)
   def watch(u,access,addr,size,val,data):
    if addr==spi and val==1:launches.append((bytes(u.mem_read(tx,n+1)).hex(),len(ins)))
   h=c.uc.hook_add(UC_HOOK_MEM_WRITE,watch,begin=spi,end=spi+3)
   code=c.uc.hook_add(UC_HOOK_CODE,lambda u,a,s,d:ins.append(a))
   assert c.run(0xe06dc34,command,n)==1
   c.uc.hook_del(h);c.uc.hook_del(code);assert len(launches)==1
   assert c.u32(spi+0x740)==c.u32(spi+0x708)==n+1
   assert c.run(0xe06dc34,0x16,n)==0
   c.put32(spi+0x108,0);c.run(0xe06d7a0);assert len(samples)==before
   c.uc.mem_write(rx,b'\xab\x88'+bytes([status])+b'\x01\x80\xff\x7f\x64\x00');c.put32(spi+0x108,1)
   ins=[];code=c.uc.hook_add(UC_HOOK_CODE,lambda u,a,s,d:ins.append(a));c.run(0xe06d7a0);c.uc.hook_del(code)
   assert c.byte(0x2300e1f1)==0 and c.u32(0x2300bb84)==1 and c.u32(spi+0x108)==0
   current=list(samples[before:]);count=len(samples);c.run(0xe06d7a0);assert len(samples)==count
   out.append(dict(tx=launches[0][0],start_instructions=launches[0][1],end_instructions=len(ins),samples=current))
 return out

def main():
 im=load_baseline();ordinary=[(0x16,6),(0x16,8)]
 ref=[(0x41c0,1),(0x40c0,1),(0x1616,8),(0x16,6)]
 native=0;raw=0;metrics={}
 for enabled,wireless,direct,ms,status in itertools.product((0,1),(0,1),(False,True),(False,True),(0xb7,0xbf)):
  base=replay(im,enabled,wireless,False,ordinary,direct,ms,status);test=replay(im,enabled,wireless,True,ordinary,direct,ms,status)
  assert [(x['tx'],x['samples']) for x in base]==[(x['tx'],x['samples']) for x in test]
  native+=len(test)
  data=replay(im,enabled,wireless,True,ref,direct,ms,status)
  expected=['c041','c040','16'+'ff'*8,'16'+'00'*6] if enabled and not wireless else ['4000','4000','16'+'00'*8,'16'+'00'*6]
  assert [x['tx'] for x in data]==expected
  assert not data[0]['samples'] and not data[1]['samples']
  assert data[2]['samples']==test[1]['samples'] and data[3]['samples']==test[0]['samples']
  raw+=len(data)
  if enabled and not wireless:
   for i,n in enumerate(('control_on','control_off','reference_read','native_read')):
    v=metrics.setdefault(n,{'start':[],'end':[]});v['start'].append(data[i]['start_instructions']);v['end'].append(data[i]['end_instructions'])
 return {'native_comparisons':native,'sequence_transactions':raw,'raw_wrapper_bytes':len(RAW),'completion_guard_bytes':len(GUARD),'instruction_ranges':{n:{k:[min(v),max(v)] for k,v in m.items()} for n,m in metrics.items()},'actual_hardware':False,'firmware_generated':False,'timing_measured':False}
if __name__=='__main__':print(json.dumps(main(),indent=2))
