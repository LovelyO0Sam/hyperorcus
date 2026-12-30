// Temporary sensor-timing A/B for E7 real-device observation. No persistence.
using System;
using System.Diagnostics;
using System.IO;
using System.Threading;

namespace OrcusConfig {
internal partial class Orcus {
    void ConfirmE7Timing(byte id) {
        var raw=Command(5,12);
        Check(Applied(raw) && raw[2]==id, "Unexpected sensor timing readback");
        Console.WriteLine("timing_readback="+BitConverter.ToString(raw));
    }
    void RunTemporaryTiming(byte target,int count) {
        string python=@"D:\SuperLamzu\.venv\Scripts\python.exe";
        Check(File.Exists(python)&&File.Exists("phase_e7_series.py"),"Missing E7 test tools");
        {
            int profile=NativeProfile();
            byte beforeId=Command(5,12)[2];
            int beforeIdInt=beforeId;
            Check(beforeIdInt!=target,"Target timing already active; no A/B");
            var before=Run();
            Check(before.Beta10 && before.Supported && !before.Pending &&
                  before.Values.Id==35 && before.Values.UsbLead==35 &&
                  before.FreshSpi && before.FreshSof && profile==1 &&
                  NativeHz(ProfileByte(profile,0x80))==8000 &&
                  ProfileByte(profile,0x89)==0, "Unexpected baseline; no timing test");
            ConfirmE7Timing(35);
            var psi=new ProcessStartInfo(python,
                "-B phase_e7_series.py moving --count "+count+" --interval 0.18") {
                UseShellExecute=false,CreateNoWindow=true
            };
            try {
                Change(new Settings{Id=target},true,false);
                ConfirmE7Timing(target);
                Console.WriteLine("E7 timing test START: target="+target+" count="+count);
                Console.Out.Flush();
                using(var child=Process.Start(psi)) {
                    Check(child.WaitForExit(count*650+10000) && child.ExitCode==0,
                          "E7 sampling interrupted");
                }
                Console.WriteLine("E7 timing test STOP");
                Console.Out.Flush();
            } finally {
                var current=Command(5,12);
                if(current[2]!=35) {
                    Change(new Settings{Id=35},true,false);
                }
                ConfirmE7Timing(35);
                var restored=Run();
                Check(restored.Values.SameRadio(before.Values) &&
                      restored.Values.UsbLead==before.Values.UsbLead &&
                      restored.Values.SameTiming(before.Values) && !restored.Pending &&
                      NativeProfile()==profile && ProfileByte(profile,0x89)==0,
                      "Timing restoration mismatch");
                Console.WriteLine("restored timing=35; no save");
            }
        }
    }
    static int Main(string[] args) {
        try {
            if(args.Length==1 && args[0]=="status") {
                using(var d=new Orcus(false)) {
                    int p=d.NativeProfile();var s=d.Run();
                    Console.WriteLine("profile={0} hz={1} id={2} pending={3} usb={4} lock8={5} lead={6}",
                        p,NativeHz(d.ProfileByte(p,0x80)),s.Values.Id,s.Pending,
                        s.Values.UsbLead,s.Values.Lock8,s.Values.Lead);
                }
                return 0;
            }
            if(args.Length==2 && args[0]=="--temporary-id") {
                int target=int.Parse(args[1]);
                Check(target>=0&&target<38,"Target must be a non-follow timing id 0..37");
                using(var d=new Orcus(false)) d.RunTemporaryTiming((byte)target,55);
                return 0;
            }
            if(args.Length==4 && args[0]=="--temporary-id" && args[2]=="--count") {
                int target=int.Parse(args[1]);
                int count=int.Parse(args[3]);
                Check(target>=0&&target<38,"Target must be a non-follow timing id 0..37");
                Check(count>=10&&count<=100,"Count must be 10..100");
                using(var d=new Orcus(false)) d.RunTemporaryTiming((byte)target,count);
                return 0;
            }
            Console.Error.WriteLine("Usage: PhaseE7Timing status | --temporary-id N [--count M]");
            return 2;
        } catch(Exception e) {
            Console.Error.WriteLine(e.Message);
            return 1;
        }
    }
}
}
