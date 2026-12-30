using System;
using System.IO;
using System.Linq;
namespace OrcusConfig {
class PanelCheck {
 static void Must(bool x){if(!x)throw new Exception("assert");}
 static void Bad(Action f){try{f();}catch(IOException){return;}catch(InvalidDataException){return;}throw new Exception("accepted malformed input");}
 static void Main(){
 const uint n=0x12345678;
 var q=Orcus.Request(n);Must(q.Length==65&&BitConverter.ToString(q,0,15)=="00-00-00-00-08-01-96-00-67-78-56-34-12-47-67"&&q.Skip(15).All(x=>x==0));
 var a=new byte[]{0}.Concat(File.ReadAllBytes(@"..\research\W67-MOTION-BURST-LAB\mock.bin")).ToArray();
 Bad(()=>Orcus.Decode(a,n));a[1]=0xa1;
 Must(Orcus.Decode(a,n).Describe().Contains("4503599627370494")&&Orcus.Decode(a,n).Raw.Length==130);
 Bad(()=>Orcus.Decode(a,n+1));Bad(()=>Orcus.Decode(a.Skip(1).ToArray(),n));
 foreach(int k in new[]{0,1,3,4,7,8,9,10,11,12,13,14,15,16,24,26,52}){
  var b=(byte[])a.Clone();b[k]^=128;Bad(()=>Orcus.Decode(b,n));}
 a[6]=0;Must(Orcus.Decode(a,n)==null);
 var d=new byte[]{0}.Concat(File.ReadAllBytes(@"..\research\W67-MOTION-BURST-LAB\stats.bin")).ToArray();
 d[1]=0xa1;Bad(()=>Orcus.Decode(d,n));
 Must(Orcus.Request(n,true)[13]==0x48);
 var desc=Orcus.Decode(d,n,true).Describe();
 Must(desc.Contains("SPI END")&&desc.Contains("U37")&&desc.Contains("8 / 8")&&desc.Contains("匹配"));
 d[64]=1;Bad(()=>Orcus.Decode(d,n,true));
 Must(Snapshot.Budget(46.25m,2,1,8).Contains((-0.75m).ToString("F2")));
 var lines="time_ns,event 0,read 100000,exposure 200000,exposure 201000,fall 220000,u37 301000,exposure 302000,fall 303000,fall 401000,exposure 501000,exposure 520000,read".Split(' ');
 var s=Trace.Analyze(lines);Console.WriteLine(s);Must(s.Contains("u37   n=1")&&s.Contains("1000")&&s.Contains("无边沿 1")&&s.Contains("多边沿 1")&&s.Contains("单边沿 1"));
 foreach(string bad in new[]{"10,fall","520000,read","520000,write","520000,u99","-1,usb"})Bad(()=>Trace.Analyze(lines.Concat(new[]{bad})));
 Bad(()=>Trace.Analyze(lines.Take(4))); Console.WriteLine("PASS");
 }
}
}
