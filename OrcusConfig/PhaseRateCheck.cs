// Read-only experiment using Qiye-Theideamaker/ViperV4Pro-OpenConfig ORCUS transport.
using System;
namespace OrcusConfig {
internal partial class Orcus {
    static int Main(string[] args) {
        try {
            if(args.Length!=1 || (args[0]!="wired" && args[0]!="wireless" && args[0]!="receiver"))return 2;
            using(var d=new Orcus(args[0]!="wired")) {
                if(args[0]=="receiver"){
                    var m=d.NativeCallTarget(1,0,0x8b,6,2);
                    Check(m.Length==6 && m[2]==55 && m[3]==176 && m[4]==0 && m[5]==66,"paired model mismatch");
                    var v=d.NativeCallTarget(0,0,0x81,16);
                    Check(v.Length>=4 && v[0]==0 && v[1]==0 && v[2]==1 && v[3]==9,"receiver version mismatch");
                    Console.WriteLine("Crystal paired model 37B0:0042, version 0.0.1.9");
                } else {
                    d.CheckRelay();
                    int p=d.NativeProfile(), hz=NativeHz(d.ProfileByte(p,0x80));
                    Console.WriteLine("{0} profile={1} rate={2}",args[0],p,hz);
                    if(hz!=8000)return 3;
                }
            }
            return 0;
        } catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
    }
}
}
