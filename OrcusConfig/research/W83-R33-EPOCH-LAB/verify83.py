import sys,struct,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'W76-R29-WIRELESS-PLL-LAB'))
from firmware83 import *
from passive83 import SITE,SEQ,PAGE1,PAGE2
from verify76 import setup,PACKET,R_TIMER
from unicorn import UC_HOOK_MEM_WRITE
from unicorn.arm_const import UC_ARM_REG_APSR,UC_ARM_REG_PRIMASK

def tag(m,index,phase,t,seq=0,high=0,marker=0xd9,length=5):
 m.uc.mem_write(SEQ,b'\0');m.put32(e1.GRTC,t);m.put32(e1.GRTC+4,high);m.uc.mem_write(PACKET+0x146,bytes([length,seq<<1,0xa8,marker,phase,index,0]));m.setreg('r4',PACKET)
 old=[m.reg('r'+str(i)) for i in range(13)];sp=m.reg('sp');m.uc.reg_write(UC_ARM_REG_APSR,0xa0000000);m.uc.reg_write(UC_ARM_REG_PRIMASK,1);m.ends.add(SITE+8)
 writes=[];h=m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,z)));m.run(SITE);m.uc.hook_del(h);m.ends.remove(SITE+8)
 assert all(p<0x50000000 for p,z in writes),writes
 assert all(m.reg('r'+str(i))==old[i] for i in range(13) if i not in (0,8));assert m.reg('r0')==seq<<1 and m.reg('r8')==SEQ and m.reg('sp')==sp
 assert m.uc.reg_read(UC_ARM_REG_APSR)&0xf8000000==0xa0000000 and m.uc.reg_read(UC_ARM_REG_PRIMASK)==1

def pages(m):return list(m.uc.mem_read(D+76,8)),list(m.uc.mem_read(D+96,4))+list(m.uc.mem_read(D+108,4))
def query(m,magic,target):
 q=bytearray(packet(kind='rfstats'));q[2]=target;q[12:14]=struct.pack('<H',magic);m.uc.mem_write(M.PACKET,bytes(q));m.run(M.GROUP1);return bytes(m.uc.mem_read(M.PACKET,64))
def main():
 b,im=build();res=[]
 scenarios=[('normal',[(4+4*i,54,1000+i*500) for i in range(5)],[5,5,5,5,5,5,4,4],[4,5,4,4,4,54,54,54]),('wrap',[(4+4*i,p,1000+i*500) for i,p in enumerate([122,124,1,3,5])],[5,5,5,0,0,0,0,0],[0,5,4,4,4,1,124,5]),('gap',[(4+8*i,54,1000+i*1000) for i in range(3)],[3,3,3,3,3,3,0,0],[0,3,2,2,2,54,54,54]),('badtime',[(4+4*i,54,1000+i*10) for i in range(3)],[3,3,3,3,3,3,2,0],[0,3,2,0,0,54,54,54]),('jumps',[(4+4*i,p,1000+i*500) for i,p in enumerate([30,90,30,90])],[4,4,4,4,4,4,3,3],[0,4,3,3,0,30,90,90])]
 for name,samples,e1,e2 in scenarios:
  with setup(b,im) as m:
   for k,p,t in samples:tag(m,k,p,t)
   a,z=pages(m);assert a==e1 and z==e2,(name,a,z,e1,e2);res.append(dict(name=name,page1=a,page2=z))
   for target in (0,2):
    for op,expected in ((9,[0]*8),(10,a),(11,z)):
     q=query(m,MAGIC+op,target);assert q[0]==0xa0 and q[3]==18 and q[14:16]==struct.pack('<H',SCHEMA) and list(q[16:24])==expected,(name,op,target,q.hex())
   for target in (1,3,255):assert query(m,MAGIC+11,target)[0]==0xa3
   assert query(m,MAGIC+12,2)[0]==0xa3
 for mode in ('seq','link','clock','marker','length','badindex'):
  with setup(b,im) as m:
   if mode=='link':m.uc.mem_write(M.RADIO_STATE+2,b'\0')
   args=dict(seq=int(mode=='seq'),high=(1<<16 if mode=='clock' else 0),marker=(0 if mode=='marker' else 0xd9),length=(2 if mode=='length' else 5));tag(m,1 if mode=='badindex' else 4,54,1000,**args)
   a,z=pages(m);expected={'seq':[1,0,0,0,0,0,0,0],'link':[1,1,0,0,0,0,0,0],'clock':[1,1,1,1,1,0,0,0],'marker':[0]*8,'length':[0]*8,'badindex':[1,1,1,1,0,0,0,0]}[mode]
   assert a==expected and z[:5]==[0]*5,(mode,a,z);res.append(dict(name=mode,page1=a,page2=z))
 with setup(b,im) as m:
  m.uc.mem_write(D+76,bytes([255])*8);m.uc.mem_write(D+96,bytes([255])*4);m.uc.mem_write(D+108,bytes([255,20,100,54]));tag(m,4,54,1000);a,z=pages(m);assert a==[255]*8 and z[:5]==[255]*5
 assert b.image.get(S.flash_source(0x23003998),8)==im.get(S.flash_source(0x23003998),8)
 assert b.image.get(S.flash_source(0x23004a5c),8)==im.get(S.flash_source(0x23004a5c),8)
 (HERE/'phase83.json').write_text(json.dumps(dict(cases=len(res)+1,model_only=True,peripheral_writes=0,page1=PAGE1,page2=PAGE2,scenarios=res),indent=2),encoding='utf-8');print('PASS',len(res)+1,'raw gate census, circular shadow, nonce pages, no peripheral writes')
if __name__=='__main__':main()