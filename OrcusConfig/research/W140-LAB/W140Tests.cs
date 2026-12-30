using System;
using System.IO;
using System.Collections.Generic;
using System.Drawing;
using System.Linq;
using System.Reflection;
using System.Windows.Forms;
namespace OrcusFactory140 {
 sealed class GateWire:IWire {
  internal readonly FactoryMock M;
  internal Action AfterSend,AfterRead;
  internal bool FailSetBeforeReturn;
  internal GateWire(int schema){M=new FactoryMock(schema);}
  public string Identity{get{return M.Identity;}}
  public void Dispose(){M.Dispose();}
  public void Send(byte[] q){
    M.Send(q);if(AfterSend!=null)AfterSend();
    if(FailSetBeforeReturn&&M.IsSet)throw new IOException("mock send interrupted after application");
  }
  public byte[] Read(){byte[] r=M.Read();if(AfterRead!=null)AfterRead();return r;}
 }
 internal static class W140Tests {
  static int total;
  static void C(bool v,string reason){if(!v)throw new Exception("W140: "+reason);total++;}
  static void Canceled(Action f){
    bool bad=false;try{f();}catch(OperationCanceledException){bad=true;} C(bad,"expected cancellation");
  }
  static void IoRefused(Action f){
    bool bad=false;try{f();}catch(IOException){bad=true;} C(bad,"expected refusal");
  }
  static FactorySession Session(GateWire w,OperationGate op=null) {
    uint seq=0;return new FactorySession(w,_=>{},()=>++seq,op);
  }
  static void Gates(){
    foreach(int schema in new[]{FactoryWire.W112,FactoryWire.W118,FactoryWire.W127,FactoryWire.W131,FactoryWire.W134}){
      // Cancel on either the sending or receiving side of every preflight GET;
      // the final active-profile echo is the exact W135 regression.
      foreach(bool atSend in new[]{false,true})for(int i=1;i<=20;i++){
        var w=new GateWire(schema);var prior=Session(w).Read();
        int cut=w.M.Requests+i;var op=new OperationGate();
        Action trigger=()=>{if(w.M.Requests==cut)op.Cancel();};
        if(atSend)w.AfterSend=trigger;else w.AfterRead=trigger;
        Canceled(()=>Session(w,op).Change(prior,"rate",2000));
        C(w.M.Writes==0&&!op.Attempted&&op.Cancelled,"cancelled preflight wrote or got SET admission");
        C(w.M.Requests==cut,"must not send another request after cancellation boundary");
      }
      foreach(bool atSend in new[]{false,true})foreach(int cut in new[]{21,22,25,39}){
        // SET at request 21; readback status/factory events after 21.
        var w=new GateWire(schema);var prior=Session(w).Read();int limit=w.M.Requests+cut;var op=new OperationGate();
        Action cancel=()=>{if(w.M.Requests==limit)op.Cancel();};
        if(atSend)w.AfterSend=cancel;else w.AfterRead=cancel;
        Canceled(()=>Session(w,op).Change(prior,"rate",2000));
        C(w.M.Writes==1&&op.Attempted&&op.Cancelled,"admitted SET must stay single and uncertain");
        C(w.M.Requests==limit,"cancelled readback sent more queries");
      }
      {
        var w=new GateWire(schema);var prior=Session(w).Read();var op=new OperationGate();
        op.Cancel();int before=w.M.Requests;
        Canceled(()=>Session(w,op).Change(prior,"rate",2000));
        C(before==w.M.Requests&&w.M.Writes==0&&!op.Attempted,"cancelled before connect/preflight");
      }
      {
        var w=new GateWire(schema);var prior=Session(w).Read();var op=new OperationGate();
        var after=Session(w,op).Change(prior,"rate",4000);
        C(after.Same(prior)&&w.M.Writes==0&&!op.Attempted,"no-op never consumes SET");
      }
      {
        var w=new GateWire(schema);var prior=Session(w).Read();var op=new OperationGate();
        w.FailSetBeforeReturn=true;IoRefused(()=>Session(w,op).Change(prior,"rate",2000));
        C(w.M.Writes==1&&op.Attempted,"interrupt at write API remains uncertain, no retry");
      }
      {
        var w=new GateWire(schema);var prior=Session(w).Read();int baseCount=w.M.Requests;var op=new OperationGate();
        w.AfterRead=()=>{if(w.M.Requests==baseCount+18)w.M.Identity="different mock device path";};
        IoRefused(()=>Session(w,op).Change(prior,"rate",2000));
        C(w.M.Writes==0&&!op.Attempted,"late device identity change refuses SET");
      }
    }
    // Linearization orders. An admitted command cannot be admitted again,
    // and cancelled operations never enter a new send stage.
    var g=new OperationGate();g.Cancel();Canceled(()=>g.AdmitSet());C(!g.Attempted,"cancel first");
    g=new OperationGate();g.AdmitSet();g.Cancel();C(g.Attempted&&g.Cancelled,"admit first, uncertain");
    Canceled(()=>g.AdmitSet());
    g=new OperationGate();g.AdmitSet();bool duplicate=false;try{g.AdmitSet();}catch(InvalidOperationException){duplicate=true;}C(duplicate,"one SET only");
  }
  static object Get(object o,string name){return o.GetType().GetField(name,BindingFlags.Instance|BindingFlags.NonPublic).GetValue(o);}
  static void Set(object o,string name,object v){o.GetType().GetField(name,BindingFlags.Instance|BindingFlags.NonPublic).SetValue(o,v);}
  static object Invoke(object o,string method,params object[] args){return o.GetType().GetMethod(method,BindingFlags.Instance|BindingFlags.NonPublic).Invoke(o,args);}
  static void Closing(FactoryForm f,CloseReason reason,bool cancel){
    var e=new FormClosingEventArgs(reason,false);
    typeof(Form).GetMethod("OnFormClosing",BindingFlags.Instance|BindingFlags.NonPublic).Invoke(f,new object[]{e});
    C(e.Cancel==cancel,"close reason "+reason);
  }
  static FactoryForm Fixture(){
    return new FactoryForm(()=>{throw new Exception("Mock preview must never open a device");});
  }
  static void Lifecycle(){
    foreach(int code in new[]{7,0x8000,0x8001,0x8003,0x8004}){
      using(var f=Fixture()){
        Set(f,"state",FactoryTests.Fixture());Invoke(f,"LoadState");
        var op=(OperationGate)Invoke(f,"StartOperation");
        // Simulate documented broadcast messages directly; no real device events.
        Message m=Message.Create(f.Handle,0x219,new IntPtr(code),IntPtr.Zero);
        f.GetType().GetMethod("WndProc",BindingFlags.Instance|BindingFlags.NonPublic).Invoke(f,new object[]{m});
        C(Get(f,"state")==null&&op.Cancelled&&(int)Get(f,"deviceEpoch")==1,"device-change invalidates epoch and operation "+code);
        C(((List<Button>)Get(f,"apply")).All(x=>!x.Enabled),"stale UI cannot write");
        Invoke(f,"Finish",op);
        C(!(bool)Get(f,"busy"),"cancelled operation restored UI");
      }
    }
    foreach(CloseReason reason in new[]{CloseReason.WindowsShutDown,CloseReason.ApplicationExitCall,CloseReason.TaskManagerClosing,CloseReason.FormOwnerClosing}){
      using(var f=Fixture()){
        var op=(OperationGate)Invoke(f,"StartOperation");
        Closing(f,CloseReason.UserClosing,true);
        C(!op.Cancelled,"user close waits without silently dropping the task");
        Closing(f,reason,false);
        C(op.Cancelled,"system/application close signals cancellation");
      }
    }
    var disposed=Fixture();var active=(OperationGate)Invoke(disposed,"StartOperation");
    disposed.Dispose();Invoke(disposed,"Finish",active);disposed.Dispose();
    var fonts=(System.Collections.IDictionary)Get(disposed,"ownedFonts");
    C(active.Cancelled&&fonts.Count==0,"dispose cancels current operation and clears owned fonts, late continuation no UI access");
  }
  static IEnumerable<Control> Desc(Control box){
    foreach(Control c in box.Controls){yield return c;foreach(Control d in Desc(c))yield return d;}
  }
  static void Geometry(){
    foreach(float scale in new[]{1f,1.25f,1.5f,1.75f,2f}){
      using(var f=Fixture()){
        Set(f,"state",FactoryTests.Fixture());Invoke(f,"LoadState");
        var canvas=(Panel)Get(f,"canvas");var viewport=(Panel)Get(f,"viewport");
        if(scale!=1)canvas.Scale(new SizeF(scale,scale));
        f.ShowInTaskbar=false;f.Opacity=0;f.StartPosition=FormStartPosition.Manual;f.Location=new Point(-32000,-32000);
        f.ClientSize=new Size(690,400);f.Show();Application.DoEvents();viewport.PerformLayout();
        C(f.AutoScaleMode==AutoScaleMode.Dpi&&f.MaximizeBox&&f.FormBorderStyle==FormBorderStyle.Sizable&&viewport.AutoScroll,"small-screen viewport is scrollable");
        C(canvas.Width>viewport.ClientSize.Width&&canvas.Height>viewport.ClientSize.Height&&viewport.AutoScrollMinSize==canvas.Size,"scaled content exceeds available but scroll extent covers content "+scale);
        viewport.AutoScrollPosition=new Point(canvas.Width,canvas.Height);Application.DoEvents();
        C(viewport.AutoScrollPosition.X<0&&viewport.AutoScrollPosition.Y<0,"both scroll directions accessible "+scale);
        var status=(TextBox)Get(f,"status");
        C(status.ReadOnly&&status.Multiline&&status.ScrollBars==ScrollBars.Vertical,"status detail can scroll and be copied");
        foreach(Control c in Desc(canvas)){
          C(c.Left>=0&&c.Top>=0&&c.Right<=c.Parent.ClientSize.Width+2&&c.Bottom<=c.Parent.ClientSize.Height+2,"scaled child out of bounds "+scale+" "+c.GetType().Name);
        }
        f.Hide();
      }
    }
  }
  internal static string Run(){
    total=0;Gates();Lifecycle();Geometry();
    C(WiredFactoryTransport.EnumerationExhausted(false,259),"only normal end is accepted");
    C(!WiredFactoryTransport.EnumerationExhausted(true,5),"successful enumeration ignores stale last error");
    foreach(int error in new[]{0,2,5,13,122})IoRefused(()=>WiredFactoryTransport.EnumerationExhausted(false,error));
    return "PASS W140 "+total+" additional assertions: cancellation and once-only admission across five schemas, stale identity, shutdown/dispose, synthetic device-change, 5 scale/scroll geometry, enum errors. No actual HID or DPI changes.";
  }
 }
}
