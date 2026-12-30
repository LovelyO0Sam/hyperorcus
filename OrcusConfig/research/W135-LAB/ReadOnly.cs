using System;
namespace OrcusFactory135 {
sealed class ReadOnly:IWire {
 readonly WiredFactoryTransport w=new WiredFactoryTransport();
 public string Identity{get{return w.Identity;}}
 public void Dispose(){w.Dispose();}
 public byte[] Read(){return w.Read();}
 public void Send(byte[] q){
  FactoryWire.Validate(q);
  if(q[6]<128)throw new Exception("SET blocked");
  w.Send(q);
 }
 static void Main(){
  using(var w=new ReadOnly()){
   var s=new FactorySession(w).Read();
   Console.WriteLine("{0} profile {1} rate {2} stage {3} X {4} Y {5} sensor {6} sleep {7} speed {8}",FactoryWire.Version(s.Schema),s.Profile,s.Rate,s.Stage,string.Join(",",s.X),string.Join(",",s.Y),s.Sensor,s.Sleep,s.Speed);
  }
 }
}
}
