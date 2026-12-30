from firmware import *
def callsites(im):
 pairs=set()
 for entry,args in [(S.DISPATCH,(i,j)) for i in range(1,9) for j in range(1,4)]+[(x,()) for x in (*S.RECIPES.FLASH_RECIPES,S.STARTUP)]:
  for v in S.run(im,entry,args=args):
   if v['op']!='write' or v['reg']!=66 or v['value'] not in (20,37,40):continue
   assert v['page']==7
   pc=int(v['site'],16);lr=pc+5
   from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
   ins=next(Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS).disasm(im.get(S.flash_source(pc),4),pc))
   assert ins.mnemonic=='bl' and int(ins.op_str[1:],0) in (S.WRITE,0x230069b8),(hex(pc),ins.op_str)
   pairs.add((hex(lr),v['value']))
 assert len(pairs)==14
 assert all(a in (ROOT/'control-studio-w65-r27/Panel65.cs').read_text(encoding='utf-8-sig') for a,_ in pairs)
 return sorted(pairs)
if __name__=='__main__':print(callsites(build()[1]))
