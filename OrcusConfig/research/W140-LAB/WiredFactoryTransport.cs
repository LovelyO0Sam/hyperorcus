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

namespace OrcusFactory140 {
internal sealed class WiredFactoryTransport : IWire {
    static readonly IntPtr INVALID_HANDLE = new IntPtr(-1);
    const int REPORT_BYTES = 65;

    IntPtr handle=INVALID_HANDLE;
    public string Identity { get; private set; }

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
        [DllImport("setupapi.dll", CharSet = CharSet.Unicode, SetLastError = true)] static extern IntPtr SetupDiGetClassDevsW(ref Guid g, string e, IntPtr p, uint f);
        [DllImport("setupapi.dll", SetLastError = true)] static extern bool SetupDiEnumDeviceInterfaces(IntPtr i, IntPtr d, ref Guid g, uint idx, ref SP_DEVICE_INTERFACE_DATA data);
        [DllImport("setupapi.dll", CharSet = CharSet.Unicode, SetLastError = true)] static extern bool SetupDiGetDeviceInterfaceDetailW(IntPtr i, ref SP_DEVICE_INTERFACE_DATA d, IntPtr det, uint sz, out uint req, IntPtr dd);
        [DllImport("setupapi.dll")] static extern bool SetupDiDestroyDeviceInfoList(IntPtr i);
        [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] static extern IntPtr CreateFileW(string n, uint a, uint s, IntPtr sec, uint d, uint f, IntPtr t);
    [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);

    internal static bool EnumerationExhausted(bool ok,int error){
        if(ok)return false;
        if(error==259)return true;
        throw new IOException("HID 接口枚举未完成（Windows 错误 "+error+"），未确认唯一设备。");
    }
    static List<string> Devices() {
        var list = new List<string>();
            Guid g;
            HidD_GetHidGuid(out g);
            IntPtr info = SetupDiGetClassDevsW(ref g, null, IntPtr.Zero, 0x12);
            Check(info != INVALID_HANDLE,"HID 枚举不可用，无法确认唯一设备。");
            try
            {
                for (uint i = 0; ; i++)
                {
                    var iface = new SP_DEVICE_INTERFACE_DATA { cbSize = (uint)Marshal.SizeOf(typeof(SP_DEVICE_INTERFACE_DATA)) };
                    bool okEnum=SetupDiEnumDeviceInterfaces(info, IntPtr.Zero, ref g, i, ref iface);
                    int enumerationError=okEnum?0:Marshal.GetLastWin32Error();
                    if(EnumerationExhausted(okEnum,enumerationError))break;
                    uint req;
                    SetupDiGetDeviceInterfaceDetailW(info, ref iface, IntPtr.Zero, 0, out req, IntPtr.Zero);
                    Check(req>=6&&req<=65536,"HID 接口详情大小不完整，未确认唯一设备。");
                    IntPtr mem = Marshal.AllocHGlobal((int)req);
                    try
                    {
                        Marshal.WriteInt32(mem, IntPtr.Size == 8 ? 8 : 6);
                        uint dummy;
                        Check(SetupDiGetDeviceInterfaceDetailW(info, ref iface, mem, req, out dummy, IntPtr.Zero),"HID 接口详情读取失败，未确认唯一设备。");
                        string path = Marshal.PtrToStringUni(new IntPtr(mem.ToInt64() + 4));
                        Check(!string.IsNullOrEmpty(path),"HID 接口路径无效，未确认唯一设备。");
                        string up = path.ToUpperInvariant();
                        if (!up.Contains("VID_37B0&PID_0042&MI_02")) continue;
                        IntPtr h = CreateFileW(path, 0, 3, IntPtr.Zero, 3, 0, IntPtr.Zero);
                        Check(h!=INVALID_HANDLE,"匹配的 ORCUS 接口无法打开，无法确认唯一设备。");
                        try
                        {
                            var attr = new HIDD_ATTRIBUTES { Size = (uint)Marshal.SizeOf(typeof(HIDD_ATTRIBUTES)) };
                            IntPtr pp;
                            Check(HidD_GetAttributes(h,ref attr)&&attr.VendorID==0x37B0&&attr.ProductID==0x0042,
                                  "匹配的 ORCUS 接口身份未确认。");
                            Check(HidD_GetPreparsedData(h,out pp)&&pp!=IntPtr.Zero,"匹配的 ORCUS 接口描述不可用。");
                            try {
                                HIDP_CAPS caps;
                                Check(HidP_GetCaps(pp,out caps)==0x00110000,"匹配的 ORCUS 接口能力读取失败。");
                                if(caps.FeatureLen==REPORT_BYTES&&caps.UsagePage==65535&&caps.Usage==0)list.Add(path);
                            } finally { HidD_FreePreparsedData(pp); }
                        }
                        finally { CloseHandle(h); }
                    }
                    finally { Marshal.FreeHGlobal(mem); }
                }
            }
            finally { SetupDiDestroyDeviceInfoList(info); }
        return list;
    }
    public WiredFactoryTransport() {
        var paths=Devices();
        Check(paths.Count==1,"请通过 USB 数据线连接唯一一只 ORCUS H20 8K（37B0:0042，MI_02）");
        Identity=paths[0];
        handle=CreateFileW(paths[0],0,3,IntPtr.Zero,3,0,IntPtr.Zero);
        Check(handle!=INVALID_HANDLE,"无法打开有线鼠标的诊断接口");
        // Re-check identity on the actual retained handle after enumeration.
        try {
            var attr=new HIDD_ATTRIBUTES{Size=(uint)Marshal.SizeOf(typeof(HIDD_ATTRIBUTES))};
            IntPtr pp;
            Check(HidD_GetAttributes(handle,ref attr)&&attr.VendorID==0x37B0&&attr.ProductID==0x0042,
                "设备已变化或不匹配");
            Check(HidD_GetPreparsedData(handle,out pp)&&pp!=IntPtr.Zero,"设备诊断接口描述不可用");
            bool ok;
            try {
                HIDP_CAPS caps;ok=HidP_GetCaps(pp,out caps)==0x00110000&&caps.FeatureLen==65&&caps.UsagePage==65535&&caps.Usage==0;
            } finally {HidD_FreePreparsedData(pp);}
            Check(ok,"诊断接口描述不匹配");
        } catch { Dispose();throw; }
    }
    public void Send(byte[] request) {
        FactoryWire.Validate(request);
        Check(handle!=INVALID_HANDLE,"接口已关闭");
        Check(HidD_SetFeature(handle,request,65),"原厂请求发送失败，请重新读取，不自动重试。");
    }
    public byte[] Read() {
        Check(handle!=INVALID_HANDLE,"接口已关闭");
        byte[] report=new byte[65];
        Check(HidD_GetFeature(handle,report,65),"原厂应答读取失败。");
        return report;
    }
    public void Dispose() {
        if(handle!=INVALID_HANDLE){CloseHandle(handle);handle=INVALID_HANDLE;}
    }
    static void Check(bool ok, string message) { if (!ok) throw new IOException(message); }

}
}



