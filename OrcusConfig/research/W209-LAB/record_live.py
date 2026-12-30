from pathlib import Path
import json,hashlib,shutil
dst=Path('../../release/W209-R41-EXPERIMENTAL')
dest=dst/'Evidence/Live'
dest.mkdir(exist_ok=True)
def read(p):return json.loads(p.read_text(encoding='utf8'))
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,x):p.write_text(json.dumps(x,indent=2,ensure_ascii=False),encoding='utf8')
for pat in ['wired-*.json','live-*.json','port*.json','aba*.json','rx-log*.json','live209.py','pipeline.py','check_aba.py','readrx209.py']:
 for f in Path('.').glob(pat):shutil.copy2(f,dest/f.name)
w=read(next(dest.glob('live-wired-*.json')))
r=read(next(dest.glob('live-radio-*.json')))
n=read(next(dest.glob('port2-*.json')))['window']
aba=read(next(dest.glob('aba-*.json')))
assert [a['ref_delta']!=0 for a in aba]==[True,False,True]
assert all(x['mode']==3 and not any(x[k] for k in ('short','long','errors','recoveries')) for x in w['samples']+r['samples']+n['samples'])
assert all(not x['end'] and not x['pairs'] for x in w['samples']+r['samples'])
assert all(not x['capture'] and not x['paired'] for x in n['samples'])
out=dict(mouse='W209 schema 0209, PID 0042, mode 3 after manual reconnect',receiver='R41 PID 0036, 4152 read confirmed',updater='Mouse showed FAIL at 99%, initially 0043. Manual replug restored normal enumeration. No rollback or reflash.',wired=w['summary'],wireless_first=r['summary'],wireless_second={k:v for k,v in n.items() if k!='samples'},feedback_restored=True,control_corrections_observed=False,exposure_verified=False,root_cause=None)
save(dst/'Evidence/hardware.json',out)
report="""# W209 / R41 实机复测 · 2026-12-29

鼠标升级器在 99% 显示 FAIL，当时停留在 0043。用户拔插一次后，正常枚举为 0042，读取到 W209 专用 0209 响应，模式 3。未重新刷写或回退。接收器 R41 保持反馈开启。

| 条件 | 估算内部帧率 | 有效 END 读数 | 周期校正增量 |
|---|---:|---:|---:|
| 有线，25.17 秒 | 7986.4 | 0 / 120 | 0 |
| 无线，原控制器 USB(9)，18.16 秒 | 6424.7 | 0 / 78 | 0 |
| 无线，另一控制器 USB(1)，17.59 秒 | 6420.2 | 0 / 77 | 0 |

有线另测 6.016 秒，帧、解码、回调计数分别增加 48049，未见新增错误。另一次并发读取时单次超时，改为串行读取后 32 次读取均成功。帧率来自设备计数与主机时间，不是 USB 报告率或端到端延迟。

原口开、关、再开反馈各约 3 秒。鼠标参考时间增量为 3065244、0、3055898 µs，校正参考时间增量为 3076804、0、3055831 µs。内部帧率分别为 6528.1、6582.9、6433.5。停止反馈时鼠标仍继续采样。反馈恢复后确认 R41 处于允许状态。无线 phase 1 至 3 的跨周期计数均已到 255，无法由饱和值推算具体漏帧数。

新口先用原读取器出现超时。随后按本轮发出的只读请求 nonce 配对，78 次请求匹配 77 个响应，全部落后一次请求，未采信首条旧响应。按对应请求时刻算帧率。77 个鼠标参考时间与 77 个已通过参考筛选的时间均有变化。原口逐次读接收器再中继读鼠标，新口在窗口前后读接收器，窗口内只读中继。移动轨迹、控制器和读法有差异，不能据此断定接口质量。

三段测试的有效捕获字段、配对计数低八位及校正计数均为零。已证实反馈到达，未证实定时校正或光学曝光锁定。END 字段只记录通过筛选的值，无法从零区分没有捕获、捕获超出 32 至 255 或服务间隔超出 96 个计数。下一步需记录原始 CC5、服务时刻计数和各拒绝原因。无独立曝光仪器。

原始样本与测试脚本在本目录。check_aba.py 会暂时关闭再恢复反馈，其他采集脚本只读。脚本依赖同版本 Tools 下的模块。
"""
(dest/'README.md').write_text(report,encoding='utf8')
p=dst/'README.md';s=p.read_text(encoding='utf8');s=s[s.index('# W209 / R41'):]
p.write_text('> **实测更新**  手动拔插后 W209 已正常启动。无线反馈到达鼠标，但两种连接下均未观察到有效 END 捕获或周期校正。详见 [实机记录](Evidence/Live/README.md)。\n\n'+s,encoding='utf8')
p=dst/'manifest.json';x=read(p)
for k in ('release_blocked','mouse_flash_pass'):x.pop(k,None)
x.update(mouse_updater_status='FAIL at 99%',mouse_boot_verified_after_replug=True,feedback_delivery_verified=True,period_correction_observed=False,rollback_performed=False)
for k,v in x['sha256'].items():
 if k.endswith('.exe') or k.endswith('.hex'):assert sha(dst/k)==v
x['sha256']={f.relative_to(dst).as_posix():sha(f) for f in dst.rglob('*') if f.is_file() and f not in (p,dst/'SHA256SUMS.txt')}
save(p,x)
sums=dst/'SHA256SUMS.txt'
sums.write_text(''.join(sha(f)+'  '+f.relative_to(dst).as_posix()+'\n' for f in sorted(dst.rglob('*')) if f.is_file() and f!=sums),encoding='utf8')
assert all(sha(dst/l[66:])==l[:64] for l in sums.read_text(encoding='utf8').splitlines())
print('verified',len(x['sha256']),dest.resolve())
