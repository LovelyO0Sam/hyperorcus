using System;
using System.IO;
using System.Linq;
using System.Threading;
using System.Security.Cryptography;
namespace OrcusConfig {
 internal partial class Orcus {
  internal static byte[] PassiveRequest77(uint n){var q=MouseRequest76(n);q[3]=0;q[13]=0x51;return q;}
  internal static byte[] PassiveDecode77(byte[] a,uint n){var q=PassiveRequest77(n);if(a==null||a.Length!=65||a[0]!=0)throw new IOException("Bad report length");if(a[5]!=1||a[6]!=0x96)return null;
   if((a[1]!=0xa1&&a[1]!=2)||a[3]!=0||a[4]!=18||a[7]!=0||a[8]!=0x76||!a.Skip(9).Take(6).SequenceEqual(q.Skip(9).Take(6))||a[15]!=76||a[16]!=1)throw new IOException("W77 nonce, target or schema mismatch");
   var c=a.Skip(17).Take(8).ToArray();if(c[1]>c[0]||c[2]>c[0]||c[3]>c[2]||c[4]>c[2]||c[5]>c[4]||c[6]>c[5]||c[7]>c[5])throw new IOException("Counters inconsistent");return c;}
  internal byte[] PassiveRead77(){
#if EMULATE
   throw new Exception("offline only");
#else
   if(ViaReceiver)throw new IOException("Wired mouse only");uint n=0;using(var rng=RandomNumberGenerator.Create()){var b=new byte[4];while(n==0){rng.GetBytes(b);n=BitConverter.ToUInt32(b,0);}}
   var q=PassiveRequest77(n);Check(HidD_SetFeature(handle,q,65),"W77 read request failed");for(int i=0;i<32;i++){Thread.Sleep(20);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"W77 read failed");var s=PassiveDecode77(a,n);if(s!=null)return s;}throw new IOException("W77 read timeout");
#endif
  }
 }
 internal static class Read77 {
  internal static string Format(byte[] c){string[] names={"TAGGED_CRC","SEQUENCE_MATCH","LINK_READY","PHASE_RANGE","NATIVE_OWNER","NATIVE_COMPARES","EVENTS_CLEAR","DYNAMIC_ZERO"};return String.Join(" ",names.Select((n,i)=>n+"="+c[i]));}
  static void Test(){uint n=0x12345678;var q=Orcus.PassiveRequest77(n);q[1]=0xa1;q[4]=18;q[15]=76;q[16]=1;byte[] c={63,0,63,63,63,60,30,20};Array.Copy(c,0,q,17,8);if(!Orcus.PassiveDecode77(q,n).SequenceEqual(c))throw new Exception("decode");int cases=0;foreach(int k in new[]{0,1,3,4,7,8,9,10,11,12,13,14,15,16}){var b=(byte[])q.Clone();b[k]^=128;try{Orcus.PassiveDecode77(b,n);throw new Exception("accepted mutation "+k);}catch(IOException){cases++;}}var bad=(byte[])q.Clone();bad[18]=64;try{Orcus.PassiveDecode77(bad,n);throw new Exception("accepted impossible count");}catch(IOException){cases++;}Console.WriteLine("PASS "+cases+" parser rejects");}
  internal static string Run(string action){using(var d=new Orcus(false)){if(action=="mouse-read")return Format(d.PassiveRead77());var before=d.Once29(0);if(action=="arm"){if(before.Active)throw new IOException("Already active");var base77=d.PassiveRead77();if(base77.Any(v=>v>192))throw new IOException("Counter saturation risk; reboot before another trial");var ms=d.MouseRead76();if(ms[0]!=0||ms[1]!=0)throw new IOException("Passive firmware required");d.Once29(1);}else if(action=="stop"&&before.Active)d.Once29(2);else if(action!="read"&&action!="stop")throw new IOException("invalid action");var after=d.Once29(0);if(action=="stop"&&after.Active)throw new IOException("STOP unconfirmed");return "ACTIVE="+after.Active+" COUNT="+after.Count+" LAST="+after.Last+"\r\n"+Format(d.PassiveRead77());}}
  static int Main(string[] args){try{if(args.Length!=1)throw new ArgumentException("read | mouse-read | arm | stop | --selftest");if(args[0]=="--selftest")Test();else Console.WriteLine(Run(args[0]));return 0;}catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}}
 }
}