using System;
using System.IO;
using System.Linq;
using System.Globalization;
using System.Runtime.InteropServices;

namespace ReportLab{
internal static class Tests{
    static void Check(bool ok,string test){if(!ok)throw new Exception(test);Console.WriteLine("PASS "+test);}
    static bool Near(double a,double b){return Math.Abs(a-b)<1e-6;}
    internal static void Run(){
        Check(IntPtr.Size==8 && Marshal.SizeOf(typeof(Raw.Header))==24 && Marshal.SizeOf(typeof(Raw.Input))==48 &&
            Marshal.SizeOf(typeof(Raw.Registration))==16 && Marshal.SizeOf(typeof(Raw.DeviceList))==16 &&
            Marshal.OffsetOf(typeof(Raw.Motion),"X").ToInt32()==12 && Marshal.OffsetOf(typeof(Raw.Motion),"Y").ToInt32()==16,
            "native x64 mouse header/data offsets and sizes");
        Check(Raw.Product(@"\\?\HID#VID_37b0&PID_0042&MI_00#abc",0)!=null &&
              Raw.Product(@"\\?\HID#VID_37B0&PID_0036&MI_00&COL01#abc",0)!=null,"exact wired and receiver mouse path");
        foreach(var name in new[]{@"\\?\HID#VID_37B0&PID_0043#abc",@"\\?\HID#VID_37B0&PID_0037#abc",
                                 @"\\?\HID#VID_046D&PID_0042#abc",@"\\?\HID#VID_37B0&PID_00421#abc","VID_37B0&PID_0042#abc"})
            Check(Raw.Product(name,0)==null,"reject nonmatching mouse or bootloader path");
        Check(Raw.Product(@"\\?\HID#VID_37B0&PID_0042#abc",1)==null,"reject keyboard type");
        var a=new IntPtr(17); var b=new IntPtr(19);
        var hdr=new Raw.Header{Device=a,Type=0,Size=48};
        Check(Raw.Matches(hdr,a) && !Raw.Matches(hdr,b) && !Raw.Matches(hdr,IntPtr.Zero),"exact selected handle only");
        hdr.Type=1;Check(!Raw.Matches(hdr,a),"reject wrong input type");
        hdr.Type=0;hdr.Size=47;Check(!Raw.Matches(hdr,a),"reject unexpected payload length");
        foreach(int hz in new[]{1000,2000,4000,8000}){
            var r=new Session(hz,1000000);int t=1000000/hz;
            for(int i=0;i<hz*5;i++)r.Add(1000+i*t,2,-1,true,true,false);
            r.Add(9999999,100,200,false,false,false);
            r.Add(9999999,0,0,true,false,false);
            var s=r.Analyze();
            Check(s.Reports==hz*5 && Near(s.Hz,hz) && Near(s.P50,t) && Near(s.P95,t) && Near(s.P99,t)
                && s.Long==0 && s.Short==0 && r.X==2L*hz*5 && r.Y==-hz*5 && r.AbsX==2L*hz*5 && r.AbsY==hz*5
                && r.Absolute==1 && r.Zero==1,"ideal "+hz+" Hz and displacement/zero/absolute policy");
        }
        var l=new Session(8000,1000000);
        foreach(long tick in new long[]{10,135,135,136,635,760})l.Add(tick,1,0,true,false,true);
        var z=l.Analyze();
        Check(z.Long==1 && z.Short==2 && z.SameTick==1 && z.Gap2==1 && Near(z.P99,499) && l.QueuedHint==6,
            "retain burst and long-gap samples, no synthesized 125 us values");
        var writer=new StringWriter(CultureInfo.InvariantCulture);l.Export(writer);
        string[] x=writer.ToString().Split(new[]{'\r','\n'},StringSplitOptions.RemoveEmptyEntries);
        Check(x.Length==7 && x[0]=="timestamp_us" && x[1]=="0.000000000" && x[2]=="125.000000000" && x[3]==x[2]
            && x[4]=="126.000000000" && x[5]=="625.000000000","Studio-compatible relative monotonic timestamps; duplicate timestamps preserved");
        l.Add(750,5,0,true,false,false);Check(l.ClockFault && l.Count==6,"clock regression rejected, not silently sorted");
        var n=new Session(8000,10000000);n.Add(10,int.MinValue,int.MaxValue,true,false,false);
        Check(n.AbsX==2147483648L && n.AbsY==2147483647L && n.Analyze().Intervals==0,"large movement and single-sample safety");
        bool blocked=false;try{n.Export(new StringWriter());}catch(InvalidOperationException){blocked=true;}
        Check(blocked,"empty/single sample cannot export");
        var bound=new Session(8000,1000000);for(int i=0;i<=200000;i++)bound.Add(i,1,0,true,false,false);
        Check(bound.Overflow && bound.Count==200000,"fixed memory, bounded capture");
    }
}}
