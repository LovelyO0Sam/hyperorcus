"""W118 separate native button-report and chunk queue lifecycles."""
from audit import *
PEEK=0x23002dc0
POP=0x23002e08
PEEKBUF=D+0x400

def button_life(im):
 rows=[]
 with Arm(im,layout=S.LAYOUT) as m:
  f=life.Fixture(m)
  for rate,start,speed,failure,pattern in itertools.product(P['rates'],(0,24),(0,1),('allocfail','enqueuefail'),(0,0x89)):
   f.reset(0,0,2,start,speed,failure)
   m.uc.mem_write(P['rate'],bytes([rate]));m.uc.mem_write(0x2300e1f7,b'\x00')
   m.uc.mem_write(D,bytes([pattern])+bytes(7))
   chain=[f.capture(m.run(P['entry'],2,D,1))]
   assert m.byte(Q+1)==0
   chain.append(f.capture(m.run(FIRST)));assert not f.pending
   f.result='ok';chain.append(f.capture(m.run(FIRST)));assert f.pending
   assert f.pending[0][1]==bytes([pattern])+bytes(7)
   chain.append(f.capture(f.lifecycle(1)));assert not f.pending
   chain.append(f.capture(f.lifecycle(5)))
   chain.append(f.capture(m.run(FIRST)));assert f.pending
   chain.append(f.capture(f.consume()));assert not f.pending and m.byte(Q+1)==1 and m.u32(BUSY)==0
   rows.append(chain)
 return rows

def aux_life(im):
 rows=[]
 with Arm(im,layout=S.LAYOUT) as m:
  for typ,length,start,rate,pri in itertools.product((6,7,8,9,10),(1,8,9,12,13,24,25,64),(0,24),(1,8),(0,0x60)):
   reset_queue(m,Q,0,start,25,3);reset_queue(m,AUXQ,0,start,25,6)
   source=bytes((i*23+typ)&255 for i in range(128));m.uc.mem_write(D,source);m.uc.mem_write(P['rate'],bytes([rate]))
   m.uc.reg_write(UC_ARM_REG_BASEPRI,pri);m.uc.reg_write(UC_ARM_REG_PRIMASK,0)
   chain=[]
   for step in range(2):
    result=m.run(P['entry'],typ,D,length)
    assert result==1 and m.reg('sp')==STACK
    pieces=[]
    for j in range(25):
     m.uc.mem_write(PEEKBUF,b'\xcd'*32)
     rc=m.run(PEEK,5,PEEKBUF)
     if not rc:break
     assert m.byte(PEEKBUF)==16
     raw=bytes(m.uc.mem_read(PEEKBUF+2,16))
     # Compare explicitly repeated peek before pop; all data and canaries.
     m.uc.mem_write(PEEKBUF,b'\xcd'*32)
     assert m.run(PEEK,5,PEEKBUF)==1 and bytes(m.uc.mem_read(PEEKBUF+2,16))==raw
     assert m.run(POP,5)==1
     pieces.append(raw)
    assert m.byte(AUXQ+1)==1 and m.run(POP,5)==0
    assert bytes(m.uc.mem_read(D,128))==source
    chain.append((result,pieces,bytes(m.uc.mem_read(AUXQ-4,648))))
   # Native generic producer rejects when full, preserving stock behavior,
   # regardless of whether it had to initialize a record first.
   reset_queue(m,AUXQ,25,start,25,6)
   chain.append((m.run(P['entry'],typ,D,length),bytes(m.uc.mem_read(AUXQ-4,648))))
   assert chain[-1][0]==0
   assert m.uc.reg_read(UC_ARM_REG_BASEPRI)==pri
   rows.append(chain)
 return rows

def nested(im,modern):
 rows=[]
 with Arm(im,layout=S.LAYOUT) as m:
  for typ,inner,n,start,k in itertools.product((2,7),(2,3,7),(0,24),(0,24),(0,1,2)):
   # type 2 goes directly to no-op path if Q1 not empty, so Q1 is empty
   # for initializations; stress full/nearly full Q5 with independent Q1.
   reset_queue(m,Q,0,start,25,3);reset_queue(m,AUXQ,n,start,25,6)
   m.uc.mem_write(D,bytes(range(32)));m.uc.mem_write(D+64,bytes(range(32,64)))
   m.uc.mem_write(P['rate'],b'\x08');m.uc.mem_write(0x2300e1f7,b'\x42')
   m.uc.reg_write(UC_ARM_REG_BASEPRI,0);m.uc.reg_write(UC_ARM_REG_PRIMASK,0)
   a=0x23002ac6 if typ==2 else 0x23002a58
   at=(a,a+12,a+4 if modern else 0xe088654)[k]
   assert m.preempt((P['entry'],(typ,D,8)),(P['entry'],(inner,D+64,8)),at)
   assert m.reg('sp')==STACK and m.uc.reg_read(UC_ARM_REG_BASEPRI)==0
   rows.append((m.reg('r0'),m.byte(0x2300e1f7),bytes(m.uc.mem_read(Q-4,648)),bytes(m.uc.mem_read(AUXQ-4,648))))
 return rows

def main():
 out={}
 for v in ('W112','W113'):
  _,old=pinned(v);new=candidate(old)
  a,b=button_life(old),button_life(new);assert a==b
  c,d=aux_life(old),aux_life(new);assert c==d
  e,f=nested(old,False),nested(new,True);assert e==f
  out[v]=dict(button_usb_fail_retry_disconnect_cases=len(a),auxiliary_enqueue_peek_repeat_pop_full_reject_cases=len(c),nested_private_stack_cases=len(e))
 print(json.dumps(out,indent=2))
 (LAB/'lifecycle.json').write_text(json.dumps(out,indent=2)+'\n','utf-8')
if __name__=='__main__':main()
