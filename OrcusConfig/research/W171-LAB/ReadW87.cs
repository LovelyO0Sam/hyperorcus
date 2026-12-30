using System;
using System.Threading;
namespace OrcusConfig {
 internal static class ReadW76 {
  static int Main(){try{using(var dev=new Orcus(false)){
    Console.WriteLine("host_utc,page,report_hex");
    for(int i=0;i<2;i++){var s=dev.Once76("stats");Console.WriteLine(s.Utc+",stats,"+s.Raw);if(!s.Idle)throw new Exception("unexpected active lease");Thread.Sleep(300);}
    return 0;
  }}catch(Exception ex){Console.Error.WriteLine(ex.Message);return 1;}}
 }
}


