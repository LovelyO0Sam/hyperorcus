using System;
using System.Collections.Generic;
using System.Diagnostics;
namespace OrcusMonitor119 {
sealed class ScriptClock {
 readonly Queue<long> stamps;
 public bool IsRunning=true;
 public ScriptClock(params long[] ms){stamps=new Queue<long>(ms);}
 public long ElapsedMilliseconds{get{return stamps.Dequeue();}}
 public int Left{get{return stamps.Count;}}
}
sealed class FakeLabel {
 public string Text="";
 public int RefreshCount;
 public void Refresh(){RefreshCount++;}
}
sealed class FakeTrial { public int Count; public void Add(int x,int y,int f){Count++;} }
sealed class Check137 {
 bool Combined,Pause=true;
 string Source="fixture";
 ScriptClock clock;
 CueGuard cues;
 FakeLabel info=new FakeLabel();
 FakeTrial trial=new FakeTrial();
 Recovery recovery=new Recovery();
 string error;
 void Stop(string s){error=s;clock.IsRunning=false;}
 internal static bool SourceMatch(string name,bool radio){return false;} // unused legacy CueTests compile dependency
  void UpdateHud(){
  bool paint=false;
  if(cues!=null&&!cues.Tick(clock.ElapsedMilliseconds,out paint)){Stop("提示超时，结果无效。 "+cues.Error);return;}
  RefreshCounts();
  if(paint){
   info.Refresh();
   long visible=clock.ElapsedMilliseconds;
   if(!clock.IsRunning)return;
   if(!cues.Painted(visible)){Stop("提示未及时绘制，结果无效。 "+cues.Error);return;}
   if(cues.Resume>=0)recovery.ResumeMs=cues.Resume-(Combined?10000:0);
  }
 }
 void RefreshCounts(){
   long ms=clock.ElapsedMilliseconds;
   if(Combined&&ms<10000){
    info.Text=Source+"\n请画圈并按下松开五键    "+(10-ms/1000)+" 秒\n\n"+trial;return;
   }
   if(Combined)ms-=10000;
   if(Pause){
    info.Text=Source+"\n\n"+(ms<5000?"请连续画圈":ms<15000?"请停止移动，保持静止":"请恢复画圈")+"    "+Math.Max(0,((ms<5000?5000:ms<15000?15000:20000)-ms+999)/1000)+" 秒\n\n"+recovery.Count+" 个非零位移包";return;}
   info.Text=Source+"     剩余 "+(20-clock.ElapsedMilliseconds/1000)+" 秒\n请在窗口内画圈并依次按下、松开五键\n\n"+trial;}
 static void Must(bool ok,string label){if(!ok)throw new Exception(label);}
 static Check137 Seed(bool combined,int boundary){
  var p=new Check137{Combined=combined,cues=new CueGuard(combined)};
  for(int t=0;t<boundary;t+=100){
   bool paint;Must(p.cues.Tick(t,out paint),"seed tick");
   if(paint)Must(p.cues.Painted(t),"seed paint");
  }
  return p;
 }
 static void Boundary(bool combined,int boundary,string next){
  var p=Seed(combined,boundary);
  p.clock=new ScriptClock(boundary-1,boundary);
  p.UpdateHud();
  Must(p.clock.Left==0,"clock consumed exactly two reads");
  Must(p.error==null&&p.info.RefreshCount==0,"no authorized refresh");
  Must(p.info.Text.Contains(next),"new cue text assigned");
  Must(!p.cues.Admit(boundary),"new stage not admitted");
  Must(p.cues.Admit(boundary-1),"old timestamp admitted");
  if(boundary==(combined?25000:15000))Must(p.recovery.ResumeMs<0,"not yet timed");
  Console.WriteLine((combined?"combined":"pause")+" at "+boundary+"ms: Text switched, Refresh=0, Admit(new)=false, ResumeMs="+p.recovery.ResumeMs);
  p.clock=new ScriptClock(boundary+100,boundary+100,boundary+103);
  p.UpdateHud();
  Must(p.clock.Left==0&&p.info.RefreshCount==1&&p.cues.Admit(boundary+104),"later authorized paint");
  if(boundary==(combined?25000:15000))Must(p.recovery.ResumeMs==15103,"later recorded resume");
 }
 public static int Main(){
  Boundary(false,5000,"请停止移动");
  Boundary(false,15000,"请恢复画圈");
  Boundary(true,10000,"请连续画圈");
  Boundary(true,15000,"请停止移动");
  Boundary(true,25000,"请恢复画圈");
  Console.WriteLine("W137 receipt gate deterministic split: same sample admitted at prior snapshot, rejected at subsequent phase-boundary snapshot.");
  // Legacy basic (no cue guard) first checks 19999ms and later routes based on
  // the new receipt timestamp. Its original branch has no second end check.
  long outerMs=19999,ticks=20*Stopwatch.Frequency;
  var q=new FakeTrial();bool combined=false,pause=false;
  if(outerMs<20000){
   if(combined&&ticks<10*Stopwatch.Frequency)q.Add(1,1,0);
   else if(pause)throw new Exception("not basic");
   else q.Add(1,1,0);
  }
  Must(q.Count==1,"basic sample at end is counted by old branch");
  Console.WriteLine("W137 basic route model at 19999ms outer check then 20000ms sample: counted outside window.");
  Console.WriteLine("Legacy proof: exact UpdateHud/RefreshCounts source under scripted clock; Label assignment/model only, not real display or device.");
  return 0;
 }
}
}
