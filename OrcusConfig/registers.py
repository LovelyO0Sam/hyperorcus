"""Reproduce the stock sensor write matrix using the staged ARM image."""
import csv
import sys
from pathlib import Path
root = Path(__file__).resolve().parent
sys.path.insert(0,str(root/'bin/source'))
from ORCUS import sensor, target
from superlamzu.hexfile import Image

image = Image(target.IMAGES["mouse"].path)
variants = [(m,v) for m in (2,3,4,6,7) for v in (1,2,3)]
reads = (0,0xa5,255)
runs = {}
for args in variants:
    for value in reads:
        events = sensor.run(image,sensor.DISPATCH,rd_value=value,args=args)
        runs[args,value] = {(e['page'],e['reg']):e['value'] for e in events
                            if e['op']=='write' and e['reg']!=127}
keys = sorted(set().union(*runs.values()))
extra = [(5,68),(5,74),(5,96),(6,84),(6,109),(6,110),(24,97),(24,98)]
assert set(extra)<=set(keys)
# Compare writes at fixed input. Group registers by their partition of the
# 15 cases, so equivalent patterns need not have equal numeric values.
from collections import Counter
startup = {(e['page'],e['reg']): e for e in sensor.run(image,sensor.STARTUP)
           if e['op']=='write' and e['reg']!=127}
groups={}
classes=Counter()
def classify(key):
    vals={a:runs[a,165].get(key) for a in variants}
    seq=list(vals.values())
    signature=tuple(seq.index(v) for v in seq)
    group=groups.setdefault(signature,len(groups)+1)
    mode=any(len({vals[m,v] for m in (2,3,4,6,7)})>1 for v in (1,2,3))
    variant=any(len({vals[m,v] for v in (1,2,3)})>1 for m in (2,3,4,6,7))
    category=('恒定','仅模式','仅变体','模式与变体')[int(mode)+2*int(variant)]
    classes[category]+=1
    return category,group,len(set(seq))
notes={
 (7,66):'FPS 时间单位 U', (6,83):'FPS 慢速倍率',(6,98):'FPS 快速倍率',
 (6,107):'静止死区候选',(12,77):'落地平滑候选 A',(24,84):'落地平滑候选 B',
 (5,68):'CPI Downshift B 位候选',
 (6,84):'随模式分档，非已知延迟控制',(6,109):'与 06:6E 同组',(6,110):'与 06:6D 同组',
 (24,97):'与 18:62 同组',(24,98):'与 18:61 同组',(0,64):'读改写，依赖初值'}
notes.update({
 (5,0x5B):'仅配方变化，未列入快照白名单，语义未定',
 (5,0x61):'启动/配方变化，与同页其它值分组不同，语义未定',
 (5,0x6E):'启动/配方变化，与同页其它值分组不同，语义未定',
})
def hx(n):
    return f'0x{n:02X}' if n is not None else ''
with (root/'release/beta10/Orcus-registers.csv').open('w',encoding='utf-8-sig',newline='') as out:
    writer = csv.writer(out)
    writer.writerow(['page','register','beta4_extra','mode_varies_A5','read_dependent']+
                    ['变化来源','同变化组','不同取值数','启动值','GUI写入','用途或观察']+[f'mode_{m}_{v}_A5' for m,v in variants])
    counts=[0,0]
    for key in keys:
        values=[runs[a,165].get(key) for a in variants]
        flags=[len(set(values))>1,any(len({runs[a,r].get(key) for r in reads})>1 for a in variants)]
        counts=[x+y for x,y in zip(counts,flags)]
        control='FPS' if key in ((7,66),(6,83),(6,98)) else '寄存器' if key in ((6,107),(12,77),(24,84),(5,68)) else '无'
        writer.writerow([*map(hx,key),key in extra,*flags,*classify(key),
                         hx(startup.get(key,{}).get('value')),control,notes.get(key,'未定'),*map(hx,values)])
with (root/'release/beta10/Orcus-startup.csv').open('w',encoding='utf-8-sig',newline='') as out:
    writer=csv.writer(out)
    writer.writerow(['page','register','startup_A5','site','in_119'])
    for key,e in sorted(startup.items()):
        writer.writerow([*map(hx,key),hx(e['value']),e['site'],key in keys])
print(len(startup),'startup writes (distinct),',len(startup.keys()-set(keys)),'startup only')
print(ascii(dict(classes)),len(groups),'partitions')
print(len(keys),'stock addresses, variable by mode / simulated read:',counts)
