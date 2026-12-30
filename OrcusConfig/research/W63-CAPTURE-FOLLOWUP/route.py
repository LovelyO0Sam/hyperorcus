"""Stock CPURAD Thumb replay, simulated RAM and synthetic peripheral pages only."""
import sys,json
from pathlib import Path
from unicorn import UC_HOOK_CODE
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W63-V3-DPLL-LAB'))
from resource_replay import Arm,Image,T,S,sha,UC_HOOK_MEM_WRITE
source=T.IMAGES['mouse']
assert sha(source.path)==source.sha256
im=Image(source.path)
def path(sink,fork=None,mask=(0xfb,0xd,9,0x3f,255,255)):
 with Arm(im,layout=S.LAYOUT) as m:
  for base in (0x5f934000,0x5f99c000,0x5f9b2000,0x5f9b3000,0x53029000,0x5302a000,0x5f921000,0x53024000,0x53022000,0x5f922000,0x5f991000,0x5f9b1000):
   m.uc.mem_map(base,4096)
  masks=(0x230074e4,0x230074e0,0x230074dc,0x230074d8,0x230074ec,0x230074e8)
  for a,v in zip(masks,mask):m.put32(a,v)
  m.put32(0x230074d4,1)
  assert m.run(0xe07c418,0x23020000)==0xbad0000 and m.byte(0x23020000)==0
  writes=[]
  m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:writes.append((hex(p),hex(v))),begin=0x40000000,end=0x5fffffff)
  m.run(0xe07c4f8,0,0x5f934100,sink)
  def state():return [m.u32(a) for a in masks]
  before=state()
  if fork:
   m.run(0xe07c44c,0,fork)
   assert before==state()
  rec=bytes(m.uc.mem_read(0x2300dc64,12)).hex()
  setup=list(writes)
  if fork:m.run(0xe07c4ac,0,fork)
  m.run(0xe07c740,0,0x5f934100,sink)
  assert m.run(0xe07c84c,0)==0xbad0000
  assert m.u32(0x230074d4)==1 and tuple(state())==tuple(mask),state()
  return dict(setup=setup,masks=before,record=rec,clear=writes[len(setup):],residual={a:hex(m.u32(int(a,16))) for a,v in setup if m.u32(int(a,16))})

def timer132():
 # Replay only straight-line timer initialization up to the handle request.
 b=0x5f9b2000
 with Arm(im,layout=S.LAYOUT) as m:
  m.uc.mem_map(b,4096)
  trace=[]
  m.uc.hook_add(UC_HOOK_MEM_WRITE,lambda u,a,p,z,v,d:trace.append((p-b,v)),begin=b,end=b+4095)
  m.ends.add(0xe06a7c0)
  m.uc.hook_add(UC_HOOK_CODE,lambda u,a,n,d:u.emu_stop() if a==0xe06a7c0 else None)
  m.run(0xe06a784)
  init=dict(trace)
  assert init=={0x508:3,0x200:4,0x304:1<<17,0x510:4,0x548:800,0x544:20,0x540:0,0x54c:0,12:1,4:1}
  trace.clear()
  m.run(0xe06a858,27,610)
  assert trace==[(4,1),(12,1),(0x548,610),(0x544,27),(0,1)]
  return dict(init={hex(k):v for k,v in init.items()},synthetic_retime=trace)

def check():
 dts=(LAB.parent/'FLASH-MOTION-LAB/sdk/nrf54h20_cpurad.dtsi').read_text()
 assert 'source-channel-links = <0 NRF_DOMAIN_ID_RADIOCORE 0>,' in dts
 assert 'sink-channel-links = <0 NRF_DOMAIN_ID_GLOBALSLOW 0>,' in dts
 assert '<2 NRF_DOMAIN_ID_RADIOCORE 2>' in dts and '<2 NRF_DOMAIN_ID_GLOBALSLOW 2>' in dts
 # Explicit rows of the SDK baseline, never treated as installed permissions.
 links={(0,0),(2,2)}
 with Arm(im,layout=S.LAYOUT) as m:
  initial=[m.u32(a) for a in (0x230074e4,0x230074e0,0x230074dc,0x230074d8,0x230074ec,0x230074e8)]
  assert initial==[255,13,13,0xffffffff,255,255]
  for t in (0x53029000,0x5302a000):assert m.run(0xe07c8dc,t)==0xe089dec
  for t in (0x5f9b2000,0x5f9b3000):assert m.run(0xe07c8dc,t)==0xe089dd4
 report=dict(stock=source.sha256,synthetic_mmio=True,physical_tested=False,granted=False,
             initial_bitmaps=initial,timer132=timer132())
 report['grtc']=[path(0x5f99c000+i*4) for i in (7,13,14)]
 report['same_apb']=[path(0x5f9b2040+i*4,0x5f9b3008) for i in (4,5)]
 for entry in report['grtc']+report['same_apb']:
  assert not entry['residual'] and all(v=='0x80000003' for a,v in entry['setup'])
 for entry in report['same_apb']:assert entry['masks']==[243,13,1,63,255,255]
 report['ipct_initial']=path(0x53029040,0x5302a008,initial)
 assert report['ipct_initial']['record'].endswith('071f0707')
 matches=[]
 for a in range(8):
  for b in range(8):
   e=path(0x53029040,0x5302a008,(251,13,9,63,1<<a,1<<b))
   assert not e['residual'] and bytes.fromhex(e['record'])[10:]==bytes([a,b])
   assert e['setup'][-2:]==[('0x530290c0','0x80000005'),('0x5302a088','0x80000005')]
   if (a,b) in links:matches.append((a,b))
 report.update(ipct_simulated_pairs=64,sdk_baseline_matches=matches,board_links_verified=0)
 return report
if __name__=='__main__':
 if not __debug__:raise RuntimeError('assertions required')
 data=check()
 (LAB/'route.json').write_text(json.dumps(data,indent=2))
 print(data['sdk_baseline_matches'],data['timer132'])


