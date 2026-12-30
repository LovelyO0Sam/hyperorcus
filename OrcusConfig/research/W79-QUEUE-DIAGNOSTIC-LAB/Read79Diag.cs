using System;
using System.IO;
using System.Linq;
using System.Threading;
using System.Security.Cryptography;
namespace OrcusConfig {
 internal partial class Orcus {
  internal static byte[] DiagRequest79(uint n){var q=MouseRequest76(n);q[13]=0x51;return q;}
  internal static string DiagDecode79(byte[] a,uint n){var q=DiagRequest79(n);if(a==null||a.Length!=65||a[0]!=0)throw new IOException("Bad frame");if(a[5]!=1||a[6]!=0x96)return null;
   if((a[1]!=0xa1&&a[1]!=2)||a[3]!=2||a[4]!=18||a[7]!=0||a[8]!=0x76||!a.Skip(9).Take(6).SequenceEqual(q.Skip(9).Take(6))||a[15]!=79||a[16]!=1)throw new IOException("W79 nonce/target/schema mismatch");
   uint votes=BitConverter.ToUInt32(a,17);byte queued=a[21],attempted=a[22],dynamic=a[23],reason=a[24];if(attempted>queued||reason>6)throw new IOException("Malformed W79 counters");string[] causes={"none","debt_or_budget","link","stale","native_owner","event","dynamic"};return "VOTES="+votes+" QUEUED="+queued+" ATTEMPTED="+attempted+" DYNAMIC_OR_CLAMPED="+dynamic+" LAST_REJECT="+causes[reason];}
  internal string DiagRead79(){
#if EMULATE
   throw new Exception("offline only");
#else
   if(!ViaReceiver)throw new IOException("Crystal receiver only");uint n=0;using(var rng=RandomNumberGenerator.Create()){var b=new byte[4];while(n==0){rng.GetBytes(b);n=BitConverter.ToUInt32(b,0);}}
   var q=DiagRequest79(n);Check(HidD_SetFeature(handle,q,65),"W79 GET failed");for(int i=0;i<32;i++){Thread.Sleep(20);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"W79 read failed");var s=DiagDecode79(a,n);if(s!=null)return s;}throw new IOException("W79 diag timeout");
#endif
  }
 }
 internal static class Read79Diag {
  static void Test(){uint n=0x12345678;var q=Orcus.DiagRequest79(n);q[1]=0xa1;q[4]=18;q[15]=79;q[16]=1;q[17]=40;q[21]=3;q[22]=3;q[23]=125;q[24]=6;var s=Orcus.DiagDecode79(q,n);if(!s.Contains("VOTES=40")||!s.Contains("LAST_REJECT=dynamic"))throw new Exception("decode");int c=0;foreach(int k in new[]{0,1,3,4,7,8,9,10,11,12,13,14,15,16,24}){var b=(byte[])q.Clone();b[k]^=128;try{Orcus.DiagDecode79(b,n);throw new Exception("accepted mutation "+k);}catch(IOException){c++;}}Console.WriteLine("PASS "+c+" diagnostic parser rejects");}
  static int Main(string[] args){try{if(args.Length==1&&args[0]=="--selftest")Test();else{using(var d=new Orcus(true)){Console.WriteLine(d.DiagRead79());}}return 0;}catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}}
 }
}