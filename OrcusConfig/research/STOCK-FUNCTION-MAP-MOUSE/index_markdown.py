"""Render the static index from the verified JSON. Writes only stdout."""
from pathlib import Path
import json
p=Path(__file__).resolve().parent
x=json.loads((p/'functions.json').read_text('utf-8-sig'))
print('# ORCUS ZERO 原厂普通 CPURAD 函数目录 (research aliases)\n')
print('80 个已定位普通功能入口；地址为本地固定明文镜像的逻辑索引；并非完整函数体、原始符号或整个镜像反编译。下列 related 为已证相关路径/边界，不全是直接 BL；确切的23个已复核直接调用位于 functions.json。N=此前普通虚拟CPU回放，N+=本轮纯算术回放，S=静态，B=仅边界。检查跨度不是函数完整大小。\n')
sec=None
for e in x['functions']:
 if e['group']!=sec:
  sec=e['group'];print(f'\n## {sec}\n');print('| 入口（推定名） | 地址 / 级别 | 输入 | 输出/作用 | 相关入口 | 证据 | 未知 |');print('|---|---|---|---|---|---|---|')
 def clean(s):return s.replace('|','\\|')
 print('| '+' | '.join(map(clean,[e['name'],e['address']+' / '+e['grade'],e['inputs'],e['outputs'],', '.join(e['related'])or'—',e['evidence'],e['unknown']]))+' |')
