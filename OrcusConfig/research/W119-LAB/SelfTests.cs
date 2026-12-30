using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Threading;

namespace OrcusMonitor119 {
 internal static class SelfTests {
  static int checks;
  static void Assert(bool yes,string name) {checks++;if(!yes)throw new Exception(name);}
  static void Throws<T>(Action a,string name) where T:Exception {
   bool failed=false;try{a();}catch(T){failed=true;}
   Assert(failed,name);
  }
  static byte[] Clone(byte[] a){return (byte[])a.Clone();}
  static byte[] Fixture(int schema,int page) {
   string name=(schema==Protocol.W112?"W112":"W118")+"-"+(page==0?"mock.bin":page==1?"detail.bin":"samples.bin");
   byte[] raw=File.ReadAllBytes(Path.Combine(AppDomain.CurrentDomain.BaseDirectory,name));
   Assert(raw.Length==64,"fixture length");
   byte[] a=new byte[65];Buffer.BlockCopy(raw,0,a,1,64);a[1]=161;return a;
  }
  static void Word(byte[] a,int i,uint x){Buffer.BlockCopy(BitConverter.GetBytes(x),0,a,17+4*i,4);}
  static byte[] ReplyFor(int schema,byte[] q,bool compatible=true) {
   int page=q[13]-74;byte[] a=Fixture(schema,page);Buffer.BlockCopy(q,5,a,5,10);
   if(compatible&&page==0){Word(a,9,31);Word(a,10,0x7fffffff);}
   return a;
  }
  static byte[] Reject(byte[] q) {
   byte[] a=Clone(q);a[1]=163;a[4]=0;return a;
  }
  static byte[] WrongNonce(byte[] a){byte[] b=Clone(a);b[9]^=1;return b;}
  static int[] Versions(){return new[]{Protocol.W112,Protocol.W118};}
  sealed class ScriptTransport:IReportTransport {
   readonly Func<byte[],int,int,byte[]> response;
   public readonly List<int> Pages=new List<int>();
   public readonly HashSet<uint> Nonces=new HashSet<uint>();
   byte[] active;int reads;public int TotalReads;public bool Closed;
   public ScriptTransport(Func<byte[],int,int,byte[]> r){response=r;}
   public void Send(byte[] request) {
    Protocol.ValidateRequest(request);
    Assert(!Closed,"transport open");active=Clone(request);reads=0;
    Pages.Add(active[13]-74);Assert(Nonces.Add(BitConverter.ToUInt32(active,9)),"unique nonce");
   }
   public byte[] Read(){Assert(active!=null&&!Closed,"read active query");reads++;TotalReads++;return response(active,Pages.Count,reads);}
   public void Dispose(){Closed=true;}
  }
  static ReadSession Session(ScriptTransport t,Action<int,CancellationToken> delay=null,Func<uint> nonce=null) {
   uint n=100;
   return new ReadSession(t,delay??((ms,c)=>c.ThrowIfCancellationRequested()),nonce??(()=>++n));
  }
  static void ProtocolTests() {
   foreach(int v in Versions())for(int page=0;page<3;page++) {
    byte[] a=Fixture(v,page);byte[] q=Protocol.Request(BitConverter.ToUInt32(a,9),page);
    var r=Protocol.Decode(a,q,v);Assert(r.Kind==ReplyKind.Accepted&&r.Schema==v&&r.Words.Length==12,"real fixture decode");
    Assert(Protocol.Decode(a,q,0).Schema==v,"initial unknown identity");
    // report[2] is not a documented validation byte, matching the existing reader.
    for(int i=0;i<=16;i++) {
     if(i==2)continue;
     byte[] bad=Clone(a);bad[i]^=128;
     if(i>=9&&i<=14)Assert(Protocol.Decode(bad,q,v).Kind==ReplyKind.Stale,"stale nonce/page");
     else Throws<IOException>(()=>Protocol.Decode(bad,q,v),"malformed matching packet");
    }
    foreach(int legacy in new[]{0x0108,0x0113,0,0x9999}) {
     byte[] bad=Clone(a);bad[15]=(byte)legacy;bad[16]=(byte)(legacy>>8);
     Throws<IOException>(()=>Protocol.Decode(bad,q,0),"unknown schema");
    }
    byte[] other=Clone(a);int ov=v==Protocol.W112?Protocol.W118:Protocol.W112;other[15]=(byte)ov;other[16]=(byte)(ov>>8);
    Throws<IOException>(()=>Protocol.Decode(other,q,v),"schema changed");
    Assert(Protocol.Decode(Reject(q),q,v).Kind==ReplyKind.Rejected,"matching A3");
    Assert(Protocol.Decode(WrongNonce(Reject(q)),q,v).Kind==ReplyKind.Stale,"stale A3 ignored");
    byte[] wrongPage=Reject(q);wrongPage[13]=(byte)(74+(page+1)%3);
    Assert(Protocol.Decode(wrongPage,q,v).Kind==ReplyKind.Stale,"stale A3 page");
    byte[] invalidA3=Reject(q);invalidA3[4]=58;
    Throws<IOException>(()=>Protocol.Decode(invalidA3,q,v),"malformed A3");
    if(page==2)for(int slot=0;slot<12;slot++) {
     foreach(uint value in new uint[]{30,62,0,16,17}){byte[] b=Clone(a);Word(b,slot,value);Assert(Protocol.Decode(b,q,v).Kind==ReplyKind.Accepted,"valid slot");}
     foreach(uint value in new uint[]{18,28,31,63,94,0xfffffffe}){byte[] b=Clone(a);Word(b,slot,value);Throws<IOException>(()=>Protocol.Decode(b,q,v),"invalid slot");}
    }
    for(int i=0;i<65;i++) {
     if(i>=9&&i<=12)continue; // valid new nonce is still a read-only GET
     byte[] bad=Clone(q);bad[i]^=128;
     Throws<Exception>(()=>Protocol.ValidateRequest(bad),"mutated outgoing query");
    }
   }
   Throws<ArgumentException>(()=>Protocol.Request(0,0),"zero nonce");
   Throws<ArgumentException>(()=>Protocol.Request(1,3),"unknown page");
  }
  static void SessionTests() {
   foreach(int v in Versions()) {
    var t=new ScriptTransport((q,s,r)=>r==1?WrongNonce(ReplyFor(v,q)):ReplyFor(v,q));
    using(t) {
     Snapshot s=Session(t).Fetch(true,8,CancellationToken.None);
     Assert(s.Schema==v&&s.ResourceCompatible&&s.Route!=null&&s.Windows.Count==8,"bounded multi-page session");
     Assert(t.Pages.SequenceEqual(new[]{0,1,2,2,2,2,2,2,2,2}),"exact GET page whitelist/count");
     Assert(s.StaleReplies==10&&t.TotalReads==20,"stale replies counted, not accepted");
    }
    Assert(t.Closed,"transport disposed");
    var gaps=new ScriptTransport((q,seq,r)=>q[13]==76?(r==1?WrongNonce(Reject(q)):Reject(q)):ReplyFor(v,q));
    var result=Session(gaps).Fetch(false,1,CancellationToken.None);
    Assert(result.Windows.Count==1&&result.Windows[0].Rejected&&result.StaleReplies==1,"A3 only current query");
    Observations g=Observations.Compute(result.Windows);Assert(g.RejectedWindows==1&&g.RejectedSlots==12&&g.Valid==0,"A3 counts no timestamp");
    var mismatch=new ScriptTransport((q,s,r)=>ReplyFor(v,q,false));
    result=Session(mismatch).Fetch(true,8,CancellationToken.None);
    Assert(!result.ResourceCompatible&&mismatch.Pages.SequenceEqual(new[]{0})&&result.Windows.Count==0,"resource gate no further requests");
    var changing=new ScriptTransport((q,s,r)=>ReplyFor(s==1?v:v==Protocol.W112?Protocol.W118:Protocol.W112,q));
    Throws<IOException>(()=>Session(changing).Fetch(false,8,CancellationToken.None),"changed schema stops");
    Assert(changing.Pages.Count==2,"schema change no further GET");
    var timeout=new ScriptTransport((q,s,r)=>WrongNonce(ReplyFor(v,q)));
    Throws<IOException>(()=>Session(timeout).Fetch(false,0,CancellationToken.None),"stale timeout bounded");
    Assert(timeout.Pages.Count==1&&timeout.TotalReads==8,"8 poll limit");
    var rejectedStatus=new ScriptTransport((q,s,r)=>Reject(q));
    Throws<IOException>(()=>Session(rejectedStatus).Fetch(false,1,CancellationToken.None),"status rejected stops");
    Assert(rejectedStatus.Pages.Count==1,"no query after rejected identity");
    var routeRejected=new ScriptTransport((q,s,r)=>q[13]==75?Reject(q):ReplyFor(v,q));
    result=Session(routeRejected).Fetch(true,0,CancellationToken.None);Assert(result.RouteRejected&&result.Route==null,"route reject not falsely matched");
    using(var c=new CancellationTokenSource()) {
     var cancelled=new ScriptTransport((q,s,r)=>ReplyFor(v,q));c.Cancel();
     Throws<OperationCanceledException>(()=>Session(cancelled).Fetch(false,1,c.Token),"pre-cancel no send");
     Assert(cancelled.Pages.Count==0,"pre-cancel HID send blocked");
    }
    using(var c=new CancellationTokenSource()) {
     var cancelled=new ScriptTransport((q,s,r)=>ReplyFor(v,q));
     Throws<OperationCanceledException>(()=>Session(cancelled,(ms,token)=>{c.Cancel();token.ThrowIfCancellationRequested();}).Fetch(false,1,c.Token),"mid-delay cancelled");
     Assert(cancelled.Pages.Count==1&&cancelled.TotalReads==0,"cancel stops polls");
    }
    var repeated=new ScriptTransport((q,s,r)=>ReplyFor(v,q));
    Throws<IOException>(()=>Session(repeated,null,()=>100).Fetch(false,1,CancellationToken.None),"nonce reuse rejected");
    Assert(repeated.Pages.Count==1,"nonce never sent twice");
    var limit=new ScriptTransport((q,s,r)=>ReplyFor(v,q));
    Throws<ArgumentOutOfRangeException>(()=>Session(limit).Fetch(true,9,CancellationToken.None),"window cap");
    Assert(limit.Pages.Count==0,"oversized request never sent");
   }
  }
  static uint Pack(uint t,uint width,uint level){return (t<<5)|(width<<1)|level;}
  static void ObservationTests() {
   // Same conservative gap contract as prior audit118: transition across
   // every possible sentinel position must not be fabricated.
   for(int i=0;i<12;i++)foreach(uint sentinel in new uint[]{30,62}) {
    uint[] w=Enumerable.Range(0,12).Select(j=>Pack((uint)j*2,2,(uint)(j<i?1:0))).ToArray();w[i]=sentinel;
    var o=Observations.Compute(new[]{new Window{Raw=w}});
    Assert(o.Valid==11&&o.ApertureGap+o.CounterGap==1&&o.TransitionCount==0&&o.PartialWindows==1,"mixed gap window");
   }
   foreach(uint sentinel in new uint[]{30,62}) {
    var o=Observations.Compute(new[]{new Window{Raw=Enumerable.Repeat(sentinel,12).ToArray()}});
    Assert(o.Valid==0&&o.TransitionCount==0&&o.EmptyWindows==1,"empty window");
   }
   foreach(uint invalid in new uint[]{18,31,63,94})Throws<IOException>(()=>Observations.Compute(new[]{new Window{Raw=Enumerable.Repeat(invalid,12).ToArray()}}),"invalid gap rejected");
   var a=Enumerable.Repeat(30u,12).ToArray();a[0]=Pack(0x07fffffe,2,0);a[1]=Pack(1,2,1);
   var z=Observations.Compute(new[]{new Window{Raw=a}});
   Assert(z.Valid==2&&z.TransitionCount==1&&z.MinBound==6&&z.MaxBound==6,"timestamp modular wrap");
   a[0]=Pack(1,2,0);a[1]=Pack(0x07fffffe,2,1);
   z=Observations.Compute(new[]{new Window{Raw=a}});Assert(z.TransitionCount==0,"ambiguous long gap suppressed");
   var p=Enumerable.Range(0,12).Select(j=>Pack((uint)(j+1),1,0)).ToArray();
   var q=Enumerable.Range(0,12).Select(j=>Pack((uint)(j+20),1,1)).ToArray();
   z=Observations.Compute(new[]{new Window{Raw=p},new Window{Raw=q}});
   Assert(z.Valid==24&&z.TransitionCount==0,"independent windows not linked");
  }
  static void FunctionalTests() {
   var f=new FunctionalCheck();
   f.Move(0,1,1);f.Button(0,0,true);Assert(!f.Active&&f.Moves==0&&f.Down[0]==0,"no prestart capture");
   f.Begin(100);Assert(f.Active&&f.Remaining(100)==15000,"15s");
   f.Move(101,1,1);f.Move(102,1,1);f.Move(103,2,1);Assert(f.Moves==1,"movement position changes");
   for(int i=0;i<5;i++){f.Button(104,i,true);f.Button(105,i,false);Assert(f.Down[i]==1&&f.Up[i]==1&&f.Pairs[i]==1&&!f.Held(i),"complete click");}
   f.Button(106,0,false);Assert(f.UnmatchedUp[0]==1&&f.Pairs[0]==1,"loose release not pair");
   f.Button(107,1,true);Assert(f.Held(1),"unpaired hold");
   Assert(f.Tick(15099)&&!f.Tick(15100),"exact expiration");
   f.Move(15101,30,30);f.Button(15101,0,true);Assert(f.Moves==1&&f.Down[0]==1,"after expiry ignored");
   f.Begin(20000);Assert(f.Moves==0&&!f.Held(1)&&f.Pairs[0]==0,"restart resets state");
   f.Stop();Assert(!f.Active&&f.Remaining(20001)==0,"explicit stop");
  }
  static void FormTests() {
   int opens=0;
   using(var view=new MonitorForm(()=>{opens++;throw new Exception("NO REAL HID IN SELFTEST");})) {
    Assert(opens==0&&view.ReadCount==0&&view.RenderedRows==0,"no HID on constructor");
    foreach(int v in Versions()) {
     var t=new ScriptTransport((q,s,r)=>ReplyFor(v,q));
     Snapshot snapshot=Session(t).Fetch(true,1,CancellationToken.None);
     view.Render(snapshot);Assert(view.RenderedRows==12&&view.IdentityText.Contains(Protocol.Name(v))&&view.FooterText.Contains("不证明")&&view.FooterText.Contains("SensorLock"),"mock-rendered summary/slots with evidence warning");
     snapshot.Windows.Add(new Window{Rejected=true});view.Render(snapshot);
     Assert(view.RenderedRows==24&&view.CountsText.Contains("拒绝窗口 1"),"rejected slots displayed separately");
    }
    Assert(opens==0&&view.ReadCount==0,"offline rendering no HID");
   }
  }
  public static void SavePreview(string path,bool functional) {
   // Hidden bitmap of fixture data, no Show/Run and no device factory called.
   using(var view=new MonitorForm(()=>{throw new Exception("NO REAL HID IN PREVIEW");})) {
    var t=new ScriptTransport((q,s,r)=>ReplyFor(Protocol.W118,q));
    Snapshot d=Session(t).Fetch(true,1,CancellationToken.None);
    var gap=Enumerable.Range(0,12).Select(i=>Pack((uint)i*6,2,(uint)(i%2))).ToArray();gap[2]=30;gap[7]=62;
    d.Windows.Add(new Window{Raw=gap});d.Windows.Add(new Window{Rejected=true});
    view.Render(d);view.MarkFixturePreview();if(functional)view.SelectFunctionalFixture();view.Show();System.Windows.Forms.Application.DoEvents();view.PerformLayout();
    using(var bmp=new System.Drawing.Bitmap(view.Width,view.Height)) {
     view.DrawToBitmap(bmp,new System.Drawing.Rectangle(0,0,bmp.Width,bmp.Height));
     bmp.Save(path,System.Drawing.Imaging.ImageFormat.Png);
    }
   }
  }
  public static string Run(){
   ProtocolTests();SessionTests();ObservationTests();FunctionalTests();FormTests();
   return "PASS "+checks+" assertions\n6 existing firmware fixtures; exact W112/W118 schema, stale nonce/page/A3, malformed response/header, bounded polling/cancellation/resources, gap/wrap/independent windows, local 15-second motion/button events and two mock UI renderings. No real HID/physical device/flash/set configuration.\n";
  }
 }
}



