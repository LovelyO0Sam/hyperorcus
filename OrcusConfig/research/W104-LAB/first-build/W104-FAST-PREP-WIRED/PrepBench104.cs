using System;
using System.IO;
using System.Threading;
using System.Diagnostics;
using System.Security.Cryptography;
namespace OrcusConfig {
 internal sealed class Prep104 {
  internal uint[] W;
  internal string Raw;
  internal uint Remaining {get{return W[9];}}
  internal uint Valid {get{return W[6]>>16;}}
  internal uint Rejected {get{return W[10];}}
  internal string Describe(){
   string t=Valid==0?"no qualified sample":String.Format("min/last/max={0}/{1}/{2} us",W[5]>>16,W[5]&65535,W[6]&65535);
   return String.Format("remaining_native_entries={0} qualified_entries={1} unpaired={2} valid={3} rejected={4} {5} Software preparation interval between same-invocation qualified entry mark and post-START mark; not exposure, electrical start or end-to-end latency.",Remaining,W[0],W[0]-Valid-Rejected,Valid,Rejected,t);
  }
 }
 internal partial class Orcus {
  internal static byte[] Request104(uint nonce,int action){
   if(nonce==0||action<0||action>2)throw new ArgumentException();
   var q=new byte[65];q[4]=8;q[5]=1;q[6]=(byte)(action==0?0x96:0x16);q[8]=0x79;
   Buffer.BlockCopy(BitConverter.GetBytes(nonce),0,q,9,4);
   q[13]=(byte)(0x47+action);q[14]=0x7d;return q;
  }
  internal static Prep104 Decode104(byte[] a,uint nonce,int action){
   if(a==null||a.Length!=65||a[0]!=0)throw new IOException("Invalid HID report");
   var q=Request104(nonce,action);
   if(a[5]!=1||a[6]!=q[6])return null;
   if((a[1]!=0xa1&&a[1]!=2)||a[3]!=0||a[4]!=58||a[7]!=0||a[8]!=0x79||BitConverter.ToUInt32(a,9)!=nonce||a[13]!=q[13]||a[14]!=0x7d||BitConverter.ToUInt16(a,15)!=0x0104)
    throw new IOException("W104 response unconfirmed or rejected. Never repeat ARM.");
   var w=new uint[12];Buffer.BlockCopy(a,17,w,0,48);
   if(w[9]>16384||w[0]>256||w[10]>w[0]||(w[6]>>16)>w[0]||w[10]+(w[6]>>16)>w[0]||(w[6]>>16)>256||w[10]>256||((w[6]>>16)!=0&&((w[5]>>16)>(w[5]&65535)||(w[5]&65535)>(w[6]&65535)||(w[6]&65535)>124)))throw new IOException("Invalid W104 counters");
   return new Prep104{W=w,Raw=BitConverter.ToString(a).Replace("-","")};
  }
  internal Prep104 Once104(int action){
   if(ViaReceiver)throw new IOException("W104 wired only");
   uint n=0;using(var rng=RandomNumberGenerator.Create()){var z=new byte[4];while(n==0){rng.GetBytes(z);n=BitConverter.ToUInt32(z,0);}}
   var q=Request104(n,action);
   Check(HidD_SetFeature(handle,q,65),"HID send failed; do not repeat ARM");
   for(int i=0;i<8;i++){Thread.Sleep(30);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"HID read failed");var p=Decode104(a,n,action);if(p!=null)return p;}
   throw new IOException("No matched W104 response. Never repeat ARM.");
  }
 }
 internal static class PrepBench104 {
  static void Assert(bool v){if(!v)throw new Exception("selftest");}
  static byte[] Mock(uint n,int action){var a=Orcus.Request104(n,action);a[1]=0xa1;a[4]=58;a[15]=4;a[16]=1;return a;}
  static void Bad(Action a){try{a();}catch(IOException){return;}catch(ArgumentException){return;}throw new Exception("expected rejection");}
  static int Selftest(){
   uint n=0x12345678;
   for(int i=0;i<3;i++){var q=Orcus.Request104(n,i);Assert(q[8]==0x79&&q[13]==0x47+i&&q[6]==(i==0?0x96:0x16));Assert(Orcus.Decode104(Mock(n,i),n,i).Remaining==0);}
   foreach(int i in new[]{1,3,4,7,8,9,13,14,15,16}){var a=Mock(n,0);a[i]^=0x80;Bad(()=>Orcus.Decode104(a,n,0));}
   Bad(()=>Orcus.Request104(0,0));Bad(()=>Orcus.Request104(n,3));
   var b=Mock(n,0);Buffer.BlockCopy(BitConverter.GetBytes(16385u),0,b,17+36,4);Bad(()=>Orcus.Decode104(b,n,0));
   b=Mock(n,0);Buffer.BlockCopy(BitConverter.GetBytes(257u<<16),0,b,17+24,4);Bad(()=>Orcus.Decode104(b,n,0));
   b=Mock(n,0);Buffer.BlockCopy(BitConverter.GetBytes((1u<<16)|125u),0,b,17+24,4);Buffer.BlockCopy(BitConverter.GetBytes(0u),0,b,17+20,4);Bad(()=>Orcus.Decode104(b,n,0));
   b=Mock(n,0);b[6]=0x16;Assert(Orcus.Decode104(b,n,0)==null);
   Console.WriteLine("PASS offline request/ABI/nonce/bounds checks; no devices");return 0;
  }
  static void Print(Prep104 x){Console.WriteLine(DateTime.UtcNow.ToString("o")+","+x.Raw);Console.Error.WriteLine(x.Describe());}
  static int Main(string[] args){
   try{
    if(args.Length==1&&args[0]=="selftest")return Selftest();
    if(args.Length!=1||Array.IndexOf(new[]{"status","observe","stop"},args[0])<0)throw new ArgumentException("status | observe | stop | selftest");
    using(var d=new Orcus(false)){
     var s=d.Once104(0);Print(s);
     if(args[0]=="status")return 0;
     if(args[0]=="stop"){if(s.Remaining!=0)Print(d.Once104(2));return 0;}
     if(s.Remaining!=0)throw new IOException("Observer already active; no duplicate arm");
     Console.Error.WriteLine("One bounded passive run; press Enter to confirm, other input cancels.");
     if(Console.ReadLine()!="")return 2;
     try{Print(d.Once104(1));}catch(IOException){throw new IOException("ARM unconfirmed. Check status. Do not repeat ARM.");}
     var sw=Stopwatch.StartNew();Prep104 last=null;
     while(sw.ElapsedMilliseconds<6000){
      Thread.Sleep(200);
      try{last=d.Once104(0);Print(last);if(last.Remaining==0)break;}
      catch(IOException e){Console.Error.WriteLine(e.Message+" (read only)");}
     }
     if(last==null)throw new IOException("No verified status; bounded start budget remains, no repeat command");
     if(last.Remaining!=0){Print(d.Once104(2));last=d.Once104(0);Print(last);}
     if(last.Remaining!=0||last.Rejected!=0||last.Valid==0||last.Valid!=last.W[0])throw new IOException("No verified completed timing sample");
     return 0;
    }
   }catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
  }
 }
}



