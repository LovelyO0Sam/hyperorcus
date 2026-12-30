// ORCUS Control Studio diagnostic. Only the wired configuration interface.
using System;
using System.Diagnostics;
using System.IO;
namespace OrcusConfig {
internal partial class Orcus {
    void ConfirmTiming(byte id) {
        var raw=Command(5,12);
        Check(Applied(raw) && raw[2]==id && raw[11]==1 &&
              raw[8]==(id==38?25:24) && raw[9]==(id==38?4:2) && raw[10]==raw[9],
              "Unexpected FPS register readback");
        Console.WriteLine("active="+BitConverter.ToString(raw));
    }
    void Compare(State before,int profile) {
        Check(before.Beta10 && before.Supported && !before.Pending &&
              before.Values.Id==35 && before.Values.UsbLead==35 &&
              before.FreshSpi && before.FreshSof && profile==1 &&
              NativeHz(ProfileByte(profile,0x80))==8000 && ProfileByte(profile,0x89)==0,
              "Baseline changed, no timing test");
        ConfirmTiming(35);
        string python=@"D:\SuperLamzu\.venv\Scripts\python.exe";
        Check(File.Exists(python) && File.Exists("phase_e5_series.py"),"Missing test files");
        try {
            Change(new Settings { Id=38 },true,false);
            ConfirmTiming(38);
            using(var child=Process.Start(new ProcessStartInfo(python,
                "-B phase_e5_series.py moving --version e6") {UseShellExecute=false,CreateNoWindow=true})) {
                Check(child.WaitForExit(22000) && child.ExitCode==0,"Sampling interrupted");
            }
        } finally {
            var current=Command(5,12);
            if(current[2]==38)Change(new Settings { Id=35 },true,false);
            ConfirmTiming(35);
            var restored=Run();
            Check(restored.Values.SameRadio(before.Values) && restored.Values.UsbLead==before.Values.UsbLead &&
                  restored.Values.SameTiming(before.Values) && !restored.Pending && NativeProfile()==profile &&
                  ProfileByte(profile,0x89)==0,"Restoration mismatch");
            Console.WriteLine("restored 35; no save");
        }
    }
    static int Main(string[] args) {
        try {
            if(args.Length!=1 || (args[0]!="status" && args[0]!="--temporary-x1"))return 2;
            using(var d=new Orcus(false)) {
                int p=d.NativeProfile();
                var s=d.Run();
                Console.WriteLine("profile={0} hz={1} nativeMS={2} timing={3} id={4} pending={5} usb={6} wireless={7} lock8={8} lead={9} direct={10}",
                  p,NativeHz(d.ProfileByte(p,0x80)),d.ProfileByte(p,0x89),s.Timing,s.Values.Id,s.Pending,s.Values.UsbLead,s.Values.Lock,s.Values.Lock8,s.Values.Lead,s.Values.Direct);
                Console.WriteLine(BitConverter.ToString(d.Command(5,12)));
                if(args[0]=="--temporary-x1")d.Compare(s,p);
            }
            return 0;
        } catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
    }
}
}
