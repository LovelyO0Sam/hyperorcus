"""1.10 OEM launcher and offline W219/R42 verifier. No HID command or HEX import."""
import hashlib, os, subprocess, sys
from pathlib import Path
import tkinter as tk
from tkinter import ttk, messagebox
import w167_diag

ROOT=Path(sys.executable if getattr(sys,'frozen',False) else __file__).resolve().parent
OEM={
 'mouse':('鼠标 ORCUS H20 · 37B0:0042','LAMZU ORCUS H20 8K Mouse 00.00.01.10 Fac 37B0 0042 37B0 0043 1 20261207_14_16_16.exe','a0a1d69f7ed81afe9b389ae91c44cdfa1cc9dc9d8e65c81fcecd75ce8e31818f'),
 'receiver':('接收器 Crystal 8K · 37B0:0036','LAMZU Crystal 8K Receiver 00.00.01.10 Fac 37B0 0036 37B0 0037 2 20261207_14_17_42.exe','5d4f40cf70d5bce7d9b16dcfc8b3dd87eeea207fe75429e8b606b29047a5df1f')}
IMAGES={
 'Mouse/W219-CPURAD.hex':'a6f59975f0f82b227a80ab04b91296909eec1b234e43da03fc44b1f1a249b616',
 'Receiver/R42-CPURAD.hex':'214218a288a8c68f2b58df67d8dffc175557140a703d19ccf92b52520b7da0f0',
 'Receiver/CPUAPP-1.10.hex':'d4745dbdb5012d638a963428730ee2d0ebb26ad59096d44a9236c1c89eb63cf1'}
def checked(rel,digest):
    p=ROOT/rel
    if p.resolve()!=p or not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=digest:
        raise ValueError('文件缺失或 SHA-256 不符，已停止。请保留完整目录。\n'+str(rel))
    return p
def original(role):
    _,name,digest=OEM[role]
    return checked(Path('Recovery/OEM-1.10')/name,digest)
def verify():
    for role in OEM:original(role)
    for path,digest in IMAGES.items():checked(path,digest)
def ready(role):
    p=original(role)
    n=len(w167_diag.find_mouse(role=='receiver'))
    if n!=1:raise ValueError(f'需直连唯一的{OEM[role][0]}，当前匹配 {n} 个。')
    return p
def launch(role,confirm):
    path=ready(role)
    if not confirm(OEM[role][0]):return False
    if ready(role)!=path:raise RuntimeError('目标发生变化，已停止。')
    subprocess.Popen([str(path)],cwd=path.parent,shell=False)
    return True
def main():
    root=tk.Tk();root.title('ORCUS  ·  原厂更新与候选校验')
    root.resizable(False,False)
    box=ttk.Frame(root,padding=24);box.pack()
    def label(text,size=11):
        ttk.Label(box,text=text,wraplength=590,font=('Microsoft YaHei UI',size)).pack(anchor='w',pady=5)
    label('原厂固件 1.10',18)
    label('下面的按钮只启动随附的原厂升级器。已经是 1.10 时无需重刷。原厂工具可能在启动后立即写入设备。')
    status=tk.StringVar(value='尚未校验。启动本程序不会写入设备。')
    def confirm(name):
        return messagebox.askyesno('确认原厂升级',name+'\n将启动原厂 1.10 升级器，可能立即覆盖现有固件。请关闭其他配置工具，保持供电并备好备用输入设备。\n\n不会安装 W219 或 R42。继续吗？',default='no',parent=root)
    def act(role=None):
        try:
            if role:
                if launch(role,confirm):
                    for button in controls:button.state(['disabled'])
                    status.set('已启动原厂工具。请在该工具中确认结果，切勿重复启动。')
                else:status.set('已取消。')
            else:
                verify()
                status.set('两份原厂程序和三份 HEX 的 SHA-256 均符合本次构建记录。此校验不代表厂商授权。')
        except (OSError,ValueError,RuntimeError) as ex:status.set(str(ex))
    controls=[]
    for role,(name,_,_) in OEM.items():
        btn=ttk.Button(box,text='启动原厂升级器   '+name,command=lambda r=role:act(r),padding=10)
        btn.pack(fill='x',pady=4);controls.append(btn)
    ttk.Separator(box).pack(fill='x',pady=14)
    label('W219 / R42  ·  仅离线校验',14)
    label('当前没有获支持的自定义升级入口。候选 HEX 不会交给原厂程序。')
    ttk.Button(box,text='校验交付文件',command=act,padding=10).pack(fill='x',pady=5)
    ttk.Label(box,textvariable=status,wraplength=590,foreground='#155773',font=('Microsoft YaHei UI',10)).pack(anchor='w',pady=10)
    root.mainloop()
if __name__=='__main__':
    if sys.argv[1:]==['--verify']:verify()
    elif len(sys.argv)==1:main()
    else:raise SystemExit(2)



