from ORCUS import sensor,target
from superlamzu.hexfile import Image
from collections import defaultdict
import csv
from pathlib import Path
i=Image(target.IMAGES["mouse"].path)
rows=defaultdict(dict)
for m in (2,3,4,6,7):
 for v in (1,2,3):
  for e in sensor.run(i,sensor.DISPATCH,args=(m,v)):
   if e['op']=='write' and e['reg']!=127:
    rows[e['page'],e['reg']][m,v]=e['value']
for (p,r),a in sorted(rows.items()):
 if len(set(a.values()))>1 or (p in (5,6,7,12,24) and r in (0x41,0x40,0x44,0x6b,0x4d,0x54,0x43)):
  print('%02X:%02X'%(p,r),' '.join('%02X'%a.get((m,v),-1) for m in (2,3,4,6,7) for v in (1,2,3)))
print(len(rows))
