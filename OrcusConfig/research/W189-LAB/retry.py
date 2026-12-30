from stall import *
def next_packet(m,out,expected):
 m.run(ISR)
 assert not m.byte(BUSY) and m.u32(0x2300bb84)==1 and m.u32(q.Q+32)==len(expected)
 m.run(POLL);assert m.byte(BUSY) and m.byte(AGE)==0
 complete(m,7);m.run(ISR);m.run(ISR)
 for _ in range(1+len(expected)):m.run(q.THREAD)
 assert out==expected+[q.decode(q.payload(7))] and not m.u32(q.Q+32)
def run():
 b,im=build()
 n=0
 for mode,mask,delay,kind in itertools.product((0,1),(0,1),(32,47,48,63,64,65,256),('stop','late','partial','both')):
  with fixture(im,mode,8,mask) as (m,out,failed,writes):
   repeat(m,delay)
   assert writes==[(spi+0x104,0)]+[(spi+4,1)]*(1+(delay>=48)+max(0,(delay-64)//128)),(delay,writes)
   assert m.byte(BUSY) and m.byte(AGE)==(delay if delay<64 else 64+(delay-64)%128) and not failed
   if kind in ('stop','both'):m.put32(spi+0x104,1)
   if kind!='stop':complete(m,5,6 if kind=='partial' else 7)
   repeat(m,1)
   if kind!='stop':
    assert writes[-1]==(NV+256,32)
    m.run(ISR)
   next_packet(m,out,[q.decode(q.payload(5))] if kind in ('late','both') else [])
   n+=1
 lost=0
 for before,after in itertools.product((0,32),repeat=2):
  with fixture(im) as (m,out,failed,writes):
   complete(m,5);m.put32(NV+256,before);repeat(m,32)
   assert writes==[(NV+256,32)]*(before==0)
   m.put32(NV+256,after);repeat(m,300)
   assert writes==[(NV+256,32)]*((before==0)+(after==0)) and m.byte(AGE)==236
   m.run(ISR);next_packet(m,out,[q.decode(q.payload(5))]);lost+=1
 accepted=reject=0
 for length,rc,tc in itertools.product((6,8),range(11),range(11)):
  with fixture(im) as (m,out,failed,writes):
   if length==8:
    complete(m,2);m.run(ISR);m.run(q.THREAD);out.clear()
    assert m.run(0xe06dc34,0x16,8)==1
   complete(m,4,rc,tc);m.run(ISR)
   good=(rc==tc==length+1)
   next_packet(m,out,[q.decode(q.payload(4))] if good else [])
   accepted+=good;reject+=not good
 with fixture(im) as (m,out,failed,writes):
  repeat(m,4096)
  assert m.byte(AGE)==128 and m.byte(BUSY)==1 and not m.u32(q.Q+32) and not failed
  assert writes==[(spi+0x104,0)]+[(spi+4,1)]*33
  m.put32(spi+0x104,1);repeat(m,1);next_packet(m,out,[])
 for mode,drop in itertools.product((0,1),(1,3,7)):
  with fixture(im,mode) as (m,out,failed,writes):
   complete(m,5);repeat(m,32)
   for j in range(drop):
    m.put32(NV+256,0);repeat(m,16 if not j else 32)
    assert writes==[(NV+256,32)]*(j+2)
   m.run(ISR);next_packet(m,out,[q.decode(q.payload(5))])
 return dict(late_resume=True,repeated_irq=6,stop_end=n,irq=lost,length_pass=accepted,length_discard=reject,unresponsive_held=4096,physical=False)
if __name__=='__main__':
 r=run();print(r);(LAB/'retry.json').write_text(json.dumps(r,indent=2))
