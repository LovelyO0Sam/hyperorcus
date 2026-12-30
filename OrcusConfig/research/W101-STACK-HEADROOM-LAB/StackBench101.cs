using System;
using System.IO;
using System.Threading;
using System.Diagnostics;
using System.Security.Cryptography;
namespace OrcusConfig {
 internal sealed class Stack101 {
  internal uint[] W;
  internal string Raw;
  internal uint Remaining {get{return W[9];}}
  internal uint Valid {get{return W[1];}}
  internal string Describe(){
   string m=W[4]==0?"unobserved":String.Format("{0}..{1} bytes (n={2})",W[2],W[7],W[4]);
   string p=W[5]==0?"unobserved":String.Format("{0}..{1} bytes (n={2})",W[3],W[8],W[5]);
   return String.Format("remaining={0} samples={1} valid={2} invalid={3} MSP={4} PSP={5} context_mask=0x{6:X} last={7} bytes. Sampled native SPI entry after original prologue; not worst-case consumption or optical latency.",Remaining,W[0],Valid,W[6],m,p,W[11],W[10]);
  }
 }
 internal partial class Orcus {
  internal static byte[] Request101(uint nonce,int action){
   if(nonce==0||action<0||action>2)throw new ArgumentException();
   var q=new byte[65];q[4]=8;q[5]=1;q[6]=(byte)(action==0?0x96:0x16);q[8]=0x79;
   Buffer.BlockCopy(BitConverter.GetBytes(nonce),0,q,9,4);q[13]=(byte)(0x47+action);q[14]=0x7b;return q;
  }
  internal static Stack101 Decode101(byte[] a,uint nonce,int action){
   if(a==null||a.Length!=65||a[0]!=0)throw new IOException("Invalid HID report");
   var q=Request101(nonce,action);
   if(a[5]!=1||a[6]!=q[6])return null;
   if((a[1]!=0xa1&&a[1]!=2)||a[3]!=0||a[4]!=58||a[7]!=0||a[8]!=0x79||BitConverter.ToUInt32(a,9)!=nonce||a[13]!=q[13]||a[14]!=0x7b||BitConverter.ToUInt16(a,15)!=0x0101)
    throw new IOException("W101 response rejected or unconfirmed; do not repeat ARM");
   var w=new uint[12];Buffer.BlockCopy(a,17,w,0,48);
   if(w[0]>1024||w[1]>w[0]||w[6]>w[0]||w[1]+w[6]!=w[0]||w[4]>w[1]||w[5]>w[1]||w[4]+w[5]!=w[1]||w[9]>16384||w[11]>7||w[10]>65535||
      (w[4]==0?(w[2]!=0||w[7]!=0||(w[11]&3)!=0):(w[2]>w[7]||w[7]>65535||(w[11]&3)==0))||
      (w[5]==0?(w[3]!=0||w[8]!=0||(w[11]&4)!=0):(w[3]>w[8]||w[8]>65535||(w[11]&4)==0)))
    throw new IOException("Invalid W101 counters");
   return new Stack101{W=w,Raw=BitConverter.ToString(a).Replace("-","")};
  }
  internal Stack101 Once101(int action){
   if(ViaReceiver)throw new IOException("W101 wired only");
   uint n=0;using(var rng=RandomNumberGenerator.Create()){var z=new byte[4];while(n==0){rng.GetBytes(z);n=BitConverter.ToUInt32(z,0);}}
   var q=Request101(n,action);Check(HidD_SetFeature(handle,q,65),"HID send failed; do not repeat ARM");
   for(int i=0;i<8;i++){Thread.Sleep(30);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"HID read failed");var p=Decode101(a,n,action);if(p!=null)return p;}
   throw new IOException("No matched W101 response; never repeat ARM");
  }
 }
 internal static class StackBench101 {
  static void Assert(bool v){if(!v)throw new Exception("selftest");}
  static byte[] Mock(uint n,int action){var a=Orcus.Request101(n,action);a[1]=0xa1;a[4]=58;a[15]=1;a[16]=1;return a;}
  static void Put(byte[] a,int i,uint v){Buffer.BlockCopy(BitConverter.GetBytes(v),0,a,17+4*i,4);}
  static void Bad(Action a){try{a();}catch(IOException){return;}catch(ArgumentException){return;}throw new Exception("expected rejection");}
  static int Selftest(){
   uint n=0x12345678;
   for(int i=0;i<3;i++){var q=Orcus.Request101(n,i);Assert(q[8]==0x79&&q[13]==0x47+i&&q[14]==0x7b);Assert(Orcus.Decode101(Mock(n,i),n,i).Remaining==0);}
   foreach(int i in new[]{1,3,4,7,8,9,13,14,15,16}){var a=Mock(n,0);a[i]^=0x80;Bad(()=>Orcus.Decode101(a,n,0));}
   Bad(()=>Orcus.Request101(0,0));Bad(()=>Orcus.Request101(n,3));
   var b=Mock(n,0);Put(b,9,16385);Bad(()=>Orcus.Decode101(b,n,0));
   b=Mock(n,0);Put(b,0,1025);Bad(()=>Orcus.Decode101(b,n,0));
   b=Mock(n,0);Put(b,0,1);Bad(()=>Orcus.Decode101(b,n,0));
   b=Mock(n,0);Put(b,0,1);Put(b,1,1);Put(b,4,1);Put(b,2,100);Put(b,7,90);Put(b,11,1);Bad(()=>Orcus.Decode101(b,n,0));
   b=Mock(n,0);Put(b,0,2);Put(b,1,2);Put(b,4,2);Put(b,2,100);Put(b,7,512);Put(b,11,1);Assert(Orcus.Decode101(b,n,0).Valid==2);
   b=Mock(n,0);b[6]=0x16;Assert(Orcus.Decode101(b,n,0)==null);
   Console.WriteLine("PASS offline request/schema/nonce/aggregate bounds; no devices");return 0;
  }
  static void Print(Stack101 x){Console.WriteLine(DateTime.UtcNow.ToString("o")+","+x.Raw);Console.Error.WriteLine(x.Describe());}
  static int Main(string[] args){
   try{
    if(args.Length==1&&args[0]=="selftest")return Selftest();
    if(args.Length!=1||Array.IndexOf(new[]{"status","observe","stop"},args[0])<0)throw new ArgumentException("status | observe | stop | selftest");
    using(var d=new Orcus(false)){
     var s=d.Once101(0);Print(s);if(args[0]=="status")return 0;
     if(args[0]=="stop"){if(s.Remaining!=0)Print(d.Once101(2));return 0;}
     if(s.Remaining!=0)throw new IOException("Already active; no duplicate ARM");
     Console.Error.WriteLine("One bounded passive stack sample. Enter to confirm, other input cancels.");
     if(Console.ReadLine()!="")return 2;
     try{Print(d.Once101(1));}catch(IOException e){Console.Error.WriteLine(e.Message+"; status only; no repeat ARM");}
     var sw=Stopwatch.StartNew();Stack101 last=null;
     while(sw.ElapsedMilliseconds<6000){
      Thread.Sleep(200);try{last=d.Once101(0);Print(last);if(last.Remaining==0)break;}
      catch(IOException e){Console.Error.WriteLine(e.Message+" (read only)");}
     }
     if(last==null)throw new IOException("Unconfirmed status; do not repeat ARM");
     if(last.Remaining!=0){Print(d.Once101(2));last=d.Once101(0);Print(last);}
     if(last.Remaining!=0||last.Valid==0)throw new IOException("No verified completed stack observation");
     return 0;
    }
   }catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
  }
 }
}
