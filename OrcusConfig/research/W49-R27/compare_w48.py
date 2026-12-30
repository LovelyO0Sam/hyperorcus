from probe_gate_replay import good,load,init,HERE,mouse,receiver,baseline,json
from closure_guard import check

def compare():
 p=HERE.parent/'W48-R27'
 old=load('w48_reference',p/'mouse23.py').mouse()
 runner=load('w48_runner',p/'replay.py').init
 new=mouse()
 result={'rf':check(new,receiver(baseline())),'modes':{},'hardware_tested':False}
 assert result['rf']['rf_claim_mask_cases']==28
 for mode in (1,2,11,12,13,14,15,16):
  left=good(old,runner,mode,True)
  right=good(new,init,mode,True)
  assert len(left)==len(right)==24
  savings={}
  for (a,x,m,t),(b,y,n,u) in zip(left,right):
   assert m==n
   if mode<15:assert x==y and a==b
   else:
    assert x[:89]==y[:89] and x[92:]==y[92:]
    assert a==b or (a[1]=='c219' and a[:1]+a[2:]==b)
   delta=sum(v for _,v in t)-sum(v for _,v in u)
   savings.setdefault(b[1],[]).append(delta)
  result['modes'][mode]={cmd:dict(frames=len(v),min_saved=min(v),max_saved=max(v)) for cmd,v in savings.items()}
 result['remaining_pool_bytes']=[e-a for a,e in new[0].pools]
 result['code']=[a for a in new[0].allocations if a['name'] in ('w16_split_timer_step','w23_window','w16_lab_frame_done')]
 return result
if __name__=='__main__':
 report=compare()
 (HERE/'compare_w48.json').write_text(json.dumps(report,indent=2))
 print(report)
