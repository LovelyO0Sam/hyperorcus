import dual
from receiver37 import *
from phase_timing_w9 import BUSY,SUBMIT,COMPLETE,submit_test,check_entries
from phase_slot_w11 import endpoint_tests
from phase_rf_ack_lifecycle import ordinary
from regression33 import direct
from unicorn import UC_HOOK_CODE
import firmware87 as w
def check():
 old,new,layout=build37();_,baseline,_=build30()
 check_entries(old,R.LAYOUT,[(SUB,SUB+4),(DONE,DONE+4),(R.flash_source(SUB),R.flash_source(SUB)+4),(R.flash_source(DONE),R.flash_source(DONE)+4)])
 from verify28 import packet,request
 cases=0
 for op,n in ((0x81,16),(0x80,1),(0x95,8),(0x9d,32),(0xf6,7),(0xf8,7)):
  outs=[]
  for im in (w.Image(Path(__file__).resolve().parents[2]/'DEEPSEEK-STOCK-LAB/v1.10/inputs/receiver_cpurad.hex'),new):
   with Arm(im,layout=R.LAYOUT) as d:
    def copy(c):
     dest,src,size=(c.reg("r0"),c.reg("r1"),c.reg("r2"));c.uc.mem_write(dest,bytes(c.uc.mem_read(src,size)));return dest
    d.stub(0xe0c27fa,effect=copy)
    q=bytearray(packet());q[3]=n;q[5]=op
    try:outs.append(request(d,bytes(q)))
    except Exception as e:raise RuntimeError(f"stock command {op:#x} execution {d.reg('pc'):#x}: {e}") from e
  assert outs[0]==outs[1],(op,outs);cases+=1
 assert cases==6
 with dual.setup(new) as d:
  dual.sof(d,875,0);dual.sof(d,1000,1)
  assert dual.request(d,1)[0]==160
  dual.sof(d,(1<<62)+1125,2)
  dual.sof(d,1250,3)
  dual.ack(d,1270,16)
  assert not d.byte(PHASE) and d.byte(DIAG)&127==127 and d.byte(DIAG+1)==0
  dual.sof(d,1375,4);assert dual.ack(d,1395,16)[0]==5
  assert d.byte(DIAG+1)==4
  assert dual.request(d,1)[0]==160
  dual.sof(d,1500,5);dual.ack(d,1520,16)
  assert d.byte(DIAG+1)==5
 out=direct(baseline,new);out.update(stock_reads=cases,bad_clock_auto_reacquire=True)
 a=submit_test(baseline,True);b=submit_test(new,True);assert [x[:3] for x in a]==[x[:3] for x in b]
 ep0,ep1=endpoint_tests(baseline),endpoint_tests(new);assert [x[:-1] for x in ep0]==[x[:-1] for x in ep1]
 mouse=w.Image(w.LAB.parent.parent/"W209-LAB/W209.hex");assert ordinary(old,mouse,R,S,Arm)==ordinary(new,mouse,R,S,Arm)
 costs=[]
 for im in (baseline,new):
  with dual.setup(im) as d:
   d.stub(0x230039a0,value=0);d.put32(BUSY,0)
   tr=[];h=d.uc.hook_add(UC_HOOK_CODE,lambda u,p,z,x:tr.append(p));d.run(SUBMIT,0x23021000,8)
   costs.append(len(tr));d.uc.hook_del(h)
 with dual.setup(new) as d:
  assert dual.request(d,2)[0]==160
  for k in range(255):
   dual.sof(d,1000+k*125,k);a=dual.ack(d,1080+k*125,16);assert a[0]==2 and a[2]==168
 assert costs==[41,29],costs
 out.update(usb_submit_R33_R37=costs,manual_stop_no_tag=255,ordinary=208,submit=len(b),endpoints=len(ep1),physical_tested=False)
 print(out);(w.LAB/'usb41.json').write_text(json.dumps(out,indent=2))
if __name__=='__main__':check()
