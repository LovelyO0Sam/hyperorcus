from firmware import *
def native_rate(b,im):
 rows=[]
 for rate,expected,ticks in ((0,0xabab,0x9a),(125,115,8),(250,250,4),(500,500,2),(1000,1000,1)):
  vals=[]
  for image in (b.image,im):
   with Arm(image,layout=S.LAYOUT) as m:
    m.uc.mem_map(0x5f9a2000,4096);m.put32(0x5f9a2540,0xabab);m.uc.mem_write(0x2300e1f4,b'\x9a')
    m.run(0xe06de64,rate)
    vals.append((m.u32(0x5f9a2540),m.byte(0x2300e1f4)))
  assert vals==[(expected,ticks)]*2,vals
  rows.append(dict(request_us=rate,compare=expected,ticks=ticks))
 return rows
