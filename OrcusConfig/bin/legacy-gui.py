"""Wired ORCUS configuration. No firmware flashing or automatic writes."""
import queue
import threading
import time
import tkinter as tk
from tkinter import messagebox
from superlamzu import cfg

OP = 48
MODES = ((0, 6, 2), (3, 4, 5))
DEAD = ('原厂  ·  20', '零死区  ·  00')
SMOOTH = ('跟随原厂', '微平滑  ·  02 / 02', '零平滑  ·  00 / 00')
NAMES = {v: f'{DEAD[i]}    /    {SMOOTH[j]}' for i,row in enumerate(MODES) for j,v in enumerate(row)}
NAMES[1] = 'RC1 兼容档  ·  reduced'


def exchange(mouse, op, value=None):
    data = mouse._extension(0, op, () if value is None else (value,),
                            write=value is not None, reply_length=3 if op == OP else 19)
    if data[:2] != bytes((0, op)):
        raise ValueError('设备回复与请求不符，请关闭其他驱动后重试。')
    return data[2:]


def status(mouse, value=None):
    raw = exchange(mouse, OP, value)[0]
    mode, state = raw & 7, raw & ~7
    if mode not in NAMES or state not in (0,8,16,64) or (value is not None and mode != value):
        raise ValueError('预设回读不匹配，请重新读取。')
    return mode, state


def saved(mouse, save=False):
    valid, *record = exchange(mouse, 8, 1 if save else None)
    if not valid and not save:
        return '尚未保存'
    if (valid != 1 or bytes(record[:4]) != b'SLZ2' or record[5] not in NAMES
            or sum(record[:14])+0x5a5a != int.from_bytes(bytes(record[14:]),'little')):
        raise ValueError('板载记录校验失败。')
    return record[5]


def configure(mouse, mode=None, persist=False):
    caps = mouse.capabilities()
    if caps['flags'] & cfg.abi.F_SMOOTHING:
        if mode is not None:
            raise ValueError('请先安装 ZERO 鼠标固件。')
        current = mouse.smoothing_status()
        return False, '已连接   /   SUPER', '当前平滑  ·  ' + current['requested'], '现有固件仅支持旧档。安装 ZERO 鼠标固件后再读取。'
    active, state = status(mouse)
    if mode is not None:
        active, state = status(mouse, mode)
        deadline = time.monotonic()+3
        while state == 8 and time.monotonic() < deadline:
            time.sleep(.06)
            active, state = status(mouse)
        if active != mode:
            raise ValueError('当前档位已改变，未保存。')
    verified = state == 16
    stored = saved(mouse, persist and verified)
    if persist and verified and (stored != mode or saved(mouse) != mode):
        raise ValueError('板载预设与所选档位不符。')
    note = {0:'尚未应用',8:'等待传感器切换，请稍后读取',16:'三处寄存器已校验',64:'校验失败，已请求恢复原厂配方'}[state]
    if persist and verified:
        note += '，已保存'
    return True, '已连接   /   ZERO', NAMES[active]+'   ·   '+note, '板载    '+NAMES.get(stored,stored)


def device_action(mode=None, persist=False):
    nodes = [n for n in cfg.hid.find_nodes(0x37B0,0x0042)
             if (n.iface,n.usage_page,n.usage) == ('2',0xffff,0)]
    if len(nodes) != 1:
        raise ValueError('请用 USB 数据线连接一只 ORCUS H20 8K，再点击读取。')
    dev = cfg.hid.open_node(nodes[0])
    try:
        return configure(cfg.Mouse(cfg.Link(dev,.02,False),0),mode,persist)
    finally:
        dev.close()


BG, PANEL, FG, DIM, MINT = '#10151d','#1c2531','#f0f4fc','#a5b6cc','#60ead0'


class Window:
    def __init__(self, root):
        self.root = root
        root.title('ORCUS   /   OpenConfig ZERO   ·   β1')
        root.configure(bg=BG,padx=28,pady=24)
        root.resizable(False,False)
        self.inbox = queue.Queue()
        self.options = []
        self.choice = [1,2]
        self.ready = False
        self.busy = False

        def bar():
            row = tk.Frame(root,bg=BG)
            row.pack(fill='x',pady=5)
            return row

        def label(parent,text,size=10,fg=DIM,bold=False):
            return tk.Label(parent,text=text,bg=BG,fg=fg,anchor='w',
                            font=('Microsoft YaHei UI',size,'bold' if bold else 'normal'))

        def button(parent,text,command,width):
            b = tk.Button(parent,text=text,command=command,width=width,font=('Microsoft YaHei UI',10,'bold'),
                          relief='flat',bd=0,pady=10,bg=PANEL,fg=FG,activebackground=MINT,
                          activeforeground=BG,disabledforeground='#8194ab',cursor='hand2')
            b.pack(side='left',expand=True,fill='x',padx=3)
            return b

        top = bar()
        label(top,'ORCUS',23,FG,True).pack(side='left')
        label(top,'   H20  8K    /    ZERO',11,MINT,True).pack(side='left')
        self.connection = label(top,'USB',10,MINT)
        self.connection.pack(side='right')
        self.current = label(bar(),'正在读取…',11,FG,True)
        self.current.pack(fill='x')
        self.detail = label(bar(),'',10)
        self.detail.configure(wraplength=560,justify='left')
        self.detail.pack(fill='x')
        for i,(title,options) in enumerate((('01    静止死区',DEAD),('02    落地平滑',SMOOTH))):
            label(bar(),title,10,DIM,True).pack(side='left',pady=(10,0))
            row = bar()
            self.options.append([button(row,name,lambda a=i,b=j:self.select(a,b),17)
                                 for j,name in enumerate(options)])
        label(bar(),'寄存器值为十六进制。仅应用到本次会话，或保存全部高级设置。',9).pack(pady=8)
        row = bar()
        self.refresh = button(row,'重新读取',self.run,13)
        self.apply = button(row,'应用到本次会话',lambda:self.write(False),18)
        self.save = button(row,'应用并保存',lambda:self.write(True),18)
        self.select(0,1)
        self.run()

    def select(self,i,j):
        self.choice[i] = j
        for a,row in enumerate(self.options):
            for b,item in enumerate(row):
                selected = self.choice[a] == b
                item.configure(bg=MINT if selected else PANEL,fg=BG if selected else FG)

    def write(self,persist):
        mode = MODES[self.choice[0]][self.choice[1]]
        if persist and not messagebox.askokcancel('保存到鼠标',NAMES[mode]+'\n将同时保存当前 FPS、LOCK、运动路径等高级设置。'):
            return
        self.run(mode,persist)

    def run(self,mode=None,persist=False):
        if self.busy:
            return
        self.busy = True
        for b in [self.refresh,self.apply,self.save,*sum(self.options,[])]:
            b.configure(state='disabled')
        self.current.configure(text='正在读取…' if mode is None else '正在应用并校验…')
        self.detail.configure(text='')

        def worker():
            try:
                self.inbox.put(device_action(mode,persist))
            except Exception as exc:
                self.inbox.put((False,'USB   /   未就绪','无法确认设备状态',str(exc)))

        threading.Thread(target=worker,daemon=True).start()
        self.root.after(50,self.poll)

    def poll(self):
        try:
            self.ready,connection,current,detail = self.inbox.get_nowait()
        except queue.Empty:
            self.root.after(50,self.poll)
            return
        self.busy = False
        self.connection.configure(text=connection)
        self.current.configure(text=current)
        self.detail.configure(text=detail)
        for b in [self.refresh,*sum(self.options,[])]:
            b.configure(state='normal')
        for b in (self.apply,self.save):
            b.configure(state='normal' if self.ready else 'disabled')


if __name__ == '__main__':
    root = tk.Tk()
    Window(root)
    root.mainloop()
