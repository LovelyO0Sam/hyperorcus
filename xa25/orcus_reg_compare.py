"""Read-only cross-reference: ORCUS 0.0.1.9 recipe traces vs public PAW3950 SDK mode scripts.

No device access. Inputs: ORCUS CSVs produced by registers.py, Hyperdrako script_diff.csv,
and the public bs2x_sdk mouse_sensor_pmw3950.c downloaded from GitHub.
"""
import csv, re, collections, hashlib
from pathlib import Path

ROOT = Path(r'D:\code\ViperV4Pro-OpenConfig\OrcusConfig')
XA = Path(r'D:\code\xa25')
HY = Path(r'D:\code\hyperdrako')

# --- ORCUS CSV ---
orcus = {}
for r in csv.DictReader((ROOT/'release/beta7/Orcus-registers.csv').open(encoding='utf-8-sig')):
    k = (int(r['page'],16), int(r['register'],16))
    orcus[k] = dict(startup=r['启动值'], group=r['同变化组'], src=r['变化来源'],
                    note=r['用途或观察'],
                    vals=[r['mode_%d_%d_A5'%(m,v)] for m in (2,3,4,6,7) for v in (1,2,3)])
startup = {}
for r in csv.DictReader((ROOT/'release/beta7/Orcus-startup.csv').open(encoding='utf-8-sig')):
    startup[(int(r['page'],16),int(r['register'],16))] = r['startup_A5']

# --- public SDK mode arrays ---
text = (XA/'paw3950_sdk_modes.c').read_text(encoding='utf-8')
pat = re.compile(r'const spi_mouse_cfg_t (\w+)\[\] = \{(.*?)\n\};', re.S)
sdk = {}
for name, body in pat.findall(text):
    page = 0
    regs = {}
    order = []
    for m in re.finditer(r'\{\s*WRITE,\s*(0x[0-9a-fA-F]+|0X[0-9a-fA-F]+)\s*,\s*(0x[0-9a-fA-F]+|0X[0-9a-fA-F]+)\s*,\s*NULL\s*\}', body):
        reg = int(m.group(1),16); val = int(m.group(2),16)
        if reg == 0x7F:
            page = val
        else:
            regs[(page,reg)] = val
            order.append((page,reg,val))
    sdk[name] = dict(regs=regs, order=order)
print('SDK mode arrays:', {k:len(v['regs']) for k,v in sdk.items()})

# --- Hyperdrako script_diff.csv ---
hy = {}
for r in csv.DictReader((HY/'out/tables/script_diff.csv').open()):
    try: k=(int(r['page'],16),int(r['reg'],16))
    except ValueError: continue
    hy[k] = dict(meaning=r['meaning'], evidence=r['evidence'], group=r['group'],
                 vals={c:r[c] for c in ('B','C','D','copy1','copy2','copy3')})

sdk_all = set().union(*(d['regs'].keys() for d in sdk.values()))
print('SDK distinct addresses:', len(sdk_all), 'ORCUS 119:', len(orcus), 'Hyperdrako diff table:', len(hy))
print('ORCUS ∩ SDK:', len(set(orcus)&sdk_all), ' ORCUS ∩ Hyperdrako:', len(set(orcus)&set(hy)))

print('\n=== Focus registers ===')
FOCUS = [(6,0x54),(6,0x6D),(6,0x6E),(0x18,0x61),(0x18,0x62),(0x18,0x40),(0x18,0x41),
         (0x18,0x43),(0x18,0x46),(5,0x5B),(5,0x61),(5,0x6E),(7,0x42),(6,0x53),(6,0x62),
         (0x0D,0x48),(1,0x53),(6,0x6B),(0x0C,0x4D),(0x18,0x54),(5,0x44),
         (5,0x4E),(5,0x4F),(5,0x51),(5,0x52),(0,0x47),(0x18,0x63)]
for k in FOCUS:
    o = orcus.get(k)
    s = {n:d['regs'][k] for n,d in sdk.items() if k in d['regs']}
    h = hy.get(k)
    print('\n%02X:%02X  ORCUS startup=%s  modes=%s' % (k[0], k[1], startup.get(k,'-'),
          ','.join(sorted(set(o['vals']))) if o else '-'))
    print('   ORCUS note=%s group=%s src=%s' % (o['note'],o['group'],o['src']) if o else '   ORCUS: not written in 119')
    print('   SDK: %s' % ({n:hex(v) for n,v in s.items()} if s else 'absent'))
    if h: print('   Hyperdrako: meaning=%r evidence=%s vals=%s' % (h['meaning'],h['evidence'],{a:b for a,b in h['vals'].items() if b}))

print('\n=== ORCUS startup vs SDK g_sle_paw3950dm_cfg (init script) ===')
init = sdk['g_sle_paw3950dm_cfg']['regs']
common = set(init)&set(startup)
print('common',len(common),'of startup',len(startup))
same = [(k,startup[k],init[k]) for k in sorted(common) if int(startup[k],16)==init[k]]
diff = [(k,startup[k],init[k]) for k in sorted(common) if int(startup[k],16)!=init[k]]
print('same value',len(same),'different',len(diff))
print('same:',['%02X:%02X=%s'%(*k,v) for k,v,_ in same[:60]])
print('diff:',['%02X:%02X orcus=%s sdk=0x%02X'%(*k,v,s) for k,v,s in diff[:60]])
