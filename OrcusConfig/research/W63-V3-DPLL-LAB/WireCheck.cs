#if !EMULATE
#error Mock transport only
#endif
using System;
using System.IO;
namespace OrcusConfig {
 class WireCheck {
  static void Main(){
   var data=File.ReadAllBytes("frames.bin");int at=0;
   foreach(int version in new[]{49,50,51,52,53,54,55,56,57,58,59,60,61,62,63})foreach(int op in new[]{1,11,13,15,2,72,12,14,16}){
    bool rf=op==2||op==72||op==12||op==14||op==16;
    int mode=Array.IndexOf(rf?new[]{2,72,12,14,16}:new[]{1,11,13,15},op);
    var d=new NativeMockDevice{Rate=128};int writes=0;
    Orcus.NativeMock=q=>{
     if(q[5]!=1||q[8]!=86)return d.Send(q);
     var a=new byte[65];int off=(at/56)%2;
     Array.Copy(data,at,a,off,56);at+=56;a[off+2]=2;
     if(a[off+5]!=q[6])throw new Exception("command order");
     if(q[6]==0x16&&q[9]!=(writes++==0?op:0))throw new Exception("unexpected write");
     return a;
    };
    using(var o=new Orcus(rf)){
     var s=Panel29Logic.Start(o,mode,72,3,true);
     if(s.P[18]!=version||s.P[2]!=1||!Panel29Logic.Confirm(o,new Session29(o.Session(0)),0,0).Idle||writes!=2)
      throw new Exception("session");
    }
   }
   if(at!=data.Length)throw new Exception("surplus frames");
   Console.WriteLine("PASS 135 native Thumb / panel start and stop sessions");
  }
 }
}
