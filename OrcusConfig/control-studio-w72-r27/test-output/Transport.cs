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

}
}
