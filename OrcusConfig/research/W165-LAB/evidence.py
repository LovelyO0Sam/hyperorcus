from firmware import *
import capstone as c,hashlib
b,i=build()
d=c.Cs(c.CS_ARCH_ARM,c.CS_MODE_THUMB|c.CS_MODE_MCLASS)
index=LAB.parent/'DEEPSEEK-STOCK-LAB/whole-firmware'
src=(index/'ALL-FUNCTIONS.tsv').read_text().splitlines()
assert len(src)==3232
out=[]
for start,size in [(0xe07eee0,102),(0xe07d3e0,174),(0xe06d7a0,100)]:
 row,=[r for r in src if r.startswith(f'mouse_cpurad\t0x{start:08x}\t')]
 assert (index/row.split('\t')[-1]).is_file()
 for name,img in [('stock',b.image),('W165',i)]:
  out.append(name+' '+row)
  out.extend(f'{x.address:08x} {x.bytes.hex()} {x.mnemonic} {x.op_str}' for x in d.disasm(img.get(start,size),start))
(LAB/'disassembly.txt').write_text('\n'.join(out))
regs=[(6,0x53),(6,0x62),(6,0x6d),(6,0x6e),(7,0x42)]
rows=[]
for addr in S.RECIPES.FLASH_RECIPES:
 events=S.run(i,addr,rd_value=0,args=())
 writes={(e['page'],e['reg']):e['value'] for e in events if e['op']=='write'}
 rows.append([hex(addr),*[f'{writes[k]:02x}' if k in writes else '-' for k in regs]])
assert all(row[1:]!=['03','03','8f','70','19'] for row in rows)
atk={}
for f in Path('D:/atk/ATK-PHANTOM-SYNC-RESEARCH').rglob('*.bin'):
 raw=f.read_bytes()
 atk[f.name]=dict(sha256=sha(f),burst=raw.find(bytes.fromhex('16'+'ff'*8)),pair=raw.find(bytes.fromhex('c041c040')),worker=raw.find(b'pixart_phase_worker'))
(LAB/'sensor.json').write_text(json.dumps(dict(registers=regs,recipes=rows,atk=atk),indent=2))
print(rows,atk)
