using System;
using System.IO;
using System.Linq;
using System.Threading;
using System.Security.Cryptography;
namespace OrcusConfig {
 internal partial class Orcus {
  internal static byte[] Request80(byte page,uint n){if(page!=0x51&&page!=0x52)throw new ArgumentException();var q=MouseRequest76(n);q[13]=page;return q;}
  internal static byte[] Decode80(byte[] a,byte page,uint n){var q=Request80(page,n);if(a==null||a.Length!=65||a[0]!=0)throw new IOException("Bad frame");if(a[5]!=1||a[6]!=0x96)return null;
   if((a[1]!=0xa1&&a[1]!=2)||a[3]!=2||a[4]!=18||a[7]!=0||a[8]!=0x76||!a.Skip(9).Take(6).SequenceEqual(q.Skip(9).Take(6))||a[15]!=81||a[16]!=1)throw new IOException("W81 nonce/target/schema mismatch");return a.Skip(17).Take(8).ToArray();}
  internal byte[] Read80(byte page){
#if EMULATE
   throw new Exception("offline only");
#else
   if(!ViaReceiver)throw new IOException("Crystal receiver only");uint n=0;using(var rng=RandomNumberGenerator.Create()){var b=new byte[4];while(n==0){rng.GetBytes(b);n=BitConverter.ToUInt32(b,0);}}
   var q=Request80(page,n);Check(HidD_SetFeature(handle,q,65),"W81 GET failed");for(int i=0;i<32;i++){Thread.Sleep(20);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"W81 read failed");var s=Decode80(a,page,n);if(s!=null)return s;}throw new IOException("W81 diag timeout");
#endif
  }
 }
 internal static class Read80Diag {
  static string Format(byte[] a,byte[] z){for(int i=1;i<8;i++)if(a[i]>a[i-1])throw new IOException("Invalid strict stages");if(z[0]>a[7]||z[1]>a[2]||z[2]>z[1]||z[3]>z[2]||z[4]>z[3])throw new IOException("Invalid shadow stages");if(a[0]>0&&(z[5]>z[7]||z[7]>z[6]))throw new IOException("Invalid phase extrema");string[] names={"TAGGED","SEQ_MATCH","LINK","RANGE","INDEX","CLOCK","STEP","TIME","LINEAR_VOTES","SHADOW_CLOCK","SHADOW_STEP","SHADOW_TIME","CIRCULAR_VOTES","PHASE_MIN","PHASE_MAX","PHASE_LAST"};var v=a.Concat(z).ToArray();return String.Join(" ",names.Select((n,i)=>n+"="+v[i]));}
  static void Test(){uint n=0x12345678;int c=0;foreach(byte page in new byte[]{0x51,0x52}){var q=Orcus.Request80(page,n);q[1]=0xa1;q[4]=18;q[15]=81;q[16]=1;q[17]=5;if(Orcus.Decode80(q,page,n)[0]!=5)throw new Exception("decode");foreach(int k in new[]{0,1,3,4,7,8,9,10,11,12,13,14,15,16}){var b=(byte[])q.Clone();b[k]^=128;try{Orcus.Decode80(b,page,n);throw new Exception("accepted mutation "+k);}catch(IOException){c++;}}}var s=Format(new byte[]{5,5,5,0,0,0,0,0},new byte[]{0,5,4,4,4,1,124,5});if(!s.Contains("CIRCULAR_VOTES=4"))throw new Exception("format");Console.WriteLine("PASS "+c+" parser rejects and circular census");}
  static int Main(string[] args){try{if(args.Length==1&&args[0]=="--selftest")Test();else{using(var d=new Orcus(true)){var snap=d.Once29(0);if(snap.Active)throw new IOException("Read final census after R29 auto stops");Console.WriteLine(Format(d.Read80(0x51),d.Read80(0x52)));}}return 0;}catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}}
 }
}