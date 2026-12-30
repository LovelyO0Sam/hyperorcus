import sys,struct,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'W76-R29-WIRELESS-PLL-LAB'))
from firmware77 import *
from passive77 import SITE,SEQ,NAMES,R_TIMER
from verify76 import setup,PACKET
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_CODE
from unicorn.arm_const import UC_ARM_REG_APSR,UC_ARM_REG_PRIMASK
from itertools import product

def req(m,magic,target=2,cmd=0x96):
 q=bytearray(packet(kind='rfstats'));q[2]=target;q[5]=cmd;q[12:14]=struct.pack('<H',magic)
 m.uc.mem_write(M.PACKET,bytes(q));m.run(M.GROUP1);return bytes(m.uc.mem_read(M.PACKET,64))
def run(b,im,seq,case):
 with setup(b,im) as m:
  m.uc.mem_write(SEQ,b'\0');a=bytearray([5,seq<<1,0xa8,0xd9,54,4,0])
  if case=='marker':a[3]=0
  if case=='length':a[0]=2
  if case=='ordinary':a[2]=0xaa
  if case=='phase':a[4]=124
  if case=='link':m.uc.mem_write(M.RADIO_STATE+2,b'\0')
  if case=='owner':m.uc.mem_write(0x23007d01,b'\1')
  if case=='compares':m.put32(R_TIMER+0x544,0)
  if case=='events':m.put32(R_TIMER+0x158,1)
  if case=='dynamic':m.put32(R_TIMER+0x550,74)
  if case=='saturation':m.uc.mem_write(D+76,bytes([255])*8)
  m.uc.mem_write(PACKET+0x146,bytes(a));m.setreg('r4',PACKET)
  m.ends.add(SITE+8)
  old=[m.reg('r'+str(i)) for i in range(13)];sp=m.reg('sp');m.uc.reg_write(UC_ARM_REG_APSR,0xa0000000);m.uc.reg_write(UC_ARM_REG_PRIMASK,1)
  writes=[]
  h=m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((p,z)))
  m.run(SITE);m.uc.hook_del(h)
  assert all(p<0x50000000 for p,z in writes),writes
  assert all(m.reg('r'+str(i))==old[i] for i in range(13) if i not in (0,8))
  assert m.reg('r0')==a[1] and m.reg('r8')==SEQ and m.reg('sp')==sp
  assert m.uc.reg_read(UC_ARM_REG_APSR)&0xf8000000==0xa0000000 and m.uc.reg_read(UC_ARM_REG_PRIMASK)==1
  expected=[1,int(not seq),1,int(case!='phase'),1,1,int(case!='events'),int(case!='dynamic')]
  if case in ('marker','length','ordinary'):expected=[0]*8
  elif case=='link':expected[2:]=[0]*6
  elif case=='owner':expected[4:]=[0]*4
  elif case=='compares':expected[5:]=[0]*3
  elif case=='saturation':expected=[255]*8
  data=list(m.uc.mem_read(D+76,8));assert data==expected,(case,seq,data,expected)
  assert m.u32(D+100)==m.u32(D+104)==0
  for target in (0,2):
   q=req(m,MAGIC+10,target);assert q[0]==0xa0 and q[3]==18 and list(q[16:24])==expected,q.hex()
   q=req(m,MAGIC+9,target);assert q[0]==0xa0 and q[3]==18 and q[16:24]==bytes(8),q.hex()
  for target,cmd in ((1,0x96),(3,0x96),(2,0x16),(0,0x16)):
   before=bytes(m.uc.mem_read(D,124));q=req(m,MAGIC+10,target,cmd);assert q[0]==0xa3 and bytes(m.uc.mem_read(D,124))==before,q.hex()
  return data

def main():
 b,im=build();rows=[]
 for seq,case in product((0,1),('normal','marker','length','ordinary','phase','link','owner','compares','events','dynamic','saturation')):
  rows.append(dict(sequence=seq,case=case,result=run(b,im,seq,case)))
 # Restoration and late command branches remain exactly native, unlike W76.
 for addr,size in ((0x23003998,8),(0x23004a60,8)):
  a=S.flash_source(addr);assert b.image.get(a,size)==im.get(a,size)
 result=dict(cases=len(rows),model_only=True,mmio_writes=0,readback_fields=NAMES,rows=rows)
 (HERE/'passive77.json').write_text(json.dumps(result,indent=2),encoding='utf-8');print('PASS',len(rows),'passive native entry conditions, nonce query and no timer writes')
if __name__=='__main__':main()