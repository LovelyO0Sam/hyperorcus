using System;using System.IO;using System.Linq;
namespace OrcusConfig {
internal static class PanelCheck {
 static void Must(bool x){if(!x)throw new Exception("assert");}
 static void Bad(Action f){try{f();}catch(IOException){return;}throw new Exception("malformed accepted");}
 static void Main(){
 const uint n=0x12345678;
 foreach(string action in new[]{"stats","arm","stop"}){
 var q=Orcus.Request71(n,action);Must(q.Length==65&&q[8]==0x71&&q[14]==0x71&&BitConverter.ToUInt32(q,9)==n);
 var a=(byte[])q.Clone();a[1]=0xa1;a[4]=(byte)(action=="stats"?58:10);a[15]=71;a[16]=1;
 var s=Orcus.Decode71(a,n,action);Must(s!=null);
 Bad(()=>Orcus.Decode71(a,n+1,action));
 foreach(int k in new[]{0,1,3,4,7,8,9,10,11,12,13,14,15,16}){var b=(byte[])a.Clone();b[k]^=128;Bad(()=>Orcus.Decode71(b,n,action));}
 if(action=="stats"){Must(s.Idle);Must(s.Describe().Contains("115"));var b=(byte[])a.Clone();b[17+20+2]=1;Bad(()=>Orcus.Decode71(b,n,action));}
 }
 Console.WriteLine("PASS");
 }
}
}
