// ============================================================================
// ViperV4Pro-OpenConfig — 非盈利开源研究项目 / Non-Profit Research Project
// Original Author: Qiye-Theideamaker
// Original Repo:   https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig
// Copyright (c) 2026 Qiye-Theideamaker. All Rights Reserved.
//
// 【严禁商用 · 严禁转载 · 允许署名二次开发】
// 1. 本项目为纯非盈利项目，严禁任何形式的商用、售卖、付费代刷或盈利活动；
// 2. 未经作者书面授权，严禁原样转载、搬运或二次分发本源码及文档；
// 3. 允许二次开发，但必须显著注释来源于原作者 Qiye-Theideamaker 及原仓库，
//    且二次开发产物同样严禁商用盈利。详见仓库根目录 LICENSE。
//
// [STRICTLY NON-COMMERCIAL · NO REPOSTING · ATTRIBUTION REQUIRED]
// Commercial use and unauthorized reposting are prohibited. Derivative works
// are permitted ONLY with clear attribution to Qiye-Theideamaker & the repo
// above, and derivative outputs MUST remain non-commercial. See LICENSE.
// ============================================================================
using System;
using System.IO;
using System.Threading;
using System.Runtime.InteropServices;
using System.Collections.Generic;

namespace OrcusConfig {
internal partial class Orcus : IDisposable {
    static readonly IntPtr INVALID_HANDLE = new IntPtr(-1);
    const int REPORT_BYTES = 65;
    #if !EMULATE
    IntPtr handle;
    #endif
        [StructLayout(LayoutKind.Sequential)]
        struct SP_DEVICE_INTERFACE_DATA
        {
            public uint cbSize;
            public Guid InterfaceClassGuid;
            public uint Flags;
            public IntPtr Reserved;
        }

        [StructLayout(LayoutKind.Sequential)]
        struct HIDD_ATTRIBUTES
        {
            public uint Size;
            public ushort VendorID;
            public ushort ProductID;
            public ushort VersionNumber;
        }

        [StructLayout(LayoutKind.Sequential)]
        struct HIDP_CAPS
        {
            public ushort Usage, UsagePage, InputLen, OutputLen, FeatureLen;
            [MarshalAs(UnmanagedType.ByValArray, SizeConst = 17)]
            public ushort[] Reserved;
            public ushort a, b, c, d, e, f, g, h, i, j;
        }

        [DllImport("hid.dll")] static extern void HidD_GetHidGuid(out Guid hidGuid);
        [DllImport("hid.dll")] static extern bool HidD_GetAttributes(IntPtr h, ref HIDD_ATTRIBUTES attr);
        [DllImport("hid.dll")] static extern bool HidD_GetPreparsedData(IntPtr h, out IntPtr pp);
        [DllImport("hid.dll")] static extern bool HidD_FreePreparsedData(IntPtr pp);
        [DllImport("hid.dll")] static extern int HidP_GetCaps(IntPtr pp, out HIDP_CAPS caps);
        [DllImport("hid.dll")] static extern bool HidD_SetFeature(IntPtr h, byte[] buf, uint len);
        [DllImport("hid.dll")] static extern bool HidD_GetFeature(IntPtr h, byte[] buf, uint len);
        [DllImport("setupapi.dll", CharSet = CharSet.Unicode)] static extern IntPtr SetupDiGetClassDevsW(ref Guid g, string e, IntPtr p, uint f);
        [DllImport("setupapi.dll")] static extern bool SetupDiEnumDeviceInterfaces(IntPtr i, IntPtr d, ref Guid g, uint idx, ref SP_DEVICE_INTERFACE_DATA data);
        [DllImport("setupapi.dll", CharSet = CharSet.Unicode)] static extern bool SetupDiGetDeviceInterfaceDetailW(IntPtr i, ref SP_DEVICE_INTERFACE_DATA d, IntPtr det, uint sz, out uint req, IntPtr dd);
        [DllImport("setupapi.dll")] static extern bool SetupDiDestroyDeviceInfoList(IntPtr i);
        [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] static extern IntPtr CreateFileW(string n, uint a, uint s, IntPtr sec, uint d, uint f, IntPtr t);
    [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
    public readonly bool ViaReceiver;
    static List<string> Devices(bool receiver) {
        var list = new List<string>();
            Guid g;
            HidD_GetHidGuid(out g);
            IntPtr info = SetupDiGetClassDevsW(ref g, null, IntPtr.Zero, 0x12);
            if (info == INVALID_HANDLE) return list;
            try
            {
                for (uint i = 0; ; i++)
                {
                    var iface = new SP_DEVICE_INTERFACE_DATA { cbSize = (uint)Marshal.SizeOf(typeof(SP_DEVICE_INTERFACE_DATA)) };
                    if (!SetupDiEnumDeviceInterfaces(info, IntPtr.Zero, ref g, i, ref iface)) break;
                    uint req;
                    SetupDiGetDeviceInterfaceDetailW(info, ref iface, IntPtr.Zero, 0, out req, IntPtr.Zero);
                    if (req < 6 || req > 65536) continue;
                    IntPtr mem = Marshal.AllocHGlobal((int)req);
                    try
                    {
                        Marshal.WriteInt32(mem, IntPtr.Size == 8 ? 8 : 6);
                        uint dummy;
                        if (!SetupDiGetDeviceInterfaceDetailW(info, ref iface, mem, req, out dummy, IntPtr.Zero)) continue;
                        string path = Marshal.PtrToStringUni(new IntPtr(mem.ToInt64() + 4));
                        string up = path.ToUpperInvariant();
                        if (!(receiver?up.Contains("VID_37B0&PID_0036"):up.Contains("VID_37B0&PID_0042&MI_02"))) continue;
                        IntPtr h = CreateFileW(path, 0, 3, IntPtr.Zero, 3, 0, IntPtr.Zero);
                        if (h == INVALID_HANDLE) continue;
                        try
                        {
                            var attr = new HIDD_ATTRIBUTES { Size = (uint)Marshal.SizeOf(typeof(HIDD_ATTRIBUTES)) };
                            IntPtr pp;
                            if (HidD_GetAttributes(h, ref attr) && attr.VendorID == 0x37B0 &&
                                attr.ProductID == (receiver?0x0036:0x0042) &&
                                HidD_GetPreparsedData(h, out pp))
                            {
                                HIDP_CAPS caps;
                                bool ok = HidP_GetCaps(pp, out caps) == 0x00110000 && caps.FeatureLen == REPORT_BYTES;
                                HidD_FreePreparsedData(pp);
                                if (ok && caps.UsagePage == 65535 && caps.Usage == 0) list.Add(path);
                            }
                        }
                        finally { CloseHandle(h); }
                    }
                    finally { Marshal.FreeHGlobal(mem); }
                }
            }
            finally { SetupDiDestroyDeviceInfoList(info); }
        return list;
    }
#if EMULATE
    public Orcus(bool receiver=false) {ViaReceiver=receiver;}
    public void Dispose() {}
    static byte[] Exchange(byte[] report) {
        Console.WriteLine(Convert.ToBase64String(report));
        return Convert.FromBase64String(Console.ReadLine());
    }
#else
    public Orcus(bool receiver=false) {
        ViaReceiver=receiver; var paths = Devices(receiver);
        Check(paths.Count == 1, receiver?"仅连接一只 Crystal 8K（37B0:0036），且须存在唯一64字节配置集合。":"请用 USB 数据线连接一只 ORCUS H20 8K，然后重新读取。");
        handle = CreateFileW(paths[0], 0, 3, IntPtr.Zero, 3, 0, IntPtr.Zero);
        Check(handle != INVALID_HANDLE, "无法打开鼠标，请关闭其他驱动。");
    }
    public void Dispose() { CloseHandle(handle); }
#endif
    static void Check(bool ok, string message) { if (!ok) throw new IOException(message); }
    byte[] Command(byte op, int length, params byte[] args) {
        return Transfer(0,op,length,args);
    }
    byte[] Transfer(byte profile,byte op,int length,params byte[] args) {
        Check(!ViaReceiver,"ZERO 高级命令禁止经接收器发送；请用鼠标直连数据线。");
        byte[] q = new byte[65];
        q[7]=profile;
        q[4]=(byte)(2+args.Length); q[5]=1; q[6]=(byte)(args.Length==0 ? 0x96 : 0x16);
        q[8]=op;
        args.CopyTo(q,9);
        #if !EMULATE
        Check(HidD_SetFeature(handle,q,65),"USB 请求失败。");
        #endif
        for (int i=0;i<32;i++) {
            #if EMULATE
            byte[] a=Exchange(q);
            #else
            Thread.Sleep(20);
            byte[] a = new byte[65];
            Check(HidD_GetFeature(handle,a,65),"USB 读取失败。");
            #endif
            int k = a[0]==0 ? 1 : 0;
            if(a[k+4]!=1 || a[k+5]!=q[6]) continue;
            if(op==50 && args.Length==0 && a[k]==0xa2) return null; // ZERO beta2
            Check(a[k]!=0xa2 && a[k]!=0xa3,"固件拒绝请求，请检查固件版本和传感器状态。");
            if(a[k]!=0xa1 && a[k]!=2) continue;
            if(op==48 && length==3 && a[k+3]==5 && (a[k+8]&7)==7) length=5;
            Check(a[k+3]==length && (op==0 || (a[k+6]==profile && (op==1 || a[k+7]==op))), "设备回复与请求不符。");
            byte[] payload = new byte[length];
            Array.Copy(a,k+6,payload,0,length);
            return payload;
        }
        throw new IOException("鼠标响应超时，请重新连接。");
    }

    public class State {
        public string Firmware, Current, Stored, Timing, Motion, Phase, Link;
        public bool Zero, Live, Supported;
        public Settings Values;
        public byte[][] Debounce = new byte[3][];
        public byte[] Record;
        public bool Pending;
        public int Mode, Flags;
        public bool Beta5, Beta6, Beta7, Beta8, Beta9, Beta10;
        public byte FineCode, Smooth;
        public bool SameFeel(byte[] r) {
            if(r==null)return false;
            if(Mode!=7)return r[8]==Mode;
            return r[8]==(FineCode|(Smooth&128)) && (r[10]>>1)==(Smooth&127);
        }
        public byte[] Sensor, Usb;
        public bool Beta4 { get { return Usb!=null && (Usb[27]&128)!=0; } }
        public bool FreshSof,FreshSpi;
        public DateTime SampleTime;
    }
    public static readonly string[] Names = {"原厂配方","旧版微平滑","原厂死区 · 零平滑","零死区 · 原厂平滑","零死区 · 微平滑","零死区 · 零平滑","原厂死区 · 微平滑","自定义寄存器"};
    public static string FineName(int code,int smooth) {
        return string.Format("死区 {0:X2}   平滑 {1:X2}   B 位 {2}",(code&63)-8,smooth,(code&64)!=0?"关":"开");
    }
    byte[] lastRecord;
    int Stored(bool save) {
        var data = save ? Command(8,19,1) : Command(8,19);
        lastRecord=null;
        if(data[2]==0 && !save) return -1;
        int sum=0x5a5a;
        for(int i=3;i<17;i++) sum+=data[i];
        Check(data[2]==1 && BitConverter.ToUInt32(data,3)==0x325a4c53 &&
              ((data[8]<7 && data[10]<=1) || ((data[8]&63)>=8 && (data[8]&63)<=40 &&
              ((data[8]&128)|(data[10]>>1))<=144)) &&
              BitConverter.ToUInt16(data,17)==sum,"板载记录无效，请重新读取。");
        lastRecord=data;
        return Math.Min(7,(int)data[8]);
    }
    byte[] Snapshot(int size) {
        var token=BitConverter.GetBytes((ushort)new Random().Next(1,65536));
        var data=Command(49,size,token);
        for(int i=0;i<40 && data[3]==1;i++) data=Command(49,size);
        Check(data[2]==1 && data[3]==2 && data[4]==0 && data[6]==token[0] && data[7]==token[1] &&
              data[8]==token[0] && data[9]==token[1],"传感器快照失败，请移动鼠标后重试。");
        return data;
    }
    public State Run(int mode=-1, bool save=false, bool sample=false,byte code=0,byte smooth=0) {
        var caps = Command(0,12);
        Check(System.Text.Encoding.ASCII.GetString(caps,0,4)=="SLZ1" && caps[4]==1 &&
              caps[7]==3 && BitConverter.ToUInt16(caps,8)==40000,"未识别的 ORCUS 固件。");
        var s = new State();
        int flags=BitConverter.ToUInt16(caps,5);
        s.Zero=(flags&512)==0;
        s.Live=s.Zero && (flags&256)==0;
        s.Firmware=s.Live ? "ZERO  β2" : s.Zero ? "ZERO  β1" : "SUPER";
        s.Beta5=s.Live && flags==7351 && caps[11]==40;
        Check(mode<0 || (s.Zero && (flags==7351 || flags==7607) && (caps[11]==38 || s.Beta5) && (mode<=6 || (s.Beta5 && mode==7 && smooth<=144 && (code&191)>=8 && (code&191)<=40)) && mode!=1),"请先安装 ZERO 鼠标固件。");
        if(s.Zero) {
            var feel=Command(48,3);
            byte raw=feel[2];
            Check(((raw&7)<7 || (s.Beta5 && feel.Length==5)) && (raw&0xa0)==0,"未知档位。");
            if(mode>=0) {
                feel=mode==7?Command(48,3,code,smooth):Command(48,3,(byte)mode);
                raw=feel[2];
                for(int i=0;i<50 && (raw&8)!=0;i++) { Thread.Sleep(35); feel=Command(48,3); raw=feel[2]; }
                Check(raw==(mode|16) && (mode!=7 || (feel.Length==5 && feel[3]==code && feel[4]==smooth)),"寄存器尚未校验通过，未保存。请重新读取。");
                if(save) {
                    Check(Applied(Command(5,12)),"FPS 尚未生效，未保存。");
                    Check(Stored(true)==mode,"写入档位不符。");
                }
            }
            s.Mode=raw&7; s.Flags=raw&248;
            if(s.Mode==7){s.FineCode=feel[3];s.Smooth=feel[4];}
            s.Current=(s.Mode==7?FineName(s.FineCode,s.Smooth):Names[s.Mode])+"   ·   "+(s.Flags==16?"已校验":s.Flags==64?"校验失败":s.Flags==8?"待应用":"默认");
        } else {
            s.Current=(Command(7,3)[2]&1)==1 ? "旧版微平滑  /  reduced" : "原厂平滑  /  stock";
        }
        int stored=Stored(false);
        Check(!save || stored==mode,"保存后读回不符。");
        s.Stored=stored<0 ? "未保存" : stored==7?FineName(lastRecord[8],(lastRecord[8]&128)|(lastRecord[10]>>1)):Names[stored];
        s.Record=lastRecord;
        s.Supported=(flags==7351 || flags==7607 || flags==8119) && (caps[11]==38 || s.Beta5);
        if(s.Live && s.Supported) {
            s.Usb=Command(50,30);
            if(s.Usb!=null) {
                ValidateUsb(s.Usb);
                s.Beta6=s.Beta5 && s.Beta4 && (s.Usb[27]&32)!=0;
                s.Beta7=s.Beta6 && (s.Usb[27]&16)!=0;
                s.Beta8=s.Beta7 && (s.Usb[27]&8)!=0;
                s.Beta9=s.Beta8 && (s.Usb[27]&4)!=0;
                s.Beta10=s.Beta9 && (s.Usb[27]&2)!=0;
                s.Firmware=s.Beta10?"ZERO  β10":s.Beta9?"ZERO  β9":s.Beta8?"ZERO  β8":s.Beta7?"ZERO  β7":s.Beta6?"ZERO  β6":s.Beta5?"ZERO  β5":s.Beta4?"ZERO  β4":"ZERO  β3";
            }
        }
        var fps=Command(5,12);
        Check(fps[2]<Math.Min((int)caps[11],Presets.Length) || fps[2]==255,"未知 FPS 预设。");
        s.Pending=!Applied(fps);
        s.Timing=fps[2]==255 ? string.Format("自定义   {0} / {1} / {2}",fps[5],fps[6],fps[7]) :
                 fps[2]==0 ? "原厂时序" : Presets[fps[2]];
        if(!s.Pending && (fps[2]==38 || fps[2]==39))
            s.Timing=string.Format("跟随 ×{0}  ·  {1} / {2} / {3}  ·  标称 {4}k",fps[2]-37,fps[8],fps[9],fps[10],32/fps[9]);
        s.Motion=Command(10,3)[2]==1 ? "Direct" : "Thread";
        var phase=Command(3,7);
        s.Phase=phase[2]==0?"关闭":"开启   "+BitConverter.ToUInt16(phase,5)+" μs";
        s.Link=Command(11,3)[2]==1?"开启":"关闭";
        s.Values=new Settings {Id=fps[2], U=fps[5], Slow=fps[6], Fast=fps[7],
            Lock=phase[2]==1, Lead=BitConverter.ToUInt16(phase,3), Tracking=Command(9,3)[2]==1,
            Direct=s.Motion=="Direct", Abs=s.Link=="开启"};
        if(s.Usb!=null) {
            s.Values.UsbLead=s.Usb[2];
            s.Values.Lock8=s.Beta4 && (s.Usb[27]&1)!=0;
            if(s.Usb[2]!=0) {
                var next=Command(50,30);
                ValidateUsb(next);
                s.FreshSof=Word(next,10)!=Word(s.Usb,10);
                s.FreshSpi=Word(next,12)!=Word(s.Usb,12);
                Check(next[2]==s.Usb[2],"有线设置已改变，请重新读取。");
                s.Usb=next;
            }
        }
        Check(s.Values.Lead<=499,"无线提前量越界。");
        Check(!save || (s.SameFeel(s.Record) && s.Values.MatchesRecord(s.Record)),"高级设置回读不符。");
        if(s.Supported) for(byte n=1;n<=3;n++) s.Debounce[n-1]=Transfer(n,1,5);
        if(sample && s.Live) { s.Sensor=Snapshot(s.Beta5?42:s.Beta4?34:26); s.SampleTime=DateTime.Now; }
        return s;
    }
}
}
