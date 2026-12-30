from pair import *
import phase_handoff_w14 as q
from phase_queue_w12 import queues,pipeline
from mouse18 import mouse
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
 return counts
if __name__=='__main__':
 old=baseline();print(transport(mouse()[1],receiver(old),old))
