using System;
namespace OrcusConfig {
 internal static class ReadOnly {
  static int Main(){
   using(var dev=new Orcus(false)){
    var p=dev.Session(-1);
    if(p.Length!=50 || p[18]!=63)throw new Exception("W63 not confirmed");
    Console.WriteLine("utc="+DateTime.UtcNow.ToString("o"));
    Console.WriteLine("session_hex="+BitConverter.ToString(p).Replace("-",""));
    Console.WriteLine("version="+p[18]);
    for(int i=2;i<=8;i++)if(p[i]!=0)return 1;
    Console.WriteLine("profile_rate_hz="+dev.ReadExperimentRate().Poll);
    return 0;
   }
  }
 }
}
