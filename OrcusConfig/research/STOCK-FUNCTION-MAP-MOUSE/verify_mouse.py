"""Reproduce the ordinary mouse function index (read-only original bytes).
No broad disassembly, firmware generation, loader, device or security analysis.
Only individually scoped original ordinary prefixes/ranges and known branch
anchors. Two tiny pure CPU arithmetic helpers are tested on existing simulator.
"""
from pathlib import Path
import hashlib,sys,json,struct,collections
HERE=Path(__file__).resolve().parent;R=HERE.parent
sys.path.insert(0,str(R/'W145-LAB'))
from audit import Arm,S,pinned,one,instructions
from capstone import Cs,CS_ARCH_ARM,CS_MODE_THUMB,CS_MODE_MCLASS
from catalog import entries
PINS={
 'W112-LAB/spi-regression.json':'74e2b3205d8a028c270539415241e2170b881551f0061c7ca04757d54c1a2c16',
 'W112-LAB/usb-regression.json':'e2466ef5e9cd851f560d192e4425a0e21cdcae9b0b021dd5bc3ebcab55aa57d2',
 'W113-LAB/verify113.py':'250ba5250a0ac5a307c4f28cf5c1243542295abccdc66564a836d68c89326d07',
 'W134-LAB/motion.json':'fa754ca24945b5f5ba6e854b18a993a5a48824eccb063b60c734c8d28ed5b2a0',
 'W134-LAB/spi-regression.json':'b2c05de6dc7b2c09dbb255504082852757fc58010b707c5c28ae68a90edcad40',
 'W134-LAB/audit.json':'0be5c146e45464094887f0b989e3452afc26913656a6e082d407d471bbb24e61',
 'W135-LAB/native-differential.json':'83e1c43db03af8932ae57bed9b047994e448082dc8f04df7be35d34ce5072c9b',
 'W138-LAB/results.json':'b8bce8ea0f73ecd1d44902237ab94a55e2434da290939d4e348024ebe679b22a',
 'W139-LAB/native-results.json':'f350f43f88c8e127d0c61f7fc19fcb99d0ddd39a9dce184ace9839e6490c557e',
 'W145-LAB/evidence.json':'16e8b40d0cfcd257505ae2fbd6303631d344ece3a65d85f0ac7abd37d0ce9e87',
 'W146-LAB/evidence.json':'3b34a3bf6874f7805909b6dde960932e47165a7fcd81025bd24c2042c34a3078',
 'W149-LAB/evidence.json':'4f250b7cc23fea5785c41cb85c61f1f71aaad44ac729aa2d438822ec8a3e5066',
 'W151-LAB/evidence.json':'ec2e7f2865790c447577815304ef503f7935800c87bfcd8668b2f90439258ec8',
 'W152-LAB/evidence.json':'d4b56fadaedf3da7ddb3744c48e4f0a2dc7ced00aca9bf77b1b8c9a0df7b998b',
 'W153-LAB/evidence.json':'6738d073aad8f81d7ee10cf18080d2f7dd471a88ab4f07e97a4379e5d4c6ec51',
 'W154-LAB/evidence.json':'d0c8ea6d54eb942d65b032c15561269a6582c1fd9b492c4c4e407df529abf681',
 'W155-LAB/evidence.json':'4942c1deb343fb483a721d64c54c5a68986a51aa1f283cc43f595bb9fc8249b5',
 'W158-LAB/evidence.json':'85622d9e5dac1d91761fec63838b6100268fef23875ce38a644eaf2932509c0e',
 'W159-LAB/evidence.json':'06d56be5017ec93b626754ddcf7f65ed5a1ac2c2b173d40ab63f1e45bc4a0de4',
 'W160-LAB/evidence.json':'23557d3fc609ee0e07d7aacdd432f33e954b61503d17bfb9a8633008c87bdac6',
}
def sha(b):return hashlib.sha256(b).hexdigest()
def raw(image,address,n):
 src=S.flash_source(address)if address>=0x23000000 else address
 return image.get(src,n)
def sx32(x):return x-(1<<32)if x&(1<<31)else x
def sx64(x):return x-(1<<64)if x&(1<<63)else x

def arithmetic(image):
 # Pure ordinary math only; these known helpers do not invoke peripheral I/O.
 rows=[];quot=[];out=0x23022000
 # Locate original ordinary variables from the already known axis_scale literal
 # table; used ONLY with emulated RAM. Do not publish or alter device resources.
 enable,dx,nx,rx,dy,ny,ry=[image.u32(a)for a in range(0xe072d44,0xe072d60,4)]
 with Arm(image,layout=S.LAYOUT)as m:
  def configure(flag,fx,fy):
   m.uc.mem_write(enable,bytes([flag]));m.put32(dx,fx[1]);m.put32(nx,fx[0]);m.put32(dy,fy[1]);m.put32(ny,fy[0]);m.put32(rx,0);m.put32(ry,0)
  def step(name,x,y,expected,residual):
   m.run(0xe072c60,x&0xffffffff,y&0xffffffff,out,out+2)
   got=struct.unpack('<hh',m.uc.mem_read(out,4));rem=tuple(sx32(m.u32(a))for a in (rx,ry))
   assert got==expected and rem==residual,(name,got,rem)
   rows.append(dict(case=name,input_xy=[x,y],output_xy=list(got),residual=list(rem)))
  configure(1,(3,2),(3,2));step('ratio3_2_first',1,-1,(1,-1),(1,-1));step('ratio3_2_second',1,-1,(2,-2),(0,0))
  configure(1,(1,0),(3,2));step('zero_den_one_axis_pass',5,-1,(5,-1),(0,-1))
  configure(0,(3,2),(3,2));step('disabled_pass',5,-3,(5,-3),(0,0))
  configure(1,(2,1),(2,1));step('signed_limits_clamp',32767,-32768,(32767,-32768),(0,0))
  for val in (-31,-9,0,9,31):
   z=val&((1<<64)-1);r=m.run(0xe068208,z&0xffffffff,z>>32,10,0)
   q=sx64(r|(m.reg('r1')<<32));rem=sx64(m.reg('r2')|(m.reg('r3')<<32))
   exp=(abs(val)//10)*(-1 if val<0 else 1);assert q==exp and rem==val-q*10
   quot.append(dict(input=val,divisor=10,quotient=q,remainder=rem))
 return dict(scale=rows,divide=quot)

def main():
 for p,h in PINS.items():assert sha((R/p).read_bytes())==h,p
 w134,stock=pinned();d=Cs(CS_ARCH_ARM,CS_MODE_THUMB|CS_MODE_MCLASS)
 functions=list(entries());seen={e['name']for e in functions};assert len(seen)==len(functions)
 assert len({e['address']for e in functions})==len(functions)
 for e in functions:
  assert set(e['related'])<=seen,e['name']
  addr=e['address'];n=e['span'];a=raw(stock,addr,n);b=raw(w134,addr,n)
  assert len(a)==n==len(b)
  entry=next(d.disasm(a,addr,1),None);assert entry is not None and entry.address==addr,e
  e.update(address=f'0x{addr:08x}',location='ordinary copied code'if addr>=0x23000000 else 'plain CPURAD code',
    comparison_span_not_function_size=n,stock_span_sha256=sha(a),W134_span_sha256=sha(b),W134_same_checked_span=a==b,
    first_instruction_class=entry.mnemonic)
  del e['span']
 # Explicitly scoped ordinary direct edges; all else in rows is related-path
 # association, not claimed to be a literal direct branch in the same function.
 edges={0xe070522:0xe06de64,0xe0705b8:0xe06de64,0xe070608:0xe06de64,0xe07066c:0xe06de64,
  0xe06dd02:0xe072a7c,0xe06dd30:0xe0692dc,0xe06dd28:0xe06c2c8,0xe07eff6:0xe06dc34,
  0xe07ef78:0xe07d494,0xe06b1a2:0xe07d494,0xe072d94:0xe068c0c,0xe072dac:0xe069228,
  0xe072dc6:0xe072c60,0xe072ca4:0xe068208,0xe072cea:0xe068208,0xe073042:0xe06df88,
  0xe072f42:0xe088808,0xe072f6e:0xe088808,0xe06e010:0xe0885fc,
  0xe06d56c:0xe06de10,0xe06d57c:0xe06d984,0xe06d5e0:0xe06d9e4,0xe0721c0:0xe070b80}
 for a,b in edges.items():assert one(stock,a)==('bl',f'#{b:#x}'),(hex(a),one(stock,a),hex(b))
 # Known normal mode4 descriptor slots from earlier W145 native study; this is
 # a data entry, not counted as a function. No other descriptors are explored.
 assert stock.u32(0xe08a50e+0x43)==0xe07efbd and stock.u32(0xe08a50e+0x47)==0xe07eee1
 assert stock.get(0xe080596,2)==b'\x70\x47'
 a=arithmetic(stock);b=arithmetic(w134);assert a==b
 counts=collections.Counter(e['grade']for e in functions);groups=collections.Counter(e['group']for e in functions)
 result=dict(scope='partial, ordinary CPURAD mouse only; names are inferred descriptive aliases, not vendor symbols',
    no_device_or_physical_mmio=True,no_firmware_write_or_output=True,excluded='all security/boot/authorization/protection, pairing/crypto, protected data, unrelated radio internals',
    count_catalogued_function_entries=len(functions),count_by_evidence_grade=dict(sorted(counts.items())),count_by_ordinary_group=dict(sorted(groups.items())),
    W134_equal_selected_spans=sum(e['W134_same_checked_span']for e in functions),
    W134_different_selected_spans=[e['name']for e in functions if not e['W134_same_checked_span']],
    checked_direct_edges=[dict(callsite=hex(x),target=hex(y))for x,y in edges.items()],
    known_mode4_descriptor_data_not_function_counted=True,source_pin_count=len(PINS),
    ordinary_arithmetic_replay_per_image=10,ordinary_arithmetic= a,functions=functions,
    completeness='No denominator for entire original binary or full instruction coverage. Not a complete decompilation. Unknown ordinary subpaths retained.')
 print(json.dumps(result,indent=2,ensure_ascii=False))
if __name__=='__main__':main()

