using System;
using System.IO;
using System.Threading;
namespace OrcusConfig {
class Wired {
 static int Main(string[] args){
 try{
 int count=args.Length==1&&args[0]=="sample"?32:1;
 using(var o=new Orcus(false))
 using(var f=new StreamWriter(new FileStream(DateTime.UtcNow.ToString("yyyyMMdd-HHmmssfff")+".csv",FileMode.CreateNew))){
 f.WriteLine("host_utc,report_hex");f.AutoFlush=true;
 for(int i=0;i<count;i++){
 if(i>0)Thread.Sleep(215+(i*37)%151);
 var s=o.Once();if(s==null)continue;f.WriteLine(s.Utc+","+s.Raw);
 if(i==0||i==count-1)Console.WriteLine(s.Utc+" "+s.Raw+"\n"+s.Describe());
 }
 }return 0;
 }catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
 }
}
}

