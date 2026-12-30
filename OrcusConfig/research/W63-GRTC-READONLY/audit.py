"""No device I/O. Check status dependencies against the W63 production HEX digest."""
import sys, tempfile, json, hashlib
from pathlib import Path
from unicorn import UC_HOOK_MEM_READ,UC_HOOK_MEM_WRITE,UC_HOOK_CODE
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'W63-V3-DPLL-LAB'))
from replay import mouse,Arm,S,M,FLAG,command,init,ref,trigger,complete,byte
from wired_period_guard import tick
from config_worker_replay import SLOTS,Sensor
from unittest.mock import patch
from observation_deadline import trial
from short_launch_guard import boundary
from obs_e2_reader import wire_packet
from phase_gpio_live import packet

def check():
 c=mouse()
 b,im,fn,_=c
 with tempfile.TemporaryDirectory() as td:
  f=Path(td)/'candidate.hex';b.write(f)
  digest=hashlib.sha256(f.read_bytes()).hexdigest()
  assert digest==json.loads((HERE.parents[1]/'release/W63-R27-V3-DPLL-LAB/manifest.json').read_text())['artifacts']['mouse']['sha256']
 live=dict(row.split('=',1) for row in (HERE/'wired.txt').read_text().splitlines())
 payload=bytes.fromhex(live['session_hex'])
 assert len(payload)==50 and payload[18]==63
 with Arm(im,layout=S.LAYOUT) as m:
  io=[];regs=[];writes=[];reads=set()
  m.uc.hook_add(UC_HOOK_MEM_READ|UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:io.append(p),begin=0x40000000,end=0x5fffffff)
  for addr in (S.WRITE,S.READ):
   m.uc.hook_add(UC_HOOK_CODE,lambda u,p,n,d:regs.append(p),begin=addr,end=addr)
  m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append(p),begin=FLAG,end=FLAG+95)
  m.uc.hook_add(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:reads.update(range(p-FLAG,p-FLAG+z)),begin=FLAG,end=FLAG+95)
  def get(state):
   m.uc.mem_write(FLAG,bytes(state))
   out=command(m,fn)
   assert out[0]==160 and out[3]==50
   return out[6:]
  assert get(bytes(96))==payload
  deps={}
  for i in range(96):
   for v in (1,4,0x80,255):
    state=bytearray(96);state[i]=v
    out=get(state)
    for k in range(50):
     if out[k]!=payload[k]:deps.setdefault(k,set()).add(i)
  state=bytearray(96);state[42]=4;state[2]=1
  assert get(state)[5]==2
  assert not io and not regs and not writes
  assert SLOTS[7,0x42] not in reads and 87 not in reads
  # E2 belongs to a separate build. Stop BEFORE stock dispatch, offline only.
  q=bytes(wire_packet(1234))[1:]
  assert q[5]==0x96 and q[7]==51
  m.uc.mem_write(M.PACKET,q)
  fallback=b.symbols['w16_group1_original']
  m.ends.add(fallback);m.run(fn['group']);assert m.reg('pc')==fallback
  session_io=len(io)
  m.ends.remove(fallback)
  legacy={}
  for name,raw in [('E2',q)]+[(k,bytes(packet(k))[1:]) for k in ('caps','beta')]:
   m.uc.mem_write(M.PACKET,raw)
   m.run(M.GROUP1)
   legacy[name]=bytes(m.uc.mem_read(M.PACKET,8)).hex()
  assert not io and not regs and not writes
  assert all(h.startswith('a3') for h in legacy.values())
  # Match the existing stock probe's three non-GPIO stubs, only in Unicorn.
  m.uc.mem_map(0x5f938000,8192)
  def clk(cpu):cpu.setreg('r1',0);return 1234
  m.stub(0xe085ca2,effect=clk);m.stub(0xe088858,value=0);m.stub(0xe06ffc8,value=1)
  gpio_w=[]
  m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:gpio_w.append(p),begin=0x40000000,end=0x5fffffff)
  raw=[]
  for level in (0,1):
   m.put32(0x5f93800c,level<<8)
   m.uc.mem_write(M.PACKET,bytes(packet('gpio'))[1:])
   m.run(M.GROUP1)
   assert m.byte(M.PACKET+3)==47
   raw.append(bytes(m.uc.mem_read(M.PACKET+6,47)))
  changed=[i for i in range(47) if raw[0][i]!=raw[1][i]]
  assert not gpio_w and changed==[24] and raw[1][24]^raw[0][24]==1,(changed,raw)
  gpio_probe=dict(read_addresses=sorted(set(map(hex,io))),changed_byte=24,peripheral_writes=len(gpio_w))
  io.clear()
 result=dict(stock_gpio_serializer=gpio_probe,offline_only_legacy_headers=legacy,rebuilt_release_sha=digest,live_zero_state_match=True,isolated_mutations=384,
   session_reads=sorted(reads),payload_dependencies={k:sorted(v) for k,v in deps.items()},
   special_case='status 4 plus restore ownership maps to fault 2',peripheral_accesses=session_io,
   experiment_state_writes=len(writes),sensor_calls=len(regs),E2_delegates_to_stock=True)
 result['observed_limits']={}
 for t in (74,106):
  result['observed_limits'][t]=[trial(c,init,15,t,d,'direction')['bits'] for d in (0,1,2,3)]
  assert result['observed_limits'][t][:2]==[4,4] and min(result['observed_limits'][t][2:])>7
 results=[]
 for mode in (15,16):
  for u in (24,26):
   def trace(effect):
    with Arm(im,layout=S.LAYOUT) as m:
     m.uc.mem_map(0x5f938000,4096)
     trace42=[]
     rd,wr=Sensor.read,Sensor.write
     def read(s,a):
      if (s.bank,a.reg('r0'))==(7,0x42):trace42.append(['read',s.reg[7,0x42]])
      return rd(s,a)
     def write(s,a):
      if (s.bank,a.reg('r0'))==(7,0x42):trace42.append(['write',a.reg('r1')])
      return wr(s,a)
     with patch.object(Sensor,'read',read),patch.object(Sensor,'write',write):
      st,sensor=init(m,im,fn,mode)
     assert trace42==[['read',sensor.initial[7,0x42]],['write',25],['read',25]],trace42
     result['mock_setup_0742']=trace42
     calls=sensor.calls;history=[];gpio=[];times=[];cc=[]
     m.uc.hook_add(UC_HOOK_MEM_READ,lambda *args:gpio.append(st['now']),begin=0x5f93800c,end=0x5f93800c)
     m.uc.hook_add(UC_HOOK_MEM_READ,lambda u,a,p,z,v,d:cc.append(p),begin=0x5f99c520,end=0x5f99c61f)
     for i in range(2):
      ref(m,st,fn,1 if mode==15 else 3,i+1)
      if i==0:
       for k,v in {91:u,90:u,77:1,63:0,62:0,85:1,76:64,80:64}.items():byte(m,FLAG+k,v)
      pos=len(st['starts'])
      for t,e,n in [(46,48,2),(50,52,2),(56,58,2),(74,0,0),(84,0,0),(91,92,1),(96,104,8),(106,0,0)]:
       m.put32(0x5f93800c,int(t in (56,74,106))<<8)
       trigger(m,fn['irq'],st,t)
       if n:complete(m,st,e,n)
       if t==50 and effect:sensor.reg[7,0x42]=u if not i else 25
       history.append(command(m,fn)[6:])
       times.append(sensor.reg[7,0x42])
      assert st['starts'][pos+1]==('c2%02x'%(u if not i else 25))
      assert history[-1][45]==(131 if i==0 else 25)
      tick(m,st,fn)
     assert sensor.calls==calls and not cc and gpio==[56,74,84,91,106]*2
     return history,times,gpio
   a,x,g=trace(True);z,y,_=trace(False)
   assert a==z and x!=y
   results.append(dict(mode=mode,pulse=u,equal_status_payloads=len(a),levels_us=g[:5],actual_sensor_readback=False))
 result['model_only_paired_traces']=results
 result['launch46_simulated']={str(mode):[boundary(c,init,mode,46,delay)['launched'] for delay in range(3)] for mode in (15,16)}
 return result
if __name__=='__main__':
 if not __debug__:raise RuntimeError('assertions required')
 d=check();print(d);(HERE/'audit.json').write_text(json.dumps(d,indent=2))

