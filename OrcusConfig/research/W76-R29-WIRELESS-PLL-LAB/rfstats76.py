from verify76 import *
def request(m,key,target=0,mod=None):
 q=bytearray(packet(kind=key));q[2]=target
 if mod:
  for idx,val in mod:q[idx]=val
 m.uc.mem_write(M.PACKET,bytes(q));m.run(M.GROUP1);return bytes(m.uc.mem_read(M.PACKET,64))
def main():
 b,im=build();cases=0
 with setup(b,im) as m:
  assert qualify(m,56)[6]==1;direct_restore(m)
  for target,mask in product((0,2),(0,1)):
   m.uc.reg_write(UC_ARM_REG_PRIMASK,mask)
   q=request(m,'rfstats',target)
   assert q[0]==0xa0 and q[2]==target and q[3]==18 and q[14:16]==struct.pack('<H',SCHEMA)
   assert struct.unpack('<II',q[16:24])==(1,1) and m.uc.reg_read(UC_ARM_REG_PRIMASK)==mask
   cases+=1
  for target,key in product((1,2,3,255),('stats','arm','stop','soak')):
   before=m.uc.mem_read(D,124);q=request(m,key,target);assert q[0]==0xa3 and m.uc.mem_read(D,124)==before
   cases+=1
  for field in (2,3,4,6,12,13):
   q=request(m,'rfstats',2,[(field,(packet(kind='rfstats')[field]^128))])
   assert q[0]==0xa3,(field,q.hex());cases+=1
  m.put32(D+48,0);assert request(m,'rfstats',2)[0]==0xa3
  cases+=1
 print('PASS',cases,'read-only relay command gates')
 (LAB/'w76-rfstats.json').write_text(json.dumps(dict(cases=cases,wireless_target_two_only_for_read=True,hardware_relay_tested=False),indent=2))
if __name__=='__main__':main()
