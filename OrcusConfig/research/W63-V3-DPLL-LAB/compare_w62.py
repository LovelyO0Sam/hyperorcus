from probe_gate_replay import good,load,init,HERE,mouse,json
def compare():
 p=HERE.parent/'W62-MOTION-SNAPSHOT-LAB'
 old=load('w62_reference',p/'mouse23.py').mouse()
 runner=load('w62_runner',p/'replay.py').init
 new=mouse()
 result={'frames':0,'modes':{},'hardware_tested':False}
 for mode in (1,2,11,12,13,14,15,16):
  a=good(old,runner,mode,True);b=good(new,init,mode,True)
  assert len(a)==len(b)==24
  ds=[];diverged=0;spi=[]
  for (s1,f1,x1,t1),(s2,f2,x2,t2) in zip(a,b):
   assert x1==x2
   if mode!=15:assert (s1,f1)==(s2,f2)
   if s1!=s2:
    assert mode==15 and s1[1] in ('c218','c219') and s2[1]=='c040'
    diverged+=1
   spi.append(dict(t2)[96]-dict(t1)[96])
   ds.append(sum(n for _,n in t2)-sum(n for _,n in t1))
   result['frames']+=1
  assert diverged==(2 if mode==15 else 0)
  assert set(spi)=={-1},spi
  result['modes'][mode]=dict(total_delta=[min(ds),max(ds)],spi_delta=-1,changed_sequences=diverged)
 return result
if __name__=='__main__':
 d=compare();(HERE/'compare_w62.json').write_text(json.dumps(d,indent=2));print(d)
