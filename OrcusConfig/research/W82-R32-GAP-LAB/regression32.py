from verify32 import *
from usb_head_guard import setup as usb_setup,interleave,FIRST,END,Q
from phase_rf_closedloop import RX_STATE,R_SEQ,RX_ACK,QUEUE,R_TIMER as RT
from replay import peripherals
from phase_stock_probe import mapped
from unicorn import UC_HOOK_CODE

def direct(old,new):
 snapshots=[]
 for im in (old,new):
  rows=[]
  with Arm(im,layout=R.LAYOUT) as c:
   offers=[];trace=[];c.stub(0x230039a0,effect=lambda a:offers.append(bytes(a.uc.mem_read(a.reg('r2'),8))) or rc);c.add_hook(UC_HOOK_CODE,lambda u,p,z,d:trace.append(p));c.ends.add(END)
   for n,i,busy,rc in product((0,1,2,25),range(25),(0,1),(0,1,255)):
    usb_setup(c,n,i,busy);offers.clear();trace.clear();c.run(FIRST);rows.append((tuple(offers),c.u32(BUSY),bytes(c.uc.mem_read(Q,640)),len(trace)))
  snapshots.append(rows)
 assert [x[:3] for x in snapshots[0]]==[x[:3] for x in snapshots[1]]
 cases=0
 for n,i,rc in product((1,2,25),range(25),(0,1,255)):
  a=interleave(old,True,n,i,rc);b=interleave(new,True,n,i,rc);assert a==b,(n,i,rc,a,b);cases+=1
 return dict(direct_cases=len(snapshots[0]),interleave_cases=cases,extra_direct_instructions=sorted(set(y[3]-x[3] for x,y in zip(*snapshots))))

def host(r):
 cases=0
 with setup(r) as m:
  for action in (0,1,2,3,5):
   q=request(m,action);assert q[0]==0xa0 and q[3]==9 and q[9:13]==struct.pack('<I',0x12345678);cases+=1
  for action,magic,nonce,target in ((4,MAGIC,1,0),(0,MAGIC,0,0),(0,0x2952,1,0),(0,MAGIC,1,2),(255,MAGIC,1,0)):
   before=state(m);q=request(m,action,magic,nonce,target);assert q[0]==0xa3 and state(m)==before;cases+=1
 return cases

def no_rf(r):
 with Arm(r,layout=R.LAYOUT) as d:
  d.uc.mem_map(GRTC&~4095,4096);peripherals(d);d.put32(0x5302c000+0x500,9);d.uc.mem_write(0x23004443,b'\x80');d.uc.mem_write(R_SEQ,b'\0\0');d.uc.mem_write(QUEUE,bytes([0,1,0,0,25]));d.uc.mem_write(0x2300456b,b'\0');d.ends.add(mapped(0xe0c5498,R.LAYOUT.copies));start=mapped(0xe0c5460,R.LAYOUT.copies)
  assert request(d,5)[0]==0xa0
  for k in range(1,256):
   t=2000+125*k;d.put32(GRTC,t);d.put32(GRTC+4,0);d.run(SERVICE,0,0,0x23021000,(t//125)&16383);d.put32(GRTC,t+70);d.put32(RT+0x554,24)
   d.uc.mem_write(RX_STATE+0x109,bytes([7,0,2])+bytes(13));d.setreg('r2',0);d.setreg('r4',RX_STATE);d.setreg('r5',0);d.setreg('r7',1);d.setreg('r8',R_SEQ+1);d.run(start)
   ack=bytes(d.uc.mem_read(RX_ACK,7));assert ack[0]==2 and ack[2]==0xa8,(k,ack.hex())
  assert (state(d)>>14)==2 and ((state(d)>>8)&63)==63 and not(state(d)&128) and (state(d)&127)==70,hex(state(d))
 return 255

def main():
 old,r,layout=build30();check_entries(old,R.LAYOUT,[(SUB,SUB+4),(DONE,DONE+4),(R.flash_source(SUB),R.flash_source(SUB)+4),(R.flash_source(DONE),R.flash_source(DONE)+4)]);out=direct(old,r);out.update(host_cases=host(r),motion_acks_no_tags=no_rf(r),model_only=True);(Path(__file__).resolve().parent/'regression32.json').write_text(json.dumps(out,indent=2));print(out)
if __name__=='__main__':main()