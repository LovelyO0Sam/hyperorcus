using System;
using System.Diagnostics;
using System.IO;
using System.Runtime.InteropServices;

namespace OrcusMonitor119 {
 internal static class WheelTests148 {
  static int checks;
  static void C(bool ok,string why){checks++;if(!ok)throw new Exception("W148 check "+checks+": "+why);}
  static void Bad(Action f,string why){
   bool rejected=false;
   try{f();}catch(InvalidDataException){rejected=true;}catch(ArgumentException){rejected=true;}catch(InvalidOperationException){rejected=true;}
   C(rejected,why);
  }
  static ClockStamp T(int ms,long extra=0){
   return new ClockStamp(((long)ms*Stopwatch.Frequency+999)/1000+extra);
  }
  static WheelPlan Plan(bool wireless=false,bool combined=false,bool positive=true,bool calibrated=false,
                        int planned=3,decimal units=120,ReferenceKind kind=ReferenceKind.Manual){
   return new WheelPlan(wireless,combined,positive,planned,units,calibrated,kind,wireless?0:Protocol.W134);
  }
  static WheelSample S(short delta,bool motion=false){return new WheelSample(motion,true,false,delta);}
  static readonly IntPtr Selected=new IntPtr(0x641),Other=new IntPtr(0x642);
  static void Header(IntPtr b,int full,int kind,IntPtr target,IntPtr wp){
   Marshal.WriteInt32(b,0,kind);Marshal.WriteInt32(b,4,full);
   Marshal.WriteIntPtr(b,8,target);Marshal.WriteIntPtr(b,8+IntPtr.Size,wp);
  }
  static void Frame(IntPtr b,ushort buttons,short delta,int dx=0,int dy=0,ushort motion=0){
   int h=WheelRaw.HeaderBytes;
   for(int i=0;i<WheelRaw.Capacity;i++)Marshal.WriteByte(b,i,0);
   Header(b,h+WheelRaw.MouseBytes,0,Selected,IntPtr.Zero);
   Marshal.WriteInt16(b,h,unchecked((short)motion));
   Marshal.WriteInt16(b,h+4,unchecked((short)buttons));
   Marshal.WriteInt16(b,h+6,delta);
   Marshal.WriteInt32(b,h+12,dx);Marshal.WriteInt32(b,h+16,dy);
  }
  static void Decode(){
   IntPtr b=Marshal.AllocHGlobal(WheelRaw.Capacity);
   int h=WheelRaw.HeaderBytes,full=h+WheelRaw.MouseBytes;
   try{
    Frame(b,0x0400,0);
    C(WheelRaw.SelectedHeader(b,(uint)h,Selected)==full,"selected header");
    // Exhaust the signed SHORT decoding domain using the actual parser.
    // This is in-memory fixture parsing only, never real input.
    for(int d=short.MinValue;d<=short.MaxValue;d++){
     Marshal.WriteInt16(b,h+6,(short)d);
     var a=WheelRaw.Decode(b,(uint)full,full,Selected);
     C(a.Vertical&&!a.Horizontal&&!a.Motion&&a.Delta==d,"signed short "+d);
    }
    foreach(ushort f in new ushort[]{0,1,2,4,8,0x10,0x20,0x40,0x80,0x100,0x200,0x3ff})
     foreach(short v in new short[]{-32768,-120,0,120,32767}){
      Frame(b,f,v);var a=WheelRaw.Decode(b,(uint)full,full,Selected);
      C(!a.Vertical&&!a.Horizontal&&a.Delta==0,"buttons/middle click do not imply wheel");
     }
    foreach(short d in new short[]{-32768,-120,-1,0,1,120,32767}){
     Frame(b,0x0400|0x0010,d,int.MinValue,int.MaxValue,8);
     var a=WheelRaw.Decode(b,(uint)full,full,Selected);
     C(a.Vertical&&a.Motion&&a.Delta==d,"combined motion and wheel/middle flag");
     Frame(b,0x0800,d);
     a=WheelRaw.Decode(b,(uint)full,full,Selected);
     C(a.Horizontal&&!a.Vertical&&a.Delta==0,"horizontal excluded");
    }
    Frame(b,0x0c00,120);Bad(()=>WheelRaw.Decode(b,(uint)full,full,Selected),"ambiguous shared data");
    Frame(b,0x0400,120,1,2,1);Bad(()=>WheelRaw.Decode(b,(uint)full,full,Selected),"absolute motion rejected");
    foreach(int size in new[]{0,h-1,h+1,WheelRaw.Capacity}){
     Frame(b,0x0400,120);
     Bad(()=>WheelRaw.SelectedHeader(b,(uint)size,Selected),"malformed short header");
    }
    foreach(int size in new[]{0,h+23,257,int.MaxValue,-1}){
     Frame(b,0x0400,120);Header(b,size,0,Selected,IntPtr.Zero);
     Bad(()=>WheelRaw.SelectedHeader(b,(uint)h,Selected),"selected dwSize");
    }
    Frame(b,0x0400,120);Header(b,full,0,Selected,new IntPtr(1));
    Bad(()=>WheelRaw.SelectedHeader(b,(uint)h,Selected),"sink header");
    Bad(()=>WheelRaw.Decode(b,(uint)full,full,Selected),"sink full");
    Frame(b,0x0400,120);Header(b,full,0,Other,IntPtr.Zero);
    C(WheelRaw.SelectedHeader(b,(uint)h,Selected)==0,"other mouse header only");
    Bad(()=>WheelRaw.Decode(b,(uint)full,full,Selected),"full changed source");
    Frame(b,0x0400,120);Header(b,full,1,Selected,IntPtr.Zero);
    C(WheelRaw.SelectedHeader(b,(uint)h,Selected)==0,"other input type excluded");
    Bad(()=>WheelRaw.Decode(b,(uint)full,full,Selected),"full changed type");
    Frame(b,0x0400,120);
    Bad(()=>WheelRaw.SelectedHeader(b,(uint)h,IntPtr.Zero),"no target");
    Bad(()=>WheelRaw.Decode(b,(uint)full,full,IntPtr.Zero),"no target decode");
    foreach(uint n in new uint[]{0,(uint)(h+23),(uint)(full+1),uint.MaxValue})
     Bad(()=>WheelRaw.Decode(b,n,full,Selected),"payload exact size");
    Header(b,full+1,0,Selected,IntPtr.Zero);
    Bad(()=>WheelRaw.Decode(b,(uint)full,full,Selected),"full declared mismatch");
   }finally{Marshal.FreeHGlobal(b);}
  }
  sealed class Harness {
   internal WheelRound Round;
   internal bool Active=true,PaintObserved=true;
   internal Action Show,Refresh;
   internal int PaintCalls,Displays;
   internal Harness(WheelPlan plan){Round=new WheelRound(plan);}
   internal HudResult Step(int ms,int paintMs,long paintExtra=0){
    return Round.Update(T(ms),()=>Active,
      v=>{Displays++;C(v.Stage==HudStage.BasicTrial,"authorized basic cue");if(Show!=null)Show();},
      ()=>{PaintCalls++;if(Refresh!=null)Refresh();return PaintObserved;},
      ()=>T(paintMs,paintExtra));
   }
   internal bool Add(int ms,WheelSample sample,long extra=0){return Round.Accept(T(ms,extra),Active,sample);}
   internal void FinishFrom(int begin){
    for(int i=begin;i<20000;i+=100)C(Step(i,i)==HudResult.Running,"ordinary heartbeat");
    C(!Add(20000,S(120)),"exclusive end boundary before timer");
    C(Step(20000,20000)==HudResult.Complete,"complete exactly once");
    C(Step(20100,20100)==HudResult.Complete&&!Add(20100,S(120)),"post-completion rejects");
   }
  }
  static void CompleteTrials(){
   foreach(bool radio in new[]{false,true})
    foreach(bool mixed in new[]{false,true})
     foreach(bool positive in new[]{false,true})
      foreach(bool calibrated in new[]{false,true})
       foreach(ReferenceKind reference in new[]{ReferenceKind.Manual,ReferenceKind.IndependentRecord}){
        var plan=Plan(radio,mixed,positive,calibrated,3,120,reference);
        var h=new Harness(plan);
        C(!h.Add(0,S(120)),"pre-cue rejected");Bad(()=>h.Round.CompletedResult(),"no early result");
        C(h.Step(0,0,2)==HudResult.Running,"first cue painted");
        C(!h.Add(0,S(120),1),"same-ms before software paint rejected");
        C(h.Step(100,100)==HudResult.Running,"heartbeat");
        if(mixed)for(int i=0;i<10;i++)C(h.Add(101+i,new WheelSample(true,false,false,0)),"motion observed");
        short sign=positive?(short)1:(short)-1;
        C(h.Add(120,S((short)(65*sign),mixed)),"partial wheel");
        C(h.Add(130,S((short)(55*sign))),"partial wheel");
        C(h.Add(140,S((short)(240*sign))),"aggregated wheel");
        C(h.Add(150,S(0)),"zero vertical message");
        h.FinishFrom(200);
        var done=h.Round.CompletedResult();
        C(done.Plan==plan&&done.Totals.VerticalMessages==4&&done.Totals.ZeroWheelMessages==1&&done.Totals.NonzeroWheel==3,"count semantics");
        C(done.Totals.PositiveUnits==(positive?360:0)&&done.Totals.NegativeUnits==(positive?0:360)&&
          done.Totals.Net==(positive?360:-360)&&done.Totals.AbsoluteUnits==360,"signed totals");
        C(done.Opposite==0&&done.ContextSupported,"valid isolated/mixed host contexts");
        C(done.Totals.NearMotionMessages==(mixed?3:0)&&done.Totals.CoMessage==(mixed?1:0),"near movement separate from same message");
        C(done.Describe(3).Contains("汇总")&&done.Describe(3).Contains("观察－预期 0 单位"),"reference matches split/merged wheel units");
        C(done.Describe(null).Contains("未提供独立刻度数")&&!done.Describe(null).Contains("预期净值"),"no-reference output");
        C(done.Describe(2).Contains("有差异")&&done.Describe(2).Contains("不等于确定固件丢失"),"honest reference mismatch");
        C(done.Describe(0).Contains("实际参考为零"),"zero reference not a pass");
        C(done.Describe(3).Contains(calibrated?"声明已独立标定":"单位未独立标定"),"calibration confidence");
        C(done.Describe(3).Contains(reference==ReferenceKind.Manual?"手工数实体刻度":"独立机械/视频记录"),"reference confidence");
       }
  }
  static void TotalsBoundaries(){
   var total=new WheelTotals();
   total.Add(T(0),new WheelSample(false,false,false,120));
   C(total.PositiveUnits==0&&total.VerticalMessages==0,"middle/non-wheel data ignored");
   total.Add(T(1),S(short.MinValue));total.Add(T(1),S(short.MaxValue));
   C(total.NegativeUnits==32768&&total.PositiveUnits==32767&&total.Net==-1&&total.AbsoluteUnits==65535,"negative extreme not overflow");
   total.Add(T(10),new WheelSample(true,false,false,0));
   total.Add(T(260),S(120));total.Add(T(261),S(120));
   C(total.NearMotionMessages==1,"250ms inclusive prior motion, 251ms excluded");
   total.Add(T(262),new WheelSample(false,false,true,120));
   C(total.HorizontalMessages==1&&total.PositiveUnits==33007,"horizontal ignored");
   Bad(()=>total.Add(T(260),S(120)),"timestamps not reordered");
   var t2=new WheelTotals();
   t2.Add(T(100),S(240));t2.Add(T(101),S(-120));
   var r=new WheelResult(Plan(planned:1),t2);
   C(r.Totals.Net==120&&r.Opposite==120,"net cancellation disclosed");
   C(r.Describe(1).Contains("条件或方向不一致")&&!r.Describe(1).Contains("计算一致"),"not mistaken for directional agreement");
   C(!new WheelResult(Plan(combined:true),t2).ContextSupported,"no mixed movement context");
   t2.Add(T(102),new WheelSample(true,false,false,0));
   C(!new WheelResult(Plan(),t2).ContextSupported,"only-wheel trial movement contamination");
   var empty=new WheelResult(Plan(),new WheelTotals());
   C(empty.Totals.Net==0&&empty.Describe(3).Contains("有差异"),"missing all input still reported descriptively");
   var fractional=new WheelTotals();fractional.Add(T(5),S(3));
   C(new WheelResult(Plan(units:1.25m),fractional).Describe(2).Contains("观察－预期 0.5"),"fractional calibrated expectation retained");
   Bad(()=>r.Describe(-1),"negative reference");Bad(()=>r.Describe(1001),"oversized reference");
   Bad(()=>Plan(planned:0),"planned minimum");Bad(()=>Plan(units:0),"unit minimum");
   Bad(()=>new WheelPlan(true,false,true,1,120,false,ReferenceKind.Manual,Protocol.W134),"receiver version not invented");
   Bad(()=>new WheelPlan(false,false,true,1,120,false,ReferenceKind.Manual,0),"wired unknown schema");
  }
  static void TimingFailures(){
   var h=new Harness(Plan());h.PaintObserved=false;
   C(h.Step(0,1)==HudResult.Invalid&&!h.Add(2,S(120)),"no paint invalid");
   h=new Harness(Plan());C(h.Step(0,251)==HudResult.Invalid,"late paint");
   h=new Harness(Plan());C(h.Step(251,251)==HudResult.Invalid,"late first cue");
   h=new Harness(Plan());C(h.Step(0,0)==HudResult.Running,"first");
   C(h.Step(350,350)==HudResult.Running,"exact heartbeat limit");
   C(!h.Add(349,S(120)),"old receipt rejected against newer heartbeat");
   C(h.Step(701,701)==HudResult.Invalid,"heartbeat gap");
   h=new Harness(Plan());h.Step(0,0);h.Active=false;
   C(!h.Add(1,S(120))&&h.Round.State==WheelRoundState.Invalid,"focus loss rejects sample");
   h=new Harness(Plan());h.Show=()=>h.Active=false;
   C(h.Step(0,0)==HudResult.Invalid,"focus lost during display");
   h=new Harness(Plan());h.Refresh=()=>h.Active=false;
   C(h.Step(0,0)==HudResult.Invalid,"focus lost during paint");
   h=new Harness(Plan());h.Show=()=>h.Round.Invalidate("cancelled");
   C(h.Step(0,0)==HudResult.Invalid,"cancel during display");
   h=new Harness(Plan());h.Refresh=()=>h.Round.Invalidate("cancelled");
   C(h.Step(0,0)==HudResult.Invalid,"cancel during paint");
   h=new Harness(Plan());h.Show=()=>h.Step(0,0);
   C(h.Step(0,0)==HudResult.Invalid,"reentrant cue update invalid");
   h=new Harness(Plan());h.Refresh=()=>h.Step(0,0);
   C(h.Step(0,0)==HudResult.Invalid,"reentrant paint invalid");
   h=new Harness(Plan());h.Refresh=()=>C(!h.Add(0,S(120)),"no admission during pending paint");
   C(h.Step(0,0)==HudResult.Running,"pending paint completes");
   C(h.Add(1,S(120)),"ordinary post-paint admission");
   h.Round.Invalidate("device changed");
   C(!h.Add(2,S(120))&&h.Step(100,100)==HudResult.Invalid,"late input after cancellation");
   Bad(()=>h.Round.CompletedResult(),"canceled result unavailable");
   h=new Harness(Plan());h.Step(0,0);h.FinishFrom(100);
   h.Round.Invalidate("final identity mismatch");
   Bad(()=>h.Round.CompletedResult(),"completed but final invalid identity");
  }
  public static void Run(){
   C(IntPtr.Size==8&&WheelRaw.HeaderBytes==24,"actual x64 header layout");
   Decode();CompleteTrials();TotalsBoundaries();TimingFailures();
   C(WheelCheck148.UniqueTarget(new[]{Selected})==Selected,"unique target");
   Bad(()=>WheelCheck148.UniqueTarget(new IntPtr[0]),"no target");
   Bad(()=>WheelCheck148.UniqueTarget(new[]{Selected,Other}),"ambiguous target");
   Bad(()=>WheelCheck148.UniqueTarget(new[]{IntPtr.Zero}),"zero target");
   foreach(bool radio in new[]{false,true}){
    string s=@"\\?\HID#VID_37B0&PID_"+(radio?"0036":"0042")+"&MI_00#Fixture";
    C(Check144.SourceMatch(s,radio)&&!Check144.SourceMatch(s,!radio),"existing selected identity");
    C(!Check144.SourceMatch(s.Replace("MI_00","MI_02"),radio),"not vendor interface");
   }
   C(WheelCheck148.OfflineLayoutProbe(),"nonshown ordinary GUI layout and disabled reference/registration");
   Recovery.Test();CueTests.Run();CueSessionTests.Run();
   Console.WriteLine("PASS W148 "+checks+" synthetic checks; W144 cue/identity/recovery regressions; no device opened.");
  }
 }
}
