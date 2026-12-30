using System;
using System.IO;
using System.Reflection;
using System.Windows.Forms;
namespace OrcusFactory135 {
sealed class LegacyWire:IWire {
 internal readonly FactoryMock M=new FactoryMock(FactoryWire.W134);
 internal FactoryForm Form;internal int InvalidateAt;internal bool Invalidated;internal int Epoch;
 public string Identity{get{return M.Identity;}}
 public void Send(byte[] q){M.Send(q);}
 public byte[] Read(){
    var response=M.Read();
    if(M.Requests==InvalidateAt&&!Invalidated){
        Invalidated=true;
        typeof(FactoryForm).GetMethod("InvalidateDevice",BindingFlags.Instance|BindingFlags.NonPublic).Invoke(Form,null);
        Epoch=(int)typeof(FactoryForm).GetField("deviceEpoch",BindingFlags.Instance|BindingFlags.NonPublic).GetValue(Form);
    }
    return response;
 }
 public void Dispose(){M.Dispose();}
}
static class LegacyProbe {
 [STAThread] static int Main(string[] args){
  try{
   Application.EnableVisualStyles();
   var m=new LegacyWire();
   uint n=0;
   var ses=new FactorySession(m,_=>{},()=>++n);
   var state=ses.Read();
   int baseline=m.M.Requests;
   using(var f=new FactoryForm(()=>{throw new Exception("No devices");})){
    m.Form=f;
    typeof(FactoryForm).GetField("state",BindingFlags.Instance|BindingFlags.NonPublic).SetValue(f,state);
    typeof(FactoryForm).GetMethod("LoadState",BindingFlags.Instance|BindingFlags.NonPublic).Invoke(f,null);
    m.InvalidateAt=baseline+20; // last active-profile GET of the confirmed Change preflight
    var after=ses.Change(state,"rate",2000);
    if(!m.Invalidated||m.Epoch!=1||typeof(FactoryForm).GetField("state",BindingFlags.Instance|BindingFlags.NonPublic).GetValue(f)!=null||m.M.Writes!=1||after.Rate!=2000)throw new Exception("Missing baseline race");
    typeof(FactoryForm).GetField("busy",BindingFlags.Instance|BindingFlags.NonPublic).SetValue(f,true);
    var close=new FormClosingEventArgs(CloseReason.WindowsShutDown,false);
    typeof(Form).GetMethod("OnFormClosing",BindingFlags.Instance|BindingFlags.NonPublic).Invoke(f,new object[]{close});
    if(!close.Cancel)throw new Exception("Missing legacy shutdown bug");
    if(f.AutoScroll||f.AutoScaleMode!=AutoScaleMode.None||f.MaximizeBox||f.ClientSize.Width<=960||f.ClientSize.Height<=540)throw new Exception("Legacy small-work-area reproduction changed");
    Console.WriteLine("Legacy original source: UI invalidation epoch="+m.Epoch+"; setting SET attempts after known invalidation="+m.M.Writes+"; WindowsShutDown cancelled="+close.Cancel+"; fixed client="+f.ClientSize+" baseline requests="+baseline);
   }
   return 0;
  }catch(Exception e){Console.Error.WriteLine(e);return 1;}
 }
}
}
