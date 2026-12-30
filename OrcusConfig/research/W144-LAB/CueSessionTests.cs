using System;
using System.Diagnostics;
using System.Collections.Generic;
using System.Drawing;
namespace OrcusMonitor119 {
 internal static class CueSessionTests {
  static int checks;
  static void C(bool ok,string why){checks++;if(!ok)throw new Exception("W144 test "+checks+": "+why);}
  static ClockStamp T(long ms,long extra=0){
   return new ClockStamp((ms*Stopwatch.Frequency+999)/1000+extra);
  }
  sealed class Harness {
   public readonly CueSession Session;
   public bool Active=true,PaintObserved=true;
   public int Shows,Refreshes,PaintReads;
   public HudStage LastStage;
   public string Text;
   public Action OnDisplay,OnRefresh;
   public Harness(bool combined,bool pause){Session=new CueSession(combined,pause);}
   public HudResult Step(long ms,long visible,long extra=0) {
    return Session.Update(T(ms),delegate{return Active;},
     delegate(HudView view){Shows++;LastStage=view.Stage;Text=view.Text("fixture","trial",17);if(OnDisplay!=null)OnDisplay();},
     delegate{Refreshes++;if(OnRefresh!=null)OnRefresh();return PaintObserved;},
     delegate{PaintReads++;return T(visible,extra);});
   }
   public SampleRoute At(long ms,long extra=0){return Session.Admit(T(ms,extra),Active);}
  }
  static string Label(HudStage stage) {
   switch(stage){
    case HudStage.BasicTrial:return "请在窗口内画圈并依次按下、松开五键";
    case HudStage.CombinedTrial:return "请画圈并按下松开五键";
    case HudStage.Move:return "请连续画圈";
    case HudStage.Rest:return "请停止移动，保持静止";
    case HudStage.Resume:return "请恢复画圈";
    default:throw new Exception("unknown stage");
   }
  }
  static Harness Seed(bool both,bool pause,int stop){
   var h=new Harness(both,pause);
   for(int t=0;t<stop;t+=100){
    C(h.Step(t,t+3)==HudResult.Running,"seed step");
   }
   return h;
  }
  static void Boundary(bool both,int b,HudStage oldStage,HudStage nextStage,int shift){
   var h=Seed(both,true,b);
   C(h.LastStage==oldStage&&h.Text.Contains(Label(oldStage)),"pre-boundary actual text");
   int oldRefresh=h.Refreshes,oldReads=h.PaintReads;
   // A scripted wall-clock change during the presentation callback must
   // never choose another label. The actual shared text builder gets old stage.
   h.OnDisplay=delegate{
    C(h.Text.Contains(Label(oldStage))&&!h.Text.Contains(Label(nextStage)),"old rendered text during crossed clock");
    C(h.At(b)==SampleRoute.Rejected,"new planned stage not painted");
   };
   C(h.Step(b-1,b+5)==HudResult.Running,"old-phase update crossing during display");
   C(h.LastStage==oldStage&&h.Text.Contains(Label(oldStage)),"old instruction retained");
   C(h.Refreshes==oldRefresh&&h.PaintReads==oldReads,"no unapproved phase repaint");
   C(h.At(b-1)!=SampleRoute.Rejected,"same receipt snapshot admitted in old phase");
   C(h.At(b)==SampleRoute.Rejected,"new time excluded until render");
   h.OnDisplay=delegate{
    C(h.Text.Contains(Label(nextStage))&&!h.Text.Contains(Label(oldStage)),"actual new instruction");
    C(h.At(b+shift)==SampleRoute.Rejected,"pending text alone does not admit");
   };
   h.OnRefresh=delegate{
    C(h.At(b+shift)==SampleRoute.Rejected,"pending synchronous refresh does not admit");
   };
   int pm=b+shift+2;
   C(h.Step(b+shift,pm,2)==HudResult.Running,"authorized prompt render");
   C(h.LastStage==nextStage&&h.Text.Contains(Label(nextStage)),"actual displayed phase committed");
   C(h.Refreshes==oldRefresh+1&&h.PaintReads==oldReads+1,"one authorized refresh/ack");
   C(T(pm,1).Ms==T(pm,2).Ms,"same rounded millisecond fixture");
   C(h.At(pm,1)==SampleRoute.Rejected,"old receipt within same millisecond excluded");
   C(h.At(pm,2)==SampleRoute.Recovery,"exact painted tick accepted in new phase");
   if(nextStage==HudStage.Resume){
    C(h.Session.ResumeMs==pm-(both?10000:0),"paint completion is recovery anchor");
    C(new ClockStamp(h.Session.RecoveryTicks(T(pm,2))).Ms==h.Session.ResumeMs,"same routed timestamp and recovery anchor");
    var recovery=new Recovery{ResumeMs=h.Session.ResumeMs};
    recovery.Add(h.Session.RecoveryTicks(T(pm,2)));
    C(recovery.ToString().Contains("0 ms"),"actual recovery formatter starts at host paint ms");
   }
  }
  static void FullRound(bool both,bool pause,int jitter){
   var h=new Harness(both,pause);int end=both?30000:20000;
   var displays=new List<HudStage>();
   for(int t=0;t<=end;t+=100){
    long at=t+jitter;
    HudResult result=h.Step(at,at+3);
    if(t==end){C(result==HudResult.Complete,"completed window");break;}
    C(result==HudResult.Running,"full-round step");
    if(displays.Count==0||displays[displays.Count-1]!=h.LastStage)displays.Add(h.LastStage);
    C(h.Text.Contains(Label(h.LastStage)),"actual shared text has authorized instruction");
    SampleRoute route=h.At(at+4);
    bool trial=!pause||(both&&t<10000);
    C(route==(trial?SampleRoute.Trial:SampleRoute.Recovery),"committed display determines sample route");
   }
   C(h.At(end)==SampleRoute.Rejected,"end not counted");
   C(h.PaintReads==h.Refreshes&&h.Refreshes==(pause?(both?4:3):1),"one paint per actual phase");
   C(displays.Count==h.Refreshes,"actual stage changes equal authorized paints");
  }
  static void EndAndTiming(){
   foreach(bool both in new[]{false,true})foreach(bool pause in new[]{false,true}){
    if(both&&!pause)continue;
    int end=both?30000:20000;var h=Seed(both,pause,end);
    C(h.Session.WithinWindow(T(end-1)),"one receipt snapshot before raw decoding remains within window");
    C(!h.Session.WithinWindow(T(end)),"out-of-window raw receipt rejected before decoding");
    C(h.At(end-1)!=SampleRoute.Rejected,"just before end admitted");
    C(h.At(end)==SampleRoute.Rejected,"exact end rejected even before timer");
    C(h.At(end+1)==SampleRoute.Rejected,"after end rejected");
    int shows=h.Shows;C(h.Step(end,end)==HudResult.Complete,"end complete");
    C(h.Shows==shows,"end does not render another cue");
   }
   var u=new Harness(false,true);
   C(u.At(0)==SampleRoute.Rejected,"no first paint no receipt");
   C(u.Step(251,251)==HudResult.Invalid,"old 250ms paint gate preserved");
   u=new Harness(false,true);C(u.Step(0,251)==HudResult.Invalid,"late repaint gate");
   u=new Harness(false,true);C(u.Step(0,250)==HudResult.Running,"250ms boundary accepted");
   C(u.At(249)==SampleRoute.Rejected&&u.At(250)!=SampleRoute.Rejected,"timestamp before paint rejected");
   u=new Harness(false,true);C(u.Step(0,3)==HudResult.Running,"heartbeat seed");
   C(u.At(353)!=SampleRoute.Rejected,"350ms boundary admitted");
   C(u.At(354)==SampleRoute.Rejected,"heartbeat over-budget rejects receipt");
   C(u.Step(354,354)==HudResult.Invalid,"old 350ms heartbeat gate preserved");
   u=new Harness(false,true);C(u.Step(0,3)==HudResult.Running,"clock seed");
   C(u.Step(2,2)==HudResult.Invalid,"backwards time rejected");
   u=new Harness(false,true);C(u.Step(5000,5000)==HudResult.Invalid,"missing initial phase rejected");
   u=new Harness(false,true);C(u.Step(5,4)==HudResult.Invalid,"paint timestamp goes backwards");
   u=new Harness(false,false);C(u.Step(0,3)==HudResult.Running,"basic first paint");
   C(u.Step(100,100)==HudResult.Running,"basic heartbeat");
   C(u.At(99)==SampleRoute.Rejected,"before latest committed snapshot rejected");
  }
  static void PaintEvidence(){
   var h=new Harness(false,true);h.PaintObserved=false;
   C(h.Step(0,3)==HudResult.Invalid&&h.PaintReads==0&&h.At(3)==SampleRoute.Rejected,"refresh without paint callback never commits");
   h=Seed(false,true,15000);h.PaintObserved=false;
   C(h.Step(15000,15003)==HudResult.Invalid&&h.Session.ResumeMs==-1,"missing resume paint callback blocks cue");
   using(var label=new CueLabel{Size=new Size(240,60),Text="offscreen software paint fixture"}){
    int prior=label.PaintSerial;
    using(var bitmap=new Bitmap(240,60))label.DrawToBitmap(bitmap,new Rectangle(0,0,240,60));
    C(label.PaintSerial!=prior,"actual standalone Label software paint callback observed in offscreen bitmap");
   }
  }
  static void Focus(){
   var h=new Harness(false,true);h.Active=false;
   C(h.Step(0,3)==HudResult.Invalid&&h.Shows==0,"lost before update");
   h=new Harness(false,true);h.OnDisplay=delegate{h.Active=false;};
   C(h.Step(0,3)==HudResult.Invalid&&h.Refreshes==0&&h.At(3)==SampleRoute.Rejected,"lost during label assignment");
   h=new Harness(false,true);h.OnRefresh=delegate{h.Active=false;};
   C(h.Step(0,3)==HudResult.Invalid&&h.PaintReads==0&&h.At(3)==SampleRoute.Rejected,"lost during refresh");
   h=new Harness(false,true);h.OnRefresh=delegate{h.Session.Cancel();};
   C(h.Step(0,3)==HudResult.Cancelled&&h.PaintReads==0,"reentrant stop during refresh");
   h=Seed(true,true,25000);h.OnRefresh=delegate{h.Active=false;};
   C(h.Step(25000,25003)==HudResult.Invalid&&h.Session.ResumeMs==-1,"resume anchor not committed on focus loss");
   h=Seed(false,false,100);h.Active=false;C(h.At(99)==SampleRoute.Rejected,"receipt inactive");
   h.Session.Cancel();h.Active=true;C(h.At(100)==SampleRoute.Rejected,"old session cannot resume after cancellation");
  }
  public static void Run(){
   foreach(int jitter in new[]{0,25,80}){
    FullRound(false,false,jitter);FullRound(false,true,jitter);FullRound(true,true,jitter);
   }
   foreach(int shift in new[]{0,1,25,100,248}){
    Boundary(false,5000,HudStage.Move,HudStage.Rest,shift);
    Boundary(false,15000,HudStage.Rest,HudStage.Resume,shift);
    Boundary(true,10000,HudStage.CombinedTrial,HudStage.Move,shift);
    Boundary(true,15000,HudStage.Move,HudStage.Rest,shift);
    Boundary(true,25000,HudStage.Rest,HudStage.Resume,shift);
   }
   EndAndTiming();Focus();PaintEvidence();
   Console.WriteLine("W144 shared-label/receipt/focus synthetic checks: "+checks);
  }
 }
}
