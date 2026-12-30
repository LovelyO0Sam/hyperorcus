from verify28 import *
from usb_head_guard import check as usb_head_check
from phase_slot_w11 import endpoint_tests
def worker(d,q):
    d.uc.mem_write(PACK,q);d.stub(0xe0bb748,value=0)
    d.ends.add(0xe0b3188);d.run(0xe0b3130);assert d.reg('pc')==0xe0b3188
    return bytes(d.uc.mem_read(PACK,64))
def main():
 old,new,layout=build_r28()
 results=check()
 # Actual native outer task's A0-to-A1 and queue notification contract.
 with Arm(new,layout=R.LAYOUT) as d:
  for action,count,result in ((0,0,0),(1,0,255),(0,0,255),(2,0,127),(0,0,127)):
   q=bytearray(packet(action));q[0]=0
   a=worker(d,bytes(q));assert a[0]==0xa1 and a[3]==9 and a[6:13]==q[6:13] and a[13:15]==bytes([result,count]),a.hex()
  # Native link reset wrapper (hardware portions modeled) leaves receiver diagnostic data intact.
  d.uc.mem_write(DIAG,bytes([63,255]))
  d.stub(0xe0b17a8,value=1);d.stub(0x2300229c,value=0)
  assert d.run(0xe0b1e50)==1
  assert bytes(d.uc.mem_read(DIAG,2))==bytes([63,255])
  a=worker(d,bytes(bytearray(packet(0))));assert a[13:15]==bytes([63,255])
 # Existing R27 USB head/endpoint lifecycle must remain unchanged.
 assert endpoint_tests(old)==endpoint_tests(new)
 baseline_old=baseline();r26=receiver_r26(baseline_old)
 results['usb_head']=usb_head_check(r26,new)
 results.update(native_worker_cases=6,mouseless_receiver_retention_modeled=True,endpoint_old_new_equal=True)
 (HERE/'full28.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
 print(results)
if __name__=='__main__':main()
