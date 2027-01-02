"""Strict allow-listed ORCUS GPIO diagnostic. No configuration writes.

HID SET_FEATURE carries a read-only *GET command* (0x81/0x96/0x9d).
No arbitrary arguments, device paths, register reads or configuration opcodes.
Default invocation does not access a device. Actual capture only via explicit
'one' or scheduled 'trial'; each I/O worker has a wall-clock process timeout.
"""
import ctypes as C
from ctypes import wintypes as W
import csv
import json
import pathlib
import random
import subprocess
import sys
import time
from phase_gpio import parse_payload

ROOT=pathlib.Path(__file__).resolve().parent
VID,PID=0x37B0,0x0042
REPORT=65
VERSION=bytes.fromhex('000001090042')
CAP=bytes.fromhex('534c5a3101b71c03409c0028')
INTERVAL=.2

# Only verified read-only GET packets. Native group0 0x81 (version),
# SLZ group1 getter 0x96 for capability and beta revision, group1 0x9d
# selector 1 for GPIO. On stock 0x96 was verified to reject without MMIO writes.
ALLOWED={
    'version':(0,0x81,16,b'',6),
    'caps':(1,0x96,2,b'\0\0',12),
    'beta':(1,0x96,2,b'\0\x32',30),
    'gpio':(1,0x9d,1,b'\x01',47),
}

def packet(key):
    group,opcode,length,payload,_=ALLOWED[key]
    q=bytearray(REPORT)
    q[4:7]=bytes((length,group,opcode))
    q[7:7+len(payload)]=payload
    return bytes(q)

def decode(key,raw):
    if len(raw)!=REPORT or raw[0]!=0:
        raise IOError('Unexpected report length/ID')
    group,opcode,_,_,length=ALLOWED[key]
    if raw[5:7]!=bytes((group,opcode)):
        return None # possibly a stale previous GET; do not re-send
    if raw[1] in (0xa2,0xa3):
        if key=='caps' and raw[1]==0xa3 and raw[4]==2:
            return b'' # verified stock rejection
        raise IOError(f'{key}: device rejected read-only query (status 0x{raw[1]:02x})')
    if raw[1]!=0xa1:
        return None
    if raw[3]!=0 or raw[4]!=length:
        raise IOError(f'{key}: mismatched target or length')
    return raw[7:7+length]


class Attributes(C.Structure):
    _fields_=[('size',W.DWORD),('vid',W.USHORT),('pid',W.USHORT),('version',W.USHORT)]

class Caps(C.Structure):
    _fields_=[('usage',W.USHORT),('page',W.USHORT),('input',W.USHORT),
              ('output',W.USHORT),('feature',W.USHORT),
              ('reserved',W.USHORT*17),('counts',W.USHORT*10)]

class Device:
    def __init__(self):
        import hid
        candidates=[i for i in hid.enumerate(VID,PID)
                    if i['interface_number']==2 and i['usage_page']==0xffff
                    and i['usage']==0 and i.get('product_string')=='LAMZU ORCUS'
                    and i.get('manufacturer_string')=='LAMZU']
        if len(candidates)!=1: raise IOError('Exactly one wired ORCUS MI_02 required')
        item=candidates[0]
        path=item['path'].decode('ascii')
        if 'vid_37b0&pid_0042&mi_02' not in path.lower():raise IOError('Wrong interface path')
        k=C.WinDLL('kernel32',use_last_error=True)
        h=C.WinDLL('hid',use_last_error=True)
        k.CreateFileW.argtypes=[W.LPCWSTR,W.DWORD,W.DWORD,W.LPVOID,W.DWORD,W.DWORD,W.HANDLE]
        k.CreateFileW.restype=W.HANDLE
        k.CloseHandle.argtypes=[W.HANDLE];k.CloseHandle.restype=W.BOOL
        h.HidD_GetAttributes.argtypes=[W.HANDLE,C.POINTER(Attributes)]
        h.HidD_GetAttributes.restype=W.BOOL
        h.HidD_GetPreparsedData.argtypes=[W.HANDLE,C.POINTER(C.c_void_p)]
        h.HidD_GetPreparsedData.restype=W.BOOL
        h.HidD_FreePreparsedData.argtypes=[C.c_void_p];h.HidD_FreePreparsedData.restype=W.BOOL
        h.HidP_GetCaps.argtypes=[C.c_void_p,C.POINTER(Caps)];h.HidP_GetCaps.restype=C.c_long
        for f in (h.HidD_SetFeature,h.HidD_GetFeature):
            f.argtypes=[W.HANDLE,C.c_void_p,W.ULONG];f.restype=W.BOOL
        self.k,self.h=k,h
        self.handle=k.CreateFileW(path,0,3,None,3,0,None) # identical to Orcus.cs
        if self.handle in (None,C.c_void_p(-1).value):
            raise IOError('Cannot open diagnostic HID interface')
        try:
            attr=Attributes();attr.size=C.sizeof(attr)
            if not h.HidD_GetAttributes(self.handle,C.byref(attr)) or (attr.vid,attr.pid)!=(VID,PID):
                raise IOError('HID identity failed')
            ptr=C.c_void_p()
            if not h.HidD_GetPreparsedData(self.handle,C.byref(ptr)):
                raise IOError('HID caps unavailable')
            try:
                caps=Caps()
                if h.HidP_GetCaps(ptr,C.byref(caps))!=0x00110000 or (caps.usage,caps.page,caps.feature)!=(0,0xffff,65):
                    raise IOError('Wrong HID usage/feature length')
            finally:h.HidD_FreePreparsedData(ptr)
            self.ident={'vid':'37B0','pid':'0042','usb_bcd':f'{attr.version:04x}',
                        'interface':2,'usage_page':'ffff','feature_bytes':65,'mode':'wired USB'}
        except BaseException:
            self.close();raise

    def close(self):
        if self.handle:
            self.k.CloseHandle(self.handle);self.handle=None
    def __enter__(self): return self
    def __exit__(self,*args): self.close()
    def get(self,key):
        q=C.create_string_buffer(packet(key),REPORT)
        if not self.h.HidD_SetFeature(self.handle,q,REPORT):
            raise IOError(f'{key}: read-only GET request transport failed')
        for i in range(4):
            time.sleep(.03)
            raw=C.create_string_buffer(REPORT)
            if not self.h.HidD_GetFeature(self.handle,raw,REPORT):
                raise IOError(f'{key}: reply transport failed')
            payload=decode(key,raw.raw)
            if payload is not None:return payload
        raise IOError(f'{key}: no matching reply in 4 reads')
    def validate(self):
        version=self.get('version')
        if version!=VERSION: raise IOError('Unexpected native firmware build; stop before GPIO')
        info={**self.ident,'native_version':'0.0.1.9','identity_query_matches_baseline':True}
        caps=self.get('caps')
        if not caps:
            info['firmware_family']='stock-compatible (capability rejected; not image attestation)'
        elif caps==CAP:
            beta=self.get('beta')
            # beta7 additionally verified by manifest SHA256 and actual Thumb GPIO
            # path after the connected device returned exactly marker 0xf1.
            matched={0xf0:'beta7',0xfe:'beta10'}.get(beta[27]&0xfe)
            if beta[:2]!=b'\0\x32' or not matched:
                raise IOError('SLZ capability recognized but firmware marker is unverified; stop')
            info['firmware_family']=f'ZERO {matched}-compatible (not image attestation)'
        else:
            raise IOError('Unknown SLZ extension capabilities; stop')
        return info

def log_path(name):
    if not name.isascii() or any(x not in 'ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-_' for x in name):
        raise ValueError('invalid trial basename')
    return ROOT/'backups'/('gpio-live-'+name+'.csv')

def worker(kind, name=''):
    with Device() as d:
        info=d.validate()
        if kind=='one':
            t=time.monotonic()
            p=d.get('gpio');parsed=parse_payload(p)
            # Save exactly one diagnostic payload locally; no serial/path/hardware ID.
            path=log_path(time.strftime('%Y%m%dT%H%M%S',time.gmtime())+'-probe')
            with path.open('x',encoding='utf-8',newline='') as f:
                wr=csv.writer(f);wr.writerow(('run_id','condition','payload_hex','host_ms'))
                wr.writerow(('probe','uncontrolled',p.hex(),round((time.monotonic()-t)*1000,3)))
            # Values not needed by user are not echoed; raw payload stays local.
            return {'device':info,'one_got_live_selector1':True,'payload_bytes':len(p),
                    'request_ms':round((time.monotonic()-t)*1000,2),'file':path.name}
        if kind not in ('trial','repeat'):raise ValueError('unsupported trial')
        # Repeat: independent pre-registered P0.08 comparison. Never exceed
        # prior 5 Hz request rate; small deterministic timing dither breaks
        # fixed-period aliasing without using a new device operation.
        repeat=(kind=='repeat')
        if repeat and not info['firmware_family'].startswith('ZERO beta7-compatible'):
            raise IOError('Repeat requires the same beta7-compatible wired device')
        condition=name.split('-')[0]
        if condition not in (('idle','moving','lifted') if repeat else ('idle','moving')):
            raise ValueError('invalid condition')
        length=20 if repeat else 10
        row_limit=100 if repeat else 50
        rng=random.Random(name)
        rows=[]
        start=time.monotonic()
        end=start+length
        while time.monotonic()<end and len(rows)<row_limit:
            t0=time.monotonic()
            p=d.get('gpio')
            parse_payload(p)
            rows.append((name,condition,p.hex(),round((t0-start)*1000,3)))
            interval=INTERVAL+(rng.uniform(0,.04) if repeat else 0)
            delay=interval-(time.monotonic()-t0)
            if delay>0:time.sleep(delay)
        path=log_path(name)
        with path.open('x',encoding='utf-8',newline='') as f:
            wr=csv.writer(f);wr.writerow(('run_id','condition','payload_hex','host_ms'));wr.writerows(rows)
        return {'device':info,'trial':name,'rows':len(rows),
                'distinct_tags':len({parse_payload(bytes.fromhex(r[2]))['time_tag'] for r in rows}),
                'duration_s':round(time.monotonic()-start,2),'file':path.name}

def main():
    args=sys.argv[1:]
    if args[:1]==['_worker']:
        # worker only supported via parent process wall-clock timeout
        print(json.dumps(worker(args[1],args[2] if len(args)>2 else '')),flush=True)
        return
    if args==['one'] or len(args)==2 and args[0]=='trial':
        try:
            p=subprocess.run([sys.executable,'-B',str(pathlib.Path(__file__).resolve()),'_worker',*args],
                             capture_output=True,text=True,timeout=5 if args[0]=='one' else 14)
            if p.returncode:
                print(p.stderr or 'diagnostic worker failed',file=sys.stderr);raise SystemExit(p.returncode)
            print(p.stdout,end='')
        except subprocess.TimeoutExpired:
            raise SystemExit('Diagnostic process exceeded wall-clock timeout; stopped without retry.')
        return
    raise SystemExit('Usage: phase_gpio_live.py one | trial idle-N / moving-N')

if __name__=='__main__':main()
