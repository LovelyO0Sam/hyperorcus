"""ORCUS W219/R42 single-file manual diagnostics. No automatic flashing or polling.

Fixes over panel210.py:
- Relay query distinguishes a wired/absent wireless link from a protocol mismatch.
- Takeover/stop no longer fail solely because the second (timing) snapshot raced
  a mode change; the mode result is preserved and reported coherently.
- Control buttons lock after an uncertain control result until a clean read-only
  refresh succeeds, preventing accidental double-arm or double-stop.
- Feedback reference age and stage-crossing counters are labelled truthfully;
  they are software/hardware-timer evidence, not optical exposure or USB bus proof.
- Adds a bounded wired frame-count self-check using the wrap-safe interval/monitor
  helpers, reporting host-time bounds and explicit unverified flags.
"""
import subprocess
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
import secrets, struct, time, ctypes, sys
from concurrent.futures import ThreadPoolExecutor
import w167_diag as hid

CONTROL=('feed','stop','resume','halt')
READ=('wired','read','relay','rate','rf_rate')

def packet(action,nonce):
    if not 0<nonce<=0xffffffff or action not in (0,1,2):raise ValueError()
    q=bytearray(65);q[4]=7
    q[6:14]=struct.pack('<BHBI',0xf7,0x4152,action,nonce)
    return bytes(q)

def decode(a,q):
    if len(a)!=65 or a[0] or a[1] not in (2,161) or a[2:6]!=bytes([0,0,9,0]) or a[6:14]!=q[6:14]:return
    if len(q)!=65 or q[9] not in (0,1,2):return
    value,n=a[14:16]
    if value not in (0,126,255) and not 128<=value<=252:return
    if q[9]==1 and (value!=255 or n) or q[9]==2 and (value!=126 or n):return
    return value!=126,(value&127 if 128<=value<=252 else None),n

def radio(h,action=None,page=7):
    nonce=secrets.randbelow(0xffffffff)+1
    if action is None:
        q=bytearray(hid.request(nonce,False,page));q[3]=2;q=bytes(q)
    else:q=packet(action,nonce)
    if not hid.hid.HidD_SetFeature(h,q,65):raise IOError('发送失败')
    for i in range(24):
        if action is None and i==5 and not hid.hid.HidD_SetFeature(h,q,65):raise IOError('中继查询失败')
        time.sleep(.02)
        a=ctypes.create_string_buffer(65)
        if not hid.hid.HidD_GetFeature(h,a,65):raise IOError('读取失败')
        a=a.raw
        if action is None:
            if a[0] or a[3]!=2:continue
            if a[1]==0xa3 and a[5:15]==q[5:15]:
                raise hid.Rejected(f'无线诊断页 {page} 被拒绝（A3）。请用有线读取确认接管模式和固件版本。')
            if a[1] not in (2,161):continue
            x=hid.decode(a[:1]+b'\xa1'+a[2:],nonce,False,page)
            if x and x[0]==161:return x[1]
        else:
            x=decode(a,q)
            if x:return x
    if action is None:
        raise IOError('未收到匹配的无线响应。请检查鼠标连接和固件版本。')
    raise IOError('接收器控制无响应，操作结果未知，请重新读取状态。')

def reference(w):
    meta=w[5]
    src=(meta>>8)&255
    valid=(meta>>16)&255
    link={1:'USB',2:'RF'}.get(src,'未建立')
    status='待消费' if valid==src and src in (1,2) else '无待消费参考'
    age=str(meta>>24)+' µs' if src in (1,2) and w[4] else '—'
    return f'{link}  序号 {meta&255}  {status}  上次相位 {age}'

def describe(w):
    return (f'W219    模式 {w[0]&255}    帧 {w[1]}    错误 {w[2]}\n'
            f'缩短 {w[6]&65535}    延长 {w[6]>>16}    {reference(w)}\n'
            f'END 捕获低位 {w[10]>>16&255}    配对样本（低 8 位） {w[10]>>24}\n'
            f'恢复请求 {w[11]}    样本冲突 {w[10]>>8&255}    抬起暂停 {bool(w[9]>>16&255)}')

def display(w,read_timing):
    s=describe(w)
    if w[0]&255!=3:return s+'\n未接管（模式 0 原厂或模式 2 故障停止）。'
    try:t=hid.timing(read_timing())
    except (OSError,RuntimeError,ValueError) as exc:
        return s+f'\n接管已生效，但时序快照未同步读取：{exc}。请点「读取鼠标」或「中继读鼠标」复查。'
    labels='抬起 零 未更新 过早 过晚 服务超限 缺参考 时钟 链路 过期'.split()
    items=[f'{k} {v}' for k,v in zip(labels,t['rejected'].values())]
    return (s+f"\nCC5 {t['raw']}    服务 {t['service']}    差值 {t['delay']} ticks    "
            f"阶段跨周期累计 {t['wrap_total']}"+'\n'+'   '.join(items[:5])+'\n'+'   '.join(items[5:]))

def wireless_check(read,clock=time.perf_counter,sleep=time.sleep):
    def sample():
        a=clock()
        w=read(7)
        b=clock()
        if w[0]&255!=3:raise RuntimeError('鼠标未接管，无法估计帧率')
        return a,b,w
    a,b,x=sample()
    sleep(3)
    c,d,y=sample()
    if c<=b or any(y[j]<x[j] for j in (1,2,11)):raise RuntimeError('计数器复位或回绕，结果无效')
    frames=y[1]-x[1]
    if not frames:raise RuntimeError('未观察到帧计数增长')
    updated=y[4]!=x[4] and all((w[5]>>8)&255==2 for w in (x,y))
    lo,hi=frames/(d-a),frames/(c-b)
    verdict='上界低于 8 kHz' if hi<8000 else '下界高于 8 kHz' if lo>8000 else '区间包含 8 kHz，尚不能确认稳定达标'
    if y[2]!=x[2] or y[11]!=x[11]:verdict='窗口内出现错误或恢复，请复测'
    return (f'无线逻辑帧率估计 {2*frames/(c+d-a-b):.1f} Hz    主机时间界限 {frames/(d-a):.1f}–{frames/(c-b):.1f} Hz\n'
            f'帧增量 {frames}    错误增量 {y[2]-x[2]}    恢复增量 {y[11]-x[11]}\n'
            +('观察到 RF 参考时间戳更新' if updated else '未确认两个端点均为 RF 且参考已更新')
            +f'。{verdict}。仅统计固件逻辑帧。')

def perform(op):
    if op in ('wired','feed','stop','rate'):
        m=hid.Mouse()
        try:
            w=hid.read(m,7)
            if op=='feed':
                if w[0]&255==2:raise RuntimeError('故障停止，请先读取状态并停止接管')
                if w[0]&255==0:hid.read(m,10,True)
            if op=='stop':hid.read(m,9,True)
            if op=='rate':
                iv=hid.monitor(m,3)['interval']
                return (f'有线 3 s 自检（只读）\n帧计数增量 {iv["frames"]}    '
                        f'估计帧率 {iv["estimated_frame_hz"]} Hz\n'
                        f'主机时间上下界 {iv["frame_hz_bounds"][0]:.1f}–{iv["frame_hz_bounds"][1]:.1f} Hz\n'
                        '注意：帧计数非 USB 总线速率；counter_epoch_verified=false，'
                        'usb_rate_verified=false，exposure_lock_verified=false。')
            return display(w if op=='wired' else hid.read(m,7),lambda:hid.read(m,4))
        finally:m.close()
    paths=hid.find_mouse(True)
    if len(paths)!=1:raise IOError('需要唯一的 Crystal 8K 配置接口')
    h=hid.k32.CreateFileW(paths[0],0,3,None,3,0,None)
    if h==hid.INVALID:raise IOError('无法打开接收器')
    try:
        if op=='rf_rate':return wireless_check(lambda page:radio(h,page=page))
        if op=='relay':
            return display(radio(h),lambda:radio(h,page=4))
        active,p,n=radio(h,0)
        if op=='resume':active,p,n=radio(h,1)
        if op=='halt':active,p,n=radio(h,2)
        return (f'接收器    {"允许反馈" if active else "已停用"}    '
                f'最近 SOF 序号（低 8 位） {n}\n最近记录 '
                +('暂无' if p is None else f'{p} µs（历史值，非实时曝光相位）'))
    finally:hid.k32.CloseHandle(h)

def host_tool():
    return Path(__file__).resolve().with_name('HostTiming.exe')

def main(smoke=False):
    if smoke:subprocess.run([str(host_tool()),'--test'],check=True,timeout=10)
    root=tk.Tk();root.title('ORCUS W219 / R42');root.minsize(810,645);root.resizable(True,True)
    root.configure(bg='#101c29')
    font='Microsoft YaHei UI'
    def label(s,size,color):
        tk.Label(root,text=s,bg='#101c29',fg=color,font=(font,size),anchor='w').pack(fill='x',padx=28,pady=4)
    label('ORCUS    /    8K     •     W219   +   R42',17,'#7de6ce')
    label('硬件 SensorLock：TIMER131 / DPPIC133 / SPIM130 五相硬件触发读；CC5 与参考龄未证明光学曝光锁相',
          10,'#f3ca86')
    pool=ThreadPoolExecutor(1);buttons={}
    out=tk.StringVar(value='选择设备读取状态。启动面板不会访问设备。')
    state={'uncertain':None}
    def refresh_buttons():
        for k,b in buttons.items():
            if state['uncertain'] and k in CONTROL:b.state(['disabled'])
            else:b.state(['!disabled'])
    def run(op):
        if op in ('feed','resume') and not messagebox.askokcancel(
                '实验操作','可能丢失运动或无线连接。已备好回退包并确认继续？'):return
        for b in buttons.values():b.state(['disabled'])
        out.set('正在读取…')
        f=pool.submit(perform,op)
        def done():
            if not f.done():root.after(40,done);return
            try:
                text=f.result();out.set(text)
                if op==state['uncertain']:state['uncertain']=None
            except Exception as ex:
                out.set(str(ex)+(('  控制结果未知：请先直接读取对应设备再操作。' if op in CONTROL else '')))
                if op in CONTROL:state['uncertain']='read' if op in ('resume','halt') else 'wired'
            refresh_buttons()
        done()
    groups=[('有线鼠标    37B0 · 0042',[('读取鼠标','wired'),('有线 3s 自检','rate'),('接管 SPI','feed'),('停止接管','stop')]),
            ('无线接收器    37B0 · 0036',[('读取接收器','read'),('中继读鼠标','relay'),('无线 3s 自检','rf_rate'),('恢复反馈','resume'),('停止反馈','halt')])]
    for title,items in groups:
        label(title,11,'#c5d7e8')
        row=tk.Frame(root,bg='#101c29');row.pack(fill='x',padx=28,pady=7)
        for text,op in items:
            b=ttk.Button(row,text=text,command=lambda k=op:run(k),padding=9)
            b.pack(side='left',expand=True,fill='x',padx=3);buttons[op]=b
    tk.Label(root,textvariable=out,justify='left',wraplength=710,bg='#1e3246',fg='white',
             font=(font,11),height=11).pack(expand=True,fill='both',padx=28,pady=8)
    def host():
        try:
            dest=Path.home()/'OrcusMeasurements'
            dest.mkdir(exist_ok=True)
            subprocess.Popen([str(host_tool())],cwd=dest)
            out.set(f'持续移动 15 秒并保持测量窗口在前台。仅保存目标鼠标运动事件的到达时间。\n结果目录 {dest}\n主机事件间隔不能直接测量 USB 总线轮询率或曝光延迟。')
        except OSError as ex:out.set(str(ex))
    ttk.Button(root,text='主机到达间隔测试（兼容原厂固件）',command=host,padding=7).pack()
    label('私有诊断需 W219。接收器使用 R41 兼容协议。启动时不读取设备，不自动刷写。',10,'#94b4cb')
    if smoke:root.after(80,root.destroy)
    root.mainloop();pool.shutdown()
if __name__=='__main__':main('--smoke' in sys.argv)
