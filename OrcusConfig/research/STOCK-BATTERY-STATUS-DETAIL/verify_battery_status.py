"""Read-only ordinary cached battery reply audit; no actual battery or HID.
Only the normal existing public-panel battery read route. Its lower service
is an opaque fixture; no attempt to analyze or call actual power hardware.
"""
from pathlib import Path
import sys,json,hashlib
HERE=Path(__file__).resolve().parent;R=HERE.parent;ROOT=R.parent
sys.path.insert(0,str(R/'W145-LAB'))
from audit import Arm,S,pinned
from ORCUS import mouse as M
sys.path.insert(0,str(R/'STOCK-MOUSE-FUNCTION-DETAIL'))
from verify_detail import DPI
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
PINS={
 'control-studio-v3/NativeProtocol.cs':'e5da3c8dd1c41c8058f209b9258450607e1a7a6e83a0a6d287c1591642a1adb5',
 'control-studio-v3/NativeCheck.cs':'e42a355a01c408ddcbb8fdb0e10a5fdcf9d883502fe403971d5f96784933d7ae',
 'control-studio-v3/NativePage.cs':'ccada57b0c8e3e778adf77b3671a59ed73b7bc9d2b283d9127d4da1613297b11',
 'research/W140-LAB/FactoryProtocol.cs':'d712f909577bca11f920089c4845d1931a9cfe0cebe46f438d9d0713b0b85298',
 'research/W140-LAB/FactoryForm.cs':'2e4b2e15c9c08b5b4e1c71105e518c0306bd08b2bba5bd10a07220e2700bdc0c',
 'research/STOCK-IDLE-LIFECYCLE-DETAIL/REPORT.md':'d53564c87cde9ca12a64b27fc819ab352d41e466197fa0c3a9364daef54a350d',
 'research/STOCK-IDLE-LIFECYCLE-DETAIL/evidence.json':'f23b017c8d20999db9c69198dd5d8859522d5fd9bf0f85a84f33351f7ac36546',
 'research/STOCK-MOUSE-FUNCTION-DETAIL/verify_detail.py':'2fe6625fd0eda39dd26e4bbabf54500ad022a4270d643475b6903e41e6c3a314',
}
# Existing ordinary host battery reply source bytes in virtual RAM only.
# First source byte's physical meaning is not established.
GATE=0xe069ac4;PERCENT_CACHE=0x2300791d;FIRST_CACHE=0x2300e70a
SPANS=(('ordinary_battery_read_route',0xe072180,0xe0721a0),('ordinary_cached_reply_length',0xe072094,0xe072098),('ordinary_invalid_reply_status',0xe072086,0xe07208a),('ordinary_return',0xe0721da,0xe0721dc),('ordinary_invalid_status_store',0xe0722c6,0xe0722ca))
def sha(b):return hashlib.sha256(b).hexdigest()
def static(im,st):
 d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS);out=[]
 for name,a,b in SPANS:
  data=st.get(a,b-a);assert data==im.get(a,b-a) and len(data)==b-a
  out.append(dict(name=name,start=hex(a),end_exclusive=hex(b),comparison_span_not_function_length=b-a,sha256=sha(data),stock_W134_equal=True))
 assert 0xe07203e+2*int.from_bytes(st.get(0xe072044,2),'little')==0xe072180
 assert st.u32(0xe0722a0)==PERCENT_CACHE and st.u32(0xe0722a4)==FIRST_CACHE
 def inst(a):
  i=next(d.disasm(st.get(a,4),a,1));return i.mnemonic,i.op_str
 for a,op,operand in ((0xe072180,'bl','#0xe069ac4'),(0xe072184,'cmp','r0, #0'),(0xe07218e,'cmp','r3, #0x64'),(0xe072198,'strb','r2, [r4, #6]'),(0xe07219a,'strb','r3, [r4, #7]'),(0xe07219c,'movs','r3, #2')):assert inst(a)==(op,operand),(hex(a),inst(a))
 return dict(spans=out,known_ordinary_dispatch_anchor=True,ordinary_route_only_direct_call_boundary='opaque existing gate; not executed',cached_percentage_comparison_upper_bound=100,first_byte_semantics_unknown=True)

def battery_get(m,validity,first,pct):
 # Actual ordinary group0 getter in a virtual fixture. Cache/gate conditions
 # here are synthetic, NOT measurements and NOT commands sent to devices.
 m.stub(GATE,value=validity)
 m.uc.mem_write(FIRST_CACHE,bytes([first]));m.uc.mem_write(PERCENT_CACHE,bytes([pct]))
 # Snapshot ordinary profile storage. No unknown power fields inspected.
 profile_before=bytes(m.uc.mem_read(M.SETTINGS,3*M.PROFILE_STRIDE))
 q=bytearray(64);q[0]=0xa0;q[2]=2;q[3:6]=bytes([2,0,0x83]);m.uc.mem_write(M.PACKET,bytes(q));m.calls.clear()
 m.run(0xe071fe8);r=bytes(m.uc.mem_read(M.PACKET,64));success=validity!=0 and pct<=100
 assert r[2:6]==q[2:6]
 assert r[0]==(0xa0 if success else 0xa3)
 assert r[6:8]==(bytes([first,pct])if success else b'\0\0')
 # On reject do not parse payload as actual result. A0 is inner test fixture;
 # outer transport successful reply status and actual USB/RF not executed.
 assert len(m.calls)==1 and m.calls[0][0]==GATE,m.calls
 assert bytes(m.uc.mem_read(M.SETTINGS,3*M.PROFILE_STRIDE))==profile_before
 assert m.byte(FIRST_CACHE)==first and m.byte(PERCENT_CACHE)==pct
 return dict(gate_return_fixture=validity,synthetic_first_cache=first,synthetic_percent_cache=pct,successful_inner_reply=success,
  returned_pair=list(r[6:8])if success else None,reject_status=hex(r[0])if not success else None,ordinary_profile_unchanged=True,
  queried_cache_unchanged=True,ordinary_direct_call_count=1,only_call='opaque gate fixture',hardware_measured=False)

def replay(image):
 cases=[];cross=[]
 with Arm(image,layout=S.LAYOUT)as m:
  # Small normal representative states with both example first-byte values.
  # Value 101 is an invalid cached state fixture, not a malformed request.
  for first,pct,gate in ((0,0,1),(1,1,1),(0,20,1),(1,50,1),(0,80,1),(1,100,1),(0,100,1),(0,101,1),(1,50,0),(0,0,0)):
   cases.append(battery_get(m,gate,first,pct))
 # Independent legitimate profile setting fixtures, not actual battery/sleep
 # co-scheduling. Prior W135/ordinary DPI fixture, no physical callbacks.
 with Arm(image,layout=S.LAYOUT)as m:
  f=DPI(image,m)
  # Known normal sleep-setting selector0 avoids opaque refresh service; actual
  # idle work scheduling is evaluated separately in the pinned prior study.
  m.stub(0xe06ffc8,0)
  for p,seconds in ((1,60),(2,900)):
   assert f.call(0,7,[p,seconds>>8,seconds&255])==bytes([p,seconds>>8,seconds&255])
   assert f.call(0,0x87,[p],3)==bytes([p,seconds>>8,seconds&255])
  for p,seconds in ((1,60),(2,900),(1,60)):
   f.select(p);assert f.call(0,0x85,[],1)==bytes([p]);assert f.call(0,0x87,[p],3)==bytes([p,seconds>>8,seconds&255])
   a=battery_get(m,1,0,80);b=battery_get(m,1,1,20)
   cross.append(dict(selected_profile=p,stored_sleep_seconds=seconds,ordinary_battery_reply_examples=[a['returned_pair'],b['returned_pair']],profile_and_sleep_settings_unchanged=True,physical_sleep_battery_relationship_not_tested=True))
 return dict(ordinary_reply_examples=cases,legitimate_profile_cross_checks=cross)

def main():
 for p,want in PINS.items(): assert sha((ROOT/p).read_bytes())==want,p
 native=(ROOT/'control-studio-v3/NativeProtocol.cs').read_text('utf-8-sig');check=(ROOT/'control-studio-v3/NativeCheck.cs').read_text('utf-8-sig');page=(ROOT/'control-studio-v3/NativePage.cs').read_text('utf-8-sig')
 w140=(ROOT/'research/W140-LAB/FactoryProtocol.cs').read_text('utf-8-sig');form=(ROOT/'research/W140-LAB/FactoryForm.cs').read_text('utf-8-sig')
 assert 'var battery=NativeCallTarget(2,0,0x83,2)'in native and 'battery.Length==2 && battery[1]<=100'in native
 assert 'if(q[3]==2&&g==0&&c==0x83)return Ack(q,0,80);'in check
 a=native.index('public sealed class NativeSnapshot');b=native.index('internal static readonly int[] NativeRates')
 assert 'battery'not in native[a:b].lower() and 'charg'not in native[a:b].lower()
 assert 'battery'not in page.lower() and 'charging'not in page.lower()
 assert all('battery'not in s.lower() and 'charging'not in s.lower() and '电量'not in s and '充电'not in s for s in (w140,form))
 im,st=pinned();facts=static(im,st);a=replay(st);b=replay(im);assert a==b
 print(json.dumps(dict(no_device=True,no_physical_MMIO=True,no_firmware_output=True,plain_known_ordinary_scope_only=True,source_pin_count=len(PINS),static=facts,stock_W134_native_equal=True,normal_reply_fixture_cases_per_image=10,profile_sleep_cross_groups_per_image=3,additional_reply_cases_per_image=6,feature_source_facts=dict(old_v3_battery_result_used_for_ordinary_response_available_check=True,old_v3_mock_constant_example=[0,80],old_v3_snapshot_and_page_do_not_expose_charge_or_battery=True,W140_factory_panel_no_battery_charge_display_verified=True),evidence=a,
 unknown=['Physical battery percentage calculation, first byte charge semantics, sample/update period, low-battery action and runtime freshness unknown.', 'Existing gate stubbed explicitly; no claim about actual valid/nonvalid condition or absence of side effects inside that service.', 'Known profile sleep storage and previous idle callbacks do not establish battery threshold, power state, actual wake, or report latency relationship.']),indent=2))
if __name__=='__main__':main()
