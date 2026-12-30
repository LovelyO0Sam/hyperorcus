using System;
namespace OrcusConfig {
 internal static class RF75 {
  static void Print(Snapshot75 w){Console.WriteLine(w.Utc+","+w.Action+","+w.Raw);}
  static int Main(string[] args){
   try{
    if(args.Length!=1||!(args[0]=="read"||args[0]=="arm"||args[0]=="stop"))throw new Exception("require one explicit action");
    using(var d=new Orcus(false)){
     var b=d.Once75("stats");Print(b);if(!b.Idle)throw new Exception("wired PLL not idle");
     var r=d.Once75("rfstats");Print(r);
     if(args[0]=="arm"){
      if(r.W[0]!=0)throw new Exception("RF already armed; no repeat");
      Print(d.Once75("rfarm"));r=d.Once75("rfstats");Print(r);
      if(r.W[0]!=1||r.W[6]!=8192)throw new Exception("RF arm unconfirmed; do not repeat");
     }else if(args[0]=="stop"){
      if(r.W[0]!=0){Print(d.Once75("rfstop"));r=d.Once75("rfstats");Print(r);}
      if(r.W[0]!=0)throw new Exception("RF stop unconfirmed; no repeat");
     }
     Console.Error.WriteLine(r.Describe());return 0;
    }
   }catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
  }
 }
}
