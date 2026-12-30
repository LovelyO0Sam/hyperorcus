using System;using System.IO;
namespace OrcusConfig {
 internal sealed class Fake:ILeaseLink {
  internal int Arms,Stops,Reads,MouseReads;internal long Now;internal bool Active,FailArm,FailStop,Lost,Pending,Existing,Cancel,Auto,FailBefore,FailReadAfterArm;
  public R37Snapshot Transaction(byte op){
   if(op==1){Arms++;Active=true;if(FailArm)throw new IOException("ARM reply lost");}
   else if(op==2){Stops++;if(Lost)throw new IOException("Disconnected");Active=false;if(FailStop)throw new IOException("STOP reply lost");}
   else Reads++;
   if(Lost&&Arms>0&&Reads>1)throw new IOException("Disconnected");
   if(FailReadAfterArm&&Arms>0&&Reads==2)throw new IOException("Transient read");
   if(Auto&&Now>=200)Active=false;
   return new R37Snapshot{Phase=(byte)(Active||Existing?255:0),Count=0};
  }
  public uint[] Mouse(){MouseReads++;if(FailBefore&&MouseReads==1)throw new IOException("No mouse");return new uint[]{2,(uint)(Pending&&(Arms>0||Existing)?1:2)};}
  public void Dispose(){}
  internal LeaseResult Run(){return BoundedLease.Run(this,500,()=>Now,n=>Now+=n,()=>Cancel);}
 }
 internal static class SafeCheck {
  static void Must(bool b,string msg){if(!b)throw new Exception(msg);}
  static void Main(){
   int cases=0;
   var f=new Fake();var a=f.Run();Must(f.Arms==1&&f.Stops==1&&f.Now==500&&a.Stopped&&a.Restored,"timeout");cases++;
   f=new Fake{Auto=true};a=f.Run();Must(f.Arms==1&&f.Stops==0&&a.Stopped&&a.Restored,"auto finish");cases++;
   f=new Fake{FailArm=true};a=f.Run();Must(f.Arms==1&&f.Stops==1&&a.Stopped&&a.Error!=null,"uncertain ARM");cases++;
   f=new Fake{FailStop=true};a=f.Run();Must(f.Stops==1&&a.Stopped&&a.StopError!=null,"uncertain STOP");cases++;
   f=new Fake{Lost=true};a=f.Run();Must(f.Arms==1&&!a.Stopped&&!a.Restored&&a.StopError!=null,"disconnection");cases++;
   f=new Fake{Pending=true};a=f.Run();Must(a.Stopped&&!a.Restored&&a.StopError!=null,"restore debt");cases++;
   f=new Fake{Existing=true};a=f.Run();Must(f.Arms==0&&f.Stops==0&&!a.Attempted&&a.Error!=null,"preexisting active");cases++;
   f=new Fake{FailBefore=true};a=f.Run();Must(f.Arms==0&&f.Stops==0&&!a.Attempted&&a.Error!=null,"preflight failure");cases++;
   f=new Fake{Cancel=true};a=f.Run();Must(f.Arms==0&&f.Stops==0&&!a.Attempted,"pre-cancel");cases++;
   f=new Fake{FailReadAfterArm=true};a=f.Run();Must(f.Arms==1&&f.Stops==1&&a.Stopped&&a.Error!=null,"transient read");cases++;
   f=new Fake();a=BoundedLease.Run(f,30000,()=>f.Now,n=>f.Now+=n,()=>f.Now>=200);Must(f.Stops==1&&a.Stopped&&f.Now==200,"mid-trial cancel");cases++;
   f=new Fake{Active=true};a=BoundedLease.StopExisting(f);Must(f.Arms==0&&f.Stops==1&&a.Stopped&&a.Restored,"manual existing stop");cases++;
   f=new Fake();a=BoundedLease.StopExisting(f);Must(f.Arms==0&&f.Stops==0&&a.Stopped&&a.Restored,"manual already stopped");cases++;
   Console.WriteLine("PASS "+cases+" bounded lease cases; no hardware access");
  }
 }
}
