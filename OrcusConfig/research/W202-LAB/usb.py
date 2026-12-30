from verify import *
import phase_usb_submit_lifecycle as usb
def costs(image):
 out=[]
 with Arm(image,layout=S.LAYOUT) as m:
  f=usb.Fixture(m);pcs=[]
  m.add_hook(UC_HOOK_CODE,lambda u,p,n,d:pcs.append(p))
  for entry,n,head,speed in itertools.product((usb.FIRST,usb.COMPLETE),(0,1,2,25),range(25),(0,1)):
   f.reset(int(entry==usb.COMPLETE),n,2,head,speed)
   pcs.clear();rc=m.run(entry)
   out.append((f.capture(rc),entry,len(pcs),pcs.count(PEEK),pcs.count(fast+8)))
 return out
if __name__=='__main__':
 assert __debug__
 b,new=fw.build();fast=b.symbols["forward16"];left=usb.explore(im,False);right=usb.explore(new,False)
 assert left==right and list(map(len,left))==[1536,8,20]
 stats=collections.Counter()
 for x,y in zip(costs(im),costs(new),strict=True):
  assert x[:2]==y[:2] and x[3]==y[3]
  stats[(hex(x[1]),x[3],y[4],x[2]-y[2])]+=1
 print(json.dumps(dict(offline=True,usb=list(map(len,left)),bins=[(*key,n) for key,n in stats.items()]),indent=2))
