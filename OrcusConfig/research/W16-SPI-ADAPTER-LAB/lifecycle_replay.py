"""W16 minimal experiment lifecycle around verified native timer call sites.
Emulator-only. No real power state changes, firmware files or device access.
"""
import json,struct
from worker_handoff_replay import build_worker,FLAG,FAULT,REQ,QUEUED,STATUS,RUNNING,WORKER,PACKET,OP,Sensor,setup_case,trigger,complete,Arm,S,M,motion,patched_image,TIMER
from ORCUS import native_lock as N

def build_lifecycle():
 b,old,fn=build_worker();service=fn['service']
 # A native timer stop/rate/start or clock-off overrides experimental ownership.
 # Preserve each native call and result; no additional hardware clock request.
 transition=b.code('w16_lifecycle_transition',['push {r4,lr}',f'ldr r4,={FLAG:#x}','ldrb r0,[r4,#2]','cmp r0,#1','bne out','movs r0,#1','strb r0,[r4,#16]','movs r0,#2','strb r0,[r4,#40]',f'bl #{service:#x}','out:','pop {r4,pc}','.ltorg'])
 wrappers={}
 for name,target,sites in [('start',N.TIMER_START,N.START_CALLS),('stop',N.TIMER_STOP,{N.STOP_CALL:'00f050fc'}),('rate',N.TIMER_RATE,N.RATE_CALLS),('clockoff',N.HFXO_OFF,{N.OFF_CALL:'01f034f8'})]:
  lines=['push {r4,r5,r6,lr}','mov r4,r0','mov r5,r1','mov r6,r2',f'bl #{transition:#x}','mov r0,r4','mov r1,r5','mov r2,r6',f'ldr r3,={target|1:#x}','blx r3']
  if name=='stop':
   # Proven stock stop routine clears all timer channels/interrupts and timer-ready.
   # Do not read a potentially power-gated peripheral after that routine returns.
   lines += ['mov r4,r0',f'ldr r1,={M.TIMER_READY:#x}','ldrb r1,[r1]','cmp r1,#0','bne no_drop',f'ldr r1,={FLAG:#x}','movs r2,#0','strb r2,[r1,#12]','strb r2,[r1,#13]','strb r2,[r1,#17]','strb r2,[r1,#34]','strb r2,[r1,#30]','no_drop:',f'bl #{service:#x}','mov r0,r4']
  lines+=['pop {r4,r5,r6,pc}','.ltorg'];wrapper=b.code('w16_lifecycle_'+name,lines);wrappers[name]=(wrapper,target)
  for site,pre in sites.items():
   assert b.image.get(site,4)==bytes.fromhex(pre),(name,hex(site));b.bl(site,wrapper,'minimal lab cancel phase before native '+name)
 return b,patched_image(b),fn,wrappers

def main():
 b,im,fn,wrappers=build_lifecycle();counts={}
 for name,(wrapper,target) in wrappers.items():
  for active in (0,1):
   with Arm(im,layout=S.LAYOUT) as c:
    st=setup_case(c,im,period=115,active=active);c.uc.mem_write(FLAG,bytes(48));c.uc.mem_write(FLAG,bytes([active,active,active]));c.uc.mem_write(FLAG+34,bytes([active]));c.uc.mem_write(M.TIMER_READY,b'\1');s=Sensor();c.stub(S.WRITE,effect=s.write);c.stub(S.READ,effect=s.read);posts=[];calls=[]
    c.stub(M.SENSOR_POST,effect=lambda a:posts.append(a.reg('r0')) or 0)
    def native(a):
     calls.append(tuple(a.reg(r) for r in ('r0','r1','r2')))
     if name=='stop':a.uc.mem_write(M.TIMER_READY,b'\0')
     return 77
    c.stub(target,effect=native);assert c.run(wrapper,123,45,67)==77;assert calls==[(123,45,67)]
    if active:
     assert c.byte(FLAG+FAULT)==1 and c.byte(FLAG+REQ)==2 and posts==[M.SENSOR_QUEUE]
     if name=='stop':assert c.byte(FLAG+34)==0
    else:assert not posts and c.byte(FLAG+FAULT)==0
    counts['native_transition_cases']=counts.get('native_transition_cases',0)+1
 # Relevant non-W16 stock worker event resumes only after the prior register snapshot is safely restored.
 for fault in (False,True):
  with Arm(im,layout=S.LAYOUT) as c:
   st=setup_case(c,im,period=115,active=0);c.uc.mem_write(FLAG,bytes(48));c.uc.mem_write(M.DIVIDER,b'\1');c.uc.mem_write(M.TICKS,b'\x08');c.uc.mem_write(M.SENSOR_READY,b'\1');s=Sensor();c.stub(S.WRITE,effect=s.write);c.stub(S.READ,effect=s.read);c.stub(M.SENSOR_POST,value=0)
   assert c.run(fn['request'],1)==1;c.run(fn['worker']);assert c.byte(FLAG+2)==1
   if fault:s.fail=s.calls+1
   c.uc.mem_write(S.LAYOUT.stack+4,struct.pack('<I',3));c.ends.update((0xe07f3e2,0xe07f4f0));c.run(WORKER)
   assert c.reg('pc')==(0xe07f4f0 if fault else 0xe07f3e2)
   if not fault:assert s.reg==s.initial and c.byte(FLAG+2)==0
   else:assert c.byte(FLAG+2)==1 and c.byte(FLAG+1)==1
   counts['worker_event_cases']=counts.get('worker_event_cases',0)+1
 return dict(counts,remaining_pool_total=sum(z-a for a,z in b.pools),native_transition_calls_stubbed=True,hardware_tested=False,firmware_generated=False)
if __name__=='__main__':print(json.dumps(main(),indent=2))
