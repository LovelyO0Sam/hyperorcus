from verify79 import *
def query(m,target,magic):
 q=bytearray(packet(kind='rfstats'));q[2]=target;q[12:14]=struct.pack('<H',magic);m.uc.mem_write(M.PACKET,bytes(q));m.run(M.GROUP1);return bytes(m.uc.mem_read(M.PACKET,64))
def main():
 b,im=build();rows=[]
 for case,reason in [('success',0),('late',0),('link',2),('expired',3),('owner',4),('event',5),('dynamic',6)]:
  with setup(b,im) as m:
   for k in (4,8,12,16,20):marker(m,k,72 if case=='late' else 54)
   t=3520
   if case=='link':m.uc.mem_write(M.RADIO_STATE+2,b'\0')
   if case=='expired':t=3800
   if case=='owner':m.put32(R_TIMER+0x544,0)
   if case=='dynamic':m.put32(R_TIMER+0x540,124)
   if case=='event':
    # Introduce a fresh event after the original native handler and before the custom apply gate.
    from unicorn import UC_HOOK_CODE
    m.uc.hook_add(UC_HOOK_CODE,lambda u,a,n,c:m.put32(R_TIMER+0x158,1) if a==b.symbols['rf_apply78'] else None)
   boundary(m,t);a=bytes(m.uc.mem_read(D+120,4));assert a[0]==int(case!='late') and a[1]==int(case!='late') and a[3]==reason,(case,a.hex(),stats(m))
   if case=='success':boundary(m,t+126);assert stats(m)[6]==stats(m)[7]==1
   else:assert stats(m)[6]==0
   for target in (0,2):
    q=query(m,target,MAGIC+10);assert q[0]==0xa0 and q[3]==18 and q[14:16]==struct.pack('<H',SCHEMA) and q[20:24]==a and struct.unpack('<I',q[16:20])[0]==stats(m)[5],q.hex()
   for target in (1,3,255):assert query(m,target,MAGIC+10)[0]==0xa3
   for magic in (MAGIC+11,MAGIC+20):assert query(m,2,magic)[0]==0xa3
   rows.append(dict(case=case,votes=stats(m)[5],queued=a[0],attempted=a[1],dynamic=a[2],last_reject=a[3]))
 with setup(b,im) as m:
  for k in (4,8,12,16,20):marker(m,k,54)
  boundary(m,3520);assert stats(m)[4]==126
  m.put32(R_TIMER+0x544,0);boundary(m,3646)
  assert stats(m)[4]==126 and stats(m)[7]==0 and stats(m)[9]==1
  m.put32(R_TIMER+0x544,109);boundary(m,3772)
  assert stats(m)[4]==0 and stats(m)[7]==1 and m.u32(R_TIMER+0x54c)==125
 (HERE/'diag79.json').write_text(json.dumps(dict(cases=len(rows),model_only=True,scenarios=rows),indent=2));print('PASS',len(rows),'diagnostic gate categories and exact readback')
if __name__=='__main__':main()