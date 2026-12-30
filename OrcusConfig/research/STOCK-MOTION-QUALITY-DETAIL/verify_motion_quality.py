"""Ordinary motion quality: source-verified conditional gain/speed smoothing.
No physical device, IO, new firmware, unknown register or protected analysis.
Plain known ordinary CPU math on virtual state; established user DPI settings
and normal mode4 input software chain have explicit hardware callback fixtures.
"""
from pathlib import Path
import sys,json,hashlib,struct,math
HERE=Path(__file__).resolve().parent;R=HERE.parent
sys.path.insert(0,str(R/'W158-LAB'))
from audit158 import Arm,S,pinned,Native,prepare_mode4,sample,UC_HOOK_CODE,body
from audit151 import nodes,payload
from audit import DESC,CONF,REPORT_DIV,REPORT_COUNT,one,instructions
from ORCUS import mouse as M
sys.path.insert(0,str(R/'STOCK-MOUSE-FUNCTION-DETAIL'))
from verify_detail import DPI
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
PINS={
 'STOCK-MOUSE-FUNCTION-DETAIL/verify_detail.py':'2fe6625fd0eda39dd26e4bbabf54500ad022a4270d643475b6903e41e6c3a314',
 'STOCK-MOUSE-FUNCTION-DETAIL/evidence.json':'9bf0a9ebdc539e5cb7bd607830314abd318cb890920650e940f6b749a75e85f3',
 'STOCK-FUNCTION-MAP-MOUSE/functions.json':'5c3e4124dd13c3c7623a2cffbbbb26deafbb39351156b5cd3f41daae15f941aa',
 'W158-LAB/audit158.py':'704e5f71aef7a468eb87b1b8ace896f7585b71f05468d369c00bf8d977180907',
 'W158-LAB/evidence.json':'85622d9e5dac1d91761fec63838b6100268fef23875ce38a644eaf2932509c0e',
 'W159-LAB/evidence.json':'06d56be5017ec93b626754ddcf7f65ed5a1ac2c2b173d40ab63f1e45bc4a0de4',
 'W135-LAB/FactoryProtocol.cs':'e380dba461da0b531c571d0827b1d6cdad7d15eca69287ed7c4350d0c52b0d15',
 'W135-LAB/native-differential.json':'83e1c43db03af8932ae57bed9b047994e448082dc8f04df7be35d34ce5072c9b',
 'W134-LAB/installed.log':'8b9686419daff64ccfb1b957abdfbc20d76dc3b6ea1ca5841553834ff72ff5a7',
}
def sha(b):return hashlib.sha256(b).hexdigest()

def static(im,stock):
 # Every range is individually scoped normal math/input, not arbitrary binary.
 entries=[('optional_gain_transform',0xe06886c,0xca,'N+','current signed input and ordinary curve state','signed gain/normalization with carry and clamp, no motion history average'),
 ('periodic_speed_estimator',0xe06875c,0x10c,'N+','ordinary signed accumulated XY, normalization and nominal interval','integer magnitude then optional Q16 IIR of speed, gain lookup'),
 ('curve_interpolate',0xe08006a,0x1e0,'N+','speed and ordinary points/slopes','Q16 gain interpolation/clamp/round, not synthetic displacement'),
 ('unsigned_divide64',0xe0682a8,0x30,'S','ordinary nonzero denominator math path','used by speed estimate, not standalone full ABI audited'),
 ('ordinary_button_delay_profile_cache',0xe06c108,0x26,'S','selected ordinary profile','copy six ordinary delay/state bytes to cached config'),
 ('ordinary_button_delay_getter_a',0xe06c150,0x06,'S','cached ordinary parameter','return byte from ordinary button timing cache'),
 ('ordinary_button_delay_getter_b',0xe06c15c,0x06,'S','cached ordinary parameter','return byte from ordinary button timing cache'),
 ('ordinary_button_delay_getter_c',0xe06c168,0x06,'S','cached ordinary parameter','return byte from ordinary button timing cache')]
 out=[]
 for name,a,n,grade,inp,ret in entries:
  b=stock.get(a,n);assert b==im.get(a,n)
  out.append(dict(name=name,address=hex(a),checked_span_not_length=n,grade=grade,inputs=inp,outputs=ret,stock_W134_same=True,sha256=sha(b)))
 # The same known per-profile flag, signed accumulators and curve state are
 # shared by ordinary motion gate, history transform and maintenance path.
 for a,b in ((0xe068c14,0xe0692cc),(0xe0692cc,0xe0693c4),(0xe0692d0,0xe0693c8),(0xe0692d4,0xe0693cc),(0xe0692d8,0xe0693d4)):
  assert stock.u32(a)==stock.u32(b)
 assert stock.u32(0xe068868)==100000
 assert one(stock,0xe0692ae)==('b.w','#0xe06886c')
 assert one(stock,0xe06935a)==('bl','#0xe06875c')and one(stock,0xe0687e2)==('bl','#0xe08006a')
 assert one(stock,0xe069354)==('mov.w','r3, #0x3e8')
 assert one(stock,0xe068a62)==('bl','#0xe06899c')
 # Known X-only profile field differs from ordinary angle field validated by
 # ordinary user settings. Exact source calculation, no assumption on its name.
 assert one(stock,0xe072dd8)==('ldrsb.w','r3, [r7, #0x5f]')
 assert one(stock,0xe072dfa)==('add.w','r2, r3, #0xa')
 # Existing ordinary RAM-code veneers and timing conversion from mapped button
 # state functions. We never execute these timing or peripheral functions.
 for a,b in ((0x23006878,0xe06c150),(0x230069c0,0xe06c15c),(0x230068d0,0xe06c168)):
  assert stock.u32(S.flash_source(a+4))==b|1
 assert stock.u32(0xe06c158)==stock.u32(0xe06c164)==stock.u32(0xe06c170)==stock.u32(0xe06c134)
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 def ram_ins(a):i=next(d.disasm(stock.get(S.flash_source(a),4),a,1));return i.mnemonic,i.op_str
 assert ram_ins(0x23001cb0)==('movw','r3, #0x7a12') and ram_ins(0x23001cb8)==('mov.w','r2, #0x3e8') and ram_ins(0x23001cbe)==('addw','r0, r1, #0x3e7')
 assert ram_ins(0x23001e90)==('ldrb','r3, [r3, #0x17]')and ram_ins(0x23001eaa)==('ldrb','r3, [r3, #0x18]')
 return dict(new_ordinary_entries=out,shared_known_gain_state_references=True,maintenance_nominal_argument_us=1000,
   regular_rate_115_physical_not_inferred=True,ordinary_button_delay_cache_and_getters_proved=True,
   ordinary_scheduler_delay_formula_only=[dict(input_byte=k,integer_delay_argument=(k*31250+999)//1000)for k in (0,1,2,5,10)],
   physical_debounce_duration_unknown=True,angle_field_not_same_as_X_tune_field=True)

def q16_curve(t,slope):
 # Synthetic ordinary 2-point test profile: knots10,30; gains100,200.
 if t<=1000:return 100
 if t>=3000:return 200
 u=((t-1000)<<16)//2000;u2=(u*u)>>16;u3=(u*u2)>>16
 q0=2*u3-3*u2+65536;q1=u3-2*u2+u;q2=-2*u3+3*u2;q3=u3-u2
 y=(q0*(100<<16)+q1*(slope*20)+q2*(200<<16)+q3*(slope*20))>>16
 y=max(100<<16,min(200<<16,y));return(y+32768)>>16

def arithmetic(image):
 curves=[];speeds=[];gain=[];s=0x23022000;out=s+0x80
 with Arm(image,layout=S.LAYOUT)as m:
  # All fixture state in virtual scratch; these are NOT real vendor settings.
  m.uc.mem_write(s,bytes(0x80));m.uc.mem_write(s+6,b'\2');m.uc.mem_write(s+8,struct.pack('<HHHH',10,100,30,200))
  for slope in (0,5<<16,50<<16):
   m.put32(s+0x1c,slope);m.put32(s+0x20,slope)
   values=[]
   for t in (0,1000,1500,2000,2500,3000,3500):
    a=m.run(0xe08006a,s,t);assert a==q16_curve(t,slope),(t,a,q16_curve(t,slope));values.append(a)
   curves.append(dict(synthetic_slope_q16=slope,speed_ordinates=[0,1000,1500,2000,2500,3000,3500],gain_values=values))
  m.uc.mem_write(s,bytes(0x80));m.uc.mem_write(s+6,b'\2');m.uc.mem_write(s+8,struct.pack('<HHHH',0,100,10,200))
  for off,v in ((0x3e,500),(0x40,1),(0x42,1),(0x44,1)):m.uc.mem_write(s+off,struct.pack('<H',v))
  expected_speed=None
  for x,y,dt,expected_gain in ((3,4,1000,150),(0,0,1000,116),(3,4,1000,132),(0,0,1000,109),(3,4,20000,100),(1,1,1000,101)):
   instant=math.isqrt(x*x+y*y)*100000//dt
   alpha=(dt<<16)//(dt+1000)
   expected_speed=instant if expected_speed is None or dt>=20000 else expected_speed+((instant-expected_speed)*alpha>>16)
   m.run(0xe06875c,s,x&0xffffffff,y&0xffffffff,dt)
   assert m.u32(s+0x38)==expected_speed
   g=int.from_bytes(m.uc.mem_read(s+0x3c,2),'little');assert g==expected_gain
   speeds.append(dict(synthetic_input_xy=[x,y],supplied_interval=dt,instant_speed_coordinate=instant,smoothed_speed_coordinate=expected_speed,gain=g))
  m.uc.mem_write(s,bytes(0x80));m.uc.mem_write(s,b'\1');m.uc.mem_write(s+0x3c,struct.pack('<H',150));m.uc.mem_write(s+0x44,struct.pack('<H',1))
  for x,y,expected,carry in ((1,-1,(1,-1),(50,-50)),(0,0,(0,0),(50,-50)),(1,-1,(2,-2),(0,0)),(32767,-32768,(32767,-32768),(0,0))):
   m.uc.mem_write(S.LAYOUT.stack,struct.pack('<I',out+2));m.run(0xe06886c,s,x&0xffffffff,y&0xffffffff,out)
   got=struct.unpack('<hh',m.uc.mem_read(out,4));rem=struct.unpack('<ii',m.uc.mem_read(s+0x30,8));assert (got,rem)==(expected,carry)
   gain.append(dict(input_xy=[x,y],output_xy=list(got),signed_residual=list(rem)))
 return dict(three_curve_examples=curves,one_speed_sequence=speeds,one_immediate_gain_sequence=gain,
   model_fixture_only=True,curve_not_physical_sensor_timing=True)

def stored_standard_options(image):
 # Ordinary W135 storage tests: after legal 3200 apply, use the established
 # no-descriptor setting-storage boundary. Do not invoke other sensor modes.
 with Arm(image,layout=S.LAYOUT)as m:
  f=DPI(image,m);f.stage_table(1,(3200,3200));m.put32(CONF+4,0)
  p=M.SETTINGS;table=image.u32(0xe0689c4);flag=image.u32(0xe068c14);before_table=bytes(m.uc.mem_read(table,28))
  assert before_table[0]==0;rows=[]
  for op,val,field,name in ((4,1,0x57,'Angle snap'),(9,1,0x56,'Motion Sync'),(10,1,0x58,'Ripple'),(11,1,0x59,'Hyper'),(13,1,0x5a,'Separate XY'),(19,1,0x5d,'Tracking'),(20,30,0x5c,'Angle +30'),(20,226,0x5c,'Angle -30'),(20,0,0x5c,'Angle 0')):
   old=bytes(m.uc.mem_read(p,0xe9));f.call(1,op,[1,val]);new=bytes(m.uc.mem_read(p,0xe9));m.run(0xe068a5c)
   diff=[i for i in range(len(old))if old[i]!=new[i]];assert diff==[field]and new[field]==val
   assert bytes(m.uc.mem_read(table,28))==before_table and m.byte(flag)==0 and m.byte(p+0x5f)==0
   rows.append(dict(ordinary_setting=name,changed_profile_offset=hex(field),curve_table_unchanged=True,curve_cached_flag=0,prototype_X_extra_adjustment_flag=0))
  rapid=[]
  for a,b in ((0,0),(1,0),(0,1),(1,1)):
   f.call(0,26,[1,a,b]);assert m.byte(p+0x17)==a and m.byte(p+0x18)==b
   rapid.append(dict(ordinary_rapid_slot_flags=[a,b],profile_fields_17_18_match=True))
  return dict(storage_fixture_only_no_sensor_callback=True,ordinary_options=rows,rapid_slot_controls=rapid)

def normal_raw_reports(image,enabled):
 # Exercise original normal mode4 software motion→source→USB chain. Only
 # ordinary factory option commands whose hardware callbacks are known safe
 # fixture boundaries are exercised in this same-mode normal path. In prior
 # exploratory ordinary Hyper enable, a mode/service path left this fixture;
 # no further execution, no hardware mapping, no claim about Hyper raw output.
 with Arm(image,layout=S.LAYOUT)as m:
  a=Native(m,image);f=DPI(image,m);f.stage_table(1,(3200,3200));prepare_mode4(m,image)
  m.stubs.pop(0xe068c0c,None);m.stubs.pop(0xe068c18,None);m.run(0xe068c18)
  m.uc.mem_write(REPORT_DIV,b'\1');m.uc.mem_write(REPORT_COUNT,b'\0')
  if enabled:
   for op,val in ((4,1),(9,1),(10,1),(20,30)):f.call(1,op,[1,val])
  m.run(0xe068a5c)
  assert f.resolved()==(3200,3200)and f.coeff()==(0,1,1,1,1,0,0)and m.byte(CONF)==4
  assert m.byte(image.u32(0xe068c14))==m.byte(M.SETTINGS+0x5f)==0
  seen=[];watched=(0xe068c0c,0xe069228,0xe06886c,0xe072c60,0xe06875c)
  for p in watched:m.add_hook(UC_HOOK_CODE,lambda u,a,n,_:seen.append(a),begin=p,end=p)
  samples=[(1,-1),(0,0),(17,-9),(0,0),(-17,9),(32767,-32768),(0,0)];rows=[]
  for x,y in samples:
   sample(a,x,y,0);n=len(nodes(m));assert n==int(bool(x or y))
   if n:assert payload(m,nodes(m)[0])==body(0,x,y)
   a.drain_source()
   if n:a.finish();assert a.results[-1]['payload_at_completion_boundary']==body(0,x,y).hex()
   a.close();rows.append(dict(decoded_input_xy=[x,y],new_ordinary_reports=n,reported_xy=[x,y]if n else None))
  m.run(0xe0692dc) # only ordinary inactive-curve maintenance path, no hardware
  counts={hex(p):seen.count(p)for p in watched};assert counts=={hex(watched[0]):7,hex(watched[1]):0,hex(watched[2]):0,hex(watched[3]):7,hex(watched[4]):0}
  return dict(ordinary_raw_sample_tests=rows,original_function_visits=counts,
   factory_sensor_option_group='Angle snap/Motion Sync/Ripple/Angle setting enabled'if enabled else 'initial normal ordinary settings',
   physical_raw_sensor_effects_not_tested=True)

def main():
 for p,h in PINS.items():assert sha((R/p).read_bytes())==h,p
 im,stock=pinned();s=static(im,stock);a=arithmetic(stock);assert a==arithmetic(im)
 q=stored_standard_options(stock);assert q==stored_standard_options(im)
 b=[normal_raw_reports(stock,e)for e in (False,True)];assert b==[normal_raw_reports(im,e)for e in(False,True)]
 assert b[0]['ordinary_raw_sample_tests']==b[1]['ordinary_raw_sample_tests']
 print(json.dumps(dict(no_device=True,no_firmware_output=True,no_physical_MMIO=True,source_pins=len(PINS),static=s,
  math=a,ordinary_storage=q,ordinary_raw_software_end_to_end=b,stock_W134_equal_in_tested_scope=True,
  physical_motion_smoothing_unknown=True,current_user_optional_curve_mode_not_read=True,
  note='ordinary feature storage is distinct from actual sensor algorithm; unknown Hyper variant full runtime not executed beyond safe fixture boundary'),indent=2))
if __name__=='__main__':main()

