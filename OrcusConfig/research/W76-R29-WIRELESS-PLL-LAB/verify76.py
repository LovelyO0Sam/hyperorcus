from firmware76 import *
from mouse_loop76 import ACK_SITE,REC_SITE
from native_restore import init,RADIO_IRQ
from phase_rf_closedloop import PACKET,R_TIMER
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_PRIMASK
from itertools import product
RF=D+76
def setup(b,im,n=1,link=True):
 m=Arm(im,layout=S.LAYOUT);init(m,n,link)
 m.stub(0xe0745bc,value=1);m.run(b.symbols['init65'],2)
 m.uc.mem_write(e1.TRANSPORT,b'\1');m.uc.mem_write(M.TICKS,bytes([8]));m.uc.mem_write(M.DIVIDER,b'\1')
 m.uc.mem_map(e1.GRTC&~4095,4096)
 m.put32(R_TIMER+0x510,5);m.put32(R_TIMER+0x200,8);m.put32(R_TIMER+0x304,0x480000);m.put32(R_TIMER+0x508,0)
 for off,value in ((0x540,0),(0x544,109),(0x548,108),(0x54c,125),(0x550,0),(0x554,78),(0x558,115)):
  m.put32(R_TIMER+off,value)
 m.ends.update((0x230038ae,0x230039a0));return m
def stats(m):return struct.unpack('<12I',m.uc.mem_read(RF,48))
def marker(m,k,phase=56,t=None,kind=0xa8,tag=0xd9,length=5,mask=0,flags=0):
 if t is None:t=1000+125*k
 m.put32(e1.GRTC,t&0xffffffff);m.put32(e1.GRTC+4,flags|((t>>32)&0xfffff))
 m.uc.mem_write(PACKET+0x146,bytes([length,0,kind,tag,phase,k,0]))
 m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
 for i in range(13):m.setreg('r'+str(i),0x500+i)
 m.setreg('r4',PACKET);old=[m.reg('r'+str(i)) for i in range(13)];sp=m.reg('sp')
 m.run(ACK_SITE)
 assert m.reg('pc')==(0x230038ae if kind==0xa8 else 0x230039a0)
 assert all(m.reg('r'+str(i))==old[i] for i in range(13) if i!=3) and m.reg('r3')==kind
 assert m.reg('sp')==sp and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
def qualify(m,phase,mask=0):
 for k in (4,8,12,16,20):marker(m,k,phase,mask=mask)
 return stats(m)
def direct_restore(m):
 m.ends.update((0x23004a68,0x23004a6e));m.run(REC_SITE)
 assert m.reg('pc') in (0x23004a68,0x23004a6e)
 m.ends.difference_update((0x23004a68,0x23004a6e))
def event(m,off):
 if off==0x14c:m.ends.update((0x23004a68,0x23004a6e))
 m.put32(R_TIMER+off,1);m.run(RADIO_IRQ)
 if off==0x14c:m.ends.difference_update((0x23004a68,0x23004a6e))
 assert m.u32(R_TIMER+off)==0
def check():
 b,im=build();cases=0
 for phase,n,link,mask in product((56,72),(0,1,2),(True,False),(0,1)):
  with setup(b,im,n,True) as m:
   s=qualify(m,phase,mask)
   period=126 if phase<64 else 124
   assert s[4]==period and s[6]==1 and m.u32(R_TIMER+0x54c)==period,(phase,n,link,s)
   assert m.byte(0x23007d01)==0 # No native ACK/ownership flag modified.
   m.uc.mem_write(M.RADIO_STATE+2,bytes([int(link)]))
   event(m,0x158);event(m,0x14c)
   assert m.u32(R_TIMER+0x54c)==125 and stats(m)[4]==0 and stats(m)[7]==1,(phase,n,link,stats(m))
   for off,val in ((0x544,109),(0x548,108),(0x554,78),(0x558,115)):assert m.u32(R_TIMER+off)==val
   cases+=1
 # Native mode changes or external owner: never overwrite a differing period.
 for current in (125,126,130):
  with setup(b,im) as m:
   assert qualify(m,56)[4]==126
   m.put32(R_TIMER+0x54c,current)
   if current==125:
    for off,val in ((0x544,109),(0x548,108),(0x554,78),(0x558,115)):m.put32(R_TIMER+off,val)
   direct_restore(m)
   assert m.u32(R_TIMER+0x54c)==(125 if current in (125,126) else 130)
   assert stats(m)[4]==(126 if current==130 else 0);cases+=1
 for broken in ('nominal','mode','rate','external_pending','companion','compare_event'):
  with setup(b,im) as m:
   if broken=='nominal':m.put32(0x23007d08,250)
   elif broken=='mode':m.uc.mem_write(0x23007d00,b'\2')
   elif broken=='rate':m.uc.mem_write(0x23007bec,b'\x40')
   elif broken=='external_pending':m.uc.mem_write(0x23007d01,b'\1')
   elif broken=='companion':m.put32(R_TIMER+0x544,111)
   elif broken=='compare_event':m.put32(R_TIMER+0x158,1)
   s=qualify(m,56);assert s[4]==0 and s[6]==0 and m.u32(R_TIMER+0x54c)==125,(broken,s);cases+=1
 for bad in ('length','marker','phase','duplicate','skip','slow','clock','unpaired','wired','rate'):
  with setup(b,im) as m:
   for i,k in enumerate((4,8,12,16,20,24)):
    kw={}
    if bad=='length':kw['length']=6
    elif bad=='marker':kw['tag']=0xde
    elif bad=='phase':kw['phase']=124
    elif bad=='duplicate':k=4
    elif bad=='skip':k=4+i*8
    elif bad=='slow':kw['t']=1000+i*10000
    elif bad=='clock':kw['flags']=1<<30
    elif bad=='unpaired':m.uc.mem_write(M.RADIO_STATE+2,b'\0')
    elif bad=='wired':m.uc.mem_write(e1.TRANSPORT,b'\0')
    elif bad=='rate':m.uc.mem_write(M.TICKS,b'\4')
    kw.setdefault('phase',56);marker(m,k,**kw)
   assert stats(m)[6]==0 and m.u32(R_TIMER+0x54c)==125,(bad,stats(m));cases+=1
 # R29 bounded trial: multiple earliness observations, actual restoration after each.
 with setup(b,im) as m:
  for k in range(4,253,4):
   marker(m,k)
   if stats(m)[4]:
    direct_restore(m);assert m.u32(R_TIMER+0x54c)==125
  s=stats(m);assert 0<s[6]<=8 and s[6]==s[7] and s[4]==0,s
  cases+=1
 out=dict(cases=cases,nominal_restore_cases=24,physical_tested=False,radio_mmio_actual=0,sensor_exposure=False,receiver_feedback_required=True,bounded_corrections=8)
 (LAB/'mouse76-native.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
 print(out)
if __name__=='__main__':check()


