using System;
namespace OrcusMonitor119 {
 internal sealed class CueGuard {
  const int PaintBudget=250, HeartbeatBudget=350;
  readonly int[] plan;
  readonly int end;
  int seen=-1,pending=-1;
  long tick=-1;
  public long Resume=-1;
  public string Error;
  public CueGuard(bool combined):this(combined,true){}
  public CueGuard(bool combined,bool pause){plan=!pause?new[]{0}:combined?new[]{0,10000,15000,25000}:new[]{0,5000,15000};end=combined?30000:20000;}
  public int PresentationPhase{get{return pending>=0?pending:seen;}}
  public int CommittedPhase{get{return seen;}}
  int Which(long ms){if(ms<0)return -1;if(ms>=end)return plan.Length;int i=plan.Length-1;while(i>0&&ms<plan[i])i--;return i;}
  bool Fail(string s){if(Error==null)Error=s;return false;}
  public bool Tick(long now,out bool paint){
   paint=false; if(Error!=null)return false;
   if(pending!=-1||now<0||now<tick)return Fail("提示顺序无效");
   if(tick>=0&&now-tick>HeartbeatBudget)return Fail("界面更新间隔超过 350 毫秒");
   tick=now;int next=Which(now);
   if(next==plan.Length)return seen==plan.Length-1||Fail("漏掉提示阶段");
   if(next==seen)return true;
   if(next!=seen+1||now-plan[next]>PaintBudget)return Fail("提示迟到或跳过阶段");
   pending=next;paint=true;return true;
  }
  public bool Painted(long now){
   if(Error!=null)return false;
   if(pending<0||now<tick||Which(now)!=pending||now-plan[pending]>PaintBudget)return Fail("提示绘制迟到");
   seen=pending;pending=-1;tick=now;if(seen==plan.Length-1)Resume=now;return true;
  }
  public bool Admit(long now){return Error==null&&pending<0&&seen>=0&&now>=tick&&now-tick<=HeartbeatBudget&&Which(now)==seen;}
 }
 internal static class CueTests {
  static int cases;
  static void C(bool v){cases++;if(!v)throw new Exception("W137 fixture "+cases);}
  static void Timing(bool combined,int shift){
   var g=new CueGuard(combined);int end=combined?30000:20000;int n=0;bool paint;
   for(int t=0;t<=end;t+=100){
    C(g.Tick(t+shift,out paint));
    if(paint){C(!g.Admit(t+shift));C(g.Painted(t+shift+3));n++;}
    if(t<end)C(g.Admit(t+shift+4));
   }
   C(n==(combined?4:3));C(g.Resume==(combined?25000:15000)+shift+3);
   C(!g.Admit(end+shift+4));
  }
  static void Prefix(){
   foreach(bool radio in new[]{false,true})foreach(string prefix in new[]{@"\\?\",@"\??\"}){
    string a=prefix+"HID#VID_37B0&PID_"+(radio?"0036":"0042")+"&MI_00#UnitA";
    C(Check144.SourceMatch(a,radio));C(Check144.SourceMatch(a.ToLowerInvariant(),radio));
    C(!Check144.SourceMatch(a,!radio));C(!Check144.SourceMatch(a.Replace("MI_00","MI_02"),radio));C(!Check144.SourceMatch(a.Replace("VID_37B0","VID_37B1"),radio));C(!Check144.SourceMatch(a.Replace("UnitA",""),radio));
   }
   C(!Check144.SourceMatch(null,false));
  }
  public static void Run(){
   Prefix();foreach(bool both in new[]{false,true})foreach(int s in new[]{0,25,80})Timing(both,s);
   bool p;var g=new CueGuard(false);C(!g.Tick(251,out p));C(!g.Admit(251));
   g=new CueGuard(false);C(g.Tick(0,out p)&&p);C(!g.Painted(251));C(!g.Admit(251));
   g=new CueGuard(false);C(g.Tick(0,out p)&&p&&g.Painted(0));C(!g.Tick(351,out p));C(!g.Admit(352));
   g=new CueGuard(false);for(int i=0;i<5000;i+=100){C(g.Tick(i,out p));if(p)C(g.Painted(i));}
   C(!g.Admit(5010));C(g.Tick(5120,out p)&&p);C(!g.Admit(5121));C(g.Painted(5125));C(g.Admit(5126));
   Console.WriteLine("W137 synthetic checks: "+cases);
  }
 }
}
