using System;
using System.IO;
using System.Linq;
using System.Threading;
using System.Security.Cryptography;
using System.Collections.Generic;
namespace OrcusConfig {
 internal sealed class Snap30 { internal byte Phase,Meta; internal bool Active{get{return (Phase&128)!=0;}}internal int Last{get{return Phase&127;}}internal int Count{get{return Meta&63;}}internal int Mode{get{return Meta>>6;}}public override string ToString(){return "ACTIVE="+Active+" MODE="+Mode+" COUNT="+Count+" LAST="+Last;} }
 internal partial class Orcus {
  internal static byte[] Request30(byte action,uint n){if(action>5||action==4||n==0)throw new ArgumentException();var q=new byte[65];q[4]=7;q[6]=0xf7;q[7]=0x52;q[8]=0x32;q[9]=action;Array.Copy(BitConverter.GetBytes(n),0,q,10,4);return q;}
  internal static Snap30 Decode30(byte[] a,byte action,uint n){var q=Request30(action,n);if(a==null||a.Length!=65||a[0]!=0)throw new IOException("Bad frame");if(a[5]!=0||a[6]!=0xf7)return null;if((a[1]!=0xa1&&a[1]!=2)||a[2]!=0||a[3]!=0||a[4]!=9||!a.Skip(7).Take(7).SequenceEqual(q.Skip(7).Take(7)))throw new IOException("R32 nonce/target/schema mismatch");var s=new Snap30{Phase=a[14],Meta=a[15]};if(s.Mode>2||s.Count>0&&s.Last>124||s.Count==63&&s.Active||s.Count==0&&s.Last!=0&&s.Last!=127||s.Count==0&&s.Active&&s.Last!=127)throw new IOException("Invalid R32 state");if((action&1)!=0&&(!s.Active||s.Count!=0||s.Last!=127||s.Mode!=(action>>1))||action==2&&s.Active)throw new IOException("R32 write state unconfirmed; do not repeat");return s;}
  internal Snap30 Once30(byte action){
#if EMULATE
   throw new Exception("offline only");
#else
   if(!ViaReceiver)throw new IOException("Crystal receiver only");uint n=0;using(var rng=RandomNumberGenerator.Create()){var b=new byte[4];while(n==0){rng.GetBytes(b);n=BitConverter.ToUInt32(b,0);}}
   var q=Request30(action,n);Check(HidD_SetFeature(handle,q,65),"R32 request failed");for(int i=0;i<8;i++){Thread.Sleep(30);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"R32 read failed");var s=Decode30(a,action,n);if(s!=null)return s;}throw new IOException("R32 timeout; do not repeat writes");
#endif
  }
 }
 internal static class Read30 {
  static string[] modes={"USB_SUBMIT_OK","USB_MOTION_COMPLETION","ORDINARY_ACK_BUILD"};
  internal static string RunBatch(int count){if(count<1||count>12)throw new ArgumentException();var rows=new List<string>();rows.Add("trial,mode,samples,last_us,auto_stopped");using(var d=new Orcus(true)){
   var before=d.Once30(0);if(before.Active)throw new IOException("R32 active before batch");
   for(int i=0;i<count;i++)for(int mode=0;mode<3;mode++){
    Snap30 s=null;bool pending=true;try{d.Once30((byte)(1+mode*2));for(int k=0;k<20;k++){Thread.Sleep(40);s=d.Once30(0);if(!s.Active)break;}if(s==null)throw new IOException("No valid trial");if(s.Active){s=d.Once30(2);pending=false;rows.Add(i+","+modes[mode]+","+s.Count+","+(s.Count>0?s.Last.ToString():"")+",false");}else{pending=false;rows.Add(i+","+modes[mode]+","+s.Count+","+s.Last+",true");}if(s.Mode!=mode)throw new IOException("Mode mismatch");}finally{if(pending){try{var t=d.Once30(0);if(t.Active)d.Once30(2);}catch{} }}
   }
  }return String.Join("\r\n",rows);}
  static void Test(){uint n=0x12345678;int c=0;foreach(byte op in new byte[]{0,1,2,3,5}){var q=Orcus.Request30(op,n);q[1]=0xa1;q[4]=9;if((op&1)!=0){q[14]=255;q[15]=(byte)((op>>1)<<6);}if(Orcus.Decode30(q,op,n)==null)throw new Exception("decode");foreach(int k in new[]{0,1,2,3,4,7,8,9,10,11,12,13}){var b=(byte[])q.Clone();b[k]^=128;try{Orcus.Decode30(b,op,n);throw new Exception("accepted mutation "+k);}catch(IOException){c++;}}}Console.WriteLine("PASS "+c+" nonce/target parser rejects");}
  static int Main(string[] args){try{if(args.Length==1&&args[0]=="--selftest")Test();else if(args.Length>0&&args[0]=="batch")Console.WriteLine(RunBatch(args.Length>1?Int32.Parse(args[1]):6));else{using(var d=new Orcus(true)){var op=args.Length==0?"read":args[0];if(op=="read")Console.WriteLine(d.Once30(0));else if(op=="stop"){var s=d.Once30(0);Console.WriteLine(s.Active?d.Once30(2):s);}else throw new ArgumentException("read | stop | batch [1..12] | --selftest");}}return 0;}catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}}
 }
}