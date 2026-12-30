"""ORCUS W210 wired DMA + per-frame sync diagnostics. No automatic flashing."""
import argparse,ctypes,ctypes.wintypes as wt,struct,sys,time,json,os
from ctypes import wintypes

hid=ctypes.WinDLL('hid.dll',use_last_error=True)
setup=ctypes.WinDLL('setupapi.dll',use_last_error=True)
k32=ctypes.WinDLL('kernel32.dll',use_last_error=True)

class GUID(ctypes.Structure):
    _fields_=[('Data1',wintypes.DWORD),('Data2',wintypes.WORD),('Data3',wintypes.WORD),('Data4',ctypes.c_ubyte*8)]
class SP_DEVICE_INTERFACE_DATA(ctypes.Structure):
    _fields_=[('cbSize',wintypes.DWORD),('InterfaceClassGuid',GUID),('Flags',wintypes.DWORD),('Reserved',ctypes.c_void_p)]
class HIDD_ATTRIBUTES(ctypes.Structure):
    _fields_=[('Size',wintypes.ULONG),('VendorID',wintypes.USHORT),('ProductID',wintypes.USHORT),('VersionNumber',wintypes.USHORT)]
class HIDP_CAPS(ctypes.Structure):
    _fields_=[('Usage',wintypes.USHORT),('UsagePage',wintypes.USHORT),('InputLen',wintypes.USHORT),('OutputLen',wintypes.USHORT),('FeatureLen',wintypes.USHORT)]+[
        ('Reserved',wintypes.USHORT*17),('NumberLinkCollectionNodes',wintypes.USHORT)
    ]+[(f'Number{kind}{field}',wintypes.USHORT) for kind in ('Input','Output','Feature')
        for field in ('ButtonCaps','ValueCaps','DataIndices')]
assert ctypes.sizeof(HIDP_CAPS)==64

hid.HidD_GetHidGuid.argtypes=[ctypes.POINTER(GUID)]
hid.HidD_GetAttributes.argtypes=[wintypes.HANDLE,ctypes.POINTER(HIDD_ATTRIBUTES)]
hid.HidD_GetPreparsedData.argtypes=[wintypes.HANDLE,ctypes.POINTER(ctypes.c_void_p)]
hid.HidD_FreePreparsedData.argtypes=[ctypes.c_void_p]
hid.HidP_GetCaps.argtypes=[ctypes.c_void_p,ctypes.POINTER(HIDP_CAPS)]
hid.HidD_SetFeature.argtypes=[wintypes.HANDLE,ctypes.c_char_p,wintypes.ULONG]
hid.HidD_GetFeature.argtypes=[wintypes.HANDLE,ctypes.c_char_p,wintypes.ULONG]
setup.SetupDiGetClassDevsW.argtypes=[ctypes.POINTER(GUID),wintypes.LPCWSTR,wintypes.HWND,wintypes.DWORD]
setup.SetupDiGetClassDevsW.restype=wintypes.HANDLE
setup.SetupDiEnumDeviceInterfaces.argtypes=[wintypes.HANDLE,ctypes.c_void_p,ctypes.POINTER(GUID),wintypes.DWORD,ctypes.POINTER(SP_DEVICE_INTERFACE_DATA)]
setup.SetupDiGetDeviceInterfaceDetailW.argtypes=[wintypes.HANDLE,ctypes.POINTER(SP_DEVICE_INTERFACE_DATA),ctypes.c_void_p,wintypes.DWORD,ctypes.POINTER(wintypes.DWORD),ctypes.c_void_p]
setup.SetupDiDestroyDeviceInfoList.argtypes=[wintypes.HANDLE]
k32.CreateFileW.argtypes=[wintypes.LPCWSTR,wintypes.DWORD,wintypes.DWORD,ctypes.c_void_p,wintypes.DWORD,wintypes.DWORD,wintypes.HANDLE]
k32.CreateFileW.restype=wintypes.HANDLE
k32.CloseHandle.argtypes=[wintypes.HANDLE]
INVALID=wintypes.HANDLE(-1).value

def find_mouse(receiver=False):
    g=GUID();hid.HidD_GetHidGuid(ctypes.byref(g))
    info=setup.SetupDiGetClassDevsW(ctypes.byref(g),None,None,0x12)
    out=[]
    if info==INVALID:return out
    try:
        i=0
        while True:
            iface=SP_DEVICE_INTERFACE_DATA();iface.cbSize=ctypes.sizeof(SP_DEVICE_INTERFACE_DATA)
            if not setup.SetupDiEnumDeviceInterfaces(info,None,ctypes.byref(g),i,ctypes.byref(iface)):break
            i+=1;req=wintypes.DWORD()
            setup.SetupDiGetDeviceInterfaceDetailW(info,ctypes.byref(iface),None,0,ctypes.byref(req),None)
            if req.value<6 or req.value>65536:continue
            buf=ctypes.create_string_buffer(req.value)
            ctypes.c_uint32.from_buffer(buf).value=8 if ctypes.sizeof(ctypes.c_void_p)==8 else 6
            if not setup.SetupDiGetDeviceInterfaceDetailW(info,ctypes.byref(iface),buf,req.value,ctypes.byref(req),None):continue
            path=ctypes.wstring_at(ctypes.addressof(buf)+4)
            if ('VID_37B0&PID_0036' if receiver else 'VID_37B0&PID_0042&MI_02') not in path.upper():continue
            h=k32.CreateFileW(path,0,3,None,3,0,None)
            if h==INVALID:continue
            try:
                attr=HIDD_ATTRIBUTES();attr.Size=ctypes.sizeof(attr);pp=ctypes.c_void_p()
                if hid.HidD_GetAttributes(h,ctypes.byref(attr)) and attr.VendorID==0x37B0 and attr.ProductID==(0x0036 if receiver else 0x0042) and hid.HidD_GetPreparsedData(h,ctypes.byref(pp)):
                    caps=HIDP_CAPS();ok=hid.HidP_GetCaps(pp,ctypes.byref(caps))==0x00110000 and caps.FeatureLen==65
                    hid.HidD_FreePreparsedData(pp)
                    if ok and caps.UsagePage==0xFFFF and caps.Usage==0:out.append(path)
            finally:k32.CloseHandle(h)
    finally:setup.SetupDiDestroyDeviceInfoList(info)
    return out

def request(nonce,set_,page):
    q=bytearray(65);q[4]=8;q[5]=1;q[6]=0x16 if set_ else 0x96;q[8]=0x7a
    q[9:13]=struct.pack('<I',nonce)
    magic=0x7f50+page
    q[13]=magic&255;q[14]=(magic>>8)&255
    return bytes(q)

def decode(a,nonce,set_,page):
    want=10 if set_ else 58
    if len(a)!=65:raise RuntimeError('HID 帧长度异常')
    for s in (0,1):
        if a[s] not in (0xa0,0xa1,0xa3):continue
        if a[s+5]!=(0x16 if set_ else 0x96) or a[s+7]!=0x7a:continue
        if struct.unpack_from('<I',a,s+8)[0]!=nonce:continue
        if a[s+12]!=(request(nonce,set_,page)[13]) or a[s+13]!=request(nonce,set_,page)[14]:continue
        if a[s]==0xa3:return a[s],struct.unpack_from('<12I',a,s+16)
        if a[s+3]!=want:continue
        schema=struct.unpack_from('<H',a,s+14)[0]
        if schema!=0x021c:raise RuntimeError(f'固件 schema 不符: 0x{schema:04X}')
        return a[s],struct.unpack_from('<12I',a,s+16)
    return None

class Mouse:
    def __init__(self):
        paths=find_mouse()
        if len(paths)!=1:raise RuntimeError(f'需要唯一的有线 ORCUS H20 8K (37B0:0042)，当前匹配 {len(paths)} 个')
        self.h=k32.CreateFileW(paths[0],0,3,None,3,0,None)
        if self.h==INVALID:raise RuntimeError('无法打开 HID 配置接口')
    def close(self):k32.CloseHandle(self.h)
    def once(self,set_,page):
        nonce=0
        while nonce==0:nonce=struct.unpack('<I',__import__('os').urandom(4))[0]
        q=request(nonce,set_,page)
        if not hid.HidD_SetFeature(self.h,q,65):raise OSError(f'HidD_SetFeature page={page} write={set_} WinError={ctypes.get_last_error()}')
        for _ in range(10):
            time.sleep(0.03);a=ctypes.create_string_buffer(65)
            if not hid.HidD_GetFeature(self.h,a,65):raise OSError(f'HidD_GetFeature page={page} write={set_} WinError={ctypes.get_last_error()}')
            r=decode(a.raw,nonce,set_,page)
            if r is not None:return r
        raise RuntimeError('响应超时；不会自动重复 ARM/探测命令')

PAGES={5:'ENABLE PRESCALER CONFIG RXDELAY CSNDUR CSNPOL ORC SCK MOSI MISO CSN STALLSTAT',
       6:'RX_PTR RX_MAX RX_AMOUNT TX_PTR TX_MAX TX_AMOUNT INTENSET SHORTS SUBSCRIBE_START P0_OUT P0_PIN_CNF7 P0_IN'}

class Rejected(RuntimeError):
    pass

def read(m,page,write=False):
    st,w=m.once(write,page)
    if st not in (0xa0,0xa1):raise Rejected(f'page {page} rejected ({st:02x})')
    return w

def stats(m):
    w=read(m,3)
    return dict(auto_remaining=w[4]&255,auto_retries_left=w[4]>>8&255,auto_busy=bool(w[4]&65536),mode=w[0]&255,phase=w[0]>>8&255,mask=hex(w[0]>>16&255),status=hex(w[0]>>24),
                frames=w[1],errors=w[2],last=f'{w[3]:08X}',decoded=w[9],callbacks=w[5],pending=w[6]&255,lift_pause=w[6]>>16&255,lifts_mod256=w[6]>>24,saved_priority=hex(w[6]>>8&255),wraps_p1_to_p4=list(w[11].to_bytes(4,'little')),last_bad_amount=f'{w[10]:08X}',
                feed_rx=struct.pack('<2I',*w[7:9])[:7].hex(' ').upper())

REASONS='lift zero unchanged early late service no_ref grtc transport age'.split()
def timing(w):
    if w[8]&255 not in (2,3):raise ValueError('非接管快照')
    return dict(raw=w[0],service=w[1],delay=w[1]-w[0],wrap_total=w[9],
                rejected=dict(zip(REASONS,struct.unpack('<10H',struct.pack('<5I',*w[2:7])))))

def snapshot(m):
    w=read(m,4)
    data=struct.pack('<6I',*w[2:8])
    regs={k:hex(v) for page,names in PAGES.items() for k,v in zip(names.split(),read(m,page))}
    if w[8]&255 in (2,3):return dict(timing=timing(w),registers=regs,stats=stats(m))
    return dict(stock_rx_amount=w[0],stock_tx_amount=w[1],
                stock_tx=data[:min(9,w[1])].hex(' ').upper(),
                stock_rx=data[12:12+min(9,w[0])].hex(' ').upper(),
                registers=regs,stats=stats(m))

def stop_after_error(m,exc):
    try:
        read(m,9,True)
    except Exception as cleanup:
        raise RuntimeError(f'{exc}, stop also failed: {cleanup}. Check stats and stop or disconnect.') from exc

GUARDS=('stock TX pointer','stock RX pointer','stock SPI base','ENABLE','PRESCALER','CONFIG',
        'CSNDUR','CSNPOL','CSN','SCK','MOSI','MISO','TIMER.INTENSET','TIMER.SHORTS',
        *(f'TIMER.PUBLISH_COMPARE[{i}]' for i in range(6)),'TIMER.SUBSCRIBE_CAPTURE0',
        'TIMER.SUBSCRIBE_CAPTURE1','DPPIC.CHEN before probe','DPPIC.CHEN after clear')

def arm(m):
    refused=[]
    for attempt in range(6):
        try:
            read(m,10,True)
            return refused
        except Rejected as exc:
            try:state=stats(m)
            except Exception as check:raise RuntimeError(f'{exc}, stats failed: {check}') from exc
            code=int(state['status'],16)
            if code in (0x10,0x12,0x13,0x17) and state['mode']==0 and attempt<5:
                refused.append(hex(code))
                time.sleep(.011*(attempt+1))
                continue
            reason={1:'initial state',2:'legacy SPI or TIMER mismatch',3:'missing DPPI channels',
                    0x10:'SPI busy after setup',0x12:'first sensor write refused',0x13:'SPI unavailable before setup',
                    0x14:'partial setup, stock replay succeeded',0x15:'recovery failed, use reinit or reconnect',
                    0x16:'stock poll already suppressed',0x17:'stock SPI busy'}.get(code,'unknown')
            if 0x20<=code<=0x37:
                reason=f'{GUARDS[code-0x20]} observed=0x{read(m,4)[9]:08X}'
            raise Rejected(f"{exc}, {reason}, mode={state['mode']} status={state['status']} phase={state['phase']}") from exc

def interval(start,finish,dt):
    if not 0 < dt < float('inf'):
        raise ValueError('invalid elapsed time')
    keys=('frames','decoded','callbacks','errors')
    for k in keys:
        if any(type(s[k]) is not int or not 0<=s[k]<=0xffffffff for s in (start,finish)):
            raise ValueError(f'invalid counter {k}')
        if finish[k]<start[k]:
            raise RuntimeError(f'inconclusive: counter {k} decreased (reset or wrap)')
    delta={k:finish[k]-start[k] for k in keys}
    residual=delta['frames']-delta['decoded']+start['pending']-finish['pending']
    delta.update(seconds=round(dt,6),estimated_frame_hz=round(delta['frames']/dt,1),
                 pending_accounted_residual=residual,
                 rejected_reads=None, counter_epoch_verified=False,
                 usb_rate_verified=False, exposure_lock_verified=False)
    return delta

def wait_active(m,timeout=20):
    st=stats(m)
    end=time.monotonic()+timeout
    while st['mode']!=3:
        if not (st['auto_remaining'] or st['auto_busy']):
            raise RuntimeError('SensorLock inactive, check stats')
        if time.monotonic()>=end:
            raise RuntimeError('Auto-start pending; move mouse and retry')
        time.sleep(.25);st=stats(m)
    return st

def monitor(m,seconds):
    if not 1<=seconds<=86400:raise ValueError('seconds must be 1..86400')
    wait_active(m)
    def sample():
        lo=time.perf_counter()
        state=stats(m)
        hi=time.perf_counter()
        if hi<lo or state['mode']!=3:raise RuntimeError('inactive or invalid clock')
        return lo,hi,state
    first=sample()
    prev=first
    deadline=(first[0]+first[1])/2+seconds
    count=1
    while True:
        remain=deadline-time.perf_counter()
        if remain>0: time.sleep(min(1,remain))
        last=sample()
        if last[0]<prev[1]:raise RuntimeError('inconclusive: overlapping read windows')
        dt=(last[0]+last[1]-prev[0]-prev[1])/2
        step=interval(prev[2],last[2],dt)
        if step['frames']==0 or step['callbacks']==0:
            raise RuntimeError('no observed frame or callback progress')
        count+=1
        prev=last
        if last[1]>=deadline:break
    lo=last[0]-first[1]
    hi=last[1]-first[0]
    if lo<=0:raise RuntimeError('inconclusive: endpoint time windows overlap')
    dt=(last[0]+last[1]-first[0]-first[1])/2
    result=interval(first[2],last[2],dt)
    result['frame_hz_bounds']=[result['frames']/hi,result['frames']/lo]
    return dict(interval=result,start=first[2],finish=last[2],kept_active=True,samples=count)

def compare(m):
    before=snapshot(m)
    if before['stats']['mode']==3:return monitor(m,2)
    if before['stats']['auto_remaining'] or before['stats']['auto_busy']:
        wait_active(m);return monitor(m,2)
    if before['stats']['mode']!=0 or not before['stock_rx']:
        raise RuntimeError('Move mouse in stock mode first')
    try:
        refused=arm(m)
    except Rejected:
        raise
    except Exception as exc:
        # A lost reply can leave feed running. Attempt stop once, never repeat feed.
        stop_after_error(m,exc)
        raise
    try:
        time.sleep(.1)
        t0=time.perf_counter()
        start=stats(m)
        time.sleep(2)
        t1=time.perf_counter()
        finish=stats(m)
        after=snapshot(m)
    except BaseException as exc:
        stop_after_error(m,exc)
        raise
    read(m,9,True)
    stopped=stats(m)
    if stopped['mode']:raise RuntimeError('stop failed, disconnect mouse')
    diff={k:[v,after['registers'][k]] for k,v in before['registers'].items() if after['registers'][k]!=v}
    delta=interval(start,finish,t1-t0)
    return dict(busy_retries=len(refused),retry_statuses=refused,interval=delta,before=before,start=start,finish=finish,feed=after,changed=diff,stopped=stopped)

def main():
    ap=argparse.ArgumentParser(description='W210 DMA diagnostics')
    ap.add_argument('cmd',choices=['probe','stats','feed','stop','reinit','snapshot','compare','monitor'])
    ap.add_argument('--yes',action='store_true')
    ap.add_argument('--json',action='store_true',help='compact JSON')
    ap.add_argument('--seconds',type=int,default=10)
    a=ap.parse_args()
    if a.cmd in ('probe','feed','reinit','compare') and not a.yes:
        msg={'probe':'Write DPPIC CHENSET/CLR','feed':'Take over SPI until stop, cursor may freeze',
             'reinit':'Replay sensor configuration','compare':'Measure active feed or run a temporary 2 second feed'}[a.cmd]
        if input(msg+' [y/N] ').strip().lower()!='y':return 1
    m=Mouse()
    try:
        if a.cmd=='monitor':result=monitor(m,a.seconds)
        elif a.cmd=='snapshot':result=snapshot(m)
        elif a.cmd=='compare':result=compare(m)
        elif a.cmd=='probe':
            if stats(m)['mode']:raise RuntimeError('stop first')
            result=dict(before_enabled_after=read(m,2)[:3])
        else:
            if a.cmd!='stats':
                if a.cmd=='feed':
                    if stats(m)['mode']!=3:arm(m)
                else:read(m,dict(stop=9,reinit=15)[a.cmd],True)
                time.sleep(.05)
            result=stats(m)
        print(json.dumps(result,indent=None if a.json else 2))
    finally:m.close()
    return 0

if __name__=='__main__':
    try:rc=main()
    except Exception as e:print('ERROR:',e,file=sys.stderr);rc=2
    sys.stdout.flush();sys.stderr.flush()
    sys.exit(rc)
