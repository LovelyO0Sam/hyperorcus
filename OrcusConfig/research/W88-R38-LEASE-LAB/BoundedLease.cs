using System;
using System.IO;
using System.Threading;
using System.Diagnostics;
using System.Windows.Forms;
using System.Drawing;
using System.Threading.Tasks;

namespace OrcusConfig {
 internal interface ILeaseLink : IDisposable {
  R38Snapshot Transaction(byte op);
  uint[] Mouse();
 }
 internal sealed class NativeLeaseLink : ILeaseLink {
  readonly Orcus device=new Orcus(true);
  public R38Snapshot Transaction(byte op){return device.Once29(op);}
  public uint[] Mouse(){return device.MouseRead76();}
  public void Dispose(){device.Dispose();}
 }
 internal sealed class LeaseResult {
  internal R38Snapshot Final;
  internal uint[] MouseFinal;
  internal string Error,StopError;
  internal bool Attempted,Stopped,Restored;
  public override string ToString(){
   return "ARM attempted: "+Attempted+"\r\nReceiver inactive confirmed: "+Stopped+
    "\r\nMouse restore confirmed: "+Restored+"\r\n"+
    (Final==null?"":Final.ToString()+"\r\n")+
    (MouseFinal==null?"":"Corrections / restores: "+MouseFinal[0]+" / "+MouseFinal[1]+"\r\n")+
    (Error==null?"":"Experiment: "+Error+"\r\n")+
    (StopError==null?"":"STOP/restore: "+StopError+"\r\n")+
    (Attempted&&!Stopped?"Unknown active state. Do not arm again. Reconnect and verify STOP.\r\n":"");
  }
 }
 internal static class BoundedLease {
  // Host lease, not a device-side timeout. Transport calls can block.
  // An uncertain ARM reply is never retried; read state once and STOP if active.
  internal static LeaseResult Run(ILeaseLink d,int milliseconds,Func<long> elapsed,Action<int> wait,Func<bool> canceled){
   if(milliseconds<500||milliseconds>30000)throw new ArgumentOutOfRangeException();
   var r=new LeaseResult();
   try{
    var pre=d.Transaction(0);r.Final=pre;
    if(pre.Active)throw new IOException("Receiver already active; stop explicitly first.");
    var m=d.Mouse();
    if(m[0]!=m[1]||m[0]>=8)throw new IOException("Mouse has outstanding restoration or exhausted correction budget.");
    if(canceled())return r;
    long start=elapsed();r.Attempted=true;
    r.Final=d.Transaction(1);
    while(r.Final.Active&&!canceled()&&elapsed()-start<milliseconds){
     wait((int)Math.Min(100,Math.Max(1,milliseconds-(elapsed()-start))));
     r.Final=d.Transaction(0);
    }
   }catch(Exception e){r.Error=e.Message;}
   finally{
    if(r.Attempted){
     try{
      r.Final=d.Transaction(0);
      if(r.Final.Active){
       try{d.Transaction(2);}
       catch(Exception stop){r.StopError="STOP reply uncertain: "+stop.Message;}
       r.Final=d.Transaction(0);
      }
      r.Stopped=!r.Final.Active;
      if(!r.Stopped)throw new IOException("Receiver still active");
     }catch(Exception e){r.StopError=(r.StopError==null?"":r.StopError+"; ")+e.Message;}
     if(r.Stopped){
      try{r.MouseFinal=d.Mouse();r.Restored=r.MouseFinal[0]==r.MouseFinal[1];
       if(!r.Restored)r.StopError=(r.StopError==null?"":r.StopError+"; ")+"Mouse restoration pending";
      }catch(Exception e){r.StopError=(r.StopError==null?"":r.StopError+"; ")+"Mouse verification: "+e.Message;}
     }
    }
   }
   return r;
  }
  internal static LeaseResult StopExisting(ILeaseLink d){
   var r=new LeaseResult();
   try{
    r.Final=d.Transaction(0);
    if(r.Final.Active){try{d.Transaction(2);}catch(Exception e){r.StopError="STOP reply uncertain: "+e.Message;}r.Final=d.Transaction(0);}
    r.Stopped=!r.Final.Active;
    if(!r.Stopped)throw new IOException("Receiver still active");
    r.MouseFinal=d.Mouse();r.Restored=r.MouseFinal[0]==r.MouseFinal[1];
    if(!r.Restored)r.StopError=(r.StopError==null?"":r.StopError+"; ")+"Mouse restoration pending";
   }catch(Exception e){r.StopError=(r.StopError==null?"":r.StopError+"; ")+e.Message;}
   return r;
  }
  internal static LeaseResult Execute(int ms,CancellationToken ct){
   // Coordinates the new CLI and panel. It cannot serialize old standalone tools.
   using(var mutex=new Mutex(false,@"Local\OrcusR38BoundedLease")){
    bool held=false;
    try{
     try{held=mutex.WaitOne(0);}catch(AbandonedMutexException){held=true;}
     if(!held)throw new IOException("Another bounded session is running.");
     using(var d=new NativeLeaseLink()){
      var clock=Stopwatch.StartNew();
      return ms==0?StopExisting(d):Run(d,ms,()=>clock.ElapsedMilliseconds,n=>ct.WaitHandle.WaitOne(n),()=>ct.IsCancellationRequested);
     }
    }finally{if(held)mutex.ReleaseMutex();}
   }
  }
 }
 internal sealed class SafePanel:Form {
  readonly Button start,stop,read;readonly TextBox data;readonly NumericUpDown duration;
  CancellationTokenSource running;
  internal SafePanel(){
   Text="ORCUS W88 / Crystal R38 — Bounded wireless experiment";ClientSize=new Size(740,440);StartPosition=FormStartPosition.CenterScreen;Font=new Font("Microsoft YaHei UI",10);
   BackColor=Color.FromArgb(19,26,36);ForeColor=Color.White;
   Controls.Add(new Label{Text="Wireless phase experiment — HOST bounded session (not exposure lock)",Location=new Point(20,15),Size=new Size(700,45),ForeColor=Color.Turquoise});
   Controls.Add(new Label{Text="Duration (seconds):",Location=new Point(20,70),Size=new Size(150,28)});
   duration=new NumericUpDown{Location=new Point(175,68),Size=new Size(80,30),Minimum=1,Maximum=30,Value=3};
   start=new Button{Text="Start bounded trial",Location=new Point(270,65),Size=new Size(180,37)};
   stop=new Button{Text="Cancel / stop",Location=new Point(460,65),Size=new Size(130,37),Enabled=true};
   read=new Button{Text="Read only",Location=new Point(600,65),Size=new Size(120,37)};
   data=new TextBox{Location=new Point(20,118),Size=new Size(700,300),Multiline=true,ReadOnly=true,ScrollBars=ScrollBars.Vertical,Font=new Font("Consolas",10),Text="No automatic ARM; 255 samples OR next SOF low-byte wrap/gap OR host timeout. Receiver feedback default off. No optical lock. A disconnect may prevent host readback."};
   Controls.AddRange(new Control[]{duration,start,stop,read,data});
   start.Click+=async(s,e)=>await Trial();
   stop.Click+=async(s,e)=>{
    if(running!=null){running.Cancel();return;}
    read.Enabled=start.Enabled=stop.Enabled=false;
    try{data.Text=(await Task.Run(()=>BoundedLease.Execute(0,CancellationToken.None))).ToString();}
    catch(Exception ex){data.Text=ex.Message;}
    finally{read.Enabled=start.Enabled=stop.Enabled=true;}
   };
   read.Click+=async(s,e)=>{read.Enabled=start.Enabled=stop.Enabled=false;try{data.Text=await Task.Run(()=>{using(var d=new NativeLeaseLink())return d.Transaction(0).ToString();});}catch(Exception ex){data.Text=ex.Message;}finally{read.Enabled=start.Enabled=stop.Enabled=true;}};
   FormClosing+=(s,e)=>{if(running!=null){e.Cancel=true;running.Cancel();data.Text="Stopping session; waiting for receiver state readback. Please do not disconnect.";}};
  }
  async Task Trial(){
   if(running!=null)return;
   if(MessageBox.Show(this,"Experimental wireless timing correction; stop is attempted on timeout or cancellation. USB disconnect can prevent STOP. Continue?","R38 bounded trial",MessageBoxButtons.YesNo,MessageBoxIcon.Warning)!=DialogResult.Yes)return;
   int ms=(int)duration.Value*1000;running=new CancellationTokenSource();start.Enabled=read.Enabled=duration.Enabled=false;stop.Enabled=true;
   try{data.Text="Running bounded trial…";data.Text=(await Task.Run(()=>BoundedLease.Execute(ms,running.Token))).ToString();}
   catch(Exception e){data.Text=e.Message;}
   finally{running.Dispose();running=null;start.Enabled=read.Enabled=duration.Enabled=true;stop.Enabled=true;}
  }
  [STAThread]static void Main(string[] args){Application.EnableVisualStyles();using(var f=new SafePanel()){
    if(args.Length==1&&args[0]=="--preview-offline"){f.ShowInTaskbar=false;f.StartPosition=FormStartPosition.Manual;f.Location=new Point(-30000,-30000);f.Show();using(var b=new Bitmap(f.Width,f.Height)){f.DrawToBitmap(b,new Rectangle(Point.Empty,f.Size));b.Save("bounded-panel.png");}return;}
    Application.Run(f);
  }}
 }
 internal static class SafeCli {
  static int Main(string[] args){try{
   if(args.Length==1&&(args[0]=="read"||args[0]=="mouse-read")){using(var d=new NativeLeaseLink()){if(args[0]=="read")Console.WriteLine(d.Transaction(0).ToString());else{var m=d.Mouse();Console.WriteLine("CORRECTIONS="+m[0]+" RESTORES="+m[1]);}return 0;}}
   bool stopping=args.Length==1&&args[0]=="stop";
   if(!stopping&&(args.Length!=2||args[0]!="trial"))throw new ArgumentException("trial <milliseconds 500..30000> | stop | read | mouse-read");
   if(!stopping&&(Int32.Parse(args[1])<500||Int32.Parse(args[1])>30000))throw new ArgumentOutOfRangeException("milliseconds");
   using(var c=new CancellationTokenSource()){
    Console.CancelKeyPress+=(s,e)=>{e.Cancel=true;c.Cancel();};
    var r=BoundedLease.Execute(stopping?0:Int32.Parse(args[1]),c.Token);Console.WriteLine(r);
    return (stopping||r.Attempted)&&r.Stopped&&r.Restored&&r.Error==null&&r.StopError==null?0:1;
   }
  }catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}}
 }
}