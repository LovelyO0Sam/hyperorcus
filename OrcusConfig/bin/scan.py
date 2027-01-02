import sys,struct
from pathlib import Path
sys.path.insert(0,'bin/source')
from superlamzu.hexfile import Image
from ORCUS import sensor,receiver
from capstone import *
cs=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
cs.skipdata=True
def load(name,copies):
 f=Image(next(Path('bin/source/firmware/ORCUS',name).glob('*capurad*.hex')))
 return [(f.base,f.data)]+[(d,f.get(s,n)) for s,d,n in copies]
m=load('mouse',sensor.COPIES)
r=load('receiver',receiver.LAYOUT.copies)
def get(img,a,n):
 for b,data in img:
  if b<=a<b+len(data):return data[a-b:a-b+n]
 return b''
def u(img,a):return int.from_bytes(get(img,a,4),'little')
def refs(img,lo,hi=None):
 for b,data in img:
  for i,(v,) in enumerate(struct.iter_unpack('<I',data[:len(data)//4*4])):
   if lo<=v<=(hi or lo): print('%08x %08x'%(b+i*4,v))
def dis(img,a,n=100):
 for pc,size,op,args in cs.disasm_lite(get(img,a,n),a):
  if '[pc, #' in args and op.startswith('ldr'):
   t=(pc+4&~3)+int(args.split('#')[1].split(']')[0],0)
   args+=' ; %x -> %x'%(t,u(img,t))
  print('%08x %-6s %s'%(pc,op,args))
def xref(img,*targets):
 for b,data in img:
  for pc,size,op,args in cs.disasm_lite(data,b):
   if '[pc, #' in args and op.startswith('ldr'):
    t=(pc+4&~3)+int(args.split('#')[1].split(']')[0],0)
    if u(img,t) in targets:print('%08x %s %s = %x'%(pc,op,args,u(img,t)))
   if op in ['bl','b.w','b'] and args.startswith('#') and int(args[1:],0) in targets:print('%08x %s %s'%(pc,op,args))
