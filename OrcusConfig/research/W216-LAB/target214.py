"""1.10 build target. Run in a dedicated build/test process."""
from pair import S,M,T,Image,Builder,sha
from pathlib import Path
from types import SimpleNamespace
from dataclasses import replace
import phase_obs_firmware as e
import phase_motion_queue_candidate as q
inputs=Path(__file__).resolve().parent.parent/'DEEPSEEK-STOCK-LAB/v1.10/inputs'
mouse=inputs/'mouse_cpurad.hex'
assert __debug__ and sha(mouse)=='1fc5cfc8803edb9d79aa001f13b43ff52ffb90067386a07d0c4fd5468a972244'
assert S.COPIES[0][0]==0xe08a570
S.COPIES=((0xe08a660,0x23001c58,19848),(0xe08f3e8,0x230069e0,11160))
S.LAYOUT=replace(S.LAYOUT,copies=S.COPIES,site_exclusions=((0xe08f3c0,0xe08f3d0),(0x230069b8,0x230069c8)))
S.WRITE=0xe06dae0
S.READ=0xe06db50
S.RECIPES=SimpleNamespace(WR=S.WRITE,RD=S.READ,RECIPE_SIZES=S.RECIPES.RECIPE_SIZES,
 FLASH_RECIPES=(0xe085f3a,0xe086392,0xe0867ea,0xe086c42,0xe08709a,0xe0874f2,0xe08794e))
M.QUEUE=0x2300eb38
M.QUEUE2=0x2300ed8c
M.GROUP1=0xe070c98
M.TICKS=0x2300e1ef
M.DIVIDER=0x2300e70e
M.SENSOR_READY=e.SENSOR_READY=0x2300f37d
M.TIMER_READY=e.TIMER_READY=0x2300e1ee
e.TRANSPORT=0x2300e707
q.PRODUCER=0xe07ef18
q.THREAD=0xe07ef9c
q.THREAD_END=0xe07efc0
q.INIT=0xe07f23e
q.INIT_END=0xe07f24a
# Six original sample bytes, aligned nibble word first, sticky token at +4.
q.SAMPLE=0x2300e04c
def mouse_builder():
 target=SimpleNamespace(NAME='ORCUS 1.10',STOCK=mouse,BASE=0xe067000,SP=0x2301b9c0,
  RESET=0xe075679,SPAN=176020,flash_source=S.flash_source,PROTECTED_SOURCES=tuple(x.path for x in T.IMAGES.values()))
 return Builder(mouse,target=target)
from ORCUS import motion
motion.NATIVE_CALLBACK=0xe072d8c
motion.TRANSPORT=e.TRANSPORT
M.SCHEDULE_SAVE=0xe07381c
M.MOTION_STATE=0x2300ee0a
def configure(c,mode,direct,rate):
 c.uc.mem_write(e.SENSOR_READY,b'\1')
 c.uc.mem_write(e.TRANSPORT,bytes([mode]))
 c.uc.mem_write(M.TICKS,bytes([rate]))
 c.uc.mem_write(M.MOTION_STATE,bytes([motion.DIRECT if direct else 0]))
 c.put32(q.CALLBACK,motion.NATIVE_CALLBACK|1)
q.configure=configure
