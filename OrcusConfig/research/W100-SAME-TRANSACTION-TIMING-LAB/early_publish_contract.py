"""Abstract scheduling contract for early next-compare publication.
Not MCU instructions, no real peripheral use; test conservative acceptance only.
"""
from itertools import product
import json
def trial(pre,after_prepare,after_publish,epoch,owner,descriptor,compare,pending,done_before_b,restorable,b):
 # No physical writes are modeled prior to an accepted A launch, only reservation.
 state=dict(A_started=False,B_started=False,release=False,quarantined=False,restore_debt=False,reason='')
 def stop(reason):
  state['reason']=reason
  if restorable:state['release']=True;state['restore_debt']=False
  else:state['quarantined']=True;state['release']=False
  return state
 if not (epoch and owner and descriptor and compare==38 and not pending and pre in (43,44)):return stop('preflight')
 # Reserve/publish B within original epoch, but do not start A yet.
 if not pre<=after_prepare<=after_publish: return stop('clock ordering')
 if after_prepare>=b-1:return stop('publication deadline')
 # Absolute original A guard remains after publication; no early/late launch.
 if after_publish not in (46,47):return stop('final deadline')
 state['A_started']=True;state['restore_debt']=True
 # B must not start if A hasn't actually ended. No synthetic completion.
 if not done_before_b:
  if restorable:return stop('completion absent')
  state['reason']='restore deferred';state['quarantined']=True;return state
 state['B_started']=True
 return stop('completed')
tests=accepted=blocked=0
for pre,prep,fire,epoch,owner,desc,compare,pending,done,restore,b in product((42,43,44,45),(43,45,47,52,54),(45,46,47,48,53),(0,1),(0,1),(0,1),(38,39),(0,1),(0,1),(0,1),(54,56)):
 x=trial(pre,prep,fire,epoch,owner,desc,compare,pending,done,restore,b)
 if x['A_started']:
  assert pre in (43,44) and fire in (46,47) and epoch and owner and desc and compare==38 and not pending and pre<=prep<=fire and prep<b-1
  assert x['B_started']==bool(done);accepted+=1
 else:assert not x['B_started'];blocked+=1
 assert not(x['release'] and x['quarantined'])
 if not restore:assert x['quarantined'] and not x['release']
 tests+=1
print(json.dumps(dict(model_only=True,hardware_tested=False,peripheral_accesses=0,tests=tests,accepted_A=accepted,blocked_A=blocked,contract="B prepublication cannot authorize early/late A; missing completion blocks B; retain restore debt or quarantine"),indent=2))
