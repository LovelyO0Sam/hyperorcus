// Noncommercial derivative of Qiye-Theideamaker/ViperV4Pro-OpenConfig
using System;
using System.IO;
using System.Security.Cryptography;
using System.Threading;
namespace OrcusMonitor119 {
 internal partial class Orcus {
  static byte[] Query131(uint n,int page) {
   if(n==0||page<0||page>2)throw new ArgumentException();
   var q=new byte[65];q[4]=8;q[5]=1;q[6]=0x96;q[8]=0x7a;
   Buffer.BlockCopy(BitConverter.GetBytes(n),0,q,9,4);q[13]=(byte)(0x4a+page);q[14]=0x7f;return q;
  }
  static uint[] Decode131(byte[] a,byte[] q){
   if(a.Length!=65||a[0]!=0||(a[1]!=161&&a[1]!=2)||a[3]!=0||a[4]!=58||a[15]!=0x31||a[16]!=1)throw new IOException("Unconfirmed W131 GET");
   for(int j=5;j<=14;j++)if(a[j]!=q[j])throw new IOException("Unmatched W131 reply");
   uint[] w=new uint[12];Buffer.BlockCopy(a,17,w,0,48);
   if(q[13]==74?((w[1]>>21)!=0||unchecked(w[2]-w[0])>8||(w[8]>>24)!=0):q[13]==75?w[11]>65535:false)throw new IOException("Malformed page");
   if(q[13]==76)foreach(uint v in w)if(((v>>1)&15)>8 && v!=30 && v!=62)throw new IOException("Invalid aperture");
   return w;
  }
  static void Test131(){
   for(int p=0;p<3;p++){
    byte[] a=new byte[65];Buffer.BlockCopy(File.ReadAllBytes(p==0?"mock.bin":p==1?"detail.bin":"samples.bin"),0,a,1,64);
    a[1]=161;var q=Query131(BitConverter.ToUInt32(a,9),p);Decode131(a,q);if(Protocol.Decode(a,q,0x131).Schema!=0x131)throw new Exception();
    foreach(byte legacy in new byte[]{8,0x12,0x13,0x18,0x27}){a[15]=legacy;try{Decode131(a,q);throw new Exception("accepted legacy schema");}catch(IOException){}}a[15]=0x31;Decode131(a,q);
    if(p==2){
     for(int k=0;k<12;k++){
      int off=17+4*k;
      byte[] save=new byte[4];Buffer.BlockCopy(a,off,save,0,4);
      foreach(uint value in new uint[]{30,62,0,16,17}){
       Buffer.BlockCopy(BitConverter.GetBytes(value),0,a,off,4);Decode131(a,q);
      }
      foreach(uint value in new uint[]{18,28,31,63,94,0xFFFFFFFE}){
       Buffer.BlockCopy(BitConverter.GetBytes(value),0,a,off,4);
       try{Decode131(a,q);throw new Exception("accepted invalid slot");}catch(IOException){}
      }
      Buffer.BlockCopy(save,0,a,off,4);
     }
    }
    for(int j=0;j<=16;j++){if(j==2)continue;a[j]^=128;try{Decode131(a,q);throw new Exception("accepted mutation");}catch(IOException){}a[j]^=128;}
   }
   Console.WriteLine("PASS three firmware fixtures, 48 header mutations, 15 legacy schema rejections, 60 valid and 72 invalid slot mutations");
  }
  static int Main(string[] args){
   try{
    if(args.Length==1&&args[0]=="test"){Test131();return 0;}
    if(args.Length!=1||args[0]!="status")return 2;
    using(var d=new WiredGetTransport()){
     var s=new ReadSession(d).Fetch(false,0,CancellationToken.None);
     if(s.Schema!=0x131||!s.ResourceCompatible)throw new IOException("W131 status not confirmed");
     Console.WriteLine("{0:o} W131 0x0131 map OK",s.CompletedUtc);return 0;
    }
   }catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
  }
 }
}

