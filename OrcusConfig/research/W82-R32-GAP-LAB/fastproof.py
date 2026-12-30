import sys,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
from verify82 import *
from unicorn import UC_HOOK_CODE
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
sys.path.append(str(HERE.parent/'W80-PHASE-OBS-LAB'));import firmware80
import verify32 as v31

def mouse_cost():
 rows=[]
 for mode,f in [('W80',firmware80),('W82',sys.modules['firmware82'])]:
  b,im=f.build()
  with setup(b,im) as m:
   for n,mark in ((2,0),(5,0),(5,0xd9)):
    tr=[];h=m.uc.hook_add(UC_HOOK_CODE,lambda u,a,z,d:tr.append(a));tag(m,4,3,1000,length=n,marker=mark);m.uc.hook_del(h);rows.append(dict(firmware=mode,length=n,marker=mark,instructions=len(tr)))
 a,b=rows[0],rows[3];assert b['instructions']<a['instructions'];return rows

def receiver_cost():
 old,rx,_=v31.build30();md=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);rows=[]
 for im,label in ((old,'R29'),(rx,'R32')):
  # R29 has no USB observer; R32 default must not execute CPSID in its observer.
  with v31.setup(im) as m:
   tr=[];m.uc.hook_add(UC_HOOK_CODE,lambda u,a,z,d:tr.append(a));m.put32(v31.BUSY,0);m.run(v31.SUBMIT,0x23021000,8)
   masks=[a for a in tr if v31.CODE<=a<v31.CODE+88 and next(md.disasm(im.get(v31.R.flash_source(a),4),a,count=1)).mnemonic=='cpsid'];assert not masks,(label,masks)
   rows.append(dict(firmware=label,timing_instructions=len(tr),observer_cpsid_instructions=len(masks)))
 return rows
if __name__=='__main__':
 r=dict(model_only=True,mouse=mouse_cost(),receiver=receiver_cost());(HERE/'fastproof.json').write_text(json.dumps(r,indent=2));print(r)