"""Reproduce W118 preservation of each base native motion worker."""
from audit import *
import importlib.util
def main():
 path=LAB.parent/'W113-LAB'/'verify113.py'
 spec=importlib.util.spec_from_file_location('prior_native_cancel',path)
 q=importlib.util.module_from_spec(spec);spec.loader.exec_module(q)
 summary={}
 for v,modern in (('W112',False),('W113',True)):
  _,old=pinned(v);new=candidate(old)
  a,b=q.ordinary(old),q.ordinary(new);assert a==b and len(a)==512
  e1,e2=q.purge_status(old),q.purge_status(new);assert e1==e2==0xffffffdd
  x,y=q.failures(old,modern,e1),q.failures(new,modern,e2);assert x==y
  summary[v]=dict(ordinary_motion_worker_cases=len(a),cancellation_cases=y)
 print(json.dumps(summary,indent=2))
 (LAB/'motion-lifecycle.json').write_text(json.dumps(summary,indent=2)+'\n','utf-8')
if __name__=='__main__':main()
