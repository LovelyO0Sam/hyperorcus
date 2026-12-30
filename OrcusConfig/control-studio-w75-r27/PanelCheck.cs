using System;using System.IO;using System.Linq;
namespace OrcusConfig {
internal static class PanelCheck {
 static void Must(bool x){if(!x)throw new Exception("assert");}
 static void Bad(Action f){try{f();}catch(IOException){return;}throw new Exception("malformed accepted");}
 static void Main(){
 const uint n=0x12345678;
 foreach(string action in new[]{"stats","arm","arm75","arm81","arm87","arm90","soak","play","stop","rfstats","rfarm","rfstop"}){
 var q=Orcus.Request75(n,action);Must(q.Length==65&&q[8]==0x75&&q[14]==0x75&&BitConverter.ToUInt32(q,9)==n);
 var a=(byte[])q.Clone();a[1]=0xa1;a[4]=(byte)((action=="stats"||action=="rfstats")?58:10);a[15]=75;a[16]=1;
 var s=Orcus.Decode75(a,n,action);Must(s!=null);
 Bad(()=>Orcus.Decode75(a,n+1,action));
 foreach(int k in new[]{0,1,3,4,7,8,9,10,11,12,13,14,15,16}){var b=(byte[])a.Clone();b[k]^=128;Bad(()=>Orcus.Decode75(b,n,action));}
 if(action=="rfstats"){Must(s.Describe().Contains("8192"));var b=(byte[])a.Clone();Buffer.BlockCopy(BitConverter.GetBytes((uint)8193),0,b,17+24,4);Bad(()=>Orcus.Decode75(b,n,action));}if(action=="stats"){Must(s.Idle);Must(s.Describe().Contains("115")); var phase=(byte[])a.Clone();Buffer.BlockCopy(BitConverter.GetBytes((uint)(100+(96<<16))),0,phase,57,4);Buffer.BlockCopy(BitConverter.GetBytes((uint)(110+(5<<16))),0,phase,61,4);Must(Orcus.Decode75(phase,n,action).Describe().Contains("96 / 100 / 110"));var b=(byte[])a.Clone();b[17+20+3]=255;Bad(()=>Orcus.Decode75(b,n,action));}
 }
 Console.WriteLine("PASS");
 }
}
}

