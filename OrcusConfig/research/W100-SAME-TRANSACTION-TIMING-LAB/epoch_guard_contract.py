"""Reference contract, not firmware or physical evidence.
Independent rechecks at reservation, post-publication, launch, completion and restore.
"""
from itertools import product
from dataclasses import dataclass
import json
@dataclass
class Case:
 pre: int=43
 prep: int=45
 fire: int=46
 b: int=54
 fault: str='none'
 late_epoch: bool=False
 completion: str='exact'
 recovery: str='ok'
def run(c):
 s=dict(A=0,B=0,release=0,debt=0,quarantine=0,published=False,reason='')
 def abort(reason):
  s['reason']=reason
  # Never release while a native transfer may still be pending or restore is unverified.
  if s['A'] and (c.completion in ('missing','wrong_id','wrong_length') or c.recovery!='ok'):
   s['quarantine']=1;s['debt']=1
  elif c.recovery=='ok':s['release']=1;s['debt']=0
  else:s['quarantine']=1;s['debt']=1
  return s
 if c.pre not in (43,44) or c.fault in ('pre_epoch','pre_owner','pre_compare','pre_pending','pre_ready'):return abort('preflight')
 if c.pre>c.prep or c.prep>=c.b-1 or c.fault in ('prepare_owner','prepare_transfer','prepare_epoch','prepare_pending'):return abort('prepare')
 # Only the scheduled compare is reserved, not assumed to remain valid.
 s['published']=True
 if c.fault in ('publish_mismatch','publish_pending','publish_owner','publish_epoch'):return abort('published')
 if c.prep>c.fire or c.fire not in (46,47) or c.fault in ('final_epoch','final_owner','final_pending','final_ready','final_compare'):return abort('final')
 s['A']=1;s['debt']=1
 if c.late_epoch or c.completion!='exact' or c.fault in ('B_owner','B_compare','B_pending','B_epoch','B_deadline'):return abort('B guard')
 s['B']=1
 return abort('done')
faults=('none','pre_epoch','pre_owner','pre_compare','pre_pending','pre_ready','prepare_owner','prepare_transfer','prepare_epoch','prepare_pending','publish_mismatch','publish_pending','publish_owner','publish_epoch','final_epoch','final_owner','final_pending','final_ready','final_compare','B_owner','B_compare','B_pending','B_epoch','B_deadline')
n=a=b=q=0
for pre,prep,fire,target,fault,completion,recovery,late in product((42,43,44,45),(44,46,53),(45,46,47,48),(54,56),faults,('exact','missing','wrong_length','wrong_id'),('ok','readback_mismatch','inaccessible'),(0,1)):
 c=Case(pre,prep,fire,target,fault,bool(late),completion,recovery);x=run(c)
 if x['A']:
  assert pre in (43,44) and fire in (46,47) and prep<=fire and x['published'] and fault in ('none','B_owner','B_compare','B_pending','B_epoch','B_deadline')
  a+=1
 if x['B']:
  assert x['A'] and completion=='exact' and not late and fault=='none'
  b+=1
 if x['release']:
  assert not x['quarantine'] and not x['debt'] and recovery=='ok'
  if x['A']:assert completion=='exact'
 if x['quarantine']:
  assert x['debt'] and not x['release'];q+=1
 n+=1
print(json.dumps(dict(model_only=True,hardware_tested=False,peripheral_accesses=0,cases=n,A_launch=a,B_launch=b,quarantines=q,guard_sources=len(faults),notes="Same-epoch check and exact completion identity/length required; non-recoverable or not-confirmed transfers never released."),indent=2))
