from probe_gate_replay import good,load,init,HERE,mouse,json
def compare():
 p=HERE.parent/'W61-RING-READ-LAB'
 old=load('w61_reference',p/'mouse23.py').mouse()
 runner=load('w61_runner',p/'replay.py').init
 new=mouse()
 result={'frames':0,'modes':{},'hardware_tested':False}
 for mode in (1,2,11,12,13,14,15,16):
  a=good(old,runner,mode,True);b=good(new,init,mode,True)
  assert len(a)==len(b)==24
  ds=[]
  for (s1,f1,x1,t1),(s2,f2,x2,t2) in zip(a,b):
   assert (s1,f1,x1)==(s2,f2,x2)
   ds.append(sum(n for _,n in t2)-sum(n for _,n in t1))
   result['frames']+=1
  result['modes'][mode]=[min(ds),max(ds)]
 return result
if __name__=='__main__':
 d=compare();(HERE/'compare_w61.json').write_text(json.dumps(d,indent=2));print(d)
