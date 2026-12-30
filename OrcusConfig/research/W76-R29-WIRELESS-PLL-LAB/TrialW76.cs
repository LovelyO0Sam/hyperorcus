using System;
using System.Threading;
using System.Diagnostics;
namespace OrcusConfig {
 internal static class TrialW76 {
  static void Print(Snapshot76 s){Console.WriteLine(s.Utc+","+s.Action+","+s.Raw);}
  static int Main(){
   Console.WriteLine("host_utc,page,report_hex");
   try{using(var dev=new Orcus(false)){
    var baseline=dev.Once76("stats");Print(baseline);if(!baseline.Idle)throw new Exception("not idle");
    Print(dev.Once76("arm87"));
    var sw=Stopwatch.StartNew();Snapshot76 last=null;
    while(sw.ElapsedMilliseconds<2800){
     Thread.Sleep(80);
     try{last=dev.Once76("stats");Print(last);}
     catch(Exception e){Console.Error.WriteLine("Read-only sample rejected: "+e.Message);continue;}
     if(last.Idle&&sw.ElapsedMilliseconds>120)break;
     if(last.W[3]>0||last.W[7]==4){Console.Error.WriteLine("Guard rejected sample or native state changed");break;}
    }
    if(last!=null&&!last.Idle){Print(dev.Once76("stop"));Thread.Sleep(200);last=dev.Once76("stats");Print(last);}
    if(last==null||!last.Idle||last.W[4]!=115||last.W[7]!=3||last.W[1]!=16384||(last.W[8]>>8)!=87||last.W[11]>>16==0)throw new Exception("soak not fully completed and restored");
    Console.Error.WriteLine(String.Format("TARGET=87 TIMER_N={0} TIMER_LAST={1} SPI_MIN={2} SPI_LAST={3} SPI_MAX={4} SPI_N={5} REJECT={6} WRITES={7} RESTORED={8}",last.W[1],last.W[2],last.W[10]>>16,last.W[10]&65535,last.W[11]&65535,last.W[11]>>16,last.W[3],last.W[0],last.W[4]));
    return 0;
   }}catch(Exception e){Console.Error.WriteLine(e.Message+"; no repeat ARM, lease expires");return 1;}
  }
 }
}


