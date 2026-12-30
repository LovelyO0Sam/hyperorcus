using System;
using System.Threading;
using System.Diagnostics;
namespace OrcusConfig {
 internal static class TrialW71 {
  static void Print(Snapshot71 s){Console.WriteLine(s.Utc+","+s.Action+","+s.Raw);}
  static int Main(){
   Console.WriteLine("host_utc,page,report_hex");
   try{using(var dev=new Orcus(false)){
    var baseline=dev.Once71("stats");Print(baseline);if(!baseline.Idle)throw new Exception("already active; refuse ARM");
    // Exactly one ARM. No retry even if the acknowledgment is lost.
    var ack=dev.Once71("arm");Print(ack);
    var sw=Stopwatch.StartNew();Snapshot71 last=null;
    while(sw.ElapsedMilliseconds<2800){
     Thread.Sleep(80);
     try{last=dev.Once71("stats");Print(last);if(last.Idle&&sw.ElapsedMilliseconds>120)break;}
     catch(Exception e){Console.Error.WriteLine("Read-only sample rejected: "+e.Message);}
    }
    if(last==null||!last.Idle){
     Thread.Sleep(500);
     try{last=dev.Once71("stats");Print(last);}catch(Exception e){Console.Error.WriteLine(e.Message);}
    }
    if(last!=null&&!last.Idle){
     var stop=dev.Once71("stop");Print(stop);Thread.Sleep(200);last=dev.Once71("stats");Print(last);
    }
    if(last==null||!last.Idle){Console.Error.WriteLine("restoration not yet confirmed; do not ARM again");return 2;}
    Console.Error.WriteLine("LEASE_AND_OWNER_ZERO");
    return 0;
   }}catch(Exception e){Console.Error.WriteLine(e.Message+"; no repeat ARM; hardware lease expires");return 1;}
  }
 }
}
