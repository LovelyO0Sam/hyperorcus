import full87
from firmware87 import *
from phase_stock_probe import read_sites
import actual_callback_audit as a
from capstone import Cs, CS_ARCH_ARM, CS_MODE_THUMB, CS_MODE_MCLASS
import json
b,im=build()
stock=b.image
md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
addr=0xe06dc34
i=next(md.disasm(stock.get(addr+0x54,4),addr+0x54,count=1))
assert i.mnemonic=='strb' and i.op_str=='r4, [r3]'
for a0,size in [(0xe06d820,0x100),(addr,0xa0)]:
 assert stock.get(a0,size)==im.get(a0,size)
audit=dict(model_only=True,direct_reads=read_sites(stock,S)['real_read_sites'],launch=[],calls=[],length_bits=8)

for n in (6,8):
 with Arm(stock,layout=S.LAYOUT) as c:
  a.setup(c,init=True)
  assert c.run(0xe06d820)==1
  tx,rx=c.u32(0x2300bb7c),c.u32(0x2300bb78);assert (tx,rx)==(0x2fc0e800,0x2fc0e814)
  assert c.run(addr,0x16,n)==1
  counts=[c.byte(0x2300e1f0),c.u32(a.spi+0x740),c.u32(a.spi+0x708)]
  assert counts==[n,n+1,n+1]
  audit['launch'].append(dict(test_length=n,counts=counts,tx=hex(tx),rx=hex(rx),separation=rx-tx))
for p in range(stock.base,stock.end-3,2):
 q=stock.get(p,4)
 if int.from_bytes(q[:2],'little')&0xf800 !=0xf000:continue
 i=next(md.disasm(q,p,count=1),None)
 if i and i.mnemonic in ('bl','b.w') and i.op_str=='#'+hex(addr):
  audit["calls"].append([hex(p),[(x.mnemonic,x.op_str) for x in md.disasm(stock.get(p-10,10),p-10)]])
assert len(audit['calls'])==1 and audit['calls'][0][1][-2:]==[('movs','r1, #6'),('movs','r0, #0x16')]
Path('raw_audit.json').write_text(json.dumps(audit,indent=2))
print('PASS native launch and direct sites')
