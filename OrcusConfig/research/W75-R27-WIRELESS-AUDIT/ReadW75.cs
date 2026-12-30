using System;
using System.Threading;
namespace OrcusConfig {
 internal static class ReadW75 {
  static int Main(){try{using(var dev=new Orcus(false)){
    Console.WriteLine("host_utc,page,report_hex");
    for(int i=0;i<2;i++){var s=dev.Once75("stats");Console.WriteLine(s.Utc+",stats,"+s.Raw);if(!s.Idle)throw new Exception("unexpected wired lease");var r=dev.Once75("rfstats");Console.WriteLine(r.Utc+",rfstats,"+r.Raw);if(r.W[0]!=0||r.W[6]!=0)throw new Exception("unexpected wireless arm");Thread.Sleep(300);}
    return 0;
  }}catch(Exception ex){Console.Error.WriteLine(ex.Message);return 1;}}
 }
}
