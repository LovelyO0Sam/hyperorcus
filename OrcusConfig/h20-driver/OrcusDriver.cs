// ORCUS H20 8K Configuration Tool (unofficial, non-commercial research build)
// Layout follows the Endgame Gear OP1 8K v2 Configuration Tool reference UI.
// Protocol: CompX / LAMZU 37B0 HID feature page-command framing (65-byte report).
// W222 sensor configuration uses the private diagnostic page 8 (magic 0x7f58).
using System;
using System.Collections.Generic;
using System.Drawing;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Windows.Forms;

namespace OrcusH20Config {
    static class Native {
        [DllImport("hid.dll")] static extern void HidD_GetHidGuid(out Guid g);
        [DllImport("hid.dll", SetLastError = true)] static extern bool HidD_GetAttributes(IntPtr h, ref HIDD_ATTRIBUTES a);
        [DllImport("hid.dll", SetLastError = true)] static extern bool HidD_GetPreparsedData(IntPtr h, out IntPtr p);
        [DllImport("hid.dll")] static extern bool HidD_FreePreparsedData(IntPtr p);
        [DllImport("hid.dll")] static extern int HidP_GetCaps(IntPtr p, ref HIDP_CAPS c);
        [DllImport("hid.dll", SetLastError = true)] static extern bool HidD_SetFeature(IntPtr h, byte[] buf, uint len);
        [DllImport("hid.dll", SetLastError = true)] static extern bool HidD_GetFeature(IntPtr h, byte[] buf, uint len);
        [DllImport("setupapi.dll", CharSet = CharSet.Unicode, SetLastError = true)] static extern IntPtr SetupDiGetClassDevsW(ref Guid g, IntPtr e, IntPtr w, uint f);
        [DllImport("setupapi.dll", SetLastError = true)] static extern bool SetupDiEnumDeviceInterfaces(IntPtr s, IntPtr d, ref Guid g, uint i, ref SP_DEVICE_INTERFACE_DATA a);
        [DllImport("setupapi.dll", CharSet = CharSet.Unicode, SetLastError = true)] static extern bool SetupDiGetDeviceInterfaceDetailW(IntPtr s, ref SP_DEVICE_INTERFACE_DATA a, IntPtr b, uint n, out uint r, IntPtr d);
        [DllImport("setupapi.dll")] static extern bool SetupDiDestroyDeviceInfoList(IntPtr s);
        [DllImport("kernel32.dll", CharSet = CharSet.Unicode, SetLastError = true)] static extern IntPtr CreateFileW(string n, uint a, uint sh, IntPtr sa, uint c, uint fl, IntPtr t);
        [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);

        [StructLayout(LayoutKind.Sequential)]
        public struct GUID { public uint Data1; public ushort Data2, Data3; [MarshalAs(UnmanagedType.ByValArray, SizeConst = 8)] public byte[] Data4; }
        [StructLayout(LayoutKind.Sequential)]
        public struct HIDD_ATTRIBUTES { public uint Size; public ushort VendorID, ProductID, VersionNumber; }
        [StructLayout(LayoutKind.Sequential)]
        public struct SP_DEVICE_INTERFACE_DATA { public uint cbSize; public GUID InterfaceClassGuid; public uint Flags; public IntPtr Reserved; }
        [StructLayout(LayoutKind.Sequential)]
        public struct HIDP_CAPS {
            public ushort Usage, UsagePage, InputReportByteLength, OutputReportByteLength, FeatureReportByteLength;
            [MarshalAs(UnmanagedType.ByValArray, SizeConst = 17)] public ushort[] Reserved;
            public ushort NumberLinkCollectionNodes;
            public ushort NumberInputButtonCaps, NumberInputValueCaps, NumberInputDataIndices;
            public ushort NumberOutputButtonCaps, NumberOutputValueCaps, NumberOutputDataIndices;
            public ushort NumberFeatureButtonCaps, NumberFeatureValueCaps, NumberFeatureDataIndices;
        }

        static readonly IntPtr Invalid = new IntPtr(-1);

        public static List<string> FindConfigPaths(int pid) {
            var outp = new List<string>();
            Guid g; HidD_GetHidGuid(out g);
            IntPtr info = SetupDiGetClassDevsW(ref g, IntPtr.Zero, IntPtr.Zero, 0x12);
            if (info == Invalid) return outp;
            try {
                uint i = 0;
                while (true) {
                    var iface = new SP_DEVICE_INTERFACE_DATA();
                    iface.cbSize = (uint)Marshal.SizeOf(typeof(SP_DEVICE_INTERFACE_DATA));
                    if (!SetupDiEnumDeviceInterfaces(info, IntPtr.Zero, ref g, i, ref iface)) break;
                    i++;
                    uint req;
                    SetupDiGetDeviceInterfaceDetailW(info, ref iface, IntPtr.Zero, 0, out req, IntPtr.Zero);
                    if (req < 6 || req > 65536) continue;
                    IntPtr buf = Marshal.AllocHGlobal((int)req);
                    try {
                        Marshal.WriteInt32(buf, 0, 8);
                        if (!SetupDiGetDeviceInterfaceDetailW(info, ref iface, buf, req, out req, IntPtr.Zero)) continue;
                        string path = Marshal.PtrToStringUni(new IntPtr(buf.ToInt64() + 4));
                        string upper = path.ToUpperInvariant();
                        string tag = "VID_37B0&PID_" + pid.ToString("X4") + "&MI_02";
                        if (upper.IndexOf(tag) < 0) continue;
                        IntPtr h = CreateFileW(path, 0, 3, IntPtr.Zero, 3, 0, IntPtr.Zero);
                        if (h == Invalid) continue;
                        try {
                            var attr = new HIDD_ATTRIBUTES(); attr.Size = (uint)Marshal.SizeOf(typeof(HIDD_ATTRIBUTES));
                            IntPtr pp;
                            if (HidD_GetAttributes(h, ref attr) && attr.VendorID == 0x37B0 && attr.ProductID == pid && HidD_GetPreparsedData(h, out pp)) {
                                var caps = new HIDP_CAPS();
                                int r = HidP_GetCaps(pp, ref caps);
                                HidD_FreePreparsedData(pp);
                                if (r == 0x00110000 && caps.UsagePage == 0xFFFF && caps.Usage == 0 && caps.FeatureReportByteLength == 65)
                                    outp.Add(path);
                            }
                        } finally { CloseHandle(h); }
                    } finally { Marshal.FreeHGlobal(buf); }
                }
            } finally { SetupDiDestroyDeviceInfoList(info); }
            return outp;
        }

        public static IntPtr Open(string path) { return CreateFileW(path, 0, 3, IntPtr.Zero, 3, 0, IntPtr.Zero); }
        public static bool SetFeature(IntPtr h, byte[] b) { return HidD_SetFeature(h, b, 65); }
        public static bool GetFeature(IntPtr h, byte[] b) { return HidD_GetFeature(h, b, 65); }
        public static bool IsValid(IntPtr h) { return h != Invalid && h != IntPtr.Zero; }
        public static void Close(IntPtr h) { if (IsValid(h)) CloseHandle(h); }
    }

    sealed class DeviceError : Exception {
        public readonly int Status;
        public DeviceError(string m, int status) : base(m) { Status = status; }
    }

    sealed partial class SensorCfg {
        public bool Supported;
        public int Schema, Flags, FpsId, FpsHz, MaxCpi, Mode, Status;
        public bool HasSmooth, Extended, VerifyTiming, PulseControl;
        public int HighDpi, Deadzone;
        public string LockState {
            get {
                if (Mode == 3) return "SPI 接管中";
                if (Mode == 2) return "异常停止 (0x" + Status.ToString("X2") + ")";
                if (Mode != 0) return "模式 " + Mode;
                if (R1) return "空闲";
                return SensorLockEnabled ? "允许接管，当前空闲" : "已关闭";
            }
        }
        public bool ForceFps { get { return (Flags & 2) != 0; } }
        public int DownshiftMode { get { return (Flags >> 2) & 3; } }
        public bool SensorLockEnabled { get { return (Flags & 0x10) == 0; } }
        public int SmoothMode { get { return (Flags >> 5) & 1; } }
        public bool NoWriteControl { get { return Schema >= 0x022A; } }
    }

    sealed class StatusData {
        public int Profile = 1;
        public int FwMajor = 1, FwMinor = 10;
        public bool HasFw, ProfileOk, ActiveOk;
        public int PollingCode = 0x80, PollingHz = 8000;
        public bool PollOk;
        public int DebounceMs = 4;
        public bool HasDebounce;
        public int ActiveStage = 1;
        public List<int[]> Stages = new List<int[]>();
        public bool HasDpi;
        public int AngleSnap, MotionSync, Ripple, Hyper, DpiXY, Tracking;
        public bool AngleOk, MotionOk, RippleOk, XYOk, TrackingOk;
        public int AngleTune;
        public bool AngleTuneOk;
        public int LodCode = 0x13;
        public bool LodOk;
        public int SleepSeconds = 60;
        public bool Connected;
        public bool Receiver;
        public SensorCfg Cfg = new SensorCfg();
        public string DpiError = "";
    }

    sealed partial class OrcusDevice : IDisposable {
        IntPtr handle = IntPtr.Zero;
        public bool Receiver;
        public string Path = "";
        public StatusData Last = new StatusData();
        static readonly int[] FpsPresets = new int[] { 8000, 9000, 10000, 11000, 12000, 13000, 14000, 15000, 16000, 17000, 18000, 19000, 20000 };

        public bool IsOpen { get { return Native.IsValid(handle); } }
        int Target { get { return Receiver ? 2 : 0; } }

        public void Dispose() { Native.Close(handle); handle = IntPtr.Zero; lastSchema = 0; }

        public bool Open() {
            var wired = Native.FindConfigPaths(0x0042);
            Receiver = false;
            if (wired.Count == 0) {
                var recv = Native.FindConfigPaths(0x0036);
                if (recv.Count > 0) { wired = recv; Receiver = true; }
            }
            if (wired.Count == 0) return false;
            Path = wired[0];
            handle = Native.Open(Path);
            return Native.IsValid(handle);
        }

        static void Put(byte[] b, int off, int v) { b[off] = (byte)(v & 0xFF); }

        byte[] Request(int page, int cmd, int length, params int[] args) {
            byte[] q = new byte[65];
            q[0] = 0; q[3] = (byte)Target; q[4] = (byte)length; q[5] = (byte)page; q[6] = (byte)cmd;
            for (int i = 0; i < args.Length && 7 + i < 65; i++) q[7 + i] = (byte)args[i];
            return q;
        }
        byte[] RequestRaw(int page, int cmd, byte[] data) {
            byte[] q = new byte[65];
            q[0] = 0; q[3] = (byte)Target; q[4] = (byte)data.Length; q[5] = (byte)page; q[6] = (byte)cmd;
            Array.Copy(data, 0, q, 7, Math.Min(data.Length, 58));
            return q;
        }

        // Stock reply may start at index 0 or 1 (report-id padding varies by transport).
        static int ReplyOffset(byte[] r) { return r[0] == 0 ? 1 : 0; }

        byte[] ExchangePayload(byte[] req, bool strict, int attempts = 8) {
            if (!IsOpen) throw new DeviceError("设备未连接", 0);
            byte[] r = new byte[65];
            int last = 0;
            for (int a = 0; a < attempts; a++) {
                Array.Clear(r, 0, r.Length);
                if (!Native.SetFeature(handle, req)) throw new DeviceError("HidD_SetFeature 失败", 0);
                for (int poll = 0; poll < 6; poll++) {
                    Thread.Sleep(poll == 0 ? 18 : 12);
                    Array.Clear(r, 0, r.Length);
                    if (!Native.GetFeature(handle, r)) throw new DeviceError("HidD_GetFeature 失败", 0);
                    int p = ReplyOffset(r);
                    last = r[p];
                    if (strict && last == 0xA1 && (r[p + 4] != req[5] || r[p + 5] != req[6])) continue;
                    if (last == 0xA1) {
                        int count = r[p + 3];
                        if (count > 58) count = 58;
                        byte[] payload = new byte[count];
                        Array.Copy(r, p + 6, payload, 0, count);
                        return payload;
                    }
                    if (last == 0xA2 || last == 0xA3) throw new DeviceError("设备拒绝 (0x" + last.ToString("X2") + ")", last);
                    if (last == 0xA0) continue;
                    if (last != 0x00 && last != 0xA4) throw new DeviceError("未知状态 0x" + last.ToString("X2"), last);
                }
            }
            throw new DeviceError("无响应 (last 0x" + last.ToString("X2") + ")", last);
        }

        byte[] Read(int page, int cmd, int length, params int[] args) {
            return ExchangePayload(Request(page, cmd, length, args), true);
        }

        void Write(int page, int cmd, params int[] args) {
            ExchangePayload(Request(page, cmd, args.Length, args), false);
            Thread.Sleep(35);
        }
        void WriteRaw(int page, int cmd, byte[] data) {
            ExchangePayload(RequestRaw(page, cmd, data), false);
            Thread.Sleep(35);
        }

        // ---------- W222 private diagnostic/config page ----------
        // Frame layout matches w167_diag.request(): report id byte 0, q[4]=8, q[5]=1,
        // q[6]=0x96(GET)/0x16(SET), q[8]=0x7a, nonce q[9..12], magic q[13..14].
        // W229: relayed page-8 SET declares 16 bytes. The receiver relay scans
        // q[4] bytes and trims trailing zeroes; length 8 dropped q[15..16].
        public static byte[] DiagRequest(int target, int page, bool set, byte[] payload, int nonce, bool longWirelessSet) {
            byte[] q = new byte[65];
            q[3] = (byte)target;
            q[4] = (byte)(longWirelessSet ? 16 : 8);
            q[5] = 1; q[6] = (byte)(set ? 0x16 : 0x96); q[8] = 0x7a;
            q[9] = (byte)nonce; q[10] = (byte)(nonce >> 8); q[11] = (byte)(nonce >> 16); q[12] = (byte)(nonce >> 24);
            int magic = 0x7f50 + page;
            q[13] = (byte)magic; q[14] = (byte)(magic >> 8);
            if (payload != null) Array.Copy(payload, 0, q, 15, Math.Min(payload.Length, 40));
            return q;
        }
        int lastSchema;
        int[] Diag(int page, bool set, byte[] payload) {
            if (!IsOpen) throw new DeviceError("设备未连接", 0);
            int nonce = 0;
            var rng = new Random();
            while (nonce == 0) nonce = rng.Next(1, int.MaxValue);
            nonce |= 1; // keep the low nonce byte nonzero for the relay trim
            bool longWirelessSet = set && Receiver && payload != null && payload.Length > 0;
            if (longWirelessSet && lastSchema < 0x0229)
                throw new DeviceError("无线修改传感器配置需要 W229 或更高鼠标固件，请先更新鼠标固件", 0);
            byte[] q = DiagRequest(Target, page, set, payload, nonce, longWirelessSet);
            if (!Native.SetFeature(handle, q)) throw new DeviceError("诊断命令发送失败", 0);
            byte[] a = new byte[65];
            for (int i = 0; i < 16; i++) {
                Thread.Sleep(25);
                Array.Clear(a, 0, a.Length);
                if (!Native.GetFeature(handle, a)) throw new DeviceError("诊断读取失败", 0);
                for (int s = 0; s <= 1; s++) {
                    int st = a[s];
                    if (st != 0xA0 && st != 0xA1 && st != 0xA3 && !(Receiver && st == 2)) continue;
                    if (a[s + 2] != Target || a[s + 4] != 1) continue;
                    if (a[s + 5] != q[6] || a[s + 7] != 0x7a) continue;
                    if (a[s + 8] != q[9] || a[s + 9] != q[10] || a[s + 10] != q[11] || a[s + 11] != q[12]) continue;
                    if (a[s + 12] != q[13] || a[s + 13] != q[14]) continue;
                    if (st == 0xA3) throw new DeviceError("固件拒绝诊断命令 (0xA3)", 0xA3);
                    int want = set ? 10 : 58;
                    if (a[s + 3] != want) continue;
                    int schema = a[s + 14] | (a[s + 15] << 8);
                    if (schema != 0x0225 && schema != 0x0226 && schema != 0x0227 && schema != 0x0228 && schema != 0x0229 && schema != 0x022A && schema != 0x022B && schema != 0x022C && schema != 0x022D && !SensorCfg.IsR1(schema)) throw new DeviceError("未知传感器协议 0x" + schema.ToString("X4") + "，已禁止写入", 0);
                    if (lastSchema != 0 && schema != lastSchema) throw new DeviceError("设备协议已变化，请重新读取", 0);
                    lastSchema = schema;
                    int[] w = new int[12];
                    for (int k = 0; k < 12; k++) {
                        int o = s + 16 + k * 4;
                        w[k] = a[o] | (a[o + 1] << 8) | (a[o + 2] << 16) | (a[o + 3] << 24);
                    }
                    return w;
                }
            }
            throw new DeviceError("诊断命令超时", 0);
        }

        internal void StartBoundaryProbe(int selector) {
            if (Receiver || (lastSchema != 0x022B && lastSchema != 0x022C && lastSchema != 0x022D)) throw new InvalidOperationException("需要有线 W231–W233");
            if (selector < 0 || selector > 3) throw new ArgumentOutOfRangeException("selector");
            Diag(11, true, lastSchema == 0x022D ? new byte[]{(byte)selector} : null);
        }

        internal int[] PulseCounters(int page) {
            if (Receiver || (page != 3 && page != 4 && page != 7)) throw new InvalidOperationException();
            return Diag(page, false, null);
        }

        public SensorCfg ReadSensorCfg() {
            var c = new SensorCfg();
            try {
                int[] w = Diag(8, false, null);
                c.Supported = true;
                c.Schema = lastSchema;
                if (c.R1) {
                    c=SensorCfg.ParseR1(lastSchema,w);
                    if (lastSchema==0x234) c.SetLegacy(R1LegacyWord());
                    return c;
                }
                c.Flags = w[0] & 0xFF;
                c.PulseControl = lastSchema >= 0x0228;
                c.VerifyTiming = lastSchema >= 0x0227;
                c.Extended = lastSchema >= 0x0226;
                c.HasSmooth = c.Extended;
                c.FpsId = (w[0] >> 8) & 15;
                c.HighDpi = c.Extended ? (w[0] >> 12) & 15 : 0;
                c.Deadzone = c.Extended ? c.Flags >> 6 : 0;
                if (c.FpsId > 12 || c.HighDpi > 4 || c.Deadzone > 2 || c.DownshiftMode == 3)
                    throw new InvalidDataException("传感器配置值异常，已禁止写入");
                c.Mode = (w[0] >> 16) & 0xFF;
                c.Status = (w[0] >> 24) & 0xFF;
                c.FpsHz = w[1];
                c.MaxCpi = w[2];

            } catch (DeviceError ex) {
                c.Supported = false;
                if (ex.Status != 0xA3 || lastSchema != 0) throw;
            }
            Last.Cfg = c;
            return c;
        }

        public void WriteSensorCfg(int flags, int fpsId) {
            if (SensorCfg.IsR1(lastSchema)) throw new InvalidOperationException();
            int mask = Last.Cfg.Extended ? 255 : 63;
            Diag(8, true, new byte[] { (byte)(flags & mask), (byte)(fpsId & 0xFF) });
            SensorCfg after = ReadSensorCfg();
            if (!after.Supported || after.Flags != (flags & mask) || (after.FpsId | after.HighDpi << 4) != fpsId)
                throw new DeviceError("传感器配置读回不符", 0);
        }

        public void SensorStop() {
            Diag(9, true, null);
            Thread.Sleep(SensorCfg.IsR1(lastSchema) ? 250 : 140);
        }

        // Retryable arm statuses: 0x13 not-ready, 0x16 SPI
        // BUSY occupied (W293+; transient stock write),
        // 0x17. 0x14/0x15 sync failure stops immediately.
        public void SensorArm() {
            // CFG190: central arm refusal. Every call
            // site already refuses the all-mode hang/
            // jump fault schemas (CFG187-189), but the
            // arm primitive itself did not: a future
            // call site forgetting the check would
            // hang/jump the mouse. Refuse here too,
            // before any Diag(10) write; SensorStop
            // stays available for disarming.
            if (lastSchema == 0x249 ||
                (lastSchema >= 0x255 && lastSchema <= 0x257))
                throw new DeviceError(lastSchema == 0x249 ?
                    "W261 启用 SensorLock 即死机（全模式），已拒绝接管，请升级 W293。" :
                    "W273/W274/W276 合并分支误编码跳野（全模式），已拒绝接管，请升级 W293。", 0);
            Exception last = null;
            for (int i = 0; i < 5; i++) {
                try { Diag(10, true, null); Thread.Sleep(180); return; }
                catch (DeviceError ex) {
                    last = ex;
                    SensorCfg current = ReadSensorCfg();
                    if (!current.Supported || current.Mode != 0 || (current.R1 && current.Status != 0x13 && current.Status != 0x16 && current.Status != 0x17) || current.Status == 0x14 || current.Status == 0x15)
                        throw new DeviceError("接管失败或状态不确定，停止重试。状态 0x" + current.Status.ToString("X2"), ex.Status);
                    Thread.Sleep(80 + i * 60);
                }
            }
            throw last != null ? last : new DeviceError("SensorLock 启动失败", 0);
        }

        // ---------- Settings ----------
        public StatusData ReadStatus() {
            var s = new StatusData();
            s.Connected = IsOpen; s.Receiver = Receiver;
            byte[] fw = null;
            try { fw = Read(0, 0x81, 0x10); } catch { }
            if (fw != null && fw.Length >= 4) {
                s.HasFw = true;
                if (fw[1] > 0 && fw[1] <= 9) { s.FwMajor = fw[1]; s.FwMinor = fw[2]; }
                else { s.FwMajor = fw[2] > 0x20 ? fw[2] : 1; s.FwMinor = fw[3] <= 0x20 ? fw[3] : 10; }
            }
            try {
                byte[] ap = Read(0, 0x85, 1);
                if (ap.Length >= 1 && ap[0] >= 1 && ap[0] <= 5) { s.Profile = ap[0]; s.ProfileOk = true; }
            } catch { }
            try {
                byte[] p = Read(1, 0x80, 2, s.Profile);
                if (p.Length >= 2) { s.PollingCode = p[1]; s.PollingHz = CodeToHz(p[1]); s.PollOk = s.PollingHz != 0; }
            } catch { }
            try {
                byte[] p = Read(0, 0x88, 2, s.Profile);
                if (p.Length >= 2) { s.DebounceMs = p[1]; s.HasDebounce = true; }
            } catch { }
            try {
                byte[] p = Read(1, 0x81, 10, s.Profile, 6);
                if (p.Length >= 2) {
                    int n = p[1]; s.Stages.Clear();
                    for (int i = 0; i < n && 2 + i * 4 + 3 < p.Length; i++) {
                        int x = (p[2 + i * 4] << 8) | p[3 + i * 4];
                        int y = (p[2 + i * 4 + 2] << 8) | p[2 + i * 4 + 3];
                        s.Stages.Add(new int[] { x, y });
                    }
                    s.HasDpi = n >= 1 && n <= 5 && s.Stages.Count == n;
                    if (!s.HasDpi) s.DpiError = "count=" + n + " len=" + p.Length;
                } else s.DpiError = "short len=" + p.Length;
            } catch (Exception ex) { s.DpiError = ex.Message; }
            try {
                byte[] p = Read(1, 0x82, 2, s.Profile);
                if (p.Length >= 2 && p[1] >= 1 && p[1] <= s.Stages.Count) { s.ActiveStage = p[1]; s.ActiveOk = true; }
            } catch { }
            try { s.AngleSnap = Flag(1, 0x04, s.Profile); s.AngleOk = true; } catch { }
            try { s.MotionSync = Flag(1, 0x09, s.Profile); s.MotionOk = true; } catch { }
            try { s.Ripple = Flag(1, 0x0A, s.Profile); s.RippleOk = true; } catch { }
            try { s.Hyper = Flag(1, 0x0B, s.Profile); } catch { }
            try { s.DpiXY = Flag(1, 0x0D, s.Profile); s.XYOk = true; } catch { }
            try { s.Tracking = Flag(1, 0x13, s.Profile); s.TrackingOk = true; } catch { }
            try {
                byte[] p = Read(1, 0x94, 2, s.Profile);
                if (p.Length >= 2) { int v = p[1]; s.AngleTune = v > 127 ? v - 256 : v; s.AngleTuneOk = true; }
            } catch { }
            try {
                byte[] p = Read(1, 0x88, 2, s.Profile);
                if (p.Length >= 2) { s.LodCode = p[1]; s.LodOk = true; }
            } catch { }
            try {
                byte[] p = Read(0, 0x87, 3, s.Profile);
                if (p.Length >= 3) s.SleepSeconds = (p[1] << 8) | p[2];
            } catch { }
            if (s.ActiveStage < 1 || s.ActiveStage > Math.Max(1, s.Stages.Count)) s.ActiveStage = 1;
            Last = s;
            return s;
        }

        int Flag(int page, int cmd, int profile) {
            // Read commands are cmd|0x80; sending the bare cmd performs a SET with 0
            // and cleared the flag on every status refresh (Tracking always read back off).
            byte[] p = Read(page, cmd | 0x80, 2, profile);
            return DecodeFlag(p);
        }
        public static int DecodeFlag(byte[] p) {
            if (p == null || p.Length < 2 || p[1] > 1) throw new InvalidDataException("开关回复无效");
            return p[1];
        }

        public static int HzToCode(int hz) {
            switch (hz) {
                case 125: return 0x08; case 250: return 0x04; case 500: return 0x02; case 1000: return 0x01;
                case 2000: return 0x20; case 4000: return 0x40; case 8000: return 0x80;
            }
            return 0x80;
        }
        public static int CodeToHz(int code) {
            switch (code) {
                case 0x08: return 125; case 0x04: return 250; case 0x02: return 500; case 0x01: case 0x10: return 1000;
                case 0x20: return 2000; case 0x40: return 4000; case 0x80: return 8000;
            }
            return 0;
        }
        public static int FpsIdToHz(int id) { return id >= 0 && id < FpsPresets.Length ? FpsPresets[id] : 8000; }

        public void WritePolling(int profile, int hz) {
            int code = HzToCode(hz);
            Write(1, 0x00, profile, code);
            byte[] p = Read(1, 0x80, 2, profile);
            if (p.Length < 2 || (p[1] != code && !(hz == 1000 && (p[1] == 0x10 || p[1] == 0x01)))) {
                if (hz == 1000 && code == 0x01) { Write(1, 0x00, profile, 0x10); p = Read(1, 0x80, 2, profile); }
                if (p.Length < 2 || (p[1] != code && !(hz == 1000 && (p[1] == 0x10 || p[1] == 0x01))))
                    throw new DeviceError("回报率读回不符", 0);
            }
        }
        public void WriteDebounce(int profile, int ms) {
            Write(0, 0x08, profile, ms & 0xFF);
            byte[] p = Read(0, 0x88, 2, profile);
            if (p.Length < 2 || p[1] != ms) throw new DeviceError("消抖时间读回不符", 0);
        }
        public void WriteFlag(int page, int cmd, int profile, bool on) {
            Write(page, cmd, profile, on ? 1 : 0);
            byte[] p = Read(page, cmd | 0x80, 2, profile);
            if (DecodeFlag(p) != (on ? 1 : 0)) throw new DeviceError("开关读回不符", 0);
        }
        public void WriteLod(int profile, int code) {
            Write(1, 0x08, profile, code & 0xFF);
            byte[] p = Read(1, 0x88, 2, profile);
            if (p.Length < 2 || p[1] != (code & 0xFF)) throw new DeviceError("LOD 读回不符", 0);
        }
        public void WriteAngle(int profile, int deg) {
            if (deg < -30) deg = -30; if (deg > 30) deg = 30;
            int enc = deg & 0xFF;
            Write(1, 0x14, profile, enc);
            byte[] p = Read(1, 0x94, 2, profile);
            if (p.Length < 2) throw new DeviceError("角度读回失败", 0);
            int got = p[1] > 127 ? p[1] - 256 : p[1];
            if (got != deg) throw new DeviceError("角度读回不符", 0);
        }
        public void WriteDpi(int profile, List<int[]> stages, int active) {
            if (stages.Count < 1 || stages.Count > 5) throw new DeviceError("DPI 档位数量无效", 0);
            byte[] data = new byte[26];
            data[0] = (byte)profile; data[1] = (byte)stages.Count;
            for (int i = 0; i < stages.Count; i++) {
                data[2 + i * 4] = (byte)((stages[i][0] >> 8) & 0xFF);
                data[3 + i * 4] = (byte)(stages[i][0] & 0xFF);
                data[4 + i * 4] = (byte)((stages[i][1] >> 8) & 0xFF);
                data[5 + i * 4] = (byte)(stages[i][1] & 0xFF);
            }
            WriteRaw(1, 0x01, data);
            byte[] p = Read(1, 0x81, 10, profile, 6);
            if (p.Length < 2 || p[1] != stages.Count) throw new DeviceError("DPI 档位读回不符", 0);
            for (int i = 0; i < stages.Count; i++) {
                int o = 2 + i * 4;
                if (o + 3 >= p.Length) throw new DeviceError("DPI 读回长度不足", 0);
                int x = (p[o] << 8) | p[o + 1], y = (p[o + 2] << 8) | p[o + 3];
                if (x != stages[i][0] || y != stages[i][1]) throw new DeviceError("DPI 数值读回不符", 0);
            }
            Write(1, 0x02, profile, active);
            byte[] a = Read(1, 0x82, 2, profile);
            if (a.Length < 2 || a[1] != active) throw new DeviceError("当前 DPI 档位读回不符", 0);
        }
        public bool FactoryReset() {
            try {
                int profile = Last.Profile;
                if (!Last.ProfileOk || profile < 1 || profile > 5) return false;
                if (ReadSensorCfg().Supported) {
                    SensorStop();
                    if (ReadSensorCfg().Mode != 0) return false;
                }
                WriteRaw(0, 0x0D, new byte[] { (byte)profile });
                return true;
            } catch { return false; }
        }
    }

    static class Theme {
        public static readonly Color Bg = SystemColors.Control;
        public static readonly Color Card = SystemColors.Control;
        public static readonly Color Text = Color.FromArgb(20, 20, 20);
        public static readonly Color Muted = Color.FromArgb(90, 90, 90);
        public static readonly Color Accent = Color.FromArgb(0, 102, 204);
        public static readonly Color Warn = Color.FromArgb(190, 30, 30);
        public static readonly Color Ok = Color.FromArgb(20, 130, 60);
        public static readonly Color[] CpiColors = new Color[] {
            Color.FromArgb(45, 85, 230), Color.FromArgb(30, 200, 75), Color.FromArgb(245, 235, 35),
            Color.FromArgb(230, 30, 35), Color.FromArgb(160, 80, 220)
        };
    }

    sealed partial class DriverForm : Form {
        const int MaxLevels = 5;
        readonly OrcusDevice dev = new OrcusDevice();
        StatusData st = new StatusData();
        bool loading, dirty, canWrite, preview, restoringPreset;
        ComboBox cboDead, cboHigh;
        int uiProfile = 1, initialLodIndex = -1;
        readonly int[] cpiLevels = new int[] { 400, 800, 1600, 3200, 6400 };
        readonly int[] cpiYLevels = new int[] { 400, 800, 1600, 3200, 6400 };
        int activeCpi = 1;
        int maxCpi = 40000;

        Label lblFw, lblSw, lblStatus, lblCfgInfo;
        Button btnFactory, btnApply, btnReload, btnTiming;
        Label lblTiming;
        CheckBox chkSham;
        Button btnStudy;
        TabControl tabs;
        ComboBox cboPolling, cboLod, cboLevels, cboDownshift, cboSmoothing, cboSmoothFix, cboFps;
        CheckBox chkAngle, chkXY, chkMotion, chkForceFps, chkSensorLock, chkTracking;
        Panel[] swatch = new Panel[MaxLevels];
        TextBox[] txtCpiX = new TextBox[MaxLevels], txtCpiY = new TextBox[MaxLevels];
        TrackBar[] trkCpiX = new TrackBar[MaxLevels], trkCpiY = new TrackBar[MaxLevels];
        RadioButton[] radCpi = new RadioButton[MaxLevels];
        TrackBar trkAngle; TextBox txtAngle;
        TrackBar[] trkMulti = new TrackBar[5]; TextBox[] txtMulti = new TextBox[5];
        ComboBox[] cboSpdt = new ComboBox[2];
        readonly string[] spdtNames = new string[] { "GX Speed Mode", "SPDT Safe", "Off" };
        readonly int[] spdtMs = new int[] { 0, 2, 4 };
        static readonly int[] pollRates = new int[] { 8000, 4000, 2000, 1000, 500, 250, 125 };
        static readonly string[] lodNames = new string[] { "0.7mm", "1.0mm", "1.3mm", "1.5mm", "1.7mm" };
        static readonly int[] lodCodes = new int[] { 0x87, 0x01, 0x13, 0x15, 0x17 };
        readonly ToolTip tip = new ToolTip();

        public DriverForm(string demo) {
            Text = "ORCUS H20 8K Configuration Tool";
            Font = new Font("Segoe UI", 9F, FontStyle.Regular);
            AutoScaleMode = AutoScaleMode.None;
            ClientSize = new Size(706, 656);
            FormBorderStyle = FormBorderStyle.FixedSingle;
            MaximizeBox = false;
            StartPosition = FormStartPosition.CenterScreen;
            BackColor = Theme.Bg;
            DoubleBuffered = true;
            FormClosed += delegate { dev.Dispose(); };
            BuildUi();
            if (demo != null) LoadDemo(demo); else LoadFromDevice();
            InitAutoRecovery(demo == null);
        }

        static Label LabelAt(Control p, string text, int x, int y, int w, int h) {
            var l = new Label();
            l.Text = text; l.BackColor = Color.Transparent; l.ForeColor = Theme.Text;
            l.TextAlign = ContentAlignment.MiddleLeft; l.UseMnemonic = false;
            l.SetBounds(x, y, w, h);
            p.Controls.Add(l);
            return l;
        }
        static GroupBox GroupAt(Control p, string text, int x, int y, int w, int h) {
            var g = new GroupBox();
            g.Text = text; g.ForeColor = Theme.Text; g.BackColor = Theme.Bg;
            g.SetBounds(x, y, w, h);
            p.Controls.Add(g);
            return g;
        }
        static Button ButtonAt(Control p, string text, int x, int y, int w, int h) {
            var b = new Button();
            b.Text = text; b.FlatStyle = FlatStyle.System;
            b.SetBounds(x, y, w, h);
            p.Controls.Add(b);
            return b;
        }
        static ComboBox ComboAt(Control p, int x, int y, int w, int h) {
            var c = new ComboBox();
            c.DropDownStyle = ComboBoxStyle.DropDownList;
            c.SetBounds(x, y, w, h);
            p.Controls.Add(c);
            return c;
        }
        static CheckBox CheckAt(Control p, string text, int x, int y, int w, int h) {
            var c = new CheckBox();
            c.Text = text; c.AutoSize = false; c.UseVisualStyleBackColor = true;
            c.SetBounds(x, y, w, h);
            p.Controls.Add(c);
            return c;
        }
        static TextBox TextAt(Control p, int x, int y, int w, int h) {
            var t = new TextBox();
            t.TextAlign = HorizontalAlignment.Center;
            t.SetBounds(x, y, w, h);
            p.Controls.Add(t);
            return t;
        }
        static TrackBar TrackAt(Control p, int x, int y, int w, int h, int min, int max, int val) {
            var t = new TrackBar();
            t.AutoSize = false; t.TickStyle = TickStyle.None; t.Minimum = min; t.Maximum = max; t.Value = val;
            t.BackColor = Theme.Bg; t.SetBounds(x, y, w, h);
            p.Controls.Add(t);
            return t;
        }

        void BuildUi() {
            var info = GroupAt(this, "Info", 16, 12, 674, 100);
            lblFw = LabelAt(info, "Firmware Version :", 12, 16, 250, 20);
            lblSw = LabelAt(info, "Software Version : V1.48", 12, 44, 250, 20);
            btnFactory = ButtonAt(info, "Factory Reset", 566, 60, 96, 25);
            btnFactory.Click += delegate { FactoryReset(); };
            btnReload = ButtonAt(info, "重新读取", 462, 60, 96, 25);
            btnReload.Click += delegate { LoadFromDevice(); };

            tabs = new TabControl();
            tabs.SetBounds(16, 118, 674, 478);
            tabs.Font = new Font("Segoe UI", 9F, FontStyle.Regular);
            this.Controls.Add(tabs);
            var tabBasic = new TabPage("Basic"); tabBasic.BackColor = Theme.Bg;
            var tabAdv = new TabPage("Advanced Sensor"); tabAdv.BackColor = Theme.Bg;
            var tabBtn = new TabPage("Buttons"); tabBtn.BackColor = Theme.Bg;
            tabs.TabPages.AddRange(new TabPage[] { tabBasic, tabAdv, tabBtn, BuildRadio(), BuildR1() });

            BuildBasic(tabBasic);
            BuildAdvanced(tabAdv);
            BuildButtons(tabBtn);

            btnApply = ButtonAt(this, "APPLY", 604, 615, 82, 26);
            btnApply.Enabled = false;
            btnApply.Click += delegate { ApplyAll(); };
            lblStatus = LabelAt(this, "就绪", 18, 614, 570, 26);
            lblStatus.ForeColor = Theme.Muted;
        }

        void BuildBasic(TabPage p) {
            LabelAt(p, "Polling Rate", 58, 24, 90, 20);
            cboPolling = ComboAt(p, 145, 22, 106, 22);
            foreach (int hz in pollRates) cboPolling.Items.Add(hz + "Hz");
            cboPolling.SelectedIndexChanged += delegate {
                if (!loading && cboPolling.SelectedIndex >= 0) {
                    if (pollRates[cboPolling.SelectedIndex] != 8000) chkSensorLock.Checked = false;
                    UpdateSensorAvailability();
                }
                MarkDirty();
            };

            chkAngle = CheckAt(p, "Angle Snapping", 356, 23, 130, 20);
            chkAngle.CheckedChanged += delegate { MarkDirty(); };

            LabelAt(p, "LOD", 58, 58, 50, 20);
            cboLod = ComboAt(p, 145, 56, 96, 22);
            foreach (string s in lodNames) cboLod.Items.Add(s);
            cboLod.SelectedIndexChanged += delegate { MarkDirty(); };

            LabelAt(p, "CPI Levels", 282, 58, 80, 20);
            cboLevels = ComboAt(p, 370, 56, 54, 22);
            for (int i = 1; i <= MaxLevels; i++) cboLevels.Items.Add(i.ToString());
            cboLevels.SelectedIndexChanged += delegate {
                int n = cboLevels.SelectedIndex + 1;
                UpdateCpiRows(n);
                MarkDirty();
            };

            chkXY = CheckAt(p, "X/Y Settings", 480, 57, 120, 20);
            chkXY.CheckedChanged += delegate {
                bool xy = chkXY.Checked;
                for (int i = 0; i < MaxLevels; i++) {
                    trkCpiY[i].Enabled = xy && trkCpiX[i].Enabled; txtCpiY[i].Enabled = xy && txtCpiX[i].Enabled;
                    if (!xy) { cpiYLevels[i] = cpiLevels[i]; trkCpiY[i].Value = DpiToSlider(cpiLevels[i]); txtCpiY[i].Text = cpiLevels[i].ToString(); }
                }
                MarkDirty();
            };

            for (int i = 0; i < MaxLevels; i++) {
                int row = i;
                int y = 92 + i * 70;
                radCpi[i] = new RadioButton();
                radCpi[i].SetBounds(44, y + 2, 18, 18);
                p.Controls.Add(radCpi[i]);
                radCpi[i].CheckedChanged += delegate { if (radCpi[row].Checked) { activeCpi = row + 1; MarkDirty(); } };

                swatch[i] = new Panel();
                swatch[i].BackColor = Theme.CpiColors[i];
                swatch[i].SetBounds(70, y + 4, 30, 15);
                p.Controls.Add(swatch[i]);
                LabelAt(p, "CPI " + (i + 1), 112, y, 46, 20);

                LabelAt(p, "X:", 166, y, 18, 20);
                trkCpiX[i] = TrackAt(p, 190, y - 4, 300, 28, 0, 1000, DpiToSlider(cpiLevels[i]));
                txtCpiX[i] = TextAt(p, 550, y - 1, 62, 22);
                txtCpiX[i].Text = cpiLevels[i].ToString();
                trkCpiX[i].Scroll += delegate {
                    if (loading) return;
                    int v = SliderToDpi(trkCpiX[row].Value);
                    cpiLevels[row] = v; txtCpiX[row].Text = v.ToString();
                    if (!chkXY.Checked) { cpiYLevels[row] = v; trkCpiY[row].Value = trkCpiX[row].Value; txtCpiY[row].Text = v.ToString(); }
                    MarkDirty();
                };
                txtCpiX[i].TextChanged += delegate {
                    if (loading) return;
                    int v; if (!int.TryParse(txtCpiX[row].Text, out v)) return;
                    v = ClampDpi(v); cpiLevels[row] = v;
                    loading = true; trkCpiX[row].Value = DpiToSlider(v); loading = false;
                    if (!chkXY.Checked) { cpiYLevels[row] = v; loading = true; trkCpiY[row].Value = trkCpiX[row].Value; txtCpiY[row].Text = v.ToString(); loading = false; }
                    MarkDirty();
                };

                LabelAt(p, "Y:", 166, y + 23, 18, 20);
                trkCpiY[i] = TrackAt(p, 190, y + 19, 300, 28, 0, 1000, DpiToSlider(cpiYLevels[i]));
                txtCpiY[i] = TextAt(p, 550, y + 22, 62, 22);
                txtCpiY[i].Text = cpiYLevels[i].ToString();
                trkCpiY[i].Enabled = false; txtCpiY[i].Enabled = false;
                trkCpiY[i].Scroll += delegate {
                    if (loading) return;
                    int v = SliderToDpi(trkCpiY[row].Value);
                    cpiYLevels[row] = v; txtCpiY[row].Text = v.ToString(); MarkDirty();
                };
                txtCpiY[i].TextChanged += delegate {
                    if (loading) return;
                    int v; if (!int.TryParse(txtCpiY[row].Text, out v)) return;
                    v = ClampDpi(v); cpiYLevels[row] = v;
                    loading = true; trkCpiY[row].Value = DpiToSlider(v); loading = false; MarkDirty();
                };
            }
            LabelAt(p, "CPI 50–40000，步进 50（PAW3955 最高 40000）。", 58, 424, 560, 16).Font =
                new Font("Microsoft YaHei UI", 8.25F, FontStyle.Regular);
        }

        void BuildAdvanced(TabPage p) {
            LabelAt(p, "CPI Downshift", 58, 32, 120, 20);
            cboDownshift = ComboAt(p, 190, 30, 290, 22);
            cboDownshift.Items.AddRange(new object[] {
                "原厂默认",
                "修复：降档 CPI 设为最高 CPI (40000)",
                "禁用降档 (0x45)"
            });
            cboDownshift.SelectedIndex = 0;
            cboDownshift.SelectedIndexChanged += delegate { MarkDirty(); };
            tip.SetToolTip(cboDownshift, "写入 PAW3955 降档寄存器：修复=00:4E/4F/51/52 设为最高 CPI 0x031F；禁用=05:44 写 0x45。");

            LabelAt(p, "Smoothing Tuning", 58, 68, 120, 20);
            cboSmoothing = ComboAt(p, 190, 66, 130, 22);
            cboSmoothing.Items.AddRange(new object[] { "Ripple Control Off", "Ripple Control On" });
            cboSmoothing.SelectedIndex = 0;
            cboSmoothing.SelectedIndexChanged += delegate { MarkDirty(); };
            tip.SetToolTip(cboSmoothing, "PAW3955 Ripple_Control（0D:4F，0x80 关 / 0x82 开），经原厂 page1 op 0x0A 读写。");

            LabelAt(p, "Set-down 平滑", 330, 68, 110, 20);
            cboSmoothFix = ComboAt(p, 444, 66, 200, 22);
            cboSmoothFix.Items.AddRange(new object[] { "原厂默认 (0x90)", "修复：写 0x02（未实机验证）" });
            cboSmoothFix.SelectedIndex = 0;
            cboSmoothFix.SelectedIndexChanged += delegate { MarkDirty(); };
            tip.SetToolTip(cboSmoothFix,
                "xbabtech 文章所述 set-down 平滑（放下后约 450 ms 内 16 帧平滑）的寄存器值作者未公开。" +
                "本项在 W225 固件上用 ORCUS 原厂轨迹/SDK 中已有的 reduced 值：0C:4D=0x02、18:54=0x02，" +
                "接管时写入，R1 检查写入结果；不写 Ripple（0D:4F 由 Ripple Control 控制）。未实机验证。");

            chkMotion = CheckAt(p, "Motion Sync", 58, 104, 130, 20);
            chkMotion.CheckedChanged += delegate { MarkDirty(); };

            chkForceFps = CheckAt(p, "固定传感器 FPS", 190, 104, 150, 20);
            chkForceFps.CheckedChanged += delegate { if (!loading) UpdateSensorAvailability(); MarkDirty(); };
            cboFps = ComboAt(p, 350, 102, 110, 22);
            for (int i = 0; i < 13; i++) cboFps.Items.Add((8000 + i * 1000) + " fps");
            cboFps.SelectedIndex = 0;
            cboFps.SelectedIndexChanged += delegate { if (!loading) UpdateSensorAvailability(); MarkDirty(); };
            tip.SetToolTip(chkForceFps, "固定 FPS 写入 06:53、06:62、07:42。取消后接管仍使用基础配方。W227 对固定档逐项读回。");

            chkSensorLock = CheckAt(p, "SensorLock (硬件五相)", 58, 140, 170, 20);
            chkSensorLock.CheckedChanged += delegate { if (!loading) UpdateSensorAvailability(); MarkDirty(); };
            tip.SetToolTip(chkSensorLock, "五相定时器和相位校正以 125 µs 为周期。仅 8000 Hz 可接管。SPI 接管无法确认光学曝光。");

            btnTiming = ButtonAt(p, "8K 同周期实验", 482, 100, 153, 26);
            tip.SetToolTip(btnTiming, "选择 8000 Hz、SensorLock 和固定 8000 fps。保留 Motion Sync 等其他设置，点击 APPLY 后写入。");
            btnTiming.Click += delegate {
                cboPolling.SelectedIndex = Array.IndexOf(pollRates, 8000);
                chkSensorLock.Checked = true;
                chkForceFps.Checked = true;
                cboFps.SelectedIndex = 0;
                UpdateSensorAvailability();
                MarkDirty();
            };
            lblTiming = LabelAt(p, "", 58, 380, 585, 48);
            chkSham = CheckAt(p,"B 组 · 无上升沿", 482,140,158,20);
            tip.SetToolTip(chkSham,"W228/W229 勾选为 B 组 40→40；W230–W233 勾选为 C 组不写 07:40。未勾选为 A 组 41→40。点击 APPLY 后生效。");
            chkSham.CheckedChanged += delegate { MarkDirty(); };
            btnStudy = ButtonAt(p,"有线采样分析",482,178,153,26);
            btnStudy.Click += delegate {
                if (preview || !canWrite || dirty || dev.Receiver || !st.Cfg.PulseControl || st.Cfg.Mode != 3) {
                    MessageBox.Show(this,"需要有线 W228–W233、已应用并接管。请先应用或重新读取。"); return;
                }
                using (var study = new PulseStudy(dev, st.Cfg)) study.ShowDialog(this);
            };
            chkTracking = CheckAt(p, "原厂 Tracking", 250, 140, 130, 20);
            chkTracking.CheckedChanged += delegate { MarkDirty(); };
            tip.SetToolTip(chkTracking, "原厂配置档 Tracking 开关（page1 op 0x13）。");

            LabelAt(p, "Sensor Angle Tuning", 58, 184, 140, 20);
            trkAngle = TrackAt(p, 190, 176, 200, 30, -30, 30, 0);
            txtAngle = TextAt(p, 410, 180, 56, 22);
            txtAngle.Text = "0";
            trkAngle.Scroll += delegate {
                if (loading) return;
                txtAngle.Text = trkAngle.Value.ToString(); MarkDirty();
            };
            txtAngle.TextChanged += delegate {
                if (loading) return;
                int v; if (!int.TryParse(txtAngle.Text, out v)) return;
                if (v < -30) v = -30; if (v > 30) v = 30;
                loading = true; trkAngle.Value = v; loading = false; MarkDirty();
            };

            LabelAt(p, "停后抗抖 / 死区", 58, 232, 125, 22);
            cboDead = ComboAt(p, 190, 230, 170, 22);
            cboDead.Items.AddRange(new object[]{"跟随原厂 (0x20)", "0x00 · 实验", "0x3F · 实验"});
            LabelAt(p, "高 DPI 滤波", 378, 232, 95, 22);
            cboHigh = ComboAt(p, 470, 230, 165, 22);
            cboHigh.Items.AddRange(new object[]{"跟随 Ripple", "关闭 (0x00)", "低 (0x80)", "中 (0x81)", "高 (0x82)"});
            cboDead.SelectedIndexChanged += delegate { MarkDirty(); };
            cboHigh.SelectedIndexChanged += delegate { MarkDirty(); };
            LabelAt(p, "W226+ · 仅 8000 Hz · 06:6B 可能调节抗抖超时，实际死区待测。高 DPI 档位覆盖原厂 Ripple。",58,265,585,42);
            lblCfgInfo = LabelAt(p, "传感器配置页：读取中…", 58, 320, 575, 64);
            lblCfgInfo.Font = new Font("Microsoft YaHei UI", 8.25F, FontStyle.Regular);
            lblCfgInfo.ForeColor = Theme.Muted;
        }

        void BuildButtons(TabPage p) {
            string[] names = { "Left Button Multiclick Filter", "Right Button Multiclick Filter", "Middle Button Multiclick Filter", "Forward Button Multiclick Filter", "Back Button Multiclick Filter" };
            for (int i = 0; i < 5; i++) {
                int row = i;
                int y = 44 + i * 50;
                LabelAt(p, names[i], 54, y, 170, 20);
                trkMulti[i] = TrackAt(p, 225, y - 5, 190, 28, 0, 15, 3);
                txtMulti[i] = TextAt(p, 430, y - 2, 46, 22);
                txtMulti[i].Text = "3";
                trkMulti[i].Scroll += delegate {
                    if (loading) return;
                    int v = trkMulti[row].Value;
                    SetMultiValue(v, row);
                };
                txtMulti[i].TextChanged += delegate {
                    if (loading) return;
                    int v; if (!int.TryParse(txtMulti[row].Text, out v)) return;
                    if (v < 0) v = 0; if (v > 15) v = 15;
                    loading = true; trkMulti[row].Value = v; loading = false;
                    SetMultiValue(v, row);
                };
                if (i < 2) {
                    LabelAt(p, "SPDT:", 476, y, 40, 20);
                    cboSpdt[i] = ComboAt(p, 516, y - 2, 128, 22);
                    cboSpdt[i].Items.AddRange(new object[] { "GX Speed Mode", "SPDT Safe", "Off" });
                    cboSpdt[i].SelectedIndex = 0;
                    cboSpdt[i].SelectedIndexChanged += delegate {
                        if (loading) return;
                        int idx = cboSpdt[row].SelectedIndex;
                        if (idx < 0) return;
                        SetMultiValue(spdtMs[idx], row);
                        lblStatus.Text = "SPDT 预设已选：" + spdtNames[idx] + " → 共用消抖 " + spdtMs[idx] + " ms（ORCUS 1.10 为全键共用消抖，非真正双腿开关）";
                        lblStatus.ForeColor = Theme.Muted;
                    };
                    tip.SetToolTip(cboSpdt[i], "GX Speed Mode=0 ms；SPDT Safe=2 ms；Off=4 ms（映射到 ORCUS 原生消抖值；不改固件按键扫描逻辑）");
                }
            }
            LabelAt(p, "ORCUS 1.10 仅有每档共用的按键消抖值（0–15 ms），此页各滑条同步映射到该值；SPDT 预设为消抖时间近似，并非硬件双触点逻辑。", 54, 330, 590, 40).Font =
                new Font("Microsoft YaHei UI", 8.25F, FontStyle.Regular);
        }

        void SetMultiValue(int v, int source) {
            loading = true;
            for (int i = 0; i < 5; i++) {
                trkMulti[i].Value = v; txtMulti[i].Text = v.ToString();
            }
            for (int i = 0; i < 2; i++) {
                if (v == 0) cboSpdt[i].SelectedIndex = 0;
                else if (v == 2) cboSpdt[i].SelectedIndex = 1;
                else if (v == 4) cboSpdt[i].SelectedIndex = 2;
                else cboSpdt[i].SelectedIndex = -1;
            }
            loading = false;
            MarkDirty();
        }

        int ClampDpi(int v) {
            if (maxCpi < 50) maxCpi = 40000;
            if (v < 50) v = 50; if (v > maxCpi) v = maxCpi;
            v = (v / 50) * 50; if (v < 50) v = 50;
            return v;
        }
        int DpiToSlider(int dpi) {
            if (maxCpi < 50) maxCpi = 40000;
            if (dpi < 50) dpi = 50; if (dpi > maxCpi) dpi = maxCpi;
            double p = Math.Log((double)dpi / 50.0) / Math.Log((double)maxCpi / 50.0);
            int s = (int)Math.Round(p * 1000.0); if (s < 0) s = 0; if (s > 1000) s = 1000; return s;
        }
        int SliderToDpi(int s) {
            if (maxCpi < 50) maxCpi = 40000;
            if (s < 0) s = 0; if (s > 1000) s = 1000;
            double d = 50.0 * Math.Pow((double)maxCpi / 50.0, (double)s / 1000.0);
            return ClampDpi((int)Math.Round(d / 50.0) * 50);
        }

        void UpdateCpiRows(int n) {
            for (int i = 0; i < MaxLevels; i++) {
                bool en = i < n;
                trkCpiX[i].Enabled = en; txtCpiX[i].Enabled = en;
                trkCpiY[i].Enabled = en && chkXY.Checked; txtCpiY[i].Enabled = en && chkXY.Checked;
                radCpi[i].Enabled = en;
                if (!en && activeCpi == i + 1) { activeCpi = n; radCpi[n - 1].Checked = true; }
            }
        }

        void MarkDirty() {
            if (loading) return;
            dirty = true; btnApply.Enabled = canWrite;
            lblStatus.Text = "有未应用的更改"; lblStatus.ForeColor = Color.FromArgb(160, 110, 0);
        }

        string R1PresetPath() {
            return Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData),
                "OrcusH20Config", "w239-preset.txt");
        }

        void SaveR1Preset(int phase,int period,int gain,int run,int flags,int highDpi) {
            try {
                string path=R1PresetPath();
                if (phase==20 && period==90 && gain==1 && run==40 && flags==0 && highDpi==0) {
                    if (File.Exists(path)) File.Delete(path);
                    return;
                }
                Directory.CreateDirectory(Path.GetDirectoryName(path));
                File.WriteAllText(path,string.Join("\n",new string[]{
                    "w239","1",phase.ToString(),period.ToString(),gain.ToString(),
                    run.ToString(),flags.ToString(),highDpi.ToString() }));
            } catch { }
        }

        bool LoadR1Preset(out int phase,out int period,out int gain,out int run,out int flags,out int highDpi) {
            phase=period=gain=run=flags=highDpi=0;
            try {
                string path=R1PresetPath();
                if (!File.Exists(path)) return false;
                string[] s=File.ReadAllLines(path);
                // CFG193: strict preset parse. Extra
                // trailing lines were ignored and
                // TryParse accepted signed/padded
                // forms, so a tampered preset could
                // replay parameters nobody saved.
                // Require exactly the 8 saved lines
                // (one trailing empty line allowed)
                // with canonical unsigned integers.
                if (s.Length==9 && s[8].Length==0)
                    s=new string[]{s[0],s[1],s[2],s[3],s[4],s[5],s[6],s[7]};
                if (s.Length!=8 || s[0]!="w239" || s[1]!="1") return false;
                int[] v=new int[6];
                for (int i=0;i<6;i++) {
                    string t=s[2+i];
                    if (t.Length==0 || t.Length>10) return false;
                    foreach (char c in t)
                        if (c<'0' || c>'9') return false;
                    if (!int.TryParse(t,out v[i])) return false;
                }
                phase=v[0]; period=v[1]; gain=v[2];
                run=v[3]; flags=v[4]; highDpi=v[5];
                SensorCfg.PackR1Ex(0x234,phase,period,gain,run,flags,highDpi);
                return true;
            } catch { return false; }
        }

        void TryRestoreR1Preset() {
            if (restoringPreset || preview || loading || !canWrite || !dev.IsOpen) return;
            int phase,period,gain,run,flags,highDpi;
            if (!LoadR1Preset(out phase,out period,out gain,out run,out flags,out highDpi)) return;
            var cfg=st.Cfg;
            // W240 persists its legacy word in mouse MRAM and restores it in
            // firmware; never replay a host-side preset over that authority.
            if (!cfg.R1 || cfg.Schema!=0x234 || dirty || cfg.Mode!=3 || st.PollingHz!=8000) return;
            if (cfg.Phase==phase && cfg.Period==period && cfg.Gain==gain && cfg.Run==run &&
                cfg.LegacyFlags==flags && cfg.LegacyHighDpi==highDpi) return;
            restoringPreset=true;
            try {
                dev.SensorStop();
                var idle=dev.ReadSensorCfg();
                if (!idle.Supported || idle.Mode!=0 || !idle.SameR1(cfg)) throw new DeviceError("自动恢复前参数变化，请重新读取",0);
                dev.WriteR1(SensorCfg.PackR1Ex(cfg.Schema,phase,period,gain,run,flags,highDpi));
                dev.SensorArm();
                var after=dev.ReadSensorCfg();
                if (!after.Supported || after.Mode!=3 || after.Phase!=phase || after.Period!=period ||
                    after.Gain!=gain || after.Run!=run || after.LegacyFlags!=flags || after.LegacyHighDpi!=highDpi)
                    throw new DeviceError("自动恢复后参数或接管状态不符",0);
                st.Cfg=after;
                loading=true;
                try { LoadR1(after); } finally { loading=false; }
                dirty=false; btnApply.Enabled=false;
                lblStatus.Text="已自动恢复上次 W239 设置：相位 "+phase+" µs / U "+period+" / 增益 "+gain+
                    " / 门槛 "+run+" / 旧调节 0x"+flags.ToString("X2")+" / 高DPI "+highDpi;
                lblStatus.ForeColor=Theme.Ok;
            } catch (Exception ex) {
                lblStatus.Text="自动恢复上次 W239 设置失败："+ex.Message;
                lblStatus.ForeColor=Theme.Warn;
            } finally { restoringPreset=false; }
        }

        void UpdateSensorAvailability() {
            bool available = preview || st.Cfg.Supported;
            bool eightK = cboPolling.SelectedIndex >= 0 && pollRates[cboPolling.SelectedIndex] == 8000;
            chkSensorLock.Enabled = available && eightK;
            bool active = chkSensorLock.Enabled && chkSensorLock.Checked;
            SyncR1(active);
            bool r1Legacy = st.Cfg.R1 && st.Cfg.Schema>=0x234;
            bool legacyActive = active && (!st.Cfg.R1 || r1Legacy);
            cboDead.Enabled = cboHigh.Enabled = legacyActive && (preview || st.Cfg.Extended || r1Legacy);
            cboDownshift.Enabled = cboSmoothFix.Enabled = legacyActive;
            chkForceFps.Enabled = active && !st.Cfg.R1;
            cboFps.Enabled = chkForceFps.Enabled && chkForceFps.Checked;
            chkSham.Enabled = active && !st.Cfg.R1 && (preview || st.Cfg.PulseControl);
            btnStudy.Enabled = !preview && st.Cfg.PulseControl && !dev.Receiver && st.Cfg.Mode == 3;
            btnTiming.Enabled = preview || (st.Cfg.VerifyTiming && st.PollOk);
            int[] products = {100,88,80,72,66,62,58,54,50,48,44,42,40};
            int product = cboFps.Enabled ? products[Math.Max(0,cboFps.SelectedIndex)] : 75;
            lblTiming.Text = st.Cfg.R1 ? "请在 SensorLock 页调整时序。仅 8000 Hz 可接管。" : !available ? "" : !eightK ? "五相时序固定为 125 µs，低回报率暂不支持接管。" :
                !active ? "SensorLock 未勾选。8K 同周期实验需要 W227。" :
                "待应用时序估算 · " + (cboFps.Enabled ? "固定档" : "基础配方") + "约 " +
                (product * 1.25).ToString("0.##") + " µs / 帧，USB 目标 125 µs / 报告。\n" +
                (product == 100 ? "标称周期相同，曝光相位与帧归属仍需实测。" : "自由运行时周期不同，无法推断每份报告只含一帧。");
        }

        void SetCfgControlsEnabled(bool en) {

            cboSmoothing.Enabled = st.RippleOk || preview;
            chkAngle.Enabled = st.AngleOk || preview;
            cboLod.Enabled = st.LodOk || preview;
            trkAngle.Enabled = txtAngle.Enabled = st.AngleTuneOk || preview;
            foreach (var v in trkMulti) v.Enabled = st.HasDebounce || preview;
            foreach (var v in txtMulti) v.Enabled = st.HasDebounce || preview;
            foreach (var v in cboSpdt) v.Enabled = st.HasDebounce || preview;

            chkSham.Checked = en && st.Cfg.PulseControl && (st.Cfg.Flags & 1) != 0;
            cboDead.Enabled = cboHigh.Enabled = en && (preview || st.Cfg.Extended);
            cboDead.SelectedIndex = cboDead.Enabled && !preview ? st.Cfg.Deadzone : 0;
            cboHigh.SelectedIndex = cboHigh.Enabled && !preview ? st.Cfg.HighDpi : 0;
            chkMotion.Enabled = st.MotionOk || preview;
            chkTracking.Enabled = st.TrackingOk || preview;


            UpdateSensorAvailability();
        }

        void LoadDemo(string kind) {
            loading = true;
            canWrite = false;
            preview = true;
            btnFactory.Enabled = btnReload.Enabled = false;
            maxCpi = 40000;
            lblFw.Text = "Firmware Version : V1.10 (W231)";
            lblSw.Text = "Software Version : V1.48";
            cboPolling.SelectedIndex = 0;
            cboLod.SelectedIndex = 2;
            cboLevels.SelectedIndex = 3;
            chkAngle.Checked = false; chkXY.Checked = false;
            chkMotion.Checked = true; chkForceFps.Checked = true;
            chkSensorLock.Checked = true; chkTracking.Checked = true;
            cboDownshift.SelectedIndex = 1;
            cboSmoothing.SelectedIndex = 0;
            cboSmoothFix.SelectedIndex = 1;
            cboFps.SelectedIndex = 4;
            activeCpi = 4;
            radCpi[3].Checked = true;
            trkAngle.Value = 0; txtAngle.Text = "0";
            for (int i = 0; i < 5; i++) { trkMulti[i].Value = 4; txtMulti[i].Text = "4"; }
            for (int i = 0; i < 2; i++) cboSpdt[i].SelectedIndex = 2;
            for (int i = 0; i < MaxLevels; i++) {
                trkCpiX[i].Value = DpiToSlider(cpiLevels[i]); txtCpiX[i].Text = cpiLevels[i].ToString();
                trkCpiY[i].Value = DpiToSlider(cpiLevels[i]); txtCpiY[i].Text = cpiLevels[i].ToString();
            }
            UpdateCpiRows(4);
            chkSham.Text = "C 组 · 不写 07:40";
            lblCfgInfo.Text = "传感器配置页：W231 手动接管 · 最高 CPI 40000 · 降档修复 40000 · 力锁传感器帧率 8k–20k · C 组把两次 07:40 写改为 07:40 读取 · 无线中继写入 16 字节封包";
            SetCfgControlsEnabled(true);
            loading = false; dirty = false; btnApply.Enabled = false;
            lblStatus.Text = "界面预览（未连接设备）"; lblStatus.ForeColor = Theme.Muted;
        }

        void LoadFromDevice(bool useVerifiedStatus = false) {
            if (preview) return;
            loading = true;
            ClearR1();
            btnFactory.Enabled = false;
            canWrite = false; btnApply.Enabled = false;
            lblStatus.Text = "正在读取设备…"; lblStatus.ForeColor = Theme.Muted;
            lblStatus.Refresh();
            try {
                if (!useVerifiedStatus) dev.Dispose();
                if (!useVerifiedStatus && !dev.Open()) {
                    st = new StatusData();

                    lblFw.Text = "Firmware Version : —";
                    lblSw.Text = "Software Version : V1.48";
                    lblStatus.Text = "未找到 ORCUS H20 配置接口（请用 USB 线连接鼠标，37B0:0042 MI_02）";
                    lblStatus.ForeColor = Theme.Warn;
                    SetCfgControlsEnabled(false);
                    return;
                }
                if (!useVerifiedStatus) st = dev.ReadStatus();
                SensorCfg cfg = useVerifiedStatus ? st.Cfg : dev.ReadSensorCfg();
                // Legacy firmware shares schema 0225. Never SET a test value on refresh.
                cfg.HasSmooth = cfg.Extended || cfg.SmoothMode == 1;
                st.Cfg = cfg;
                maxCpi = cfg.Supported && cfg.MaxCpi >= 50 ? cfg.MaxCpi : 40000;
                uiProfile = st.Profile;
                lblFw.Text = st.HasFw ? ("Firmware Version : V" + st.FwMajor + "." + st.FwMinor.ToString("00") + (cfg.Supported ? (cfg.R1 ? " (" + cfg.R1Name + ")" : cfg.Schema == 0x022D ? " (W233)" : cfg.Schema == 0x022C ? " (W232)" : cfg.Schema == 0x022B ? " (W231)" : cfg.Schema >= 0x022A ? " (W230)" : cfg.Schema >= 0x0229 ? " (W229)" : cfg.PulseControl ? " (W228)" : cfg.VerifyTiming ? " (W227)" : cfg.Extended ? " (W226)" : cfg.HasSmooth ? " (W225)" : " (W222–225)") : "")) : "Firmware Version : —";
                lblSw.Text = "Software Version : V1.48";
                if (st.PollOk) {
                    cboPolling.SelectedIndex = Array.IndexOf(pollRates, st.PollingHz);
                    if (cboPolling.SelectedIndex < 0) cboPolling.SelectedIndex = 0;
                }

                int lodIdx = Array.IndexOf(lodCodes, st.LodCode);
                if (lodIdx < 0) {
                    if ((st.LodCode & 0x80) != 0) {
                        int tenth = st.LodCode & 0x7F;
                        if (tenth == 7) lodIdx = 0; else if (tenth == 10) lodIdx = 1;
                        else if (tenth == 13) lodIdx = 2; else if (tenth == 15) lodIdx = 3; else if (tenth == 17) lodIdx = 4;
                    } else if (st.LodCode == 1) lodIdx = 1; else if (st.LodCode == 2) lodIdx = 4;
                }
                st.LodOk = st.LodOk && lodIdx >= 0;
                cboLod.SelectedIndex = lodIdx;
                initialLodIndex = lodIdx;

                int stageCount = st.HasDpi ? st.Stages.Count : 0;
                if (stageCount > MaxLevels) stageCount = MaxLevels;
                if (stageCount >= 1) {
                    cboLevels.SelectedIndex = stageCount - 1;
                    for (int i = 0; i < MaxLevels; i++) {
                        int v = i < st.Stages.Count ? st.Stages[i][0] : cpiLevels[i];
                        int vy = i < st.Stages.Count ? st.Stages[i][1] : v;
                        cpiLevels[i] = ClampDpi(v); cpiYLevels[i] = ClampDpi(vy);
                        trkCpiX[i].Value = DpiToSlider(cpiLevels[i]); txtCpiX[i].Text = cpiLevels[i].ToString();
                        trkCpiY[i].Value = DpiToSlider(cpiYLevels[i]); txtCpiY[i].Text = cpiYLevels[i].ToString();
                    }
                    activeCpi = Math.Min(Math.Max(1, st.ActiveStage), stageCount);
                    radCpi[activeCpi - 1].Checked = true;
                } else {
                    cboLevels.SelectedIndex = 3;
                    activeCpi = 1;
                    radCpi[0].Checked = true;
                }
                if (st.AngleOk) chkAngle.Checked = st.AngleSnap == 1;
                if (st.MotionOk) chkMotion.Checked = st.MotionSync == 1;
                if (st.RippleOk) cboSmoothing.SelectedIndex = st.Ripple == 1 ? 1 : 0;
                if (st.XYOk) chkXY.Checked = st.DpiXY == 1;
                if (st.TrackingOk) chkTracking.Checked = st.Tracking == 1;
                if (st.AngleTuneOk) { trkAngle.Value = Math.Max(-30, Math.Min(30, st.AngleTune)); txtAngle.Text = trkAngle.Value.ToString(); }
                int deb = st.HasDebounce ? st.DebounceMs : 4;
                if (deb < 0) deb = 0; if (deb > 15) deb = 15;
                for (int i = 0; i < 5; i++) { trkMulti[i].Value = deb; txtMulti[i].Text = deb.ToString(); }
                for (int i = 0; i < 2; i++) {
                    if (deb == 0) cboSpdt[i].SelectedIndex = 0;
                    else if (deb == 2) cboSpdt[i].SelectedIndex = 1;
                    else if (deb == 4) cboSpdt[i].SelectedIndex = 2;
                    else cboSpdt[i].SelectedIndex = -1;
                }
                UpdateCpiRows(stageCount > 0 ? stageCount : 4);

                if (cfg.Supported) {

                    cboDownshift.SelectedIndex = Math.Min(2, Math.Max(0, cfg.DownshiftMode));
                    cboSmoothFix.SelectedIndex = cfg.HasSmooth && cfg.SmoothMode == 1 ? 1 : 0;
                    chkForceFps.Checked = cfg.ForceFps;
                    cboFps.SelectedIndex = Math.Min(12, Math.Max(0, cfg.FpsId));
                    chkSensorLock.Checked = cfg.SensorLockEnabled && st.PollingHz == 8000 && (cfg.Schema < 0x022B || cfg.Mode == 3);
                    chkSham.Text = cfg.NoWriteControl ? "C 组 · 不写 07:40" : "B 组 · 无上升沿";
                    SetCfgControlsEnabled(true);
                    if (cfg.R1) {
                        lblCfgInfo.Text = cfg.R1Name + " · 单次 7B 读取，旧版五相设置不可用。"+
                            (cfg.Schema>=0x241 ? "\n保留 Motion Sync 设置。测试逐帧同步建议关闭它。指定高 DPI 滤波时会覆盖 Ripple。" :
                             cfg.Schema>=0x236 ? "\n接管时关闭原厂 Motion Sync。指定高 DPI 滤波时会覆盖 Ripple。退出接管后恢复原厂档案。" : "");
                    } else if (cfg.Extended) {
                        lblCfgInfo.Text = (cfg.Schema == 0x022D ? "W233 手动" : cfg.Schema == 0x022C ? "W232 手动" : cfg.Schema == 0x022B ? "W231 手动" : cfg.Schema >= 0x022A ? "W230" : cfg.Schema >= 0x0229 ? "W229" : cfg.PulseControl ? "W228" : cfg.VerifyTiming ? "W227" : "W226")
                            + (cfg.PulseControl ? ((cfg.Flags & 1) == 0 ? " A · 41→40" : cfg.NoWriteControl ? " C · 不写 07:40" : " B · 40→40") : "")
                            + " · 仅 8000 Hz · SensorLock " + cfg.LockState + " · 高 DPI 与停后抗抖仅在接管时生效，断电恢复默认。";
                    } else if (cfg.HasSmooth) {
                        lblCfgInfo.Text = "传感器配置页：W225 支持 · 最高 CPI " + cfg.MaxCpi
                            + " · 降档修复 · 力锁帧率 8k–20k · Set-down 平滑 " + (cfg.SmoothMode == 1 ? "修复 (0x02)" : "原厂")
                            + " · 当前模式 " + cfg.Mode;
                    } else {
                        lblCfgInfo.Text = "W222–225 共享协议 · 落地平滑需要 W225。高 DPI 和抗抖需要 W226。";
                    }
                } else {

                    cboDownshift.SelectedIndex = 0;
                    cboSmoothFix.SelectedIndex = 0;
                    chkForceFps.Checked = false; chkSensorLock.Checked = false;
                    SetCfgControlsEnabled(false);
                    lblCfgInfo.Text = "传感器配置页：未检测到 W222–228 固件（0xA3）；降档/ForceFPS/SensorLock/Set-down 平滑不可用，原厂配置仍可读写。";
                }

                dirty = false;
                canWrite = st.HasFw && st.ProfileOk && st.HasDpi && st.ActiveOk && st.PollOk && st.XYOk;
                LoadR1(cfg);
                btnFactory.Enabled = st.HasFw && st.ProfileOk;
                btnApply.Enabled = false;
                if (!st.HasFw)
                    lblStatus.Text = "已连接" + (dev.Receiver ? "接收器" : "设备") + "，但配置读取被拒绝；已禁止写入，避免覆盖设备设置";
                else if (!st.HasDpi)
                    lblStatus.Text = "已连接，但 DPI 读取失败(" + st.DpiError + ")；已禁止写入（不会用默认 400 覆盖设备）";
                else if (!canWrite) lblStatus.Text = "档案、当前档、X/Y 或回报率读取失败，已禁止写入";
                else
                    lblStatus.Text = "已读取：" + (dev.Receiver ? "接收器" : "有线") + " · 配置档 " + st.Profile + " · DPI 档 " + activeCpi + "/" + stageCount + " · 消抖 " + deb + " ms" + (cfg.Supported ? " · SensorLock " + cfg.LockState : "");
                lblStatus.ForeColor = canWrite ? Theme.Ok : Theme.Warn;
                if (canWrite && !preview && dev.IsOpen && cfg.R1 && cfg.Schema==0x234) {
                    try { BeginInvoke(new Action(TryRestoreR1Preset)); } catch { }
                }
            } catch (Exception ex) {
                canWrite = false; btnApply.Enabled = false;
                lblStatus.Text = "读取失败：" + ex.Message; lblStatus.ForeColor = Theme.Warn;
            } finally {
                loading = false;
            }
        }

        void ApplyAll() {
            if (!dev.IsOpen) { MessageBox.Show(this, "未连接 ORCUS H20（请用 USB 线连接）。", "未连接"); return; }
            if (!canWrite) { MessageBox.Show(this, "读取未完整，已禁止写入；请重新读取。", "未就绪"); return; }
            // CFG188: manual APPLY must not arm the all-mode
            // hang/jump fault schemas (AutoRecovery already
            // refuses; warnings alone let a click hang the
            // mouse). APPLY with lock off still works.
            if (chkSensorLock.Checked && st.Cfg.Supported && st.Cfg.R1 &&
                (st.Cfg.Schema == 0x249 || (st.Cfg.Schema >= 0x255 && st.Cfg.Schema <= 0x257))) {
                MessageBox.Show(this, st.Cfg.Schema == 0x249 ?
                    "W261 启用 SensorLock 即死机（全模式），已拒绝接管，请升级 W293。取消勾选允许接管后仍可应用其他参数。" :
                    "W273/W274/W276 合并分支误编码跳野（全模式），已拒绝接管，请升级 W293。取消勾选允许接管后仍可应用其他参数。", "拒绝接管");
                return;
            }
            if (chkSensorLock.Checked && st.Cfg.Supported && !st.Cfg.R1 && !st.Cfg.Extended && !st.Cfg.HasSmooth && cboSmoothFix.SelectedIndex == 1 &&
                MessageBox.Show("此版本无法只读识别 W225。仅 W225 支持落地平滑，旧版可能拒绝设置。继续应用？","W225",MessageBoxButtons.OKCancel) != DialogResult.OK) return;
            loading = true; btnApply.Enabled = false;
            lblStatus.Text = "正在应用…"; lblStatus.ForeColor = Theme.Muted; lblStatus.Refresh();
            var errors = new List<string>();
            int profile = uiProfile;
            SensorCfg cfg = st.Cfg;
            bool cfgOk = cfg != null && cfg.Supported;
            bool sensorLockOn = cfgOk && chkSensorLock.Enabled && chkSensorLock.Checked;
            int flags = 0, fpsId = 0;
            if (cfgOk && !cfg.R1) {
                if (chkForceFps.Checked) flags |= 2;
                flags |= (Math.Max(0, Math.Min(2, cboDownshift.SelectedIndex)) & 3) << 2;
                if (!sensorLockOn) flags |= 0x10;
                if (cboSmoothFix.SelectedIndex == 1 && (sensorLockOn || cfg.HasSmooth)) flags |= 0x20;
                fpsId = Math.Max(0, Math.Min(12, cboFps.SelectedIndex));
                flags |= cfg.PulseControl ? (chkSham.Checked ? 1 : 0) : cfg.Flags & 1;
                if (cfg.Extended) {
                    flags |= cboDead.SelectedIndex << 6;
                    fpsId |= cboHigh.SelectedIndex << 4;
                }
            }
            bool verifyArm = false;
            bool sensorChanged = cfgOk && (cfg.R1 ? !MatchesR1(cfg) : cfg.Flags != flags || (cfg.FpsId | cfg.HighDpi << 4) != fpsId);
            try {
                int hz = pollRates[Math.Max(0, cboPolling.SelectedIndex)];
                int lod = lodCodes[Math.Max(0, cboLod.SelectedIndex)];
                int levels = Math.Max(1, cboLevels.SelectedIndex + 1);
                var stages = new List<int[]>();
                for (int i = 0; i < levels; i++) {
                    stages.Add(new int[] { ClampDpi(cpiLevels[i]), chkXY.Checked ? ClampDpi(cpiYLevels[i]) : ClampDpi(cpiLevels[i]) });
                }
                int active = Math.Min(Math.Max(1, activeCpi), levels);
                int deb = trkMulti[0].Value;
                bool smoothOn = cboSmoothing.SelectedIndex == 1;
                int angle = trkAngle.Value;
                if (cfgOk && dev.Receiver && cfg.Schema < 0x0229 && sensorChanged)
                    throw new DeviceError("无线修改传感器配置需要 W229 或更高鼠标固件，请先更新鼠标固件", 0);

                if (cfg.R1) {
                    var now=dev.ReadSensorCfg();
                    if (now.Mode!=cfg.Mode || !now.SameR1(cfg)) throw new DeviceError("参数已变化，请重新读取",0);
                    if (sensorChanged && dev.Receiver && cfg.Schema<0x232)
                        throw new DeviceError("无线写入参数需要 W237",0);
                }
                // SensorLock owns SPI; release it before stock profile/sensor writes.
                if (!cfgOk && dev.ReadSensorCfg().Supported)
                    throw new DeviceError("设备能力发生变化，请重新读取", 0);
                if (cfgOk) {
                    bool writeSensor = !(dev.Receiver && cfg.Schema < 0x0229 && !sensorChanged);
                    // Cancel pending auto-arm even when the cached mode is idle.
                    if (cfg.R1 || writeSensor || cfg.Mode != 0) {
                        dev.SensorStop();
                        SensorCfg idle = dev.ReadSensorCfg();
                        if (!idle.Supported || idle.Mode != 0 || idle.Schema != cfg.Schema || (cfg.R1 && !idle.SameR1(cfg)))
                            throw new DeviceError("无法确认 SPI 已释放，停止写入", 0);
                        if (cfg.R1) {
                            if (sensorChanged) dev.WriteR1(R1Payload());
                        } else if (writeSensor) {
                            try { dev.WriteSensorCfg(flags, fpsId); }
                            catch (DeviceError ex) {
                                // Rejected legacy SET leaves the previous configuration intact.
                                if (ex.Status == 0xA3 && cfg.Mode == 3) dev.SensorArm();
                                throw;
                            }
                        }
                    }
                }

                bool dpiChanged = active != st.ActiveStage || levels != st.Stages.Count || (st.DpiXY == 1) != chkXY.Checked;
                for (int i=0; !dpiChanged && i<levels; i++)
                    dpiChanged = stages[i][0] != st.Stages[i][0] || (chkXY.Checked && stages[i][1] != st.Stages[i][1]);
                if (dpiChanged) Try(errors, "DPI/档位", delegate { dev.WriteDpi(profile, stages, active); });
                if (st.AngleOk && (st.AngleSnap == 1) != chkAngle.Checked) Try(errors, "Angle Snapping", delegate { dev.WriteFlag(1, 0x04, profile, chkAngle.Checked); });
                if (st.MotionOk && (st.MotionSync == 1) != chkMotion.Checked) Try(errors, "Motion Sync", delegate { dev.WriteFlag(1, 0x09, profile, chkMotion.Checked); });
                if (st.RippleOk && ((st.Ripple == 1) != smoothOn || cfg.HighDpi != 0 || cfg.LegacyHighDpi != 0)) Try(errors, "Ripple/Smoothing", delegate { dev.WriteFlag(1, 0x0A, profile, smoothOn); });
                if ((st.DpiXY == 1) != chkXY.Checked) Try(errors, "X/Y Settings", delegate { dev.WriteFlag(1, 0x0D, profile, chkXY.Checked); });
                if (st.TrackingOk && (st.Tracking == 1) != chkTracking.Checked) Try(errors, "Tracking", delegate { dev.WriteFlag(1, 0x13, profile, chkTracking.Checked); });
                if (st.LodOk && cboLod.SelectedIndex != initialLodIndex) Try(errors, "LOD", delegate { dev.WriteLod(profile, lod); });
                if (st.AngleTuneOk && angle != st.AngleTune) Try(errors, "Sensor Angle", delegate { dev.WriteAngle(profile, angle); });
                if (st.HasDebounce && deb != st.DebounceMs) Try(errors, "Debounce/SPDT", delegate { dev.WriteDebounce(profile, deb); });
                if (hz != st.PollingHz) Try(errors, "Polling Rate", delegate { dev.WritePolling(profile, hz); });

                if (cfgOk && sensorLockOn && errors.Count == 0) {
                    Try(errors, "启动 SensorLock", delegate {
                        if (cfg.R1) {
                            dev.CheckR1Profile(profile);
                            verifyArm = true;
                        }
                        dev.SensorArm();
                        SensorCfg after = dev.ReadSensorCfg();
                        if (!after.Supported || after.Mode != 3) throw new DeviceError("SensorLock 未进入接管模式 (mode " + after.Mode + ")", 0);
                    });
                } else if (cfgOk && sensorLockOn) {
                    errors.Add("基础配置未通过校验，SensorLock 保持空闲");
                } else if (cfgOk) {
                    Try(errors, "关闭 SensorLock", delegate {
                        SensorCfg after = dev.ReadSensorCfg();
                        if (!after.Supported || after.Mode != 0) throw new DeviceError("SensorLock 未恢复原厂模式 (mode " + after.Mode + ")", 0);
                    });
                }

                if (errors.Count == 0) {
                    st = dev.ReadStatus();
                    SensorCfg afterCfg = dev.ReadSensorCfg();
                    st.Cfg = afterCfg; afterCfg.HasSmooth = cfg.HasSmooth;
                    if (!st.ProfileOk || st.Profile != profile || !st.PollOk || st.PollingHz != hz ||
                        !st.XYOk || (st.DpiXY == 1) != chkXY.Checked)
                        throw new DeviceError("应用后配置档、回报率或 X/Y 读回不符", 0);
                    if (cfgOk && (!afterCfg.Supported || afterCfg.Schema != cfg.Schema || cfg.Extended != afterCfg.Extended ||
                        afterCfg.Mode != (sensorLockOn ? 3 : 0) || (cfg.R1 ? !MatchesR1(afterCfg) : afterCfg.Flags != flags ||
                        (afterCfg.FpsId | afterCfg.HighDpi << 4) != fpsId)))
                        throw new DeviceError("应用后传感器配置或接管状态不符", 0);
                    if (!st.HasDpi || !st.ActiveOk || st.Stages.Count != levels) throw new DeviceError("应用后 DPI 读回失败", 0);
                    for (int i = 0; i < levels; i++)
                        if (st.Stages[i][0] != stages[i][0] || (chkXY.Checked && st.Stages[i][1] != stages[i][1]))
                            throw new DeviceError("应用后 DPI 第 " + (i + 1) + " 档读回不符", 0);
                    if (st.ActiveStage != active) throw new DeviceError("应用后活动 DPI 档不符（设备 " + st.ActiveStage + " / 目标 " + active + "）", 0);
                    verifyArm = false;
                    dirty = false;
                    if (cfg.R1 && cfg.Schema==0x234) {
                        SaveR1Preset((int)rPhase.Value,(int)rPeriod.Value,(int)rGain.Value,
                            (rRun.SelectedIndex+1)*8,LegacyFlagsFromUi(),
                            Math.Min(4,Math.Max(0,cboHigh.SelectedIndex)));
                    }
                    CaptureDesired(afterCfg);
                    lblStatus.Text = "已应用并校验（" + (dev.Receiver ? "无线中继" : "有线") + "），DPI 档 " + active + "/" + st.Stages.Count + "，消抖 " + deb + " ms" + (afterCfg.Supported ? "，SensorLock " + afterCfg.LockState + (afterCfg.HasSmooth ? "，Set-down 平滑 " + (afterCfg.SmoothMode == 1 ? "修复" : "原厂") : "") : "");
                    lblStatus.ForeColor = Theme.Ok;
                } else {
                    lblStatus.Text = "部分失败：" + string.Join("；", errors.ToArray());
                    lblStatus.ForeColor = Theme.Warn;
                    dirty = true;
                }
            } catch (Exception ex) {
                lblStatus.Text = "应用失败：" + ex.Message; lblStatus.ForeColor = Theme.Warn; dirty = true;
            } finally {
                // ARM may have reached the mouse even if its reply was lost.
                if (verifyArm) {
                    try {
                        dev.SensorStop();
                        var stopped=dev.ReadSensorCfg();
                        if (!stopped.Supported || stopped.Schema!=cfg.Schema || stopped.Mode!=0)
                            throw new DeviceError("停止后状态不符",0);
                        lblStatus.Text+="，已停止接管";
                    } catch (Exception stopError) {
                        errors.Add("未确认停止接管，请重新读取或完全断电："+stopError.Message);
                    }
                }
                loading = false;
                btnApply.Enabled = dirty && canWrite;
                if (errors.Count > 0) {
                    MessageBox.Show(this, "以下项目未通过读回校验：\n\n" + string.Join("\n", errors.ToArray()) +
                        "\n\n未通过的项不会静默成功；请检查接线/固件后重试。", "应用结果");
                }
                string result = lblStatus.Text;
                Color resultColor = lblStatus.ForeColor;
                if (dev.IsOpen) LoadFromDevice(!dirty && errors.Count == 0);
                if (canWrite || resultColor == Theme.Warn) { lblStatus.Text = result; lblStatus.ForeColor = resultColor; }
            }
        }

        void Try(List<string> errors, string name, Action action) {
            try { action(); }
            catch (Exception ex) { errors.Add(name + "：" + ex.Message); }
        }

        void FactoryReset() {
            if (!dev.IsOpen) { MessageBox.Show(this, "未连接 ORCUS H20（请用 USB 线连接）。", "未连接"); return; }
            if (MessageBox.Show(this, "恢复出厂会重置当前配置档的 DPI/回报率/消抖等设置并可能重启设备。\n确认继续？", "Factory Reset",
                MessageBoxButtons.YesNo, MessageBoxIcon.Warning) != DialogResult.Yes) return;
            ClearDesired("factory reset");
            loading = true;
            bool ok = dev.FactoryReset();
            Thread.Sleep(500);
            dev.Dispose(); loading = false;
            MessageBox.Show(this, ok ? "已发送恢复出厂命令，设备可能重启；请重新连接后点击“重新读取”。" : "恢复出厂命令未获确认（设备可能已重启）。", "Factory Reset");
            LoadFromDevice();
        }

        public void SelectTab(int index) {
            if (index >= 0 && index < tabs.TabPages.Count) tabs.SelectedIndex = index;
        }

        public void DumpScreenshot(string path) {
            this.CreateControl();
            this.Show();
            Application.DoEvents();
            using (var bmp = new Bitmap(this.Width, this.Height)) {
                this.DrawToBitmap(bmp, new Rectangle(0, 0, this.Width, this.Height));
                bmp.Save(path, System.Drawing.Imaging.ImageFormat.Png);
            }
            this.Close();
        }
    }

    static class Program {
        [STAThread]
        static void Main(string[] args) {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            string demo = null;
            string shot = null;
            int tab = 0;
            for (int i = 0; i < args.Length; i++) {
                if (args[i] == "--demo") demo = "demo";
                if (args[i] == "--screenshot" && i + 1 < args.Length) shot = args[i + 1];
                if (args[i] == "--tab" && i + 1 < args.Length) { int.TryParse(args[i + 1], out tab); }
            }
            var f = new DriverForm(shot != null ? "demo" : demo);
            if (shot != null) {
                f.Shown += delegate {
                    f.SelectTab(tab);
                    var t = new System.Windows.Forms.Timer(); t.Interval = 300;
                    t.Tick += delegate { t.Stop(); f.DumpScreenshot(shot); };
                    t.Start();
                };
            }
            Application.Run(f);
        }
    }
}
