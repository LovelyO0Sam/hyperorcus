from verify84 import *
def req(m,key,target=0,mod=None):
 q=bytearray(packet(kind=key));q[2]=target
 for idx,val in (mod or []):q[idx]=val
 m.uc.mem_write(M.PACKET,bytes(q));m.run(M.GROUP1);return bytes(m.uc.mem_read(M.PACKET,64))
def main():
 b,im=build();cases=0
 with setup(b,im) as m:
  for k in (4,8,12,16,20):marker(m,k,121)
  boundary(m,3520);boundary(m,3646)
  for target,mask in product((0,2),(0,1)):
   m.uc.reg_write(UC_ARM_REG_PRIMASK,mask);q=req(m,'rfstats',target)
   assert q[0]==0xa0 and q[2]==target and q[3]==18 and q[14:16]==struct.pack('<H',SCHEMA) and struct.unpack('<II',q[16:24])==(1,1) and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
   cases+=1
  for target,key in product((1,2,3,255),('stats','arm','stop','soak')):
   before=bytes(m.uc.mem_read(D,124));q=req(m,key,target);assert q[0]==0xa3 and bytes(m.uc.mem_read(D,124))==before;cases+=1
  for field in (2,3,4,6,12,13):
   q=req(m,'rfstats',2,[(field,(packet(kind='rfstats')[field]^128))]);assert q[0]==0xa3;cases+=1
  m.put32(D+48,0);assert req(m,'rfstats',2)[0]==0xa3;cases+=1
 (HERE/'rfstats84.json').write_text(json.dumps(dict(cases=cases,model_only=True),indent=2));print('PASS',cases,'nonce readback gates')
if __name__=='__main__':main()