using System;
using System.Collections.Generic;
using System.IO;
using System.Security.Cryptography;
using System.Threading;

namespace OrcusMonitor119 {
 internal interface IReportTransport:IDisposable {
  void Send(byte[] request);
  byte[] Read();
 }
 internal enum ReplyKind { Stale, Rejected, Accepted }
 internal sealed class Reply {
  public ReplyKind Kind;
  public int Schema;
  public uint[] Words;
 }
 internal static class Protocol {
  public const int W112=0x0112,W118=0x0118,W127=0x0127,W131=0x0131,W134=0x0134;
  public static string Name(int schema) { return schema==W112?"W112 / 0x0112":schema==W118?"W118 / 0x0118":schema==W127?"W127 / 0x0127":schema==W134?"W134 / 0x0134":schema==W131?"W131 / 0x0131":"未知"; }
  public static bool Known(int schema) { return schema==W112||schema==W118||schema==W127||schema==W131||schema==W134; }
  public static byte[] Request(uint nonce,int page) {
   if(nonce==0||page<0||page>2)throw new ArgumentException("GET 参数不正确");
   byte[] q=new byte[65];q[4]=8;q[5]=1;q[6]=0x96;q[8]=0x7a;
   Buffer.BlockCopy(BitConverter.GetBytes(nonce),0,q,9,4);q[13]=(byte)(0x4a+page);q[14]=0x7f;
   return q;
  }
  public static void ValidateRequest(byte[] q) {
   if(q==null||q.Length!=65||q[13]<74||q[13]>76)throw new IOException("非许可 GET 请求");
   byte[] exact=Request(BitConverter.ToUInt32(q,9),q[13]-74);
   for(int i=0;i<65;i++)if(q[i]!=exact[i])throw new IOException("仅允许原厂已知只读 GET");
  }
  public static Reply Decode(byte[] a,byte[] q,int expectedSchema) {
   ValidateRequest(q);
   if(a==null||a.Length!=65)throw new IOException("HID 回包长度错误");
   // A stale response never changes identity or valid/rejected counts.
   // The nonce and page/magic must match before interpreting even A3.
   if(BitConverter.ToUInt32(a,9)!=BitConverter.ToUInt32(q,9)||a[13]!=q[13]||a[14]!=q[14])
    return new Reply{Kind=ReplyKind.Stale};
   if(a[0]!=0||a[3]!=0)throw new IOException("当前 GET 回包头损坏");
   for(int j=5;j<=14;j++)if(a[j]!=q[j])throw new IOException("当前 GET 回包命令不匹配");
   if(a[1]==163) {
    if(a[4]!=0)throw new IOException("无效 A3 拒绝回包");
    return new Reply{Kind=ReplyKind.Rejected};
   }
   if((a[1]!=161&&a[1]!=2)||a[4]!=58)throw new IOException("当前 GET 状态/长度错误");
   int schema=a[15]|(a[16]<<8);
   if(!Known(schema))throw new IOException(String.Format("未支持的诊断 schema 0x{0:X4}，立即停止",schema));
   if(expectedSchema!=0&&schema!=expectedSchema)throw new IOException("读取期间固件 schema 改变，丢弃此次结果");
   uint[] w=new uint[12];Buffer.BlockCopy(a,17,w,0,48);
   int page=q[13]-74;
   if(page==0 && ((w[1]>>21)!=0||unchecked(w[2]-w[0])>8||(w[8]>>24)!=0))throw new IOException("状态字段损坏");
   if(page==1&&w[11]>65535)throw new IOException("状态字段损坏");
   if(page==2)foreach(uint v in w)if(((v>>1)&15)>8&&v!=30&&v!=62)throw new IOException("采样窗口字段损坏");
   return new Reply{Kind=ReplyKind.Accepted,Schema=schema,Words=w};
  }
  public static bool CompatibleResources(uint[] w) {
   return w!=null&&w.Length==12&&w[5]==251&&w[6]==13&&w[7]==0x6080&&w[8]==65536&&w[9]==31&&w[10]==2147483647&&w[11]==9;
  }
 }
 internal sealed class Slot {
  public int Window,Index;
  public string State;
  public uint Time,Width,Level;
  public uint? Bound;
  public string Direction;
 }
 internal sealed class Window {
  public bool Rejected;
  public uint[] Raw;
 }
 internal sealed class Observations {
  public int Valid,ApertureGap,CounterGap,RejectedSlots,RejectedWindows,CompleteWindows,PartialWindows,EmptyWindows,TransitionCount;
  public uint? MinBound,MaxBound;
  public readonly List<Slot> Slots=new List<Slot>();
  public static Observations Compute(IEnumerable<Window> windows) {
   Observations result=new Observations();int win=0;
   foreach(Window w in windows) {
    win++;Slot prev=null;int valid=0;
    if(w.Rejected) {
     result.RejectedWindows++;result.RejectedSlots+=12;
     for(int i=0;i<12;i++)result.Slots.Add(new Slot{Window=win,Index=i+1,State="拒绝窗口"});
     continue;
    }
    if(w.Raw==null||w.Raw.Length!=12)throw new IOException("窗口尺寸损坏");
    for(int i=0;i<12;i++) {
     uint x=w.Raw[i];var s=new Slot{Window=win,Index=i+1};
     if(x==30||x==62) {
      if(x==30){s.State="孔径超限";result.ApertureGap++;}
      else{s.State="计数不连续";result.CounterGap++;}
      prev=null;result.Slots.Add(s);continue;
     }
     uint width=(x>>1)&15;
     if(width>8)throw new IOException("非法采样码");
     s.State="有效";s.Time=x>>5;s.Width=width;s.Level=x&1;result.Valid++;valid++;
     // Same conservative window-local bound as audit118.py. Invalid slots
     // and successive independent windows are never stitched together.
     if(prev!=null&&prev.Level!=s.Level) {
      uint gap=unchecked(s.Time-prev.Time)&0x07ffffff;
      if(gap+width<=0x04000000) {
       uint bound=gap+width+1;s.Bound=bound;s.Direction=s.Level==1?"上升":"下降";
       result.TransitionCount++;
       if(!result.MinBound.HasValue||bound<result.MinBound.Value)result.MinBound=bound;
       if(!result.MaxBound.HasValue||bound>result.MaxBound.Value)result.MaxBound=bound;
      }
     }
     result.Slots.Add(s);prev=s;
    }
    if(valid==12)result.CompleteWindows++;
    else if(valid==0)result.EmptyWindows++;
    else result.PartialWindows++;
   }
   return result;
  }
 }
 internal sealed class Snapshot {
  public int Schema;
  public uint[] Status,Route;
  public bool ResourceCompatible,RouteRejected;
  public int StaleReplies;
  public readonly List<Window> Windows=new List<Window>();
  public DateTime CompletedUtc;
 }
 internal sealed class ReadSession {
  internal const int MaxPolls=8,MaxWindows=8;
  private readonly IReportTransport transport;
  private readonly Action<int,CancellationToken> delay;
  private readonly Func<uint> nonceSource;
  private readonly HashSet<uint> nonces=new HashSet<uint>();
  private int stale;
  public ReadSession(IReportTransport t,Action<int,CancellationToken> delayMethod=null,Func<uint> nonceMethod=null) {
   if(t==null)throw new ArgumentNullException("t");
   transport=t;delay=delayMethod??((ms,c)=>{if(c.WaitHandle.WaitOne(ms))c.ThrowIfCancellationRequested();});
   nonceSource=nonceMethod??RandomNonce;
  }
  private static uint RandomNonce() {
   byte[] b=new byte[4];using(var rng=RandomNumberGenerator.Create())rng.GetBytes(b);
   return BitConverter.ToUInt32(b,0);
  }
  uint NextNonce() {
   for(int i=0;i<32;i++){uint n=nonceSource();if(n!=0&&nonces.Add(n))return n;}
   throw new IOException("无法分配唯一 GET nonce");
  }
  Reply Get(int page,int expected,CancellationToken cancel) {
   cancel.ThrowIfCancellationRequested();
   byte[] q=Protocol.Request(NextNonce(),page);transport.Send(q);
   for(int i=0;i<MaxPolls;i++) {
    delay(40,cancel);cancel.ThrowIfCancellationRequested();
    Reply reply=Protocol.Decode(transport.Read(),q,expected);
    if(reply.Kind==ReplyKind.Stale){stale++;continue;}
    return reply;
   }
   throw new IOException("8 次轮询未收到匹配 nonce/page 的响应；未采用陈旧数据");
  }
  public Snapshot Fetch(bool route,int windows,CancellationToken cancel) {
   if(windows<0||windows>MaxWindows)throw new ArgumentOutOfRangeException("windows");
   stale=0;
   var status=Get(0,0,cancel);
   if(status.Kind!=ReplyKind.Accepted)throw new IOException("状态 GET 被设备拒绝，未确认固件");
   var s=new Snapshot{Schema=status.Schema,Status=status.Words,ResourceCompatible=Protocol.CompatibleResources(status.Words)};
   if(!s.ResourceCompatible && (route||windows>0)) {
    // Report status only; no other requests if the original map gate fails.
    s.StaleReplies=stale;s.CompletedUtc=DateTime.UtcNow;return s;
   }
   if(route) {
    delay(240,cancel);var r=Get(1,s.Schema,cancel);
    if(r.Kind==ReplyKind.Accepted)s.Route=r.Words;else s.RouteRejected=true;
   }
   for(int i=0;i<windows;i++) {
    delay(i==0&&!route?240:200,cancel);
    var r=Get(2,s.Schema,cancel);
    s.Windows.Add(new Window{Rejected=r.Kind==ReplyKind.Rejected,Raw=r.Words});
   }
   s.StaleReplies=stale;s.CompletedUtc=DateTime.UtcNow;
   return s;
  }
 }
}
