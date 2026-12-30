"""Cross-check motion decode feeding event 1. Injection of event 1 is explicit."""
from stock import *
from itertools import product
from collections import Counter
def check(image):
 counts=Counter()
 with Arm(image,layout=S.LAYOUT) as m:
  data=0x23020000
  m.put32(0x2300df70,0);m.uc.mem_write(0x2300f382,b'\1')
  m.stub(0xe087d88)
  for a,b in product((0,8,32,40,128,136,160,168),range(256)):
   m.uc.mem_write(data,bytes([a,b,1,2,3,4]))
   m.run(0xe07eee0,data,6)
   identity=m.byte(0x2300f377);flag=m.byte(0x2300f378)
   assert flag==int(not a&32) and identity==b
   assert bytes(m.uc.mem_read(0x2300e04e,6))==bytes([a>>7,(a>>3)&1,1,2,3,4])
   counts['skip' if not flag and (identity&247)==183 else 'retry_candidate']+=1
 assert counts['skip']==8
 return counts
if __name__=='__main__':
 print(json.dumps(dict(model_only=True,worker_event_injected=True,cases=check(im)),indent=2))
