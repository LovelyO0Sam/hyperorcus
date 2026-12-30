# Hypothesis-only phase coverage for a periodic active-low line.
# This is not a measurement or a model fitted to the ORCUS sensor.
from collections import Counter
def coverage(period,width):
 times=(560,740,840,910,1060)
 c=Counter()
 for phase in range(period):
  a,b,d,pre,post=[int((t-phase)%period>=width) for t in times]
  c[(a<<2)|(b<<1)|d if pre==0 and post==1 else 'not-edge']+=1
 assert sum(c.values())==period
 return c
if __name__=='__main__':
 for w in (1,5,10,20,40,80,120,160,240,320,400,500,600):
  c=coverage(625,w)
  print(w/10,dict(c),'center',c[6]/625,'direction',(c[4]+c[7])/625)
 assert coverage(625,40)[6]==0
 assert coverage(625,160)[6]==90
 assert coverage(625,320)[6]==0
