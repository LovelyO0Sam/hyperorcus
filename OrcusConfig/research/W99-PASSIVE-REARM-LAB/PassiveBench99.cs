using System;
using System.IO;
using System.Threading;
using System.Diagnostics;
using System.Security.Cryptography;
namespace OrcusConfig {
 internal sealed class Passive99 {
  internal uint[] W;
  internal string Raw;
  internal uint Remaining {get{return W[9];}}
  internal uint Valid {get{return W[4];}}
  internal uint Rejected {get{return W[3]>>16;}}
  internal string Describe(){
   string t=Valid==0?"no qualified sample":String.Format("min/last/max={0}/{1}/{2} us",W[2]>>16,W[2]&65535,W[3]&65535);
   return String.Format("remaining_native_starts={0} callbacks={1} motion6={2} motion8={3} valid={4} rejected={5} {6} bins=0x{7:X2}. Software START-after-qualification to callback-entry; not exposure or electrical SPI latency.",Remaining,W[0],W[7],W[8],Valid,Rejected,t,W[11]);
  }
 }
 internal partial class Orcus {
  internal static byte[] Request99(uint nonce,int action){
   if(nonce==0||action<0||action>2)throw new ArgumentException();
   var q=new byte[65];q[4]=8;q[5]=1;q[6]=(byte)(action==0?0x96:0x16);q[8]=0x79;
   Buffer.BlockCopy(BitConverter.GetBytes(nonce),0,q,9,4);
   q[13]=(byte)(0x47+action);q[14]=0x79;return q;
  }
  internal static Passive99 Decode99(byte[] a,uint nonce,int action){
   if(a==null||a.Length!=65||a[0]!=0)throw new IOException("Invalid HID report");
   var q=Request99(nonce,action);
   if(a[5]!=1||a[6]!=q[6])return null;
   if((a[1]!=0xa1&&a[1]!=2)||a[3]!=0||a[4]!=58||a[7]!=0||a[8]!=0x79||BitConverter.ToUInt32(a,9)!=nonce||a[13]!=q[13]||a[14]!=0x79||BitConverter.ToUInt16(a,15)!=0x0299)
    throw new IOException("W99 response unconfirmed or rejected. Never repeat ARM.");
   var w=new uint[12];Buffer.BlockCopy(a,17,w,0,48);
   if(w[9]>16384||w[4]>256||w[11]>255||(w[4]!=0&&((w[2]>>16)>(w[2]&65535)||(w[2]&65535)>(w[3]&65535)||(w[3]&65535)>124)))throw new IOException("Invalid W99 counters");
   return new Passive99{W=w,Raw=BitConverter.ToString(a).Replace("-","")};
  }
  internal Passive99 Once99(int action){
   if(ViaReceiver)throw new IOException("W99 wired only");
   uint n=0;using(var rng=RandomNumberGenerator.Create()){var z=new byte[4];while(n==0){rng.GetBytes(z);n=BitConverter.ToUInt32(z,0);}}
   var q=Request99(n,action);
   Check(HidD_SetFeature(handle,q,65),"HID send failed; do not repeat ARM");
   for(int i=0;i<8;i++){Thread.Sleep(30);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"HID read failed");var p=Decode99(a,n,action);if(p!=null)return p;}
   throw new IOException("No matched W99 response. Never repeat ARM.");
  }
 }
 internal static class PassiveBench99 {
  static void Assert(bool v){if(!v)throw new Exception("selftest");}
  static byte[] Mock(uint n,int action){var a=Orcus.Request99(n,action);a[1]=0xa1;a[4]=58;a[15]=0x99;a[16]=2;return a;}
  static void Bad(Action a){try{a();}catch(IOException){return;}catch(ArgumentException){return;}throw new Exception("expected rejection");}
  static int Selftest(){
   uint n=0x12345678;
   for(int i=0;i<3;i++){var q=Orcus.Request99(n,i);Assert(q[8]==0x79&&q[13]==0x47+i&&q[6]==(i==0?0x96:0x16));Assert(Orcus.Decode99(Mock(n,i),n,i).Remaining==0);}
   foreach(int i in new[]{1,3,4,7,8,9,13,14,15,16}){var a=Mock(n,0);a[i]^=0x80;Bad(()=>Orcus.Decode99(a,n,0));}
   Bad(()=>Orcus.Request99(0,0));Bad(()=>Orcus.Request99(n,3));
   var b=Mock(n,0);Buffer.BlockCopy(BitConverter.GetBytes(16385u),0,b,17+36,4);Bad(()=>Orcus.Decode99(b,n,0));
   b=Mock(n,0);Buffer.BlockCopy(BitConverter.GetBytes(257u),0,b,17+16,4);Bad(()=>Orcus.Decode99(b,n,0));
   b=Mock(n,0);Buffer.BlockCopy(BitConverter.GetBytes(1u),0,b,17+16,4);Buffer.BlockCopy(BitConverter.GetBytes(125u),0,b,17+12,4);Bad(()=>Orcus.Decode99(b,n,0));
   b=Mock(n,0);b[6]=0x16;Assert(Orcus.Decode99(b,n,0)==null);
   Console.WriteLine("PASS offline request/ABI/nonce/bounds checks; no devices");return 0;
  }
  static void Print(Passive99 x){Console.WriteLine(DateTime.UtcNow.ToString("o")+","+x.Raw);Console.Error.WriteLine(x.Describe());}
  static int Main(string[] args){
   try{
    if(args.Length==1&&args[0]=="selftest")return Selftest();
    if(args.Length!=1||Array.IndexOf(new[]{"status","observe","stop"},args[0])<0)throw new ArgumentException("status | observe | stop | selftest");
    using(var d=new Orcus(false)){
     var s=d.Once99(0);Print(s);
     if(args[0]=="status")return 0;
     if(args[0]=="stop"){if(s.Remaining!=0)Print(d.Once99(2));return 0;}
     if(s.Remaining!=0)throw new IOException("Observer already active; no duplicate arm");
     Console.Error.WriteLine("One bounded passive run; press Enter to confirm, other input cancels.");
     if(Console.ReadLine()!="")return 2;
     try{Print(d.Once99(1));}catch(IOException e){Console.Error.WriteLine(e.Message+"; checking status only; no second ARM");}
     var sw=Stopwatch.StartNew();Passive99 last=null;
     while(sw.ElapsedMilliseconds<6000){
      Thread.Sleep(200);
      try{last=d.Once99(0);Print(last);if(last.Remaining==0)break;}
      catch(IOException e){Console.Error.WriteLine(e.Message+" (read only)");}
     }
     if(last==null)throw new IOException("No verified status; bounded start budget remains, no repeat command");
     if(last.Remaining!=0){Print(d.Once99(2));last=d.Once99(0);Print(last);}
     if(last.Remaining!=0||last.Valid==0)throw new IOException("No verified completed timing sample");
     return 0;
    }
   }catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
  }
 }
}
