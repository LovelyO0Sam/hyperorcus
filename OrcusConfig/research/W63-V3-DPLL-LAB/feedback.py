"""Offline single-producer replay. No transport, MMIO or device binding."""
from pathlib import Path
import json,sys
from dpll_reference import DPLL, MOD
from phase_error_native import check as math_check
HERE=Path(__file__).resolve().parent
sys.path.extend(str(HERE.parent/p) for p in ('FLASH-MOTION-LAB','DEEPSEEK-FRAME-LAB'))
import capture_contract,edge_count_contract

class Replay:
 def __init__(self, *, synthetic_proof=False, count=0):
  self.loop=DPLL(phase_proved=synthetic_proof)
  self.count=count
  self.state='track' if synthetic_proof else 'off'
  self.quiet=0
  self.last_ref=None
 def stop(self):
  self.loop.awaiting=0
  self.state='recover'
  return 'snapshot'
 def restored(self,*,drained,cleared,readback,progress):
  if self.state!='recover':raise ValueError('no recovery')
  self.state='off' if drained and cleared and readback and progress else 'quarantine'
  if self.state=='off':
   self.loop=DPLL(epoch=self.loop.epoch+1)
 def frame(self,edge,ref,count,*,stable=True,epoch=1,owner=True,settled=True,rf_busy=False,guard=True,stall=False):
  c=self.loop
  if self.state not in ('track','quiet'):return None
  if (not owner or epoch!=c.epoch or not stable or stall or c.awaiting or c.dirty
      or not 0<=ref<MOD or not 0<=count<2**32
      or self.last_ref is not None and not 0<(ref-self.last_ref)%MOD<250):
   return self.stop()
  self.last_ref=ref
  delta=(count-self.count)%2**32
  self.count=count
  self.quiet=0 if delta else self.quiet+1
  if self.quiet>=80:return self.stop()
  self.state='quiet' if self.quiet>=8 else 'track'
  if c.debt and (rf_busy or not guard):return self.stop()
  valid=delta==1 and edge is not None and 0<=edge<MOD and (ref-edge)%MOD<125
  return c.vote(edge=edge if valid else None,reference=ref,epoch=epoch,single=valid,
                coherent=stable,owns=owner,rf_correction=rf_busy or not settled or not guard)
 def complete(self,u,success=True):
  if self.state not in ('track','quiet') or not (u==25 if self.loop.debt else u and u==self.loop.awaiting):
   raise ValueError('unexpected SPI completion')
  if self.loop.finish(u,write_ok=success,gate_ok=success,readback_ok=success):return self.stop()

def check():
 results=dict(hardware_enabled=False,hardware_tested=False,math=math_check(),
              capture_cases=capture_contract.check()['cases'],count_cases=edge_count_contract.check()['cases'])
 for direction in (-1,1):
  for fault in ('none','busy','torn','stall','epoch','timeout','owner','guard'):
   a=Replay(synthetic_proof=True,count=2**32-2)
   def frame(i,**kw):
    t=(MOD-255+i*125)%MOD
    return a.frame(t,(t+18+direction*12)%MOD,(i-1)%2**32,**kw)
   assert frame(0)==frame(1)==None
   u=frame(2);assert u==25+direction
   a.complete(u,fault!='timeout')
   if fault=='none':
    assert frame(3,settled=False)==25
    a.complete(25)
    for i in range(4,30):assert frame(i) is None
    assert frame(30)==u
   else:
    if fault!='timeout':
     assert frame(3,**dict(busy=dict(rf_busy=True),torn=dict(stable=False),stall=dict(stall=True),
                         epoch=dict(epoch=2),owner=dict(owner=False),guard=dict(guard=False))[fault])=='snapshot'
    assert a.loop.debt
    a.restored(drained=True,cleared=True,readback=fault!='timeout',progress=True)
    assert a.state==('quarantine' if fault=='timeout' else 'off')
    assert frame(4) is None
 a=Replay(synthetic_proof=True)
 for i in range(80):
  out=a.frame(None,i*125,0)
  assert a.state==('track' if i<7 else 'quiet' if i<79 else 'recover')
 assert out=='snapshot'
 for hz in (8000,16000,20000):
  a=Replay(synthetic_proof=True);pulses=0
  for i in range(1,1001):
   ref=i*125;count=ref*hz//1000000
   u=a.frame(count*1000000//hz,ref,count)
   if u is not None:
    pulses+=int(u!=25);a.complete(u)
  if hz>8000:assert pulses==0
  results[str(hz)+'_synthetic_pulses']=pulses
 assert Replay().frame(0,18,1) is None
 return results
if __name__=='__main__':
 if not __debug__:raise RuntimeError('assertions required')
 d=check();print(d);(HERE/'feedback.json').write_text(json.dumps(d,indent=2))
