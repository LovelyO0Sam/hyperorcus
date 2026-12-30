from firmware import *
def run():
 b,image=build()
 with Arm(image,layout=S.LAYOUT) as m:
  for base in [0x5f934000,0x5f9b2000,0x5f922000,0x5f9b1000]:m.uc.mem_map(base,4096)
  for p,v in [(0x230074d4,0xffffffff),(0x230074e4,255),(0x230074dc,13),(0x230074d0,31),(0x2300dbb8,0x420048)]:m.put32(p,v)
  m.put32(0x2300ba28,0x23006cfc);m.put32(0x2300ba2c,0x23020000)
  m.uc.mem_write(0x23020003,struct.pack('<H',71))
  idx=m.run(0xe07a5ec,71);assert idx==31
  m.uc.mem_write(0x2300db20+idx*2,struct.pack('<H',5<<13))
  m.ends.add(0xe06a7e0);m.run(0xe06a784)
  assert m.byte(0x2300e06a)==31
  m.run(0xe07c148,31,1)
  for p,v in [(e1.TRANSPORT,0),(e1.SENSOR_READY,1),(e1.TIMER_READY,1)]:m.uc.mem_write(p,bytes([v]))
  m.uc.mem_write(M.PACKET,packet(page=1));m.run(M.GROUP1);assert m.byte(M.PACKET)==160
  out=struct.unpack('<12I',m.uc.mem_read(M.PACKET+16,48))
  assert out[:4]==(4,4,0x80000002,0x80000002) and out[7:10]==(0xe089dd4,0xe089da4,0xffff02)
  print(json.dumps(dict(mock_mmio=True,pin_mapping_assumed=True,channel2=[hex(v) for v in out[:4]],hardware_access=False),indent=2))
if __name__=='__main__':run()
