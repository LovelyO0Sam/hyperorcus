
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
   internal int Writes,Last,Lead,Version=63;internal bool Active,Fault,WrongMode,Failed;internal int Pending;internal bool StaleIdle;
   internal byte[] Send(byte[] q){
    if(q[5]==1&&q[7]==0&&q[8]==86&&(q[6]==0x96||q[6]==0x16)){
     if(q[6]==0x16){Last=q[9];Lead=q[10];Writes++;Active=Last!=0;Fault=false;}
     var p=new byte[50];p[1]=86;p[18]=(byte)Version;p[2]=(byte)(Active?1:0);p[5]=(byte)(Fault?1:0);
     if(Active&&StaleIdle&&q[6]==0x96){p[2]=0;StaleIdle=false;}
     else if(Active){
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
      Assert(new Session29(sample).Detail.Contains(stages[j]),"Track restore "+(131+j));
    }
    sample[18]=63;sample[45]=25;
    for(int left=24;left>0;left--){
      sample[44]=(byte)(32+24-left);
      Assert(new Session29(sample).Detail.Contains("冷却 "+left+" "),"cooldown "+left);
    }
    sample[44]=56;
    Assert(!new Session29(sample).Detail.Contains("冷却"),"cooldown complete");
    sample[44]=0;sample[9]=4;
    var rateOnly=new Orcus.NativeSnapshot{Poll=8000,ViaReceiver=false};
    foreach(byte ver in new byte[]{49,50,51,52,53,54,55,56,57,58,59,60,61,62,63}){
      sample[18]=ver;sample[5]=(byte)(ver>=52?2:0);
      var dirty=new Session29(sample);
      Assert(!dirty.Idle&&dirty.RecoveryUnknown&&!Panel29Logic.CanStart(dirty,rateOnly,false,true),"no false idle W"+ver);
    }
    sample[5]=0;
    Assert(new Session29(sample).Idle,"clean failure distinct from restore debt");
    foreach(bool rf in new[]{false,true}){
     var d=new Device();Orcus.NativeMock=d.Send;
     using(var o=new Orcus(rf)){
      int beforeInvalid=d.Writes;
      foreach(int op in new[]{-2,3,10,17,39,97,256,257})Refuse(()=>o.Session(op),"invalid opcode "+op);
      foreach(int lead in new[]{-1,6,256})Refuse(()=>o.Session(rf?2:1,lead),"invalid lead "+lead);
      Assert(d.Writes==beforeInvalid,"invalid command sent no write");
      var s=new Session29(o.Session(-1));var n=o.ReadNative();
      Assert(s.Idle&&n.Poll==8000&&d.Writes==0&&d.N.Writes==0,"read-only "+rf);
      var partial=o.ReadExperimentRate();
      Assert(Panel29Logic.CanStart(s,partial,rf,true)&&!Panel29Logic.CanNative(s,partial,rf),"rate-only no factory writes");
      if(rf)Refuse(()=>Panel29Logic.Start(o,0,64,3,false),"R27 manual confirmation");
      for(int m=0;m<(rf?5:4);m++){
       var a=Panel29Logic.Start(o,m,64,3,true);
       Assert(!a.Idle&&d.Last==Panel29Logic.Op(rf,m,64)&&d.Writes==m*2+1,"mode command "+rf+"/"+m);
       Refuse(()=>Panel29Logic.Start(o,m,64,3,true),"active start blocked");
       Refuse(()=>Panel29Logic.Native(o,n,"rate",4000),"active factory write blocked");
       Assert(d.N.Writes==0,"no factory write while active");
       Assert(new Session29(o.Session(0)).Idle,"stop roundtrip");
      }
      n=Panel29Logic.Native(o,n,"rate",4000);
      Assert(n.Poll==4000&&d.N.Writes==1,"factory readback");
      Refuse(()=>Panel29Logic.Start(o,0,64,3,true),"non-8k blocked");
      n=Panel29Logic.Native(o,n,"rate",8000);
      d.Version=49;
      Assert(!Panel29Logic.Start(o,rf?4:3,64,3,true).Idle,"W49 Track legacy ACK");
      Assert(new Session29(o.Session(0)).Idle,"W49 stop");
      d.Version=50;d.Pending=2;
      Assert(Panel29Logic.Start(o,rf?4:3,64,3,true).P[2]==1,"W50 delayed worker");
      Assert(Panel29Logic.Confirm(o,new Session29(o.Session(0)),0,0).Idle,"verified stop");
      d.Version=63;
      foreach(string issue in new[]{"pending","mismatch","failed"}){
       int before=d.Writes;d.Pending=issue=="pending"?4:0;d.WrongMode=issue=="mismatch";d.Failed=issue=="failed";
       Refuse(()=>Panel29Logic.Start(o,0,64,3,true),"refuse "+issue);
       Assert(d.Writes==before+1,"no replay "+issue);o.Session(0);
       d.Pending=0;d.WrongMode=false;d.Failed=false;
      }
      d.StaleIdle=true;
      int calls=d.Writes;
      Assert(Panel29Logic.Start(o,0,64,3,true).P[2]==1&&d.Writes==calls+1,"stale idle after ACK no rewrite");
      o.Session(0);
      int w=d.Writes;d.Version=48;
      Refuse(()=>Panel29Logic.Start(o,0,64,3,true),"wrong firmware");
      Refuse(()=>Panel29Logic.Native(o,n,"rate",4000),"wrong firmware native write blocked");
      Assert(w==d.Writes&&d.N.Writes==2,"no wrong version writes");
      d.Version=63;d.Fault=true;Refuse(()=>Panel29Logic.Start(o,0,64,3,true),"fault blocks enable");
      Assert(new Session29(o.Session(0)).Idle,"fault can stop");
      foreach(byte ld in Orcus.NativeLodCodes)n=Panel29Logic.Native(o,n,"lod",ld);
      Assert(n.Lod==0x17,"LOD roundtrip");
      n=Panel29Logic.Native(o,n,"stage",3);
      Assert(n.Stage==3,"DPI stage");
      n=Panel29Logic.Native(o,n,"dpi",0,new[]{400,800,3200},new[]{400,800,3200});
      Assert(n.X[2]==3200&&n.Y[2]==3200,"DPI X/Y roundtrip");
      for(int i=0;i<6;i++)n=Panel29Logic.Native(o,n,"f"+i,1);
      Assert(n.Flags.All(x=>x),"all native feature flags");
      n=Panel29Logic.Native(o,n,"dpi",0,new[]{400,800,3200},new[]{400,800,3000});
      Assert(n.Y[2]==3000,"independent XY");
      n=Panel29Logic.Native(o,n,"angle",-10);n=Panel29Logic.Native(o,n,"sleep",1200);n=Panel29Logic.Native(o,n,"speed",3);n=Panel29Logic.Native(o,n,"profile",3);
      Assert(n.Angle==-10&&n.Sleep==1200&&n.Speed==3&&n.Profile==3,"angle sleep click profile");
      if(rf){d.N.BadPair=true;Refuse(()=>Panel29Logic.Native(o,n,"rate",4000),"wrong paired mouse");d.N.BadPair=false;}
     }
    }
    Refuse(()=>Panel29Logic.Op(true,1,39),"invalid target");
    Refuse(()=>Panel29Logic.Op(false,4,64),"invalid wired mode");
    Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);Panel29.UiTest();Panel29.PopupTest();
    Console.WriteLine("PASS UI initial, active, connection switch, R27 confirmation, wireless rate gates");
    Console.WriteLine("Panel checks "+count);return 0;
   }catch(Exception e){Console.Error.WriteLine(e);return 1;}
  }
 }
}


