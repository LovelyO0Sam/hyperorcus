"""Instruction count through real SPI IRQ to first entry of the native callback."""
import full87,actual_callback_audit as audit, firmware87 as new,sys,json
sys.path.append(str(new.LAB.parent/'W86-R36-STREAM-LAB'))
import firmware86 as old
from unicorn import UC_HOOK_CODE
def measure(fw,n):
 b,im=fw.build()
 trace=[]
 original=audit.Arm
 class Watch(original):
  def run(self,entry,*a,**kw):
   if entry==audit.IRQ_SPI and not trace:
    h=self.uc.hook_add(UC_HOOK_CODE,lambda u,p,z,d:trace.append(p))
    try:return super().run(entry,*a,**kw)
    finally:self.uc.hook_del(h)
   return super().run(entry,*a,**kw)
 audit.Arm=Watch
 try:out=audit.run(b,im,True,0,n,128,1,True)
 finally:audit.Arm=original
 return out,trace.index(0xe07eee0)
data={}
for n in (6,8):
 a,x=measure(old,n);b,y=measure(new,n)
 assert a==b and x-y==5,(x,y)
 data[n]=[x,y]
print(data)
(new.LAB/'spi_cost.json').write_text(json.dumps(data))
