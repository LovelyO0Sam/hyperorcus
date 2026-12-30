from firmware import build,Image
from pathlib import Path
import sys,json
p=Path(__file__).resolve().parent
sys.path.insert(0,str(p.parent/'W151-LAB'))
import audit151 as a
base=Image(p.parents[1]/'release/W210C-R41-EXPERIMENTAL/Mouse/W210C-CPURAD.hex')
_,new=build()
old=a.native_heap_fifo(base);candidate=a.native_heap_fifo(new)
assert old==candidate,(old,candidate)
result={'same_native_fifo':True,'baseline':old,'candidate':candidate,'physical_tested':False}
(p/'copy8_heap.json').write_text(json.dumps(result,indent=2))
print(candidate)

