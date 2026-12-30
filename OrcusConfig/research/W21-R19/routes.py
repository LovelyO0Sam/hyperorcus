from pair import *
import phase_handoff_w14 as q
from phase_queue_w12 import queues,pipeline
from mouse21 import mouse
def transport(im,r,old):
 stock=Image(T.IMAGES['mouse'].path)
 counts={}
 for name,fn in [('reports',q.reports),('tx',lambda x:queues(x,True)),('rx',lambda x:queues(x,False))]:
    a,b=(fn(old),fn(r)) if name=='rx' else (fn(stock),fn(im))
    assert len(a)==len(b)
    for i,(x,y) in enumerate(zip(a,b)):
        assert x[:-1]==y[:-1],(name,i,x[:2],y[:2])
    counts[name]=len(a)
 a,b=pipeline(stock,old),pipeline(im,r)
 assert len(a)==len(b)==48
 assert all(x[:-2]==y[:-2] for x,y in zip(a,b))
 counts['pipeline']=len(a)
 counts['instructions_saved_to_first_endpoint']=sorted(set(x[-1]-y[-1] for x,y in zip(a,b)))
 assert min(counts['instructions_saved_to_first_endpoint'])>0
 def activate(tx):
    for off,v in [(0,1),(12,1),(34,1),(57,3),(16,0)]:
        tx.uc.mem_write(FLAG+off,bytes([v]))
 tagged=pipeline(im,r,prepare_tx=activate)
 assert len(tagged)==48
 for x,y in zip(a,tagged):
    assert y[1][2]==0xe2 and x[1][2]==2
    assert x[1][:2]+x[1][3:]==y[1][:2]+y[1][3:]
    assert x[2:-2]==y[2:-2]
 counts['tagged_motion']=len(tagged)
 return counts
if __name__=='__main__':
 old=baseline();print(transport(mouse()[1],receiver(old),old))

