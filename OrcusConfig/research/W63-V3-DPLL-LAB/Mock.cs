#if !EMULATE
#error Requires a simulated transport
#endif
using System;
using System.IO;
namespace OrcusConfig {
 class Mock {
  static int mode, writes;
  static bool reject;
  static byte[] Reply(byte[] q,params byte[] data){
    var a=new byte[65];a[1]=0xa1;a[3]=q[3];a[5]=q[5];a[6]=q[6];a[4]=(byte)data.Length;
    Array.Copy(data,0,a,7,data.Length);return a;
  }
  static byte[] Send(byte[] q){
    if(q[3]==1&&q[6]==0x8b) return Reply(q,2,0,55,176,0,66);
    if(q[6]==0x81)return Reply(q,0,0,1,9);
    if(q[6]==0x83)return Reply(q,0,75);
    if(q[3]!=2||q[5]!=1||q[7]!=0||q[8]!=86)throw new Exception("packet");
    if(q[6]==0x16 && q[4]==(mode>=2?4:3) && q[9]==mode && (mode<2 || q[10]==3))writes++;
    else if(q[6]!=0x96||q[4]!=2)throw new Exception("op");
    var p=new byte[50];p[1]=86;p[18]=(byte)(reject?0:63);return Reply(q,p);
  }
  static void Main(){
    var frames=File.ReadAllBytes("thumb.bin");
    if(frames.Length!=27*56)throw new Exception("fixture count");
    for(int k=0;k<frames.Length;k+=56)foreach(int offset in new[]{0,1}){
      var a=new byte[65];Array.Copy(frames,k,a,offset,56);a[offset+2]=2;
      var data=Orcus.NativeDecode(a,1,a[offset+5],2);
      if(data==null||data.Length!=50||data[18]!=63)throw new Exception("native reply");
      foreach(int i in new[]{2,3,6,7,24}){
        a[offset+i]^=128;
        if(Orcus.NativeDecode(a,1,a[offset+5],2)!=null)throw new Exception("malformed A0");
        a[offset+i]^=128;
      }
    }
    Console.WriteLine("54 raw Thumb replies and 270 malformed replies passed");
    Orcus.NativeMock=Send;
    foreach(int n in new int[]{-1,0,1,2,11,12,13,14,15,16,40,64,96}){
     mode=n;writes=0;
     using(var dev=new Orcus(n!=1&&n!=11&&n!=13&&n!=15)){
       dev.Session(n);
       if(writes!=(n<0?0:1))throw new Exception("write count");
       reject=true;
       try{dev.Session(n);throw new Exception("unchecked version");}catch(IOException){}
       reject=false;
       if(writes!=(n<0?0:1))throw new Exception("bad write");
     }
    }
    Console.WriteLine("26 mock command cases passed");
  }
 }
}



