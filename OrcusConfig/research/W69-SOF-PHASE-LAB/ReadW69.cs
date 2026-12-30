using System;
using System.Threading;
namespace OrcusConfig {
 internal static class ReadW69 {
  static int Main(){
   Console.WriteLine("host_utc,page,report_hex");
   try {
    using(var device=new Orcus(false)){
     foreach(bool stats in new[]{false,true,true,false}){
      var s=device.Once(stats);
      Console.WriteLine(s.Utc+","+(stats?"stats":"resources")+","+s.Raw);
      Thread.Sleep(500);
     }
    }
    return 0;
   }catch(Exception ex){Console.Error.WriteLine(ex.Message);return 1;}
  }
 }
}
