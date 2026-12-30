from test_loop import *
import panel211 as ui
from unittest.mock import patch
import ctypes
for op,value in enumerate([0,255,126]):
 req=ui.packet(op,0x12345678)
 ans=bytearray(req);ans[1]=161;ans[4]=9;ans[14]=value
 assert ui.decode(ans,req)==(op!=2,None,0)
 for j in (1,3,6,7,8,9,10,11,12,13):
  changed=bytearray(ans);changed[j]^=1
  assert ui.decode(changed,req) is None
with device(1) as m:
 replies=[]
 def send(h,q,n):
  resp=bytearray(call(m,q[1:]))
  assert resp[0]==160 and resp[2]==2
  resp[0]=161
  replies.append(bytes([0])+resp)
  return 1
 def get(h,a,n):
  ctypes.memmove(a,replies.pop(),n);return 1
 with patch.object(ui.hid.hid,'HidD_SetFeature',send),patch.object(ui.hid.hid,'HidD_GetFeature',get):
  assert ui.radio(0)[0]&255==3
 assert call(m,getpkt(3)[:2]+bytes([2])+getpkt(3)[3:])[0]==163 and m.byte(HW)==3
 assert call(m,setpkt(0x7f59)[:2]+bytes([2])+setpkt(0x7f59)[3:])[0]==160 and m.byte(HW)==0
 assert call(m,setpkt(0x7f5a)[:2]+bytes([2])+setpkt(0x7f5a)[3:])[0]==160 and m.byte(HW)==3

# Count executed Thumb instructions up to decoder entry. Both use identical fixtures.
def cost(image):
 with Arm(image,layout=S.LAYOUT) as m:
  init_hw(m)
  m.uc.mem_write(HW,b'\3');m.uc.mem_write(HW+104,b'\1')
  dest=0xe07ef18 if image.entry==im.entry else 0xe07eee0
  m.ends.add(dest)
  trace=[];m.uc.hook_add(UC_HOOK_CODE,lambda u,p,z,x:trace.append(p))
  m.run(image.u32(0xe067000+4*(16+418))&~1)
  assert m.reg('pc')==dest
  return len(trace)
a=cost(Image(Path('../W206-LAB/W206.hex')));c=cost(im)
prev=cost(Image(Path('../W208-LAB/W208.hex')))
assert c<prev<a,(a,prev,c)
results=[]
for mode in (0,1):
 for initial in (28,36):
  with device(mode) as m:
   offset=initial*16
   for i,(t,h) in enumerate(pair['acks']):
    if mode:
     ack(m,t,bytes.fromhex(h));base=t-4
    else:
     base=t;sof(m,t)
    period_ticks=frame(m,base+offset//16)
    offset+=period_ticks-1997
    if mode:
     for j in range(1,4):assert frame(m,base+offset//16+j*125)==1997
    else:
     for j in range(1,4):
      sof(m,base+125*j)
      offset+=frame(m,base+125*j+offset//16)-1997
   assert 30<=offset//16<=34
   results.append(dict(radio=bool(mode),initial_us=initial,final_us=offset/16))
Path('extra.json').write_text(json.dumps(dict(model_only=True,control=results,irq418_instructions=[a,prev,c],relay_read=True,relay_control_denied=True),indent=2))
print(results,a,c)

def refused(h,q,n):
 a=bytearray(q);a[1]=0xa3
 replies.append(bytes(a))
 return 1
with patch.object(ui.hid.hid,'HidD_SetFeature',refused),patch.object(ui.hid.hid,'HidD_GetFeature',get):
 try:ui.radio(0)
 except ui.hid.Rejected as ex:assert 'A3' in str(ex)
 else:raise AssertionError('rejection misclassified')
print('PASS matching relay rejection')
