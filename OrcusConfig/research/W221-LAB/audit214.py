"""Check the 1.10 preimages, boot copies, vectors, stock helpers and patch extent."""
from firmware import *
from capstone import *
b,i=build()
o=b.image
assert i.mem==Image(LAB/'W221.hex').mem and i.entry==o.entry and i.mem.keys()==o.mem.keys()
literals={0xe07e648:0xe08a660,0xe07e63c:0xe08f3e8,0xe0676c8:0xe06dd0d,0xe0676d4:0xe06d7c5,
 0xe0897e4:0xe080603,0xe06dcf4:0x2300e1ec,0xe06dcfc:0x2300e1eb,0xe06dd04:0x23006d04,
 0xe07ef90:0x2300e048,0xe07efc8:0x2300e048,0xe07ef98:0x2300de70,
 0xe06fff8:e1.TRANSPORT,0xe070718:M.DIVIDER,0xe06de30:e1.TIMER_READY,
 0xe06dd94:M.TICKS,0xe07ef80:e1.SENSOR_READY,0xe08f70c:0x5f9a5000}
for p,a in literals.items():assert o.u32(p)==a,(hex(p),hex(o.u32(p)),hex(a))
for p,k in [(0xe0676c8,'hw_deferred'),(0xe0676d4,'hw_isr'),(0xe0897e4,'sof208')]:
 assert i.u32(p)==b.symbols[k]|1
dis=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
def dest(image,p):
 ins=next(dis.disasm(image.get(p,4),p))
 assert ins.mnemonic=='bl'
 return int(ins.op_str[1:],0)
for p in [0xe06dc62,0xe06dc80]:
 assert dest(o,p)==0xe0804d4 and i.get(p,4)==o.get(0xe0804d4,4)
for p,name in [(0xe06e034,'forward8_private'),(0xe06ea1a,'forward16')]:
 assert dest(o,p)==0xe088668 and dest(i,p)==b.symbols[name]
assert dest(o,0xe080656)==0xe0745e4
assert i.get(0xe06c300,0x400)==o.get(0xe06c300,0x400)
assert i.get(0xe089f63,128)==o.get(0xe089f63,128)
assert i.get(0xe08480a,100)==o.get(0xe08480a,100)
assert i.get(0xe088668,26)==o.get(0xe088668,26)
out=dict(physical_tested=False,source=sha(b.source),changed_bytes=len(b.changes),
 boot_copies=S.COPIES,preimages={hex(p):hex(a) for p,a in literals.items()},
 symbols={k:hex(a) for k,a in b.symbols.items()},allocations=b.allocations,
 remaining_bytes=sum(z-a for a,z in b.pools))
Path('layout.json').write_text(json.dumps(out,indent=2))
print('PASS',len(literals),'literals, stock protection ranges and call targets',len(b.changes))
