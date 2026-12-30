from stock import *
def calls(image,target):
 dec=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 for a in range(0xe060000,0xe08f2f8,2):
  if image.mem.get(a+1,0)&248!=240 or image.mem.get(a+3,0)&208!=208:continue
  i=next(dec.disasm(image.get(a,4),a),None)
  if i and i.mnemonic in ('bl','b.w') and i.op_str=='#'+hex(target):yield a
if __name__=='__main__':
 for target in [0xe07f078,0xe087d96,0xe07f3b0,0xe07f0d8]:
  print(hex(target),[hex(i) for i in calls(im,target)])
