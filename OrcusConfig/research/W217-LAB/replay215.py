"""Replay 8000 synthetic host slots. No assumption that a host slot means delivered motion."""
from test_loop import *
import subprocess
subprocess.run([sys.executable,'-B','emit.py'],cwd='rx',check=True)
rows=json.loads(Path('rx/acks.json').read_text())
assert len(rows)==2000 and Image('W217.hex').mem==im.mem
with device(1) as m:
 w.configure(m,1,0,8)
 delivered=[]
 # Real callback -> stock RF queue -> stock dequeue. Only RF notification
 # and the radio consumer schedule are synthetic.
 assert m.u32(0x23003f5c)==m.u32(0x2300403c)==M.RADIO_STATE
 for n in range(3):m.run(0xe0745e4,n)
 queue=m.u32(0x23004cc4)+2*0x12a
 assert queue==0x2300ed8c and m.byte(queue+4)==8
 m.stub(0xe06d69c,value=0)
 def capture(u,k,a,n,v,d):
  if a==TIMER+0x54:m.put32(TIMER+0x554,89+delay)
 m.add_hook(UC_HOOK_MEM_WRITE,capture,begin=TIMER+0x54,end=TIMER+0x54)
 cc=[m.u32(TIMER+0x540+j*4) for j in (0,1,4,3,5)]
 dropped=accepted=0
 epoch=rows[0][0]-3*125
 ticks=epoch*16+32*16
 for j in range(8000):
  if j%4==3:
   t,h=rows[j//4];a=bytes.fromhex(h)
   assert t==epoch+j*125 and t+a[4]<ticks//16
   if (j//4)%23 in (5,6,7):dropped+=1
   else:
    send_time=t+a[4]
    ack(m,send_time,a)
    accepted+=int(m.byte(HW+38)==2)
  payload=bytes([0xa4,0xbf])+struct.pack('<hh',j+1,-j-1)
  delay=31+(j*73)%289
  for phase,channel in enumerate((0,1,4,3,5)):
   assert m.byte(HW+1)==phase
   pubs=[m.u32(TIMER+0x1c0+4*k) for k in range(6)]
   assert pubs[channel]==0x80000000 and sum(pubs)==0x80000000
   assert m.u32(SPIM+0x80)==0x80000000 and m.u32(DPPIC+0x500)==3
   if phase==0:m.put32(TIMER+0x148,1)
   if phase==3:m.uc.mem_write(rx,b'\xff'+payload)
   stamp=ticks+cc[phase]-cc[0]+(80 if phase==3 else 0)+(delay if not phase else 32)
   end(m,stamp//16,89)
   if phase==3:
    drain(m,b);m.run(q.THREAD)
    assert m.run(0x23004cc8,2,0x23022100,4)==1,j
    delivered.append(bytes(m.uc.mem_read(0x23022100,4)))
    assert delivered[-1]==payload[2:] and m.byte(queue+1)==1,(j,delivered[-1],payload)
  # Model three tick CLEAR overhead. No RF transmission or USB delivery implied.
  ticks+=m.u32(TIMER+0x548)+3
 assert m.u32(HW+4)==m.u32(HW+52)==m.u32(HW+108)==8000
 assert not any(m.u32(HW+x) for x in (8,100,124)) and not m.byte(HW+121)
 assert accepted+dropped==1999
 data=dict(host_slots=8000,synthetic_dma_ends=40000,callbacks=len(delivered),dropped_ack_groups=dropped,
  accepted_references=accepted,short=m.u32(HW+40)&65535,long=m.u32(HW+40)>>16,
  physical_tested=False,usb_reports_measured=False,callback_stub=False,rf_queue_dequeues=len(delivered),rf_notification_stub=True,forced_irq_delivery=True)
 Path('replay.json').write_text(json.dumps(data,indent=2));print(data)
