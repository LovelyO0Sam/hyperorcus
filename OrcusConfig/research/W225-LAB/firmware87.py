"""ORCUS ZERO W88. Noncommercial derivative of Qiye-Theideamaker/ViperV4Pro-OpenConfig.
Opt-in wired software PLL with gap release. No capture setup.
"""
import sys,types,json,struct,tempfile
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.append(str(LAB.parent/'W88-R38-LEASE-LAB'))
sys.path.insert(0,str(LAB.parent/'W74-LONG-LEASE-LAB'))
sys.path.insert(0,str(LAB.parent/'W63-V3-DPLL-LAB'))
from pair import Builder,Arm,S,T,M,patched_image,assemble,ROOT,sha,Image
import phase_obs_firmware as e1
from superlamzu.patch import check_external_recipe_entries,recipe_events
from unicorn import UC_HOOK_MEM_WRITE,UC_HOOK_MEM_READ
def build(*, extended=False, sync_after=False):
 gen=extended if isinstance(extended,int) else 0
 if gen>=282: extended=281  # W282/W283 reuse the W281 wiring
 from target214 import mouse_builder
 b=mouse_builder()
 if extended in (256,257,258,259,260,261,262,263,264,265,266,267,268,269,270,271,272,273,274,276,277,278,279,280,281): b.recipe_header=10
 if extended==252: b.recipe_header=24
 if extended in (253,254,255): b.recipe_header=16
 check_external_recipe_entries(b.image,target=S.RECIPES)
 if extended in (266,267,268,269,270,271,272,273,274,276,277,278,279,280,281):
  import recipe266, recipe267, recipe268, recipe269, recipe270, recipe271, recipe272, recipe273, recipe274, recipe276, recipe277, recipe278, recipe279, recipe280, recipe281
  (recipe281 if extended==281 else recipe280 if extended==280 else recipe279 if extended==279 else recipe278 if extended==278 else recipe277 if extended==277 else recipe276 if extended==276 else recipe274 if extended==274 else recipe273 if extended==273 else recipe272 if extended==272 else recipe271 if extended==271 else recipe270 if extended==270 else recipe269 if extended==269 else recipe268 if extended==268 else recipe267 if extended==267 else recipe266).share_tails(b,S)
 for index,entry in enumerate((S.RECIPES.FLASH_RECIPES[:5]+S.RECIPES.FLASH_RECIPES[6:7])):
  pairs=recipe_events(b.image,entry,target=S.RECIPES,runner=S.run)
  assert pairs[262:]==bytes.fromhex('c000fe017f0740407f00' if index==5 else 'c000fe007f0740407f00') and all(x<128 for x in pairs[:262:2])
  # Keep stock prologue and final RMW / bank restore; only pack the first constant writes.
  start=entry+2;tail=start+66*8
  assert b.image.get(entry,2)==bytes.fromhex('13b5') and b.image.get(tail,6)==bytes.fromhex('0c217f20e5f7' if index==5 else ('0c217f20e6f7' if index>=3 else '0c217f20e7f7'))
  from recipes210 import pack
  if extended in (255,256,257,258,259,260,261,262,263,264,265,266,267,268,269,270,271,272,273,274,276,277,278,279,280,281) and index==0: b.regs255=pairs[:260:2]
  pack(b,start,tail,pairs[:132],'headB' if index in (2,5) else 'headA',str(index))
 # Sixth recipe includes an initial native RMW; leave all of it and its first
 # write intact. Trace confirms subsequent 65 constant writes reach 0xe087720.
 entry=S.RECIPES.FLASH_RECIPES[5]
 assert entry==0xe0874f2
 pairs=recipe_events(b.image,entry,target=S.RECIPES,runner=S.run)
 start,tail=0xe087518,0xe087720
 assert pairs[:4]==bytes.fromhex('c0007f07') and all(x<128 for x in pairs[4:134:2])
 assert b.image.get(start,8).hex()=='41214020e6f7f4fa' or b.image.get(start,4).hex()=='41214020'
 assert b.image.get(tail,6).hex()=='0c217f20e6f7'
 from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
 rows=list(Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS).disasm(b.image.get(start,tail-start),start))
 assert rows[-1].address+rows[-1].size==tail and sum(i.mnemonic=='bl' for i in rows)==65
 assert all((i.mnemonic in ('movs','bl') and (i.mnemonic!='bl' or i.op_str==f'#{S.WRITE:#x}')) or (i.mnemonic=='mov' and i.op_str=='r1, r4') for i in rows)
 pack(b,start,tail,pairs[4:134],'headB','rmw')
 # W167: omit W166's opt-in wired software PLL experiment to free code space;
 # the stock register/motion paths remain intact.


 # Fallback for packets outside W167's private op/magic range: stock GROUP1 body
 # with the same callee-saved prologue as the original handler.
 assert b.image.get(M.GROUP1,8)==bytes.fromhex('2de9f041ac4c6379')
 sync_handler=b.code('stock_fallback',['push.w {r4,r5,r6,r7,r8,lr}',f'b.w #{M.GROUP1+4:#x}','.ltorg'])
 sys.path.insert(0,str(LAB))
 from mouse166 import integrate
 b,image=integrate(b,sync_handler,gen if gen>=282 else extended,sync_after=sync_after)
 # W223: native global HSFLL boot request 3 -> 0 (320 MHz); one byte only.
 from clock320 import install_mouse
 install_mouse(b)
 if extended in (277,278,279,280,281) and b.reclaim_bytes277:
  # Release the reclaim reserve only now, after the last allocation,
  # so it survives as one contiguous pool fragment (recipe277).
  # W278 spends most of it on delivery (hw167 releases it there
  # and zeroes the count); W279 holds it to here so the reclaimed
  # space survives as one contiguous fragment.
  _r=b.reclaim_reserve277; b.pools.append((_r,_r+b.reclaim_bytes277))
 return b,patched_image(b)
