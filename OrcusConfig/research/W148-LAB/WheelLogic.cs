using System;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;

namespace OrcusMonitor119 {
 internal struct WheelSample {
  public readonly bool Motion,Vertical,Horizontal;
  public readonly short Delta;
  public WheelSample(bool motion,bool vertical,bool horizontal,short delta){
   if(vertical&&horizontal)throw new InvalidDataException("垂直和水平滚轮共享数据，无法区分。");
   Motion=motion;Vertical=vertical;Horizontal=horizontal;Delta=vertical?delta:(short)0;
  }
 }
 // Standard Win32 RAWINPUT/RAWMOUSE layout. Header is inspected separately
 // before reading the full payload of only the selected foreground mouse.
 internal static class WheelRaw {
  public const uint RID_INPUT=0x10000003,RID_HEADER=0x10000005;
  public const int Capacity=256,MouseBytes=24;
  public static int HeaderBytes {get{return 8+2*IntPtr.Size;}}
  static void Bad(string s){throw new InvalidDataException(s);}
  internal static int SelectedHeader(IntPtr p,uint got,IntPtr target){
   int h=HeaderBytes;
   if(p==IntPtr.Zero||target==IntPtr.Zero||got!=h)Bad("原始输入头部不完整。");
   if(Marshal.ReadInt32(p)!=0||Marshal.ReadIntPtr(p,8)!=target)return 0;
   int declared=Marshal.ReadInt32(p,4);
   if(declared<h+MouseBytes||declared>Capacity||Marshal.ReadIntPtr(p,8+IntPtr.Size)!=IntPtr.Zero)
    Bad("目标鼠标原始输入长度或前台身份无效。");
   return declared;
  }
  internal static WheelSample Decode(IntPtr p,uint got,int expected,IntPtr target){
   int h=HeaderBytes;
   if(p==IntPtr.Zero||target==IntPtr.Zero||expected<h+MouseBytes||expected>Capacity||
      got!=expected||Marshal.ReadInt32(p)!=0||Marshal.ReadInt32(p,4)!=expected||
      Marshal.ReadIntPtr(p,8)!=target||Marshal.ReadIntPtr(p,8+IntPtr.Size)!=IntPtr.Zero)
    Bad("目标鼠标原始输入不匹配。");
   ushort motionFlags=unchecked((ushort)Marshal.ReadInt16(p,h));
   if((motionFlags&1)!=0)Bad("不接受绝对坐标输入。");
   ushort buttonFlags=unchecked((ushort)Marshal.ReadInt16(p,h+4));
   bool vertical=(buttonFlags&0x0400)!=0,horizontal=(buttonFlags&0x0800)!=0;
   // usButtonData is a SIGNED SHORT when the vertical-wheel flag is set.
   // A middle-button press/release is not a wheel movement.
   short delta=vertical?Marshal.ReadInt16(p,h+6):(short)0;
   bool motion=Marshal.ReadInt32(p,h+12)!=0||Marshal.ReadInt32(p,h+16)!=0;
   return new WheelSample(motion,vertical,horizontal,delta);
  }
 }
 internal enum ReferenceKind {Manual,IndependentRecord}
 internal sealed class WheelPlan {
  public readonly bool Wireless,Combined,Positive,Calibrated;
  public readonly int PlannedDetents,Version;
  public readonly decimal UnitsPerDetent;
  public readonly ReferenceKind Reference;
  public WheelPlan(bool wireless,bool combined,bool positive,int planned,decimal units,bool calibrated,ReferenceKind reference,int version){
   if(planned<1||planned>1000||units<0.01m||units>12000m)throw new ArgumentOutOfRangeException();
   if(reference!=ReferenceKind.Manual&&reference!=ReferenceKind.IndependentRecord)throw new ArgumentOutOfRangeException();
   if(wireless?version!=0:!Protocol.Known(version))throw new ArgumentException("未确认所选设备版本。");
   Wireless=wireless;Combined=combined;Positive=positive;PlannedDetents=planned;UnitsPerDetent=units;
   Calibrated=calibrated;Reference=reference;Version=version;
  }
  public string Source {get{return Wireless?"无线 0036（只确认接收器，配对鼠标版本未读）":"有线 "+Protocol.Name(Version);}}
  public string Condition {get{return Combined?"移动 + 滚轮":"仅滚轮（不移动鼠标）";}}
  public string Direction {get{return Positive?"正向（向远离自己方向拨动）":"负向（向自己方向拨动）";}}
  public int HistoryKey {get{return (Wireless?4:0)|(Combined?2:0)|(Positive?1:0);}}
 }
 internal sealed class WheelTotals {
  public long Packets {get;private set;}
  public long MotionPackets {get;private set;}
  public long VerticalMessages {get;private set;}
  public long PositiveMessages {get;private set;}
  public long NegativeMessages {get;private set;}
  public long ZeroWheelMessages {get;private set;}
  public long HorizontalMessages {get;private set;}
  public long PositiveUnits {get;private set;}
  public long NegativeUnits {get;private set;}
  public long NearMotionMessages {get;private set;}
  public long CoMessage {get;private set;}
  long lastMotion=-1,lastTick=-1;
  public long Net {get{return PositiveUnits-NegativeUnits;}}
  public long NonzeroWheel {get{return PositiveMessages+NegativeMessages;}}
  public long AbsoluteUnits {get{return checked(PositiveUnits+NegativeUnits);}}
  internal void Add(ClockStamp stamp,WheelSample sample){
   if(stamp.Ticks<lastTick)throw new InvalidDataException("主机接收时间倒序。");
   lastTick=stamp.Ticks;
   checked{
    Packets++;
    if(sample.Motion){MotionPackets++;lastMotion=stamp.Ticks;}
    if(sample.Horizontal)HorizontalMessages++;
    if(sample.Vertical){
     VerticalMessages++;
     if(sample.Delta==0){ZeroWheelMessages++;return;}
     if(sample.Delta>0){PositiveMessages++;PositiveUnits+=(int)sample.Delta;}
     else {NegativeMessages++;NegativeUnits-= (int)sample.Delta;}
     if(sample.Motion)CoMessage++;
     if(lastMotion>=0&&stamp.Ticks-lastMotion<=Stopwatch.Frequency/4)NearMotionMessages++;
    }
   }
  }
  internal WheelTotals Snapshot(){return (WheelTotals)MemberwiseClone();}
 }
 internal sealed class WheelResult {
  public readonly WheelPlan Plan;
  public readonly WheelTotals Totals;
  public WheelResult(WheelPlan plan,WheelTotals totals){Plan=plan;Totals=totals.Snapshot();}
  public long Opposite {get{return Plan.Positive?Totals.NegativeUnits:Totals.PositiveUnits;}}
  // The mixed trial requires actual *host* motion near each nonzero wheel
  // message (current packet or preceding 250 ms). This is a conservative
  // context check, not a sensor timing or concurrency proof.
  public bool ContextSupported {get{
   return Plan.Combined?Totals.MotionPackets>=10&&Totals.NonzeroWheel>0&&Totals.NearMotionMessages==Totals.NonzeroWheel:
                        Totals.MotionPackets==0;
  }}
  static string F(decimal n){return n.ToString("0.##",CultureInfo.InvariantCulture);}
  public string Heading {get{return Plan.Source+" | "+Plan.Condition+" | "+Plan.Direction;}}
  public string Describe(int? actual){
   if(actual.HasValue&&(actual.Value<0||actual.Value>1000))throw new ArgumentOutOfRangeException();
   string s=Heading+"\r\n"+
    "目标原始输入包 "+Totals.Packets+"；非零位移包 "+Totals.MotionPackets+"\r\n"+
    "垂直滚轮消息 "+Totals.VerticalMessages+"（零量 "+Totals.ZeroWheelMessages+"）；正向消息 "+Totals.PositiveMessages+"；负向消息 "+Totals.NegativeMessages+"\r\n"+
    "正向 +"+Totals.PositiveUnits+" 单位；负向 -"+Totals.NegativeUnits+" 单位；净值 "+Totals.Net+"；绝对总量 "+Totals.AbsoluteUnits+"\r\n"+
    "净值/120 = "+F((decimal)Totals.Net/120m)+" 个 Windows 标准滚动量（不是物理格数或报告率）\r\n"+
    "水平滚轮消息 "+Totals.HorizontalMessages+"（排除）；同消息含位移 "+Totals.CoMessage+"；滚轮消息前250ms内观察到位移 "+Totals.NearMotionMessages+"/"+Totals.NonzeroWheel+"\r\n"+
    (ContextSupported?"本轮主机观察符合所选运动条件。":"所选运动条件未充分满足；不用于隔离/混合对照。")+"\r\n"+
    (Opposite==0?"未观察到反向非零滚轮量。":"观察到反向滚轮量；不能当作单方向刻度试验。")+"\r\n";
   if(Totals.HorizontalMessages!=0)s+="本轮还包含水平滚动；水平值不计入垂直总量。\r\n";
   if(!actual.HasValue)return s+"未提供独立刻度数：只显示主机汇总，不判断缺额。\r\n不证明物理每格、固件机制、曝光或延迟。";
   decimal expected=(Plan.Positive?1m:-1m)*actual.Value*Plan.UnitsPerDetent;
   decimal difference=Totals.Net-expected;
   s+="计划 "+Plan.PlannedDetents+" 格；独立实数 "+actual.Value+" 格；预声明 "+F(Plan.UnitsPerDetent)+" 单位/格\r\n"+
      (Plan.Reference==ReferenceKind.IndependentRecord?"参考：用户声明独立机械/视频记录（未核验）":"参考：手工数实体刻度，可能有误差")+
      (Plan.Calibrated?"；用户声明已独立标定单位（未核验）。":"；单位未独立标定，只作估算。")+"\r\n"+
      "预期净值 "+F(expected)+"；观察－预期 "+F(difference)+" 单位\r\n";
   if(actual.Value==0)s+="实际参考为零，无法评价转动计数。";
   else if(!ContextSupported||Opposite!=0||Totals.HorizontalMessages!=0)s+="条件或方向不一致，仅保留描述性汇总。";
   else if(difference==0)s+="净值与预声明的参考单位计算一致。";
   else s+="汇总与参考有差异；请独立复核刻度、标定及测试条件，不等于确定固件丢失。";
   if(actual.Value!=Plan.PlannedDetents)s+="\r\n实际数与计划不同，不能直接与计划相同的轮次比较。";
   return s+"\r\n只验证 Windows 收到的有符号滚轮汇总，不证明物理每格、固件机制、曝光或延迟。";
  }
  public string Compact(int? actual){
   string context=ContextSupported&&Opposite==0&&Totals.HorizontalMessages==0?"条件一致":"条件受限";
   string reference=actual.HasValue?
     "，实际 "+actual.Value+" 格，预声明 "+F(Plan.UnitsPerDetent)+" 单位/格"+(Plan.Calibrated?"（声明标定）":"（未标定）"):
     "，无独立参考";
   if(actual.HasValue)reference+=Plan.Reference==ReferenceKind.IndependentRecord?"，声明独立记录":"，手工计数";
   return Heading+"：+"+Totals.PositiveUnits+" / -"+Totals.NegativeUnits+"，净 "+Totals.Net+"，"+context+reference;
  }
 }
 internal enum WheelRoundState {Running,Completed,Invalid}
 internal sealed class WheelRound {
  readonly CueSession cue=new CueSession(false,false);
  readonly WheelTotals total=new WheelTotals();
  readonly WheelPlan plan;
  bool updating;
  public WheelRoundState State {get;private set;}
  public string Error {get;private set;}
  internal WheelRound(WheelPlan plan){this.plan=plan;State=WheelRoundState.Running;}
  public void Invalidate(string reason){
   if(State==WheelRoundState.Invalid)return;
   State=WheelRoundState.Invalid;Error=reason;cue.Cancel();
  }
  public HudResult Update(ClockStamp at,Func<bool> active,Action<HudView> show,Func<bool> refresh,Func<ClockStamp> painted){
   if(State==WheelRoundState.Invalid)return HudResult.Invalid;
   if(State==WheelRoundState.Completed)return HudResult.Complete;
   if(updating){Invalidate("提示更新重入。");return HudResult.Invalid;}
   updating=true;
   try{
    var result=cue.Update(at,active,show,refresh,painted);
    if(State==WheelRoundState.Invalid)return HudResult.Invalid;
    if(result==HudResult.Complete)State=WheelRoundState.Completed;
    else if(result!=HudResult.Running)Invalidate(cue.Error??"提示已取消。");
    return State==WheelRoundState.Invalid?HudResult.Invalid:result;
   }catch(Exception e){Invalidate(e.Message);return HudResult.Invalid;}
   finally{updating=false;}
  }
  public bool CanCapture(ClockStamp at,bool active){
   if(State!=WheelRoundState.Running)return false;
   if(!active){Invalidate("窗口失去焦点或不可见。");return false;}
   return cue.WithinWindow(at)&&cue.Admit(at,active)==SampleRoute.Trial;
  }
  public bool Accept(ClockStamp at,bool active,WheelSample sample){
   if(!CanCapture(at,active))return false;
   try{total.Add(at,sample);return true;}
   catch(Exception e){Invalidate(e.Message);return false;}
  }
  public WheelResult CompletedResult(){
   if(State!=WheelRoundState.Completed)throw new InvalidOperationException("本轮尚未完成或无效。");
   return new WheelResult(plan,total);
  }
 }
}
