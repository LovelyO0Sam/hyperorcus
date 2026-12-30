// ORCUS foreground report lab (non-commercial project companion).
// Research only, not hardware latency measurement.
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text;
using System.Text.RegularExpressions;

namespace ReportLab {
internal static unsafe class Raw {
    internal const int WM_INPUT=0xff, WM_INPUT_DEVICE_CHANGE=0xfe;
    internal const uint RIM_TYPEMOUSE=0, RID_INPUT=0x10000003, RID_HEADER=0x10000005;
    const uint RIDI_DEVICENAME=0x20000007, RIDEV_DEVNOTIFY=0x2000, RIDEV_REMOVE=1, QS_RAWINPUT=0x0400;
    [StructLayout(LayoutKind.Sequential)]
    internal struct DeviceList {internal IntPtr Handle; internal uint Type;}
    [StructLayout(LayoutKind.Sequential)]
    internal struct Registration {internal ushort Page, Usage; internal uint Flags; internal IntPtr Target;}
    [StructLayout(LayoutKind.Sequential)]
    internal struct Header {internal uint Type, Size; internal IntPtr Device, WParam;}
    [StructLayout(LayoutKind.Explicit,Size=24)]
    internal struct Motion {
        [FieldOffset(0)] internal ushort Flags;
        [FieldOffset(12)] internal int X;
        [FieldOffset(16)] internal int Y;
        // The button/wheel fields are intentionally not interpreted or retained.
    }
    [StructLayout(LayoutKind.Sequential)]
    internal struct Input {internal Header Header; internal Motion Mouse;}
    [DllImport("user32.dll",SetLastError=true)]
    static extern uint GetRawInputDeviceList(IntPtr p,ref uint count,uint size);
    [DllImport("user32.dll",CharSet=CharSet.Unicode,SetLastError=true)]
    static extern uint GetRawInputDeviceInfo(IntPtr dev,uint cmd,StringBuilder name,ref uint size);
    [DllImport("user32.dll",SetLastError=true)]
    [return:MarshalAs(UnmanagedType.Bool)]
    static extern bool RegisterRawInputDevices(Registration* p,uint count,uint size);
    [DllImport("user32.dll",SetLastError=true)]
    static extern uint GetRawInputData(IntPtr h,uint cmd,void* p,ref uint size,uint header);
    [DllImport("user32.dll")]
    static extern uint GetQueueStatus(uint flags);
    internal sealed class Choice {
        internal IntPtr Handle;
        internal string Name,Identity;
        public override string ToString(){return Name;}
    }
    // Require exact PID suffix boundaries and a HID path (no generic system/virtual mouse).
    internal static string Product(string path,uint type) {
        if(type!=RIM_TYPEMOUSE || path==null)return null;
        if(Regex.IsMatch(path,@"^\\\\\?\\HID#VID_37B0&PID_0042(?:[&#])",RegexOptions.IgnoreCase|RegexOptions.CultureInvariant))return "ORCUS H20 8K 鼠标 · 有线 (37B0:0042)";
        if(Regex.IsMatch(path,@"^\\\\\?\\HID#VID_37B0&PID_0036(?:[&#])",RegexOptions.IgnoreCase|RegexOptions.CultureInvariant))return "Crystal 8K 接收器 · 无线 (37B0:0036)";
        return null;
    }
    internal static bool Matches(Header h,IntPtr selected){
        return selected!=IntPtr.Zero && h.Device==selected && h.Type==RIM_TYPEMOUSE && h.Size==(uint)sizeof(Input);
    }
    internal static List<Choice> Devices(){
        uint n=0,size=(uint)sizeof(DeviceList);
        if(GetRawInputDeviceList(IntPtr.Zero,ref n,size)==uint.MaxValue || n>4096)throw new InvalidOperationException("无法读取设备列表。");
        var result=new List<Choice>();
        if(n==0)return result;
        var buffer=Marshal.AllocHGlobal(checked((int)(n*size)));
        try{
            uint capacity=n,got=GetRawInputDeviceList(buffer,ref capacity,size);
            if(got==uint.MaxValue || got>n)throw new InvalidOperationException("设备列表已变化，请重新扫描。");
            var list=(DeviceList*)buffer.ToPointer();
            for(int i=0;i<got;i++){
                if(list[i].Type!=RIM_TYPEMOUSE || list[i].Handle==IntPtr.Zero)continue;
                uint chars=0;
                if(GetRawInputDeviceInfo(list[i].Handle,RIDI_DEVICENAME,null,ref chars)==uint.MaxValue || chars==0 || chars>4096)continue;
                // Re-read path only for mouse entries; never show or keep the serial/path.
                var name=new StringBuilder((int)chars);
                if(GetRawInputDeviceInfo(list[i].Handle,RIDI_DEVICENAME,name,ref chars)==uint.MaxValue)continue;
                string path=name.ToString(); string product=Product(path,list[i].Type);
                var suffix=Regex.Match(path,@"&MI_[A-F0-9]{2}(?:&COL[A-F0-9]{2})?",RegexOptions.IgnoreCase);
                if(suffix.Success)product=product==null?null:product+"   "+suffix.Value.ToUpperInvariant().Replace("&"," ");
                if(product!=null)result.Add(new Choice{Handle=list[i].Handle,Identity=path,Name=product+"  #"+(result.Count+1)});
            }
        } finally{Marshal.FreeHGlobal(buffer);}
        return result;
    }
    internal static bool Register(IntPtr hwnd) {
        var d=new Registration {Page=1,Usage=2,Flags=RIDEV_DEVNOTIFY,Target=hwnd};
        return RegisterRawInputDevices(&d,1,(uint)sizeof(Registration));
    }
    internal static bool Unregister(){
        var d=new Registration {Page=1,Usage=2,Flags=RIDEV_REMOVE,Target=IntPtr.Zero};
        return RegisterRawInputDevices(&d,1,(uint)sizeof(Registration));
    }
    internal enum ReadResult {Skipped,Motion,OtherReport,Error}
    internal static ReadResult Read(IntPtr message,IntPtr selected,Session log,long stamp){
        Header h=new Header();
        uint hs=(uint)sizeof(Header),bytes=hs;
        if(GetRawInputData(message,RID_HEADER,&h,ref bytes,hs)!=hs)return ReadResult.Error;
        // Device filtering occurs BEFORE reading any payload. No keyboard registration.
        if(h.Device!=selected || h.Device==IntPtr.Zero || h.Type!=RIM_TYPEMOUSE)return ReadResult.Skipped;
        if(!Matches(h,selected))return ReadResult.Error;
        Input r=new Input();bytes=(uint)sizeof(Input);
        if(GetRawInputData(message,RID_INPUT,&r,ref bytes,hs)!=(uint)sizeof(Input) || !Matches(r.Header,selected))
            return ReadResult.Error;
        bool relative=(r.Mouse.Flags&1)==0;
        bool queued=(GetQueueStatus(QS_RAWINPUT)&(QS_RAWINPUT<<16))!=0;
        return log.Add(stamp,r.Mouse.X,r.Mouse.Y,relative,(r.Mouse.Flags&8)!=0,queued)?ReadResult.Motion:ReadResult.OtherReport;
    }
}
}
