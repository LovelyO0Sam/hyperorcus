from firmware import build,Image
from pathlib import Path
import sys,json
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'W151-LAB'))
import audit151 as a
base=Image(p.parent/'DOT-W210C-EARLY-PUBLISH-FAST0-LAB/W210.hex')
_,new=build()
old=a.native_heap_fifo(base);candidate=a.native_heap_fifo(new)
assert old==candidate,(old,candidate)
result={'same_native_fifo':True,'baseline':old,'candidate':candidate,'physical_tested':False}
(p/'copy8_heap.json').write_text(json.dumps(result,indent=2))
print(candidate)

