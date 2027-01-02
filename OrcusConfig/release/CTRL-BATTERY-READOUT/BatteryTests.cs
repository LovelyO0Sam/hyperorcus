using System;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using System.Diagnostics;
using System.Reflection;
using System.Windows.Forms;

namespace OrcusFactory140 {
// No device transport or calls from tests. Ordinary previous FactoryMock
// handles schema/setting mock traffic; this wrapper serves only the existing
// supported battery GET and explicitly models its permitted/invalid replies.
internal sealed class BatteryWire:IWire {
    internal readonly FactoryMock M;
    internal int Percent=80,First=0,FramePrefix=1;
    internal int BatteryRequests,BatteryPolls;
    internal string Mode="ok";
    internal Action<byte[]> AfterSend;
    internal Action<bool> AfterRead;
    byte[] request;
    bool batteryActive;
    internal BatteryWire(int schema=FactoryWire.W112){M=new FactoryMock(schema);}
    public string Identity {get{return M.Identity;}}
    public void Dispose(){M.Dispose();}
    public void Send(byte[] q) {
        FactoryWire.Validate(q);
        batteryActive=q[3]==2&&q[5]==0&&q[6]==0x83;
        if(batteryActive){BatteryRequests++;request=(byte[])q.Clone();}
        else M.Send(q);
        if(AfterSend!=null)AfterSend(q);
    }
    byte[] BatteryReply(){
        BatteryPolls++;
        if(Mode=="unmatched")return new byte[65];
        var a=new byte[65];int p=FramePrefix;
        a[p]=(byte)(Mode=="echo"||(Mode=="queued"&&BatteryPolls==1)?0xa0:Mode=="refused"?0xa3:0xa1);
        a[p+2]=(byte)(Mode=="wrongTarget"?3:2);
        a[p+3]=(byte)(Mode=="short"?1:Mode=="long"?3:2);
        a[p+4]=request[5];a[p+5]=request[6];a[p+6]=(byte)First;a[p+7]=(byte)Percent;
        return a;
    }
    public byte[] Read(){
        byte[] a=batteryActive?BatteryReply():M.Read();
        if(AfterRead!=null)AfterRead(batteryActive);
        return a;
    }
}
internal static class BatteryTests {
    static int count;
    static int[] schemas={FactoryWire.W112,FactoryWire.W118,FactoryWire.W127,FactoryWire.W131,FactoryWire.W134};
    static void C(bool yes,string reason){if(!yes)throw new Exception("Battery: "+reason);count++;}
    static void Refuse(Action act,string name){
        bool ok=false;try{act();}catch(IOException){ok=true;}C(ok,name);
    }
    static void Cancel(Action act,string name){
        bool ok=false;try{act();}catch(OperationCanceledException){ok=true;}C(ok,name);
    }
    static FactorySession Session(BatteryWire w,OperationGate op=null){
        uint n=0;return new FactorySession(w,_=>{},()=>++n,op);
    }
    static FactoryState Snapshot(BatteryWire w){
        uint n=0;return new FactorySession(w.M,_=>{},()=>++n).Read();
    }
    static void NoSet(BatteryWire w,OperationGate op,string desc){
        C(w.M.Writes==0&&!op.Attempted,desc+" no SET admission");
    }
    static void ExactRead(){
        // Known ordinary GET exactly: no payload, no other target/length.
        var allowed=FactoryWire.Pack(0,0x83,2);
        FactoryWire.Validate(allowed);
        C(allowed.Skip(7).All(x=>x==0),"battery GET no payload");
        Refuse(()=>FactoryWire.Pack(0,0x83,1),"wrong length (1) denied");
        Refuse(()=>FactoryWire.Pack(0,0x83,3),"wrong length (3) denied");
        Refuse(()=>FactoryWire.Pack(0,0x83,2,1),"unexpected payload denied");
        var q=(byte[])allowed.Clone();q[3]=1;Refuse(()=>FactoryWire.Validate(q),"other target denied");
        q=(byte[])allowed.Clone();q[50]=1;Refuse(()=>FactoryWire.Validate(q),"nonzero trailing data denied");
        foreach(int schema in schemas)foreach(int value in new[]{0,1,80,100})foreach(int p in new[]{0,1}){
            var w=new BatteryWire(schema){Percent=value,First=value==100?255:value==1?1:0,FramePrefix=p};
            var snapshot=Snapshot(w);int before=w.M.IdentityGets;
            var op=new OperationGate();var result=Session(w,op).ReadBattery(snapshot);
            C(result.Percent.HasValue&&result.Percent.Value==value,"only second cached percentage accepted");
            C(w.BatteryRequests==1&&w.BatteryPolls==1,"single explicit GET");
            C(w.M.IdentityGets==before+2,"pre/post identity barriers");
            NoSet(w,op,"battery read");
        }
        // Same percentage and varying arbitrary first byte never changes the UI data.
        foreach(int v in new[]{0,1,127,255}){
            var w=new BatteryWire(){Percent=75,First=v};var snap=Snapshot(w);var op=new OperationGate();
            var r=Session(w,op).ReadBattery(snap);
            C(r.Percent==75&&r.Note=="缓存值，刷新时机未知","opaque first byte ignored");
            C(w.BatteryRequests==1&&w.BatteryPolls==1,"one explicit refresh");NoSet(w,op,"first flag");
        }
    }
    static void Unavailable(){
        foreach(string mode in new[]{"refused","short","long","wrongTarget","echo","unmatched","queued","badPercent"}){
            var w=new BatteryWire(){Mode=mode,Percent=mode=="badPercent"?101:80};
            var snap=Snapshot(w);int before=w.M.IdentityGets;var op=new OperationGate();
            var r=Session(w,op).ReadBattery(snap);
            C(r.Percent.HasValue==(mode=="queued"),"unsupported/invalid/no-completed response unknown: "+mode);
            if(mode=="queued")C(r.Percent==80,"only subsequent actual completed reply accepted");
            C(w.BatteryRequests==1&&w.M.IdentityGets==before+2,"no second battery request; same connection rechecked");
            int n=mode=="echo"||mode=="unmatched"?32:mode=="queued"?2:1;
            C(w.BatteryPolls==n,"bounded read polling "+mode);NoSet(w,op,mode);
        }
    }
    static void IdentityAndCancel(){
        // Cancel before any request.
        {
            var w=new BatteryWire();var snap=Snapshot(w);var op=new OperationGate();
            int before=w.M.Requests;op.Cancel();Cancel(()=>Session(w,op).ReadBattery(snap),"cancelled before preflight");
            C(w.M.Requests==before&&w.BatteryRequests==0,"no request after cancellation");NoSet(w,op,"cancel");
        }
        // Different device path: no battery query.
        {
            var w=new BatteryWire();var snap=Snapshot(w);var op=new OperationGate();
            int before=w.M.Requests;w.M.Identity="another mock path";
            Refuse(()=>Session(w,op).ReadBattery(snap),"stale ordinary device identity");
            C(w.M.Requests==before&&w.BatteryRequests==0,"no stale identity request");NoSet(w,op,"identity mismatch");
        }
        // Identity changes after first checked probe, before sending battery GET.
        {
            var w=new BatteryWire();var snap=Snapshot(w);var op=new OperationGate();
            w.AfterRead=b=>{if(!b)w.M.Identity="new connection";};
            Refuse(()=>Session(w,op).ReadBattery(snap),"identity changed at preflight");
            C(w.BatteryRequests==0,"preflight guards battery request");NoSet(w,op,"preflight change");
        }
        // Identity / supported schema changes while response is being read.
        foreach(bool idChange in new[]{false,true}){
            var w=new BatteryWire();var snap=Snapshot(w);var op=new OperationGate();
            w.AfterRead=b=>{if(b){if(idChange)w.M.Identity="new connection";else w.M.Schema=FactoryWire.W118;}};
            Refuse(()=>Session(w,op).ReadBattery(snap),"postflight rejects stale response");
            C(w.BatteryRequests==1,"one only on mid-read change");NoSet(w,op,"mid-read change");
        }
        // Cancel at send or receive during existing battery GET.
        foreach(bool atSend in new[]{true,false}){
            var w=new BatteryWire();var snap=Snapshot(w);var op=new OperationGate();int before=w.M.IdentityGets;
            if(atSend)w.AfterSend=q=>{if(q[3]==2&&q[6]==0x83)op.Cancel();};
            else w.AfterRead=b=>{if(b)op.Cancel();};
            Cancel(()=>Session(w,op).ReadBattery(snap),"cancellation during GET");
            C(w.BatteryRequests==1&&w.M.IdentityGets==before+1,"cancel no retry or postflight traffic");
            NoSet(w,op,"in-flight cancelled");
        }
        // Cancel after second probe has been sent: cannot publish the prior value.
        {
            var w=new BatteryWire();var snap=Snapshot(w);var op=new OperationGate();int before=w.M.IdentityGets;
            w.AfterSend=q=>{if(q[3]==0&&w.M.IdentityGets==before+2)op.Cancel();};
            Cancel(()=>Session(w,op).ReadBattery(snap),"cancellation at postflight");
            C(w.BatteryRequests==1&&w.M.IdentityGets==before+2,"one only after postflight cancel");NoSet(w,op,"postflight cancelled");
        }
    }
    static object Get(FactoryForm f,string n){return f.GetType().GetField(n,BindingFlags.Instance|BindingFlags.NonPublic).GetValue(f);}
    static void Put(FactoryForm f,string n,object v){f.GetType().GetField(n,BindingFlags.Instance|BindingFlags.NonPublic).SetValue(f,v);}
    static object Invoke(FactoryForm f,string n){return f.GetType().GetMethod(n,BindingFlags.Instance|BindingFlags.NonPublic).Invoke(f,null);}
    static string Label(FactoryForm f){return ((Label)Get(f,"batteryStatus")).Text;}
    static Task ReadBattery(FactoryForm f){return (Task)Invoke(f,"ReadBatteryAsync");}
    static void Await(Task t){
        var sw=Stopwatch.StartNew();
        while(!t.IsCompleted&&sw.ElapsedMilliseconds<5000){Application.DoEvents();Thread.Sleep(5);}
        C(t.IsCompleted,"bounded mock UI completion");
        t.GetAwaiter().GetResult();Application.DoEvents();
    }
    static void UI(){
        var w=new BatteryWire();var prior=Snapshot(w);
        using(var f=new FactoryForm(()=>w)){
            C(!((Button)Get(f,"batteryRead")).Enabled&&Label(f).Contains("未读取"),"disconnected no old value");
            Await(ReadBattery(f));C(w.BatteryRequests==0,"disconnected no request");
            Put(f,"state",prior);Invoke(f,"LoadState");
            var x=(NumericUpDown[])Get(f,"x");x[0].Value=1200;
            C(((Button)Get(f,"batteryRead")).Enabled,"loaded ordinary identity enables manual read");
            w.First=1;w.Percent=80;Await(ReadBattery(f));
            string a=Label(f);
            C(a.Contains("80%")&&a.Contains("非实时")&&a.Contains("刷新时机未知")&&!a.Contains("充电"),"only cached percentage display");
            C(Object.ReferenceEquals(Get(f,"state"),prior)&&x[0].Value==1200,"manual battery read preserves unsent settings draft");
            w.First=255;w.Percent=101;Await(ReadBattery(f));
            C(Label(f).Contains("不可用")&&!Label(f).Contains("80%")&&!Label(f).Contains("101%"),"invalid value clears stale display");
            C(x[0].Value==1200,"unavailable same-device cache leaves draft");
            w.Percent=0;Await(ReadBattery(f));C(Label(f).Contains("0%"),"valid zero not confused with failure");
            w.Percent=50;Await(ReadBattery(f));C(Label(f).Contains("50%"),"explicit next manual read refreshes label");
            Invoke(f,"InvalidateDevice");C(Label(f).Contains("未读取")&&!Label(f).Contains("50%")&&!((Button)Get(f,"batteryRead")).Enabled,"disconnect clears battery cache label");
            C(w.M.Writes==0&&w.BatteryRequests==4,"UI manual only and no setting sends");
        }
        // In-flight stale data must not surface even if a previous successful manual read existed.
        var b=new BatteryWire();var state=Snapshot(b);
        using(var f=new FactoryForm(()=>b))
        using(var entered=new ManualResetEventSlim(false))
        using(var proceed=new ManualResetEventSlim(false)){
            Put(f,"state",state);Invoke(f,"LoadState");Await(ReadBattery(f));C(Label(f).Contains("80%"),"initial valid read");
            b.Percent=99;
            b.AfterSend=q=>{if(q[3]==2&&q[6]==0x83){entered.Set();if(!proceed.Wait(3000))throw new IOException("mock timed out");}};
            var task=ReadBattery(f);
            try{
                C(entered.Wait(2000),"mock at readable battery request");
                C(!Label(f).Contains("80%"),"new reading immediately clears previous value");
                Invoke(f,"InvalidateDevice");C(!Label(f).Contains("80%"),"connection change clears prior value");
            }finally{proceed.Set();}
            Await(task);
            C(!Label(f).Contains("99%")&&!Label(f).Contains("80%")&&Get(f,"state")==null&&!((Button)Get(f,"batteryRead")).Enabled,
                "late cancelled reply never displayed");
            C(b.M.Writes==0&&b.BatteryRequests==2,"no automatic retry of cancelled GET");
        }
    }
    internal static string Run(){
        count=0;ExactRead();Unavailable();IdentityAndCancel();UI();
        return "PASS CTRL-BATTERY "+count+" additional assertions: exact existing GET, cache validity/framing, single read and bounded poll, identity/cancellation, stale UI clearing and draft preservation; no device IO.";
    }
}
}

