
#if !EMULATE
#error Tests must use mock transport.
#endif
using System;
using System.IO;
using System.Linq;
using System.Windows.Forms;
namespace OrcusConfig {
 internal class PanelCheck {
  static int count;
  static void Assert(bool ok,string name){if(!ok)throw new Exception(name);count++;Console.WriteLine("PASS "+name);}
  static void Refuse(Action a,string name){try{a();throw new Exception("Not refused: "+name);}catch(IOException){Assert(true,name);}}
  sealed class Device {
   internal NativeMockDevice N=new NativeMockDevice{Rate=128};
   internal int Writes,Last,Lead,Version=51;internal bool Active,Fault,WrongMode,Failed;internal int Pending;
   internal byte[] Send(byte[] q){
    if(q[5]==1&&q[7]==0&&q[8]==86&&(q[6]==0x96||q[6]==0x16)){
     if(q[6]==0x16){Last=q[9];Lead=q[10];Writes++;Active=Last!=0;Fault=false;}
     var p=new byte[50];p[1]=86;p[18]=(byte)Version;p[2]=(byte)(Active?1:0);p[5]=(byte)(Fault?1:0);
     if(Active){
      if(Pending>0||q[6]==0x16){p[2]=0;p[3]=1;p[4]=1;if(q[6]!=0x16)Pending--;}
      else{
       p[6]=1;p[9]=(byte)(Failed?4:3);
       p[19]=(byte)(Last==16||Last>=40?3:Last==2||Last==12||Last==14?2:1);
       p[36]=(byte)(Last>=40?Last:64);p[40]=(byte)(p[19]==1?0:Lead);
       p[41]=(byte)(WrongMode?7:Last>=11&&Last<=16?(Last-9)/2:0);
      }
     }
     var a=new byte[65];a[1]=Version==48?(byte)0xa1:(byte)0xa0;a[3]=q[3];a[4]=50;a[5]=q[5];a[6]=q[6];Array.Copy(p,0,a,7,50);return a;
    }return N.Send(q);
   }
  }
  [STAThread] static int Main(){
   try{
    var sample=new byte[50];sample[1]=86;sample[18]=49;sample[41]=3;
    var stages=new[]{"待恢复","恢复写入","恢复关门","关门完成"};
    for(int j=0;j<4;j++){
      sample[45]=(byte)(131+j);
      Assert(new Session28(sample).Detail.Contains(stages[j]),"Track restore "+(131+j));
    }
    foreach(bool rf in new[]{false,true}){
     var d=new Device();Orcus.NativeMock=d.Send;
     using(var o=new Orcus(rf)){
      var s=new Session28(o.Session(-1));var n=o.ReadNative();
      Assert(s.Idle&&n.Poll==8000&&d.Writes==0&&d.N.Writes==0,"read-only "+rf);
      var partial=o.ReadExperimentRate();
      Assert(Panel28Logic.CanStart(s,partial,rf,true)&&!Panel28Logic.CanNative(s,partial,rf),"rate-only no factory writes");
      if(rf)Refuse(()=>Panel28Logic.Start(o,0,64,3,false),"R27 manual confirmation");
      for(int m=0;m<(rf?5:4);m++){
       var a=Panel28Logic.Start(o,m,64,3,true);
       Assert(!a.Idle&&d.Last==Panel28Logic.Op(rf,m,64)&&d.Writes==m*2+1,"mode command "+rf+"/"+m);
       Refuse(()=>Panel28Logic.Start(o,m,64,3,true),"active start blocked");
       Refuse(()=>Panel28Logic.Native(o,n,"rate",4000),"active factory write blocked");
       Assert(d.N.Writes==0,"no factory write while active");
       Assert(new Session28(o.Session(0)).Idle,"stop roundtrip");
      }
      n=Panel28Logic.Native(o,n,"rate",4000);
      Assert(n.Poll==4000&&d.N.Writes==1,"factory readback");
      Refuse(()=>Panel28Logic.Start(o,0,64,3,true),"non-8k blocked");
      n=Panel28Logic.Native(o,n,"rate",8000);
      d.Version=49;
      Assert(!Panel28Logic.Start(o,rf?4:3,64,3,true).Idle,"W49 Track legacy ACK");
      Assert(new Session28(o.Session(0)).Idle,"W49 stop");
      d.Version=50;d.Pending=2;
      Assert(Panel28Logic.Start(o,rf?4:3,64,3,true).P[2]==1,"W50 delayed worker");
      Assert(Panel28Logic.Confirm(o,new Session28(o.Session(0)),0,0).Idle,"verified stop");
      d.Version=51;
      foreach(string issue in new[]{"pending","mismatch","failed"}){
       int before=d.Writes;d.Pending=issue=="pending"?4:0;d.WrongMode=issue=="mismatch";d.Failed=issue=="failed";
       Refuse(()=>Panel28Logic.Start(o,0,64,3,true),"refuse "+issue);
       Assert(d.Writes==before+1,"no replay "+issue);o.Session(0);
       d.Pending=0;d.WrongMode=false;d.Failed=false;
      }
      int w=d.Writes;d.Version=48;
      Refuse(()=>Panel28Logic.Start(o,0,64,3,true),"wrong firmware");
      Refuse(()=>Panel28Logic.Native(o,n,"rate",4000),"wrong firmware native write blocked");
      Assert(w==d.Writes&&d.N.Writes==2,"no wrong version writes");
      d.Version=51;d.Fault=true;Refuse(()=>Panel28Logic.Start(o,0,64,3,true),"fault blocks enable");
      Assert(new Session28(o.Session(0)).Idle,"fault can stop");
      foreach(byte ld in Orcus.NativeLodCodes)n=Panel28Logic.Native(o,n,"lod",ld);
      Assert(n.Lod==0x17,"LOD roundtrip");
      n=Panel28Logic.Native(o,n,"stage",3);
      Assert(n.Stage==3,"DPI stage");
      n=Panel28Logic.Native(o,n,"dpi",0,new[]{400,800,3200},new[]{400,800,3200});
      Assert(n.X[2]==3200&&n.Y[2]==3200,"DPI X/Y roundtrip");
      for(int i=0;i<6;i++)n=Panel28Logic.Native(o,n,"f"+i,1);
      Assert(n.Flags.All(x=>x),"all native feature flags");
      n=Panel28Logic.Native(o,n,"dpi",0,new[]{400,800,3200},new[]{400,800,3000});
      Assert(n.Y[2]==3000,"independent XY");
      n=Panel28Logic.Native(o,n,"angle",-10);n=Panel28Logic.Native(o,n,"sleep",1200);n=Panel28Logic.Native(o,n,"speed",3);n=Panel28Logic.Native(o,n,"profile",3);
      Assert(n.Angle==-10&&n.Sleep==1200&&n.Speed==3&&n.Profile==3,"angle sleep click profile");
      if(rf){d.N.BadPair=true;Refuse(()=>Panel28Logic.Native(o,n,"rate",4000),"wrong paired mouse");d.N.BadPair=false;}
     }
    }
    Refuse(()=>Panel28Logic.Op(true,1,39),"invalid target");
    Refuse(()=>Panel28Logic.Op(false,4,64),"invalid wired mode");
    Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);Panel28.UiTest();Panel28.PopupTest();
    Console.WriteLine("PASS UI initial, active, connection switch, R27 confirmation, wireless rate gates");
    Console.WriteLine("Panel checks "+count);return 0;
   }catch(Exception e){Console.Error.WriteLine(e);return 1;}
  }
 }
}


