#!/usr/bin/env python3
"""ORCUS W172 wired PERIPHCONF grant writer + DPPIC133 probe (no third-party packages).

Uses hid.dll / setupapi through ctypes. 'probe' writes DPPIC133 CHENSET/CHENCLR
(read-only aside from that); 'grant1/2/3' append PERIPHCONF entries 174/175/176
(DPPIC133 CH0/CH1/CH2, value 0x00030100) one at a time. Power-cycle after each
grant before probing, so IronSide applies the table at boot. No automatic flashing.
"""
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
    _fields_=[('Usage',wintypes.USHORT),('UsagePage',wintypes.USHORT),('InputLen',wintypes.USHORT),('OutputLen',wintypes.USHORT),('FeatureLen',wintypes.USHORT)]+[(f'r{i}',wintypes.USHORT) for i in range(17)]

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

def find_mouse():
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
            if 'VID_37B0&PID_0042&MI_02' not in path.upper():continue
            h=k32.CreateFileW(path,0,3,None,3,0,None)
            if h==INVALID:continue
            try:
                attr=HIDD_ATTRIBUTES();attr.Size=ctypes.sizeof(attr);pp=ctypes.c_void_p()
                if hid.HidD_GetAttributes(h,ctypes.byref(attr)) and attr.VendorID==0x37B0 and attr.ProductID==0x0042 and hid.HidD_GetPreparsedData(h,ctypes.byref(pp)):
                    caps=HIDP_CAPS();ok=hid.HidP_GetCaps(pp,ctypes.byref(caps))==0x00110000 and caps.FeatureLen==65
                    hid.HidD_FreePreparsedData(pp)
                    if ok and caps.UsagePage==0xFFFF and caps.Usage==0:out.append(path)
            finally:k32.CloseHandle(h)
    finally:setup.SetupDiDestroyDeviceInfoList(info)
    return out

def request(nonce,set_,page):
    q=bytearray(65);q[4]=8;q[5]=1;q[6]=0x16 if set_ else 0x96;q[8]=0x7a
    q[9:13]=struct.pack('<I',nonce)
    magic=({10:0x7f5a,8:0x7f58,9:0x7f59,11:0x7f5b,12:0x7f5c,13:0x7f5d,14:0x7f5e}[page]) if set_ else (0x7f50+page)
    q[13]=magic&255;q[14]=(magic>>8)&255
    return bytes(q)

def decode(a,nonce,set_,page):
    want=10 if set_ else 58
    if len(a)!=65:raise RuntimeError('HID 帧长度异常')
    for s in (0,1):
        if a[s] not in (0xa0,0xa1,0xa3):continue
        if a[s]==0xa3:
            if a[s+5]!=(0x16 if set_ else 0x96) or a[s+7]!=0x7a:continue
            if struct.unpack_from('<I',a,s+8)[0]!=nonce:continue
            if a[s+12]!=(request(nonce,set_,page)[13]) or a[s+13]!=(request(nonce,set_,page)[14]):continue
            return a[s],struct.unpack_from('<12I',a,s+16)
        if a[s+3]!=want or a[s+5]!=(0x16 if set_ else 0x96) or a[s+7]!=0x7a:continue
        if struct.unpack_from('<I',a,s+8)[0]!=nonce:continue
        if a[s+12]!=(request(nonce,set_,page)[13]) or a[s+13]!=request(nonce,set_,page)[14]:continue
        schema=struct.unpack_from('<H',a,s+14)[0]
        if schema!=0x0166:raise RuntimeError(f'固件 schema 不符: 0x{schema:04X}')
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
        if not hid.HidD_SetFeature(self.h,q,65):raise RuntimeError('HidD_SetFeature 失败')
        for _ in range(10):
            time.sleep(0.03);a=ctypes.create_string_buffer(65)
            if not hid.HidD_GetFeature(self.h,a,65):raise RuntimeError('HidD_GetFeature 失败')
            r=decode(a.raw,nonce,set_,page)
            if r is not None:return r
        raise RuntimeError('响应超时；不会自动重复 ARM/探测命令')

def pin(v):return '断开' if v&0x80000000 else f'P{(v>>5)&15}.{v&31}'
def ch(v):return '—' if not (v&0x80000000) else f'CH{v&255}'
GCODE={1:'活动状态/初始化标志不符，未写',2:'UICR PERIPHCONF 指针/上限不符，未写',3:'IronSide 版本不符，未写',4:'原厂表 FNV 不符，未写',
       5:'槽位顺序/内容不符，未写',6:'写入回读失败，已整行回滚',0x31:'条目158 CH0 写入并回读成功',0x32:'条目159 CH1 写入并回读成功',0x33:'条目160 CH2 写入并清理旧条目成功',0x34:'条目161 TIMER131 权限写入并回读成功'}
def describe(page,w):
    if page==0:
        t=w[1]
        return (f"DPPIC133 CHEN = 0x{w[0]&255:02X}\n\n"
          f"TIMER131 PRESCALER={t&255} BITMODE={(t>>8)&255} SHORTS=0x{(t>>16)&0xFFFF:X} CC0..5={w[2]&0xFFFF}/{w[2]>>16}/{w[3]&0xFFFF}/{w[3]>>16}/{w[4]&0xFFFF}/{w[4]>>16}\n"
          f"TIMER131 PUB0=CH{w[5]&255} SUB0=CH{(w[5]>>8)&255} PUB4=CH{(w[5]>>16)&255} SUB1=CH{(w[5]>>24)&255}\n\n"
          f"SPIM130 ENABLE={w[6]&255} PRESCALER={(w[6]>>8)&255} CONFIG=0x{(w[6]>>16)&255:X} CSNPOL={(w[6]>>24)&255}\n"
          f"PSEL.CSN={pin(w[7])} CSNDUR={w[8]&255} SCK/MOSI/MISO={(w[8]>>8)&255}/{(w[8]>>16)&255}/{(w[8]>>24)&255}\n"
          f"SUBSCRIBE_START={ch(w[9])} PUBLISH_END={ch(w[10])}\n"
          f"GPIO P0.07 PIN_CNF=0x{w[11]&0xFFFF:04X} OUT7={(w[11]>>16)&1}")
    if page==1:
        s=' '.join(f'条目{158+i}: 0x{w[6+2*i]:08X} / 0x{w[7+2*i]:08X}' for i in range(3))
        return (f"UICR PERIPHCONF enable=0x{w[0]:08X} address=0x{w[1]:08X} max=0x{w[2]:X}\n"
          f"IronSide boot report magic=0x{w[3]:08X} version=0x{w[4]:08X} (参考值 0x4D69546F / 0x1602000E)\n"
          f"FNV-1a(前174字)=0x{w[5]:08X} (原厂参考 0xB6C86AD5)\n"
          f"PERIPHCONF 槽位 158..160 (寄存器/值): {s}")
    if page==2:
        bits=' '.join(f'CH{i}' for i in range(8) if (w[1]>>i)&1) or '无'
        code=w[3]&0xff
        return (f"DPPIC133 CHEN 探测（自恢复）\n探测前=0x{w[0]:02X} 置位后=0x{w[1]:02X} 清除后=0x{w[2]:02X}\n"
          f"可置位通道: {bits}\n需要至少 3 个通道才能运行 START/SUSPEND/RESUME 硬件路由。\n"
          f"最近授权状态码: 0x{code:02X} ({GCODE.get(code,'无记录/未执行')})")
    if page==14:
        return (f"PERIPHCONF 写入指令已发送: grant4 → 条目161 TIMER131 权限\n"
          f"请断电重启鼠标后运行 tpeek：TIMER131 读取故障应变为“否”；随后刷入 W178 v2 运行 feed。")
    if page==4:
        names=['TIMER131 PRESCALER(0x5F9A3510)','TIMER131 BITMODE(0x5F9A3508)',
               'TIMER131 SHORTS(0x5F9A3200)','TIMER131 CC0(0x5F9A3540)',
               'TIMER130 PRESCALER(0x5F9A2510)','TIMER130 BITMODE(0x5F9A2508)']
        lines=[]
        for i in range(4):
            lines.append(f"{names[i]}: 值=0x{w[i]:08X} 读取故障={'是' if w[4+i] else '否'}")
        lines.append(f"{names[4]}: 值=0x{w[8]:08X} 读取故障={'是' if w[10] else '否'}")
        lines.append(f"{names[5]}: 值=0x{w[9]:08X} 读取故障={'是' if w[11] else '否'}")
        return "TIMER 寄存器容错读取:\n"+'\n'.join(lines)
    if page==3:
        ff='无' if w[0]==0xffffffff else str(w[0])
        ln='无' if w[1]==0xffffffff else str(w[1])
        return f"PERIPHCONF 前174项扫描:\n首个空槽(FF/FF)索引={ff}\n最后一个非空条目索引={ln} 非空条目数={w[2]}" 
    return f"SET page={page} 已确认 W={[hex(x) for x in w[:4]]}"

def main():
    ap=argparse.ArgumentParser(description='ORCUS W167 hardware FrameSync diagnostics')
    ap.add_argument('cmd',choices=['read','probe','gap','tpeek','grant4'])
    ap.add_argument('--yes',action='store_true',help='skip confirmation for probe/grant')
    ap.add_argument('--json',action='store_true')
    a=ap.parse_args()
    set_=a.cmd=='grant4';page={'read':1,'probe':2,'gap':3,'tpeek':4,'grant4':14}[a.cmd]
    if a.cmd=='probe' and not a.yes:
        if input('探测会写 DPPIC133 CHENSET=0xFF 后立即 CHENCLR=0xFF，继续? [y/N] ').strip().lower()!='y':return 1
    if set_ and not a.yes:
        if input('将向 PERIPHCONF 条目161 写入 SPU133 PERIPH[3] TIMER131 权限 0x5F9A050C/0x00030110（写后需断电重启，失败会整行回滚），确认? [y/N] ').strip().lower()!='y':return 1
    m=Mouse()
    try:
        st,w=m.once(set_,page)
        if st==0xa3:
            print(('固件拒绝该命令 (0xa3)。请运行 probe 查看“最近授权状态码”。' if not a.json else json.dumps(dict(cmd=a.cmd,status='0xa3',words=w))))
        else:
            print(describe(page,w) if not a.json else json.dumps(dict(cmd=a.cmd,status='0xa0',words=w)))
        if set_:
            time.sleep(0.05);st2,w2=m.once(False,2)
            print('\n'+describe(2,w2) if not a.json else json.dumps(dict(cmd='probe',status=hex(st2),words=w2)))
    finally:m.close()
    return 0
if __name__=='__main__':
    try:rc=main()
    except Exception as e:print('ERROR:',e,file=sys.stderr);rc=2
    try:sys.stdout.flush();sys.stderr.flush()
    except Exception:pass
    os._exit(rc)
