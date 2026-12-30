"""Manual diagnostics. No updater invocation, polling timer or automatic re-arm."""
import tkinter as tk
from tkinter import ttk,messagebox
import secrets, struct, time, ctypes, sys
from concurrent.futures import ThreadPoolExecutor
import w167_diag as hid

def packet(action,nonce):
    if not nonce or action not in (0,1,2):raise ValueError()
    q=bytearray(65)
    q[4]=7
    q[6:14]=struct.pack('<BHBI',0xf7,0x4152,action,nonce)
    return bytes(q)

def decode(a,q):
    if len(a)!=65 or a[0] or a[1] not in (2,161) or a[2:6]!=bytes([0,0,9,0]) or a[6:14]!=q[6:14]:return
    value,n=a[14:16]
    if value not in (0,126,255) and not 128<=value<=252:return
    if q[9]==1 and (value!=255 or n) or q[9]==2 and (value!=126 or n):return
    return value!=126,(value&127 if 128<=value<=252 else None),n

def radio(h,action=None):
    nonce=secrets.randbelow(0xffffffff)+1
    if action is None:
        q=bytearray(hid.request(nonce,False,7));q[3]=2;q=bytes(q)
    else:q=packet(action,nonce)
    if not hid.hid.HidD_SetFeature(h,q,65):raise IOError('发送失败')
    for _ in range(24):
        time.sleep(.02)
        a=ctypes.create_string_buffer(65)
        if not hid.hid.HidD_GetFeature(h,a,65):raise IOError('读取失败')
        a=a.raw
        if action is None:
            if a[0] or a[1] not in (2,161) or a[3]!=2:continue
            x=hid.decode(a[:1]+b'\xa1'+a[2:],nonce,False,7)
            if x:return x[1]
        else:
            x=decode(a,q)
            if x:return x
    raise IOError('版本或响应不匹配，未重复命令。请核对设备和连接。')

def describe(w):
    return (f'W209    模式 {w[0]&255}    帧 {w[1]}    错误 {w[2]}\n'
            f'缩短 {w[6]&65535}    延长 {w[6]>>16}    最近相位字段 {w[5]>>24} µs\n'
            f'END 计数 {w[10]>>16&255}    配对样本（低 8 位） {w[10]>>24}\n'
            f'恢复请求 {w[11]}    样本冲突 {w[10]>>8&255}    抬起暂停 {bool(w[9]>>16&255)}')

def perform(op):
    if op in ('wired','feed','stop'):
        m=hid.Mouse()
        try:
            w=hid.read(m,7)
            if op=='feed' and w[0]&255==0:hid.read(m,10,True)
            if op=='stop':hid.read(m,9,True)
            return describe(w if op=='wired' else hid.read(m,7))
        finally:m.close()
    paths=hid.find_mouse(True)
    if len(paths)!=1:raise IOError('需要唯一的 Crystal 8K 配置接口')
    h=hid.k32.CreateFileW(paths[0],0,3,None,3,0,None)
    if h==hid.INVALID:raise IOError('无法打开接收器')
    try:
        if op=='relay':return describe(radio(h))
        active,p,n=radio(h,0)
        if op=='resume':active,p,n=radio(h,1)
        if op=='halt':active,p,n=radio(h,2)
        return f'R41    {"允许反馈" if active else "已停用"}    最近 SOF 序号（低 8 位） {n}\n最近记录 '+('暂无' if p is None else f'{p} µs（历史值）')
    finally:hid.k32.CloseHandle(h)

def main(smoke=False):
    root=tk.Tk();root.title('ORCUS   /   W209 + R41');root.geometry('690x490');root.resizable(False,False)
    root.configure(bg='#101c29')
    font='Microsoft YaHei UI'
    def label(s,size,color):
        tk.Label(root,text=s,bg='#101c29',fg=color,font=(font,size),anchor='w').pack(fill='x',padx=28,pady=4)
    label('ORCUS    /    8K     •     W209   +   R41',17,'#7de6ce')
    label('时序实验台     硬件未验证 · 相位字段不代表曝光锁定',11,'#f3ca86')
    pool=ThreadPoolExecutor(1);buttons=[]
    out=tk.StringVar(value='选择设备读取状态。启动面板不会访问设备。')
    def run(op):
        if op in ('feed','resume') and not messagebox.askokcancel('实验操作','可能丢失运动或无线连接。已备好回退包并确认继续？'):return
        for b in buttons:b.state(['disabled'])
        out.set('正在读取…')
        f=pool.submit(perform,op)
        def done():
            if not f.done():root.after(40,done);return
            try:out.set(f.result())
            except Exception as ex:out.set(str(ex)+('  试验状态未知，请停止反馈并复查。' if op=='resume' else ''))
            for b in buttons:b.state(['!disabled'])
        done()
    for title,items in [('有线鼠标    37B0 · 0042',[('读取鼠标','wired'),('接管 SPI','feed'),('停止接管','stop')]),
                        ('无线接收器    37B0 · 0036',[('读取接收器','read'),('中继读鼠标','relay'),('恢复反馈','resume'),('停止反馈','halt')])]:
        label(title,11,'#c5d7e8')
        row=tk.Frame(root,bg='#101c29');row.pack(fill='x',padx=28,pady=7)
        for text,op in items:
            b=ttk.Button(row,text=text,command=lambda k=op:run(k),padding=9)
            b.pack(side='left',expand=True,fill='x',padx=3);buttons.append(b)
    tk.Label(root,textvariable=out,justify='left',wraplength=580,bg='#1e3246',fg='white',font=(font,11),height=6).pack(fill='x',padx=28,pady=8)
    label('接收器默认允许反馈。请对比两次读数，历史值不代表当前锁相。',10,'#94b4cb')
    if smoke:root.after(80,root.destroy)
    root.mainloop();pool.shutdown()
if __name__=='__main__':main('--smoke' in sys.argv)
