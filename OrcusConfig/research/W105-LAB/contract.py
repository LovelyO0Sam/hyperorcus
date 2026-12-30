"""Finite-state check of a candidate one-shot compare/START contract.
Synthetic events only. drain represents independent fabric + SPIM idle confirmation.
No claim that the required one-shot or drain indication is available on ORCUS.
"""
from dataclasses import dataclass,replace
from collections import deque,Counter
import json
@dataclass(frozen=True)
class State:
 owner:str='free'
 route:bool=False
 pending:bool=False
 starts:int=0
 busy:bool=False
 end:bool=False
 motion:int=0
 cancelled:bool=False
 published:bool=False
 fault:bool=False
def advance(s,a,oneshot=True,drain=True):
 def change(**kwargs):return replace(s,**kwargs)
 if s.owner=='free':
  if a=='arm':return State(owner='burst',route=True)
  if a=='control':return State(owner='register')
 if s.owner=='register':
  if a=='release':return State()
 if s.owner!='burst':return s
 if a=='compare' and s.route and not s.pending:
  return change(pending=True,route=not oneshot)
 if a=='deliver' and s.pending and not s.busy:
  return change(pending=False,busy=True,starts=s.starts+1)
 if a=='end' and s.busy:return change(busy=False,end=True)
 if a in ('cancel','timeout','gap','restart'):
  return change(route=False,cancelled=True,motion=0,fault=s.fault or a=='timeout')
 if a=='fall' and not s.cancelled and not s.end and not s.starts:
  return change(motion=min(2,s.motion+1))
 if a=='consume' and s.end and not s.busy and not s.cancelled and not s.published:
  return change(published=s.motion==1,route=False,cancelled=True,motion=0)
 if a=='drained' and s.cancelled and not s.busy and (not drain or not s.pending):
  return State(pending=s.pending)
 return s
def search(oneshot=True,drain=True):
 q=deque([(State(),[])]);seen={State()};edges=0;coverage=Counter()
 while q:
  s,path=q.popleft()
  for a in 'arm control release compare fall deliver end consume restart gap timeout cancel drained'.split():
   z=advance(s,a,oneshot,drain);edges+=1
   if z.starts>1 or (z.owner!='burst' and (z.pending or z.busy or z.route)):
    return dict(counterexample=path+[a])
   if a=='consume' and not s.published and z.published:
    assert s.motion==1 and s.end and not s.cancelled and s.starts==1
    coverage['fresh_once']+=1
   if a=='consume' and s.motion==2 and s.end:
    assert not z.published;coverage['overwrite_rejected']+=1
   if s.fault and s.busy and a=='drained':assert s==z
   if z!=s and a=='drained' and s.fault:coverage['fault_release']+=1
   if s.cancelled and s.pending and a=='deliver':coverage['late_start_while_owned']+=1
   if z not in seen:seen.add(z);q.append((z,path+[a]))
 assert len(coverage)==4
 return dict(states=len(seen),transitions=edges,coverage=coverage)
if __name__=='__main__':
 good=search()
 bad=[search(False,True),search(True,False)]
 assert 'states' in good and all('counterexample' in x for x in bad)
 print(json.dumps(dict(model_only=True,device_eligible=False,contract=good,no_oneshot=bad[0],no_drain=bad[1]),indent=2))
