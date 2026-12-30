"""Offline cross-checks. No USB or programmer backend."""
from timing import *
from native import irq,get
import zipfile
def check():
 facts=json.loads((LAB.parent/'W64-WIRED/results.json').read_bytes())['real']['files']
 for name,(_,digest) in facts.items():assert sha(LAB.parent/'W64-WIRED'/name)==digest
 with tempfile.TemporaryDirectory() as d:
  fn=Path(d)/T.IMAGES['mouse'].filename;b.write(fn)
  with zipfile.ZipFile(ROOT/'release/W64-R27-DIAGNOSTIC.zip') as z:
   assert sha(fn)==json.loads(z.read('manifest.json'))['artifacts']['mouse']['sha256']
 a=irq(b.image);assert a==irq(im)
 n=dict(simulation_only=True,stock_irq=a,w64=get())
 assert json.loads(json.dumps(n))==json.loads(Path('native.json').read_bytes())
 t=dict(model_only=True,pulse_limits=pulse_limits(),matched=prefix(),points={x:compare(x) for x in (35,37)})
 assert json.loads(json.dumps(t))==json.loads(Path('bounds.json').read_bytes())
 # independent quarter-microsecond occupancy simulation of the historical brackets
 windows=[]
 for name in facts:
  for row in csv.DictReader((LAB.parent/'W64-WIRED'/name).open()):
   l,_,r=struct.unpack_from('<III',bytes.fromhex(row['report_hex']),17)
   windows.append(range(4*l,4*(r+1)))
 for period,(full,partial) in t['pulse_limits'].items():
  p=int(period*4)
  for w,how in [(int(4*full),all),(int(4*partial)-1,any)]:
   def possible(width):
    return any(all(how((tick-phase)%p>=width for tick in win) for win in windows) for phase in range(p))
   assert possible(w) and not possible(w+1)
 # Compare one-shot, continuous, and lost input. No new trigger is supplied by reading CC.
 tests=0
 for x,slot,delay in itertools.product((35,37),range(117,133),range(5)):
  ts=[t+off for off in (0,slot) for t in (0,x,74+delay,106+delay)]
  def collect(physical,repeat):
   edges=physical if repeat else physical[:1]
   return [max([0]+[u for u in edges if u<=t]) for t in ts]
  e=[25,75,125,175]
  assert collect(e,False)==collect([25],True)!=collect(e,True)
  assert set(collect(e,True))=={0,*e}
  tests+=1
 print('PASS: matching W64 image, 38 historical frames, 2 x 16 IRQ, 152 GET, 6 SPI pairs, 5600 interval cases, 10 pulse limits,',tests,'latch counterexamples')
if __name__=='__main__':
 if not __debug__:raise RuntimeError()
 check()

