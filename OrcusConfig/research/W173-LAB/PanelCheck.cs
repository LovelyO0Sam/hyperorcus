using System;using System.IO;using System.Linq;
namespace OrcusConfig {
internal static class PanelCheck {
 static void Must(bool x){if(!x)throw new Exception("assert");}
 static void Bad(Action f){try{f();}catch(IOException){return;}throw new Exception("malformed accepted");}
 static void Main(){
 const uint n=0x12345678;
 foreach(string action in new[]{"stats","arm","arm75","arm81","arm87","arm90","soak","play","stop"}){
 var q=Orcus.Request76(n,action);Must(q.Length==65&&q[8]==0x76&&q[14]==0x6e&&BitConverter.ToUInt32(q,9)==n);
 var a=(byte[])q.Clone();a[1]=0xa1;a[4]=(byte)(action=="stats"?58:10);a[15]=102;a[16]=1;
 var s=Orcus.Decode76(a,n,action);Must(s!=null);
 Bad(()=>Orcus.Decode76(a,n+1,action));
 foreach(int k in new[]{0,1,3,4,7,8,9,10,11,12,13,14,15,16}){var b=(byte[])a.Clone();b[k]^=128;Bad(()=>Orcus.Decode76(b,n,action));}
 if(action=="stats"){Must(s.Idle);Must(s.Describe().Contains("115")); var phase=(byte[])a.Clone();Buffer.BlockCopy(BitConverter.GetBytes((uint)(100+(96<<16))),0,phase,57,4);Buffer.BlockCopy(BitConverter.GetBytes((uint)(110+(5<<16))),0,phase,61,4);Must(Orcus.Decode76(phase,n,action).Describe().Contains("96 / 100 / 110"));var b=(byte[])a.Clone();b[17+20+3]=255;Bad(()=>Orcus.Decode76(b,n,action));}
 }
 var r=Orcus.Request76(n,"route");Must(r[6]==0x96&&r[8]==0x7a&&r[13]==0x4a&&r[14]==0x7e);
 r[1]=0xa1;r[4]=58;r[15]=102;r[16]=1;r[17]=3;r[20]=128;
 Must(Orcus.Decode76(r,n,"route").Describe().Contains("CH3"));
 foreach(int k in new[]{4,8,9,13,14,15,16,58,60}){var t=(byte[])r.Clone();t[k]^=128;Bad(()=>Orcus.Decode76(t,n,"route"));}
 var bus=Orcus.Request76(n,"bus");Must(bus[13]==0x4b);
 bus[1]=0xa1;bus[4]=58;bus[15]=102;bus[16]=1;bus[20]=128;bus[21]=2;
 Must(Orcus.Decode76(bus,n,"bus").Describe().Contains("8 MHz"));
 Bad(()=>Orcus.Decode76(bus,n,"route"));Bad(()=>Orcus.Decode76(r,n,"bus"));
 Console.WriteLine("PASS W166 route and sync");
 }
}
}

