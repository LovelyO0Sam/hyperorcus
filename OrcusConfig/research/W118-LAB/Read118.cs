// Noncommercial derivative of Qiye-Theideamaker/ViperV4Pro-OpenConfig
using System;
using System.IO;
using System.Security.Cryptography;
using System.Threading;
namespace OrcusConfig {
 internal partial class Orcus {
  static byte[] Query118(uint n,int page) {
   if(n==0||page<0||page>2)throw new ArgumentException();
   var q=new byte[65];q[4]=8;q[5]=1;q[6]=0x96;q[8]=0x7a;
   Buffer.BlockCopy(BitConverter.GetBytes(n),0,q,9,4);q[13]=(byte)(0x4a+page);q[14]=0x7f;return q;
  }
  static uint[] Decode118(byte[] a,byte[] q){
   if(a.Length!=65||a[0]!=0||(a[1]!=161&&a[1]!=2)||a[3]!=0||a[4]!=58||a[15]!=0x18||a[16]!=1)throw new IOException("Unconfirmed W118 GET");
   for(int j=5;j<=14;j++)if(a[j]!=q[j])throw new IOException("Unmatched W118 reply");
   uint[] w=new uint[12];Buffer.BlockCopy(a,17,w,0,48);
   if(q[13]==74?((w[1]>>21)!=0||unchecked(w[2]-w[0])>8||(w[8]>>24)!=0):q[13]==75?w[11]>65535:false)throw new IOException("Malformed page");
   if(q[13]==76)foreach(uint v in w)if(((v>>1)&15)>8 && v!=30 && v!=62)throw new IOException("Invalid aperture");
   return w;
  }
  static void Test118(){
   for(int p=0;p<3;p++){
    byte[] a=new byte[65];Buffer.BlockCopy(File.ReadAllBytes(p==0?"mock.bin":p==1?"detail.bin":"samples.bin"),0,a,1,64);
    a[1]=161;var q=Query118(BitConverter.ToUInt32(a,9),p);Decode118(a,q);
    foreach(byte legacy in new byte[]{8,0x12,0x13}){a[15]=legacy;try{Decode118(a,q);throw new Exception("accepted legacy schema");}catch(IOException){}}a[15]=0x18;Decode118(a,q);
    if(p==2){
     for(int k=0;k<12;k++){
      int off=17+4*k;
      byte[] save=new byte[4];Buffer.BlockCopy(a,off,save,0,4);
      foreach(uint value in new uint[]{30,62,0,16,17}){
       Buffer.BlockCopy(BitConverter.GetBytes(value),0,a,off,4);Decode118(a,q);
      }
      foreach(uint value in new uint[]{18,28,31,63,94,0xFFFFFFFE}){
       Buffer.BlockCopy(BitConverter.GetBytes(value),0,a,off,4);
       try{Decode118(a,q);throw new Exception("accepted invalid slot");}catch(IOException){}
      }
      Buffer.BlockCopy(save,0,a,off,4);
     }
    }
    for(int j=0;j<=16;j++){if(j==2)continue;a[j]^=128;try{Decode118(a,q);throw new Exception("accepted mutation");}catch(IOException){}a[j]^=128;}
   }
   Console.WriteLine("PASS three firmware fixtures, 48 header mutations, 9 legacy schema rejections, 60 valid and 72 invalid slot mutations");
  }
  internal uint[] Get118(int p){
   if(ViaReceiver)throw new IOException("Wired only");
   byte[] nonce=new byte[4];using(var r=RandomNumberGenerator.Create())r.GetBytes(nonce);
   var q=Query118(BitConverter.ToUInt32(nonce,0),p);
   Check(HidD_SetFeature(handle,q,65),"GET failed");
   for(int i=0;i<8;i++){
    Thread.Sleep(40);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"Read failed");
    if(a[5]!=1||a[6]!=150||a[8]!=122||BitConverter.ToUInt32(a,9)!=BitConverter.ToUInt32(q,9))continue;
    if(a[1]==163){Console.WriteLine("{0:o},{1},A3",DateTime.UtcNow,p);return null;}
    var w=Decode118(a,q);Console.WriteLine("{0:o},{1},{2}",DateTime.UtcNow,p,BitConverter.ToString(a).Replace("-",""));return w;
   }
   throw new IOException("No matching reply");
  }
  static int Main(string[] args){
   try{
    if(args.Length==1&&args[0]=="test"){Test118();return 0;}
    if(args.Length!=1||(args[0]!="read"&&args[0]!="sample"&&args[0]!="route"&&args[0]!="status"))return 2;
    using(var d=new Orcus(false)){
     Console.WriteLine("utc,page,raw");
     var first=d.Get118(0);
     if(first==null)return 3;
     if(args[0]=="status")return 0;
     if(first[5]!=251||first[6]!=13||first[7]!=0x6080||first[8]!=65536||first[9]!=31||first[10]!=2147483647||first[11]!=9)throw new IOException("Unexpected resource map");
     Thread.Sleep(240);
     if(args[0]=="route")return d.Get118(1)==null?3:0;
     for(int i=0;i<(args[0]=="read"?1:32);i++){
      if(i>0)Thread.Sleep(184+i*31%71);
      d.Get118(2);
     }
    }return 0;
   }catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
  }
 }
}

