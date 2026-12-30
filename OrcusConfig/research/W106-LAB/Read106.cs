// Noncommercial derivative of Qiye-Theideamaker/ViperV4Pro-OpenConfig
using System;
using System.IO;
using System.Security.Cryptography;
using System.Threading;
namespace OrcusConfig {
 internal partial class Orcus {
  static byte[] Query106(uint n,int page) {
   if(n==0||page<0||page>1)throw new ArgumentException();
   var q=new byte[65];q[4]=8;q[5]=1;q[6]=0x96;q[8]=0x7a;
   Buffer.BlockCopy(BitConverter.GetBytes(n),0,q,9,4);q[13]=(byte)(0x47+page);q[14]=0x7e;return q;
  }
  static uint[] Decode106(byte[] a,byte[] q){
   if(a.Length!=65||a[0]!=0||(a[1]!=161&&a[1]!=2)||a[3]!=0||a[4]!=58||a[15]!=6||a[16]!=1)throw new IOException("Unconfirmed W106 GET");
   for(int j=5;j<=14;j++)if(a[j]!=q[j])throw new IOException("Unmatched W106 reply");
   uint[] w=new uint[12];Buffer.BlockCopy(a,17,w,0,48);
   if(q[13]==71?((w[1]>>21)!=0||unchecked(w[2]-w[0])>8||(w[8]>>24)!=0):w[11]>65535)throw new IOException("Malformed page");
   return w;
  }
  static void Test106(){
   for(int p=0;p<2;p++){
    byte[] a=new byte[65];Buffer.BlockCopy(File.ReadAllBytes(p==0?"mock.bin":"detail.bin"),0,a,1,64);
    a[1]=161;var q=Query106(BitConverter.ToUInt32(a,9),p);Decode106(a,q);
    for(int j=0;j<=16;j++){if(j==2)continue;a[j]^=128;try{Decode106(a,q);throw new Exception("accepted mutation");}catch(IOException){}a[j]^=128;}
   }
   Console.WriteLine("PASS two firmware fixtures and 32 mutations");
  }
  void Get106(int p){
   if(ViaReceiver)throw new IOException("Wired only");
   byte[] nonce=new byte[4];using(var r=RandomNumberGenerator.Create())r.GetBytes(nonce);
   var q=Query106(BitConverter.ToUInt32(nonce,0),p);
   Check(HidD_SetFeature(handle,q,65),"GET failed");
   for(int i=0;i<8;i++){
    Thread.Sleep(40);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"Read failed");
    if(a[5]!=1||a[6]!=150||a[8]!=122||BitConverter.ToUInt32(a,9)!=BitConverter.ToUInt32(q,9))continue;
    if(a[1]==163){Console.WriteLine("{0:o},{1},A3",DateTime.UtcNow,p);return;}
    Decode106(a,q);Console.WriteLine("{0:o},{1},{2}",DateTime.UtcNow,p,BitConverter.ToString(a).Replace("-",""));return;
   }
   throw new IOException("No matching reply");
  }
  static int Main(string[] args){
   try{
    if(args.Length==1&&args[0]=="test"){Test106();return 0;}
    if(args.Length!=1||(args[0]!="read"&&args[0]!="sample"))return 2;
    using(var d=new Orcus(false)){
     Console.WriteLine("utc,page,raw");
     for(int i=0;i<(args[0]=="read"?2:32);i++){if(i>0)Thread.Sleep(180+i*31%71);d.Get106(1-i%2);}
    }return 0;
   }catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
  }
 }
}
