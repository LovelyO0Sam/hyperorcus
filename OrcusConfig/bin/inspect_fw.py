import sys,struct,re
sys.path.insert(0,'D:/SuperLamzu')
from ORCUS import target as t,sensor
from superlamzu.hexfile import Image
from capstone import *
i=Image(t.IMAGES['mouse'].path)
d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);d.skipdata=True
def get(a,n):return i.get(sensor.flash_source(a),n)
def u(a):return int.from_bytes(get(a,4),'little')
def ins(a,n):
 for x in d.disasm(get(a,n),a):
  extra=''
  if x.mnemonic.startswith('ldr') and '[pc' in x.op_str:
   try:extra=hex(u(((x.address+4)&~3)+int(x.op_str.split('#')[-1].strip(']'),0)))
   except:pass
  yield x,extra
def scan():
 for a,n in [(i.base,0xe08a570-i.base)]+[(b,n) for _,b,n in sensor.COPIES]:
  yield from ins(a,n)
for arg in sys.argv[1:]:
 if arg.startswith('@'):
  want=[int(k,16) for k in arg[1:].split(',')]
  for x,v in scan():
   if v and int(v,16) in want or x.mnemonic.startswith('b') and x.op_str.lstrip('#') in map(hex,want): print(hex(x.address),x.mnemonic,x.op_str,v)
  for a in want:
   print(hex(a),[hex(m.start()+i.base) for m in re.finditer(re.escape(struct.pack('<I',a|1)),i.data)])
 else:
  a,n=[int(k,16) for k in arg.split(':')]
  for x,v in ins(a,n):print('%08x'%x.address,x.mnemonic,x.op_str,v)
