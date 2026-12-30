"""Original ordinary mechanical input timing, no real device or hardware access.
Only known W135 legal Rapid flags replayed in virtual CPU. Delay profile values
are synthetic ordinary data, callback descriptors and submission are fixtures.
No generated firmware, no permission/clock/peripheral operation.
"""
from pathlib import Path
import sys,json,hashlib,itertools
HERE=Path(__file__).resolve().parent;R=HERE.parent
sys.path.insert(0,str(R/'W158-LAB'));sys.path.insert(0,str(R/'STOCK-MOUSE-FUNCTION-DETAIL'))
from audit158 import Arm,S,pinned
from verify_detail import DPI,M,CONF
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
PINS={
 'W135-LAB/FactoryProtocol.cs':'e380dba461da0b531c571d0827b1d6cdad7d15eca69287ed7c4350d0c52b0d15',
 'W135-LAB/native_differential.py':'16aea710cf61a9f43581bb5c361a0f2fc38665c60f7748137721e0ac5a752ca5',
 'W146-LAB/check146.py':'0e123bb2b67525dc47d0a3ef1a1e11012a434e4a20c331fa73ff73de4d1be691',
 'STOCK-MOUSE-FUNCTION-DETAIL/verify_detail.py':'2fe6625fd0eda39dd26e4bbabf54500ad022a4270d643475b6903e41e6c3a314',
 'STOCK-MOTION-QUALITY-DETAIL/verify_motion_quality.py':'a441a243ca0a4305ae96574438856622a9c2fe0f4039dfdea816791bd2943fbe',
 'W158-LAB/audit158.py':'704e5f71aef7a468eb87b1b8ace896f7585b71f05468d369c00bf8d977180907'}
EDGE=0x23001e20;CONT=0x23001fe0;SCHEDULE=0x23001c60;WORK=0xe07db68;MAP=0x230027f0
STATE=0x2300e073;PROFILE=M.SETTINGS;PCACHE=0x2300e1ba;VIRTUAL=0x23022000
DESCRIPTORS=[0x2300ba4c,0x2300ba48,0x2300ba3c,0x2300ba38,0x2300ba24,0x2300ba1c,0x2300ba18,0x2300ba04]
GETTERS=[0xe06c138,0xe06c150,0xe06c15c,0xe06c168]
ENTRIES=[
 ('button_edge_state',EDGE,0x1a0,'N+','normal raw logical transition, accepted state, debounce/rapid, post-accept pending'),
 ('button_continuation_state',CONT,0x184,'N+','confirmation using caller observation; pending lock cleared, mapped event or rearm result'),
 ('button_continuation_schedule',SCHEDULE,0x17e,'N+','six normal timeout routes; two other callbacks delegated, not evaluated'),
 ('ordinary_delay_cache_copy',0xe06c108,0x26,'N+','six profile bytes copied; first four used here'),
 ('ordinary_pre_press_delay_get',GETTERS[0],6,'N+','cache +1, normal press pre-confirm delay, prior getter unindexed'),
 ('ordinary_pre_release_delay_get',GETTERS[1],6,'N+','cache +2, normal release pre-confirm delay'),
 ('ordinary_post_press_delay_get',GETTERS[2],6,'N+','cache +3, post-accept pending period'),
 ('ordinary_post_release_delay_get',GETTERS[3],6,'N+','cache +4, post-accept pending period'),
 ('ordinary_work_timeout_submit',WORK,0x56,'S','zero immediate work-submission branch; positive delay inserts timeout'),
 ('ordinary_kernel_timeout_insert_prefix',0xe07e670,0x76,'S','positive timeout argument with elapsed and extra tick arithmetic; no clock read executed'),
 ('ordinary_button_state_atomic_get',0xe0802e6,6,'N+','ordinary notification scalar read; preserves logical event argument'),
 ('ordinary_button_state_atomic_set',0xe080306,0xe,'N+','ordinary notification scalar update; no peripheral action')]
def sha(b):return hashlib.sha256(b).hexdigest()
def raw(image,a,n):return image.get(S.flash_source(a)if a>=0x23000000 else a,n)
def inst(image,a):
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 i=next(d.disasm(raw(image,a,4),a,1));return i.mnemonic,i.op_str
def static(im,stock):
 rows=[]
 for name,a,n,kind,meaning in ENTRIES:
  b=raw(stock,a,n);assert b==raw(im,a,n),name
  rows.append(dict(name=name,address=hex(a),compared_span_not_function_length=n,grade=kind,equal=True,sha256=sha(b),meaning=meaning))
 for a,b in [(0x230069b0,GETTERS[0]),(0x23006878,GETTERS[1]),(0x230069c0,GETTERS[2]),(0x230068d0,GETTERS[3]),(0x23006950,WORK),(0x23006910,0xe0802e6),(0x23006988,0xe080306)]:
  assert int.from_bytes(raw(stock,a+4,4),'little')==b|1
  assert int.from_bytes(raw(im,a+4,4),'little')==b|1
 for a in [0x23001cb0,0x23001ce6,0x23001d1c,0x23001d52,0x23001d88,0x23001dbe]:
  assert inst(stock,a)==('movw','r3, #0x7a12')
 for a,b in [(0x23001e76,0x230069b0),(0x23001efc,0x230069b0),(0x23001f1e,0x23006878),(0x23001fa4,0x23006878),(0x23001ee4,0x230069c0),(0x23001f8e,0x230068d0),(0x23002062,0x230069c0),(0x2300208a,0x23006878),(0x230020fa,0x230068d0),(0x23002146,0x230068d0),(0xe07db90,0xe07d9c4),(0xe07dbb6,0xe07e670)]:
  assert inst(stock,a)==('bl',f'#{b:#x}'),(hex(a),inst(stock,a))
 assert inst(stock,0xe07e6ac)==('adds','r5, #1')and inst(stock,0xe07e6b2)==('adds','r5, r5, r0')
 return dict(entries=rows,known_normal_getter_and_scheduler_veneers=7,ordinary_direct_call_anchors=12,normal_timing_routes=6,
  two_special_routes_delegate_callbacks_without_observed_conversion=True,timeout_unit='ordinary scheduler ticks, not hardware cycles or measured time',
  positive_timeout_extra_tick_and_elapsed_arithmetic=True,physical_elapsed_and_clock_service_not_executed=True)
def ticks(v):return (v*31250+999)//1000
class Fixture:
 def __init__(self,image,m):
  self.m=m;self.f=DPI(image,m);m.put32(CONF+4,0)
  for i,a in enumerate(DESCRIPTORS):
   m.put32(a,VIRTUAL+16*i);m.uc.mem_write(VIRTUAL+16*i+6,bytes([i]))
  self.events=[];self.sched=[]
  m.stub(MAP,effect=lambda c:self.events.append((c.reg('r1'),c.reg('r2')))or 0)
  m.stub(WORK,effect=lambda c:self.sched.append((c.reg('r2'),c.reg('r3')))or 1)
 def speed(self,profile,flags):
  self.f.call(0,26,[profile,*flags])
  # Previously proven W135 legal ordinary read-back, not physical.
  assert self.f.call(0,0x9a,[profile],3)==bytes([profile,*flags])
  assert list(self.m.uc.mem_read(PROFILE+(profile-1)*M.PROFILE_STRIDE+0x17,2))==list(flags)
 def delays(self,profile,values,apply=True):
  self.m.uc.mem_write(PROFILE+(profile-1)*M.PROFILE_STRIDE+7,bytes(values))
  if apply:
   self.m.run(0xe06c108)
   assert list(self.m.uc.mem_read(PCACHE+1,6))==list(values)
   assert tuple(self.m.run(a)for a in GETTERS)==tuple(values[:4])
 def reset(self,b):
  self.b=b;self.state=STATE+b*12
  self.m.uc.mem_write(self.state,b'\1'+b'\0'*11)
 def step(self,continuation,raw_level):
  self.events.clear();self.sched.clear();ret=self.m.run(CONT if continuation else EDGE,self.b,raw_level)
  r=self.m.uc.mem_read(self.state,12)
  assert all(e[1]==self.b for e in self.events)and all(t[1]==0 for t in self.sched)
  return (ret,[e[0]for e in self.events],[t[0]for t in self.sched],[r[0],r[1],r[10]])
 def run_nominal(self,flags,b,ds):
  self.speed(1,flags);self.delays(1,ds);self.reset(b);out=[]
  rapid=(b==2 and flags[0])or(b==3 and flags[1])
  for level,pre,post,dispatch in [(0,ds[0],ds[2],1),(1,ds[1],ds[3],0)]:
   x=self.step(False,level);out.append(x)
   if pre and not rapid:
    assert x==((5 if level==0 else 4),[],[ticks(pre)],[level,level,0]),(flags,b,ds,x)
    # The accepted state remains previous; next observation confirms.
    x=self.step(True,level);out.append(x)
   assert x==((1 if dispatch else 2),[dispatch],[ticks(post)],[level,dispatch,1]),(flags,b,ds,x)
   locked=self.step(False,1-level);out.append(locked)
   assert locked==(3,[],[],[level,dispatch,1])
   clear=self.step(True,level);out.append(clear)
   assert clear==((3 if dispatch else 4),[],[],[level,dispatch,0])
  return dict(rapid_flags=flags,fixture_button_slot=b,rapid_matching_slot=bool(rapid),synthetic_profile_delays=ds,observations=out)
 def bounce(self):
  self.speed(1,(0,0));self.delays(1,(5,7,2,3,9,11));self.reset(4)
  seq=[(False,0),(False,1),(True,1),(False,0),(True,0),(True,0),(False,1),(False,0),(True,0),(False,1),(True,1),(True,1)]
  got=[self.step(a,b)for a,b in seq]
  assert [x[0]for x in got]==[5,0,6,5,1,3,4,0,5,4,2,4]
  assert [v for x in got for v in x[1]]==[1,0]
  return dict(input_sequence=seq,observations=got,mapped_press_release_once=True)
 def configuration_generation(self):
  # Both settings are normal W135 profile controls. Only direct native cache
  # copy is executed as the ordinary apply boundary, not full hardware apply.
  self.speed(1,(0,0));self.delays(1,(5,7,2,3,9,11))
  self.speed(2,(1,0));self.delays(2,(11,13,4,6,15,17),False)
  self.reset(2);x=self.step(False,0);assert x==(5,[],[157],[0,0,0])
  self.f.select(2)
  assert self.m.byte(PROFILE+4)==1 and list(self.m.uc.mem_read(PCACHE+1,4))==[5,7,2,3]
  self.reset(2);y=self.step(False,0);assert y==(1,[1],[63],[0,1,1])
  self.m.run(0xe06c108);assert list(self.m.uc.mem_read(PCACHE+1,4))==[11,13,4,6]
  self.reset(2);z=self.step(False,0);assert z==(1,[1],[125],[0,1,1])
  return dict(profile1_before_select=x,profile2_index_selected_before_delay_cache_apply=y,profile2_after_direct_cache_copy=z,
   native_ordinary_legal_profile_select_and_speed_readback=True,synthetic_delays=True,physical_interleavings_not_proven=True)
 def all_routes(self):
  rows=[]
  for b,v in itertools.product(range(2,8),(0,1,2,5,10,255)):
   self.sched.clear();self.m.run(SCHEDULE,b,v)
   assert self.sched==[(ticks(v),0)]
   rows.append((b,v,ticks(v)))
  return rows
def native(image):
 with Arm(image,layout=S.LAYOUT)as m:
  f=Fixture(image,m)
  cases=[f.run_nominal(flags,b,(pre[0],pre[1],post[0],post[1],9,11))for flags,b,pre,post in itertools.product(
   itertools.product((0,1),repeat=2),(2,3,4),((5,7),(0,0)),((2,3),(0,0)))]
  bounce=f.bounce();routes=f.all_routes();config=f.configuration_generation()
  return dict(nominal_cases=cases,nominal_count=len(cases),ordinary_scheduled_routes=routes,route_count=len(routes),bounce=bounce,configuration=config)
def main():
 for p,h in PINS.items():assert sha((R/p).read_bytes())==h,p
 im,stock=pinned();s=static(im,stock);a=native(stock);b=native(im);assert a==b
 out=dict(scope='ordinary native CPU fixture only; zero device/MMIO access; no generated firmware',
  stock_W134_identical=True,source_pins=PINS,static=s,native_per_image=a,real_time_measured=False,physical_switch_identity_unknown=True,
  default_delay_profile_values_unknown=True,delay_configuration_legal_writer_not_confirmed=True)
 print(json.dumps(out,ensure_ascii=False,indent=2,sort_keys=True))
if __name__=='__main__':main()
