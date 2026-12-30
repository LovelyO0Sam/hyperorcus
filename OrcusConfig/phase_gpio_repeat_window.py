"""Visible, nonmodal ORCUS GPIO experiment stage supervisor.

Explicit invocation with a unique ASCII run ID opens a small countdown window.
Six twenty-second pre-registered trials, eight-second preparation before each, no hidden I/O
during the countdown. No clicks needed between trials. Cancel closes/terminates
the current read worker; never retries a failed transfer. Does not modify HID
configuration. The worker's command allowlist and report validation live in
phase_gpio_live.py; this UI does not synthesize or send HID reports.
"""
from pathlib import Path
import json
import math
import re
import subprocess
import sys
import time

ROOT=Path(__file__).resolve().parent
WORKER=ROOT/'phase_gpio_live.py'
WORKER_PY=Path(r'D:\SuperLamzu\.venv\Scripts\python.exe')
PLAN=('idle','moving','lifted','idle','moving','lifted')
PREP_SECONDS=8
TRIAL_SECONDS=20
WORKER_LIMIT=24
SERIES_LIMIT=195
READY_LIMIT=600

def sound(alias='SystemAsterisk'):
    try:
        import winsound
        # Existing configured Windows event sound; not synthesized. Respect
        # system mute/default devices/volume. Missing alias is nonfatal.
        winsound.PlaySound(alias,winsound.SND_ALIAS|winsound.SND_ASYNC|winsound.SND_NODEFAULT)
    except (ImportError,RuntimeError,OSError):
        pass

def label(condition):
    if condition=='idle':return '鼠标放在垫上，完全静止；不要按键'
    if condition=='moving':return '鼠标贴垫，均匀来回移动；不要按键'
    return '轻抬鼠标约 5–10 毫米，确认光标不再移动，再同样轻缓来回移动；不要按键。手累或不舒服立即取消'

def worker_command(run,index):
    condition=PLAN[index]
    return [str(WORKER_PY),'-B',str(WORKER),'_worker','repeat',
            f'{condition}-{run}-{index+1}']

class Series:
    def __init__(self,run):
        import tkinter as tk
        self.tk=tk
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,45}',run):raise ValueError('Invalid unique run ID')
        if not WORKER_PY.is_file() or not WORKER.is_file():raise FileNotFoundError('Diagnostic worker unavailable')
        self.run=run
        self.status=ROOT/'backups'/f'gpio-series-{run}.json'
        self.stop=ROOT/'backups'/f'gpio-series-{run}.stop'
        if self.status.exists() or self.stop.exists():raise FileExistsError('Run already exists')
        self.completed=[]
        self.child=None
        self.current=0
        self.mode='ready'
        self.opened=time.monotonic()
        self.started=self.opened
        self.deadline=self.opened+READY_LIMIT
        self.ended=False
        self.root=tk.Tk()
        self.root.title('ORCUS P0.08 独立复测 · 可取消')
        self.root.resizable(False,False)
        self.root.attributes('-topmost',True)
        width,height=500,222
        self.root.geometry(f'{width}x{height}+{max(0,self.root.winfo_screenwidth()-width-24)}+36')
        self.root.protocol('WM_DELETE_WINDOW',lambda:self.finish('cancelled','用户已关闭窗口'))
        self.root.bind('<Escape>',lambda evt:self.finish('cancelled','用户已取消'))
        self.msg=tk.Label(self.root,font=('Microsoft YaHei UI',13),padx=6,pady=6)
        self.msg.pack(fill='x')
        self.hint=tk.Label(self.root,font=('Microsoft YaHei UI',10),wraplength=475)
        self.hint.pack(fill='x')
        panel=tk.Frame(self.root)
        panel.pack(pady=7)
        self.begin_btn=tk.Button(panel,text='开始诊断',width=12,bg='#16783d',fg='white',
                                 command=self.begin)
        self.begin_btn.pack(side='left',padx=8)
        self.btn=tk.Button(panel,text='取消 (Esc)',width=12,command=lambda:self.finish('cancelled','用户已取消'))
        self.btn.pack(side='left',padx=8)
        self.msg.config(text='准备就绪 · 等待你点击开始',fg='#087d39')
        self.hint.config(text='6 轮约 2 分 50 秒，只读；每轮有系统提示音和 8 秒准备期。无需拆机。')
        self.root.update_idletasks()
        self.write_status('ready')
        self.root.after(150,sound)
        self.root.after(50,self.poll)

    def begin(self):
        if self.mode!='ready' or self.ended:return
        self.begin_btn.config(state='disabled')
        self.mode='prep'
        self.started=time.monotonic()
        self.deadline=self.started+PREP_SECONDS
        sound('SystemExclamation')
        self.write_status('preparing')

    def write_status(self,state,reason=''):
        # Only this new run's metadata/logs; no device paths or serial numbers.
        obj={'run_id':self.run,'state':state,'stage':self.current+1,
             'plan':list(PLAN),'completed':self.completed,'reason':reason,
             'elapsed_s':round(time.monotonic()-self.started,2)}
        tmp=self.status.with_suffix('.tmp')
        tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
        tmp.replace(self.status)

    def finish(self,state,reason=''):
        if self.ended:return
        self.ended=True
        if self.child is not None:
            if self.child.poll() is None:
                self.child.kill()
                try:self.child.wait(timeout=1)
                except subprocess.TimeoutExpired:pass
            self.child=None
        self.write_status(state,reason)
        self.begin_btn.config(state='disabled')
        sound('SystemAsterisk' if state=='completed' else 'SystemExclamation')
        # Leave a brief conclusion visible without stopping normal input.
        self.msg.config(text='诊断完成' if state=='completed' else '诊断已停止',
                        fg='#087d39' if state=='completed' else '#a32525')
        self.hint.config(text='已停止读取；结果保存在本地。' if state=='completed' else
                         '读取已停止，已完成的轮次保留。')
        self.btn.config(text='关闭',command=self.root.destroy)
        self.root.protocol('WM_DELETE_WINDOW',self.root.destroy)
        self.root.bind('<Escape>',lambda evt:self.root.destroy())
        self.root.after(2500,self.root.destroy)

    def launch_trial(self,now):
        # Exactly one worker process. No shell or nested supervisor.
        self.child=subprocess.Popen(worker_command(self.run,self.current),
            stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,
            text=True,encoding='utf-8',errors='replace',
            creationflags=subprocess.CREATE_NO_WINDOW,cwd=str(ROOT))
        self.mode='trial';self.trial_start=now;self.deadline=now+WORKER_LIMIT
        self.write_status('sampling')

    def next_trial(self,now):
        stdout,stderr=self.child.communicate()
        code=self.child.returncode
        self.child=None
        if code!=0:
            self.finish('failed','设备读取中止（没有重试）')
            return
        try:
            result=json.loads(stdout)
            expect=f'{PLAN[self.current]}-{self.run}-{self.current+1}'
            if result.get('trial')!=expect or not 0<result.get('rows',0)<=100:
                raise ValueError('Unexpected trial metadata')
            if result.get('device',{}).get('mode')!='wired USB':
                raise ValueError('Unexpected transport')
            self.completed.append(result)
        except Exception:
            self.finish('failed','采样结果无法验证')
            return
        self.current+=1
        if self.current==len(PLAN):
            self.current-=1
            self.finish('completed')
            return
        self.mode='prep';self.deadline=now+PREP_SECONDS
        sound('SystemExclamation')
        self.write_status('preparing')

    def poll(self):
        if self.ended:return
        now=time.monotonic()
        try:
            if self.stop.exists():
                self.finish('cancelled','远程安全停止')
                return
            if self.mode=='ready':
                if now>=self.deadline:
                    self.finish('cancelled','等待用户开始超时；未采样')
                    return
                self.root.after(100,self.poll)
                return
            if now-self.started>SERIES_LIMIT:
                self.finish('failed','总时限已到，读取停止')
                return
            stage=f'第 {self.current+1} / {len(PLAN)} 轮'
            if self.mode=='prep':
                remaining=max(0,math.ceil(self.deadline-now))
                self.msg.config(text=f'{stage} · {remaining} 秒后开始',fg='#555555')
                self.hint.config(text=f'下一轮：{label(PLAN[self.current])}。现在不采样。')
                if now>=self.deadline:
                    self.msg.config(text=f'{stage} · 开始，保持 {TRIAL_SECONDS} 秒',fg='#087d39')
                    self.hint.config(text=label(PLAN[self.current]))
                    self.root.update_idletasks()
                    sound('SystemAsterisk')
                    self.launch_trial(now)
            elif self.mode=='trial':
                if self.child.poll() is not None:
                    self.next_trial(now)
                elif now>=self.deadline:
                    self.finish('failed','单轮读取超时，已停止')
                    return
                else:
                    left=max(0,math.ceil(TRIAL_SECONDS-(now-self.trial_start)))
                    self.msg.config(text=f'{stage} · 采样 {left} 秒' if left else f'{stage} · 等待收尾',
                                    fg='#087d39')
                    self.hint.config(text=label(PLAN[self.current]))
        except Exception:
            self.finish('failed','诊断程序异常，读取停止')
            return
        if not self.ended:self.root.after(100,self.poll)

    def loop(self):
        self.root.mainloop()

def main():
    if sys.argv[1:]==['--self-test']:
        assert PLAN==('idle','moving','lifted','idle','moving','lifted')
        assert 6*(PREP_SECONDS+TRIAL_SECONDS)==168
        for i in range(6):
            q=worker_command('offline',i)
            assert q[-3:-1]==['_worker','repeat'] and q[-1].startswith(PLAN[i]+'-')
        assert WORKER_PY.is_file() and WORKER.is_file()
        print('6 stages; 168s nominal; no device access or GUI opened')
        return
    if len(sys.argv)!=2:raise SystemExit('Usage: phase_gpio_repeat_window.py UNIQUE_RUN_ID')
    Series(sys.argv[1]).loop()
if __name__=='__main__':main()
