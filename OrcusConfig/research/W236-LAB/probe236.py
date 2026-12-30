"""W236 有线实验工具。仅在 GET 8 确认 0231 后发送控制命令。"""
import argparse,json,struct,sys,time
from pathlib import Path
LAB=Path(__file__).resolve().parent
sys.path.insert(0,str(LAB.parent/'W234-FRAME-LAB'))
from probe234 import LabDevice

def exchange(d,page,payload=None):
    get=payload is None
    st,r=d.xfer(get,0x7f50+page,payload or b'')
    if st==0xa3:raise RuntimeError(f'页 {page} 被拒绝，检查模式和参数')
    if st not in (160,161) or len(r)<(64 if get else 16) or r[5]!=(150 if get else 22):
        raise RuntimeError('响应格式异常')
    schema=struct.unpack_from('<H',r,14)[0]
    if schema!=0x231:raise RuntimeError(f'需要 W236，当前协议 0x{schema:04X}')
    if get:return struct.unpack_from('<12I',r,16)

def snapshot(d):
    w=exchange(d,8)
    v=exchange(d,6)
    return dict(schema='0x0231',mode=w[1]&255,phase_us=w[0]>>8&255,base=w[0]>>16&255,
                gain=w[0]>>24&7,run_min=(w[0]>>24&248) or 40,reads=w[2],errors=w[3],busy=w[4],miss=w[5],hit=w[6],
                u=w[8]&255,strong_run=w[8]>>8&255,boost=w[8]>>16&255,gap=(w[8]>>24)%255,weak=w[8]>>24==255,
                nonzero=v[3],qualified=v[10],long_gaps=v[11],end_us=w[9]>>24,decoded=w[10],
                overrun=w[11]>>8&255,accepted=v[5],wraps=v[6],callbacks=v[8],
                watchdog=w[0]&255,page8=w,page6=v)

def configure(d,phase,base,gain,run_min=40):
    if not (0<=phase<=124 and 80<=base<=105 and 0<=gain<=4 and run_min in range(8,249,8)):raise ValueError('参数越界')
    gain |= run_min if run_min!=40 else 0
    exchange(d,9,b'')
    time.sleep(.25)
    exchange(d,8,bytes([phase,base,gain]))
    if exchange(d,8)[0]>>8 != phase+(base<<8)+(gain<<16):raise RuntimeError('SET 回读不符')
    for attempt in range(5):
        try:
            exchange(d,10,b'')
            break
        except RuntimeError:
            state=exchange(d,8)[1]
            if state&255 or state>>24 not in (0x13,0x17) or attempt==4:raise
            print('pre-write busy',hex(state),flush=True)
            time.sleep(.31+.017*attempt)
    time.sleep(.6)
    if exchange(d,8)[1]&255!=3:raise RuntimeError('接管失败')

def interval(a,z):
    diff={k:(z[k]-a[k])&0xffffffff for k in ('reads','hit','miss','accepted','busy','decoded','callbacks','nonzero','qualified','long_gaps')}
    n=diff['hit']+diff['miss']
    diff['active_hit_ratio']=diff['hit']/n if n else None
    diff['busy_ratio']=diff['busy']/diff['reads'] if diff['reads'] else None
    diff['last_phase_error_us']=(z['end_us']-z['phase_us']+62)%125-62
    diff['usable']=bool(diff['reads'] and diff['accepted']>=diff['reads']*.8
                        and abs(diff['last_phase_error_us'])<=4 and n>=diff['reads']*.8 and a['mode']==z['mode']==3
                        and not any(z[k] for k in ('errors','wraps','watchdog','overrun')))
    return diff

def wait_motion(d,seconds,log):
    before=snapshot(d)
    deadline=time.monotonic()+seconds
    streak=0
    while time.monotonic()<deadline:
        time.sleep(.3)
        now=snapshot(d)
        log.append(now)
        delta=interval(before,now)
        if now['mode']!=3 or not delta['reads'] or any(now[k] for k in ('errors','watchdog','overrun')):
            raise RuntimeError('等待期间接管异常')
        streak=streak+1 if delta['nonzero']>=delta['reads']*.5 else 0
        if streak>=2:return True
        before=now
    return False

def sweep(d,args,log):
    points=[int(x) for x in args.points.split(',')]
    if not points or any(not 0<=p<=124 for p in points):raise ValueError('相位范围 0..124 us')
    for p in points:
        configure(d,p,args.base,args.gain,args.run_min)
        print(f'请持续移动鼠标，目标 {p} us',flush=True)
        if getattr(args,'wait_motion',0):
            warm=[]
            log.append({'warmup':warm})
            if not wait_motion(d,args.wait_motion,warm):
                print('未检测到持续运动，停止接管',flush=True)
                break
            print('开始计时',flush=True)
        row={'start':snapshot(d)}
        log.append(row)
        deadline=time.monotonic()+max(40,args.seconds)
        previous=row['start']
        row['samples']=[]
        while True:
            time.sleep(min(5,max(0,deadline-time.monotonic())))
            current=snapshot(d)
            row['samples'].append(current)
            if (current['mode']!=3 or current['reads']==previous['reads'] or
                    any(current[k] for k in ('errors','watchdog','overrun'))):
                raise RuntimeError('接管异常，终止扫描')
            previous=current
            if time.monotonic()>=deadline:break
        row['end']=current
        row['delta']=interval(row['start'],row['end'])
        print(row['delta'],flush=True)
    exchange(d,9,b'')

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('cmd',choices=['info','arm','stop','reinit','sweep'])
    parser.add_argument('--phase',type=int,default=20,choices=range(125),metavar='0..124')
    parser.add_argument('--points',default='20')
    parser.add_argument('--base',type=int,default=90,choices=range(80,106))
    parser.add_argument('--gain',type=int,default=1,choices=range(5))
    parser.add_argument('--run-min',type=int,default=40,choices=range(8,249,8))
    parser.add_argument('--seconds',type=int,default=40)
    parser.add_argument('--wait-motion',type=int,default=0)
    parser.add_argument('--out',type=Path)
    args=parser.parse_args()
    if args.cmd=='sweep' and not all(x.isascii() and x.isdigit() and int(x)<=124 for x in args.points.split(',')):
        parser.error('相位需为 0..124 的逗号分隔整数')
    path=args.out or LAB/'evidence'/(time.strftime('%Y%m%d-%H%M%S-')+args.cmd+'.json')
    log=[]
    d=LabDevice()
    try:
        first=exchange(d,8)
        log.append({'initial8':first})
        if args.cmd in ('stop','reinit'):exchange(d,9 if args.cmd=='stop' else 15,b'')
        if args.cmd in ('arm','sweep'):
            try:
                if args.cmd=='arm':configure(d,args.phase,args.base,args.gain,args.run_min)
                else:sweep(d,args,log)
            except (Exception,KeyboardInterrupt):
                exchange(d,15,b'')
                raise
        last=snapshot(d)
        last['page4']=exchange(d,4)
        log.append(last)
        print(json.dumps(last,indent=2))
    except BaseException as exc:
        log.append({'error':repr(exc)})
        raise
    finally:
        d.close()
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_text(json.dumps(log,indent=2,ensure_ascii=False),encoding='utf-8')

if __name__=='__main__':main()
