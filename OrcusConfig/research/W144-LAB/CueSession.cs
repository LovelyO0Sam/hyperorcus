using System;
using System.Diagnostics;
using System.Windows.Forms;
namespace OrcusMonitor119 {
 internal struct ClockStamp {
  public readonly long Ticks,Ms;
  public ClockStamp(long ticks){
   if(ticks<0)throw new ArgumentOutOfRangeException("ticks");
   Ticks=ticks;
   long f=Stopwatch.Frequency;
   Ms=(ticks/f)*1000+(ticks%f)*1000/f;
  }
  public static ClockStamp Capture(Stopwatch clock){return new ClockStamp(clock.ElapsedTicks);}
 }
 // A paint callback is a software drawing acknowledgement, never screen scanout.
 internal class CueLabel:Label {
  public int PaintSerial {get;private set;}
  public CueLabel(){FlatStyle=FlatStyle.Standard;}
  protected override void OnPaint(PaintEventArgs e){base.OnPaint(e);unchecked{PaintSerial++;}}
  public bool RefreshAndCheck(){int prior=PaintSerial;Refresh();return PaintSerial!=prior;}
 }
 internal enum HudStage {BasicTrial,CombinedTrial,Move,Rest,Resume}
 internal struct HudView {
  public readonly HudStage Stage;
  public readonly long RemainingSeconds;
  public HudView(HudStage stage,long seconds){Stage=stage;RemainingSeconds=seconds;}
  public string Instruction {
   get {
    switch(Stage){
     case HudStage.BasicTrial:return "请在窗口内画圈并依次按下、松开五键";
     case HudStage.CombinedTrial:return "请画圈并按下松开五键";
     case HudStage.Move:return "请连续画圈";
     case HudStage.Rest:return "请停止移动，保持静止";
     case HudStage.Resume:return "请恢复画圈";
     default:throw new InvalidOperationException("unknown cue");
    }
   }
  }
  public string Text(string source,string trial,int recoveryCount){
   if(Stage==HudStage.CombinedTrial)return source+"\n"+Instruction+"    "+RemainingSeconds+" 秒\n\n"+trial;
   if(Stage==HudStage.BasicTrial)return source+"     剩余 "+RemainingSeconds+" 秒\n"+Instruction+"\n\n"+trial;
   return source+"\n\n"+Instruction+"    "+RemainingSeconds+" 秒\n\n"+recoveryCount+" 个非零位移包";
  }
 }
 internal enum HudResult {Running,Complete,Invalid,Cancelled}
 internal enum SampleRoute {Rejected,Trial,Recovery}
 internal sealed class CueSession {
  readonly CueGuard guard;
  readonly bool combined,pause;
  readonly int limit;
  long lastTicks=-1,lastPaintTicks=-1;
  bool cancelled,completed;
  public long ResumeMs {get;private set;}
  public string Error {get;private set;}
  public CueSession(bool combined,bool pause){
   if(combined&&!pause)throw new ArgumentException("combined test requires cues");
   this.combined=combined;this.pause=pause;limit=combined?30000:20000;
   guard=new CueGuard(combined,pause);
   ResumeMs=-1;
  }
  public void Cancel(){cancelled=true;}
  HudResult Invalid(string reason){Error=reason;cancelled=true;return HudResult.Invalid;}
  HudStage Stage(int i){
   if(i<0)throw new InvalidOperationException("no authorized cue");
   if(!pause)return HudStage.BasicTrial;
   if(combined&&i==0)return HudStage.CombinedTrial;
   int j=i-(combined?1:0);
   if(j==0)return HudStage.Move;
   if(j==1)return HudStage.Rest;
   if(j==2)return HudStage.Resume;
   throw new InvalidOperationException("unknown cue phase");
  }
  HudView View(int phase,long ms){
   HudStage stage=Stage(phase);long end;
   switch(stage){
    case HudStage.BasicTrial:end=20000;break;
    case HudStage.CombinedTrial:end=10000;break;
    case HudStage.Move:end=combined?15000:5000;break;
    case HudStage.Rest:end=combined?25000:15000;break;
    case HudStage.Resume:end=limit;break;
    default:throw new InvalidOperationException("unknown cue");
   }
   return new HudView(stage,Math.Max(0,(end-ms+999)/1000));
  }
  // Same initial snapshot determines the guard and presentation. The only
  // additional clock read is the completed synchronous paint observation,
  // and is NEVER used to choose a different displayed instruction.
  public HudResult Update(ClockStamp at,Func<bool> active,Action<HudView> display,
                          Func<bool> refresh,Func<ClockStamp> paintTime){
   if(cancelled)return HudResult.Cancelled;
   if(completed)return HudResult.Complete;
   if(!active())return Invalid("窗口失去焦点");
   if(at.Ticks<lastTicks)return Invalid("提示时间顺序无效");
   bool paint;
   if(!guard.Tick(at.Ms,out paint))return Invalid(guard.Error);
   lastTicks=at.Ticks;
   if(at.Ms>=limit){completed=true;return HudResult.Complete;}
   display(View(guard.PresentationPhase,at.Ms));
   if(cancelled)return HudResult.Cancelled;
   if(!active())return Invalid("窗口失去焦点");
   if(paint){
    bool painted=refresh();
    if(cancelled)return HudResult.Cancelled;
    if(!active())return Invalid("窗口失去焦点");
    if(!painted)return Invalid("未观察到提示绘制回调");
    ClockStamp visible=paintTime();
    if(visible.Ticks<at.Ticks)return Invalid("提示绘制时间顺序无效");
    if(!guard.Painted(visible.Ms))return Invalid(guard.Error);
    lastTicks=lastPaintTicks=visible.Ticks;
    if(pause&&guard.Resume>=0)ResumeMs=guard.Resume-(combined?10000:0);
   }
   return HudResult.Running;
  }
  // The receipt snapshot is used for every admission and route decision,
  // including sample-window end. Guard must be committed AND time eligible.
  // Exact ticks prevent old observations in the same rounded ms from slipping
  // past a paint acknowledgement or a newer heartbeat.
  public bool WithinWindow(ClockStamp at){return !cancelled&&!completed&&at.Ms<limit;}
  public SampleRoute Admit(ClockStamp at,bool active){
   if(!active||!WithinWindow(at)||lastPaintTicks<0||at.Ticks<lastTicks||
      at.Ticks<lastPaintTicks||!guard.Admit(at.Ms))return SampleRoute.Rejected;
   HudStage stage=Stage(guard.CommittedPhase);
   return stage==HudStage.BasicTrial||stage==HudStage.CombinedTrial?SampleRoute.Trial:SampleRoute.Recovery;
  }
  public long RecoveryTicks(ClockStamp at){return at.Ticks-(combined?10*Stopwatch.Frequency:0);}
 }
}
