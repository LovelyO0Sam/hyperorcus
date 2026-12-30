using System;
using System.Threading;
using System.Diagnostics;
namespace OrcusConfig {
 internal static class TrialW73 {
  static void Print(int target,Snapshot73 s){Console.WriteLine(target+","+s.Utc+","+s.Action+","+s.Raw);}
  static int Main(){
   Console.WriteLine("target_us,host_utc,page,report_hex");
   try{using(var dev=new Orcus(false)){
    foreach(int target in new[]{75,81,87,90}){
     var baseline=dev.Once73("stats");Print(target,baseline);if(!baseline.Idle)throw new Exception("prior trial not idle");
     var ack=dev.Once73("arm"+target);Print(target,ack); // exactly one ARM per distinct target
     var sw=Stopwatch.StartNew();Snapshot73 last=null;
     while(sw.ElapsedMilliseconds<2800){
      Thread.Sleep(80);
      try{last=dev.Once73("stats");Print(target,last);if(last.Idle&&sw.ElapsedMilliseconds>120)break;}
      catch(Exception e){Console.Error.WriteLine("Read-only sample rejected: "+e.Message);}
     }
     if(last==null||!last.Idle){Thread.Sleep(500);try{last=dev.Once73("stats");Print(target,last);}catch(Exception e){Console.Error.WriteLine(e.Message);}}
     if(last!=null&&!last.Idle){Print(target,dev.Once73("stop"));Thread.Sleep(200);last=dev.Once73("stats");Print(target,last);}
     if(last==null||!last.Idle||last.W[4]!=115||last.W[7]!=3||last.W[1]!=16384||(last.W[8]>>8)!=target||last.W[11]>>16==0)throw new Exception("trial not completed and restored: "+target);
     Console.Error.WriteLine(String.Format("TARGET={0} TIMER_LAST={1} SPI_MIN={2} SPI_LAST={3} SPI_MAX={4} SPI_N={5} REJECT={6} WRITES={7} RESTORED={8}",target,last.W[2],last.W[10]>>16,last.W[10]&65535,last.W[11]&65535,last.W[11]>>16,last.W[3],last.W[0],last.W[4]));
     Thread.Sleep(350);
    }
    Console.Error.WriteLine("ALL FOUR TRIALS LEASE_AND_OWNER_ZERO");
    return 0;
   }}catch(Exception e){Console.Error.WriteLine(e.Message+"; abort all further ARM, lease expires");return 1;}
  }
 }
}
