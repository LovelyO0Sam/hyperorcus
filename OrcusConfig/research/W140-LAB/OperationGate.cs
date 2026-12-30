using System;
using System.Threading;
namespace OrcusFactory140 {
 // Linearize cancellation versus admission of the single ordinary settings
 // request. Never hold lock during a device call or while waiting for replies.
 // Once admitted, conservatively treat write completion as uncertain if lost.
 internal sealed class OperationGate {
  readonly object gate=new object();
  bool cancelled,attempted;
  public bool Cancelled {get{lock(gate)return cancelled;}}
  public bool Attempted {get{lock(gate)return attempted;}}
  public void Cancel(){lock(gate)cancelled=true;}
  public void Check(){lock(gate){if(cancelled)throw new OperationCanceledException("设备或窗口状态已变化，本次操作已取消。");}}
  public void AdmitSet(){
   lock(gate){
    if(cancelled)throw new OperationCanceledException("设备状态变化，尚未开始写入。");
    if(attempted)throw new InvalidOperationException("本次操作的写入机会已使用，不重发。");
    attempted=true;
   }
  }
 }
}
