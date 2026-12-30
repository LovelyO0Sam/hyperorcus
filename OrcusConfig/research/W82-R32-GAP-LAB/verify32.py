from receiver32fast import *
from phase_timing_w9 import BUSY,SUBMIT,COMPLETE,submit_test,check_entries
from phase_slot_w11 import endpoint_tests
from phase_rf_ack_lifecycle import ordinary
from firmware82 import build as mousebuild
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
from unicorn.arm_const import UC_ARM_REG_PRIMASK
from itertools import product
Q=0x23006b18+1280

def request(m,action,magic=MAGIC,nonce=0x12345678,target=0):
 q=bytearray(64);q[0]=0xa0;q[2]=target;q[3]=7;q[5]=0xf7;q[6:8]=struct.pack('<H',magic);q[8]=action;q[9:13]=struct.pack('<I',nonce)
 m.uc.mem_write(PACK,bytes(q));m.run(HOST);return bytes(m.uc.mem_read(PACK,64))

def setup(r):
 m=Arm(r,layout=R.LAYOUT);m.uc.mem_map(GRTC&~4095,4096);m.stub(0x230039a0,value=0);return m

def time(m,stamp,offset):
 m.put32(GRTC,stamp&0xffffffff);m.put32(GRTC+4,stamp>>32);m.run(SERVICE,0,0,0x23021000,(stamp//125)&16383)
 t=stamp+offset;m.put32(GRTC,t&0xffffffff);m.put32(GRTC+4,t>>32)

def state(m):return struct.unpack('<H',m.uc.mem_read(DIAG,2))[0]

def phase_tests(r):
 rows=[]
 for mode,offset,rc,mask in product((1,3),(0,3,64,124,125,250),(0,1),(0,1)):
  with setup(r) as m:
   m.uc.reg_write(UC_ARM_REG_PRIMASK,mask);q=request(m,mode);assert q[0]==0xa0 and q[3]==9 and q[13]==255 and q[14]==(64 if mode==3 else 0),q.hex()
   time(m,2000,offset);m.put32(BUSY,0);m.stub(0x230039a0,value=rc)
   events=[];h=m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:events.append((m.reg('pc'),p)) if p>=0x50000000 else None)
   if mode==1:assert m.run(SUBMIT,0x23021000,8)==rc
   else:
    # Exact existing completion branch: native busy and special-report gates passed.
    m.put32(BUSY,1);m.uc.mem_write(0x23008b7d,b'\0');hid.reset_queue(m,Q,1,0,25,3);m.run(COMPLETE)
   m.uc.hook_del(h);assert not events,events
   expected=(offset<=124 and (mode==3 or rc==0));s=state(m);assert (s>>14)==int(mode==3) and ((s>>8)&63)==int(expected) and (s&127)==(offset if expected else 127),(mode,offset,rc,mask,hex(s),expected)
   assert m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
   q=request(m,2);assert q[0]==0xa0 and not(q[13]&128) and (q[14]&63)==int(expected)
   rows.append(dict(mode=mode,offset=offset,rc=rc,mask=mask,accepted=expected))
 with setup(r) as m:
  for mode in (1,3):
   assert request(m,mode)[0]==0xa0
   for k in range(66):
    time(m,10000+k*125,27);m.put32(BUSY,0)
    if mode==1:m.run(SUBMIT,0x23021000,8)
    else:m.put32(BUSY,1);m.uc.mem_write(0x23008b7d,b'\0');hid.reset_queue(m,Q,1,0,25,3);m.run(COMPLETE)
   s=state(m);assert ((s>>8)&63)==63 and not(s&128) and (s&127)==27,hex(s)
 return rows

def main():
 old,r,layout=build30() # compare functional rows without instruction index
 a=submit_test(old,True);b=submit_test(r,True);assert [x[:3] for x in a]==[x[:3] for x in b];ep0,ep1=endpoint_tests(old),endpoint_tests(r);assert [x[:-1] for x in ep0]==[x[:-1] for x in ep1];costs=sorted(set(y[-1]-x[-1] for x,y in zip(ep0,ep1)))
 _,mouse=mousebuild();assert ordinary(old,mouse,R,S,Arm)==ordinary(r,mouse,R,S,Arm)
 rows=phase_tests(r);out=dict(model_only=True,physical_tested=False,usb_cases=len(rows),submit_cases=len(a),rows=rows,receiver_ack_ordinary=208,endpoint_cases=len(ep0),extra_instructions_to_endpoint=costs,layout=layout,no_rf_tags=True,peripheral_writes=0)
 (Path(__file__).resolve().parent/'usb32.json').write_text(json.dumps(out,indent=2),encoding='utf-8');print('PASS',len(rows),'native USB service phase cases;',len(a),'stock submit cases; 208 ordinary ACKs')
if __name__=='__main__':main()