from probe_gate_replay import good,load,init,HERE,mouse,receiver,baseline,json
from closure_guard import check

def compare():
 p=HERE.parent/'W50-R27'
 old=load('w50_reference',p/'mouse23.py').mouse()
 runner=load('w50_runner',p/'replay.py').init
 new=mouse()
 result={'rf':check(new,receiver(baseline())),'modes':{},'hardware_tested':False}
 assert result['rf']['rf_claim_mask_cases']==28
 for mode in (1,2,11,12,13,14,15,16):
  left=good(old,runner,mode,True)
  right=good(new,init,mode,True)
  assert len(left)==len(right)==24
  savings={}
  for (a,x,m,t),(b,y,n,u) in zip(left,right):
   if mode==12 and x!=y:
    assert x[91]==25 and y[91]==0 and x[:91]==y[:91] and x[92:]==y[92:] and y[90]>=16
   else:assert x==y
   assert m==n and a==b
   delta=sum(v for _,v in t)-sum(v for _,v in u)
   savings.setdefault(b[1],[]).append(delta)
   savings.setdefault('stage50_'+b[1],[]).append(t[1][1]-u[1][1])
  result['modes'][mode]={cmd:dict(frames=len(v),min_saved=min(v),max_saved=max(v)) for cmd,v in savings.items()}
 result['remaining_pool_bytes']=[e-a for a,e in new[0].pools]
 result['code']=[a for a in new[0].allocations if a['name'] in ('w16_split_timer_step','w23_window','w16_lab_frame_done')]
 return result
if __name__=='__main__':
 report=compare()
 (HERE/'compare_w50.json').write_text(json.dumps(report,indent=2))
 print(report)
