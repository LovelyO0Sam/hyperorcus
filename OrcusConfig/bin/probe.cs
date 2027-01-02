using System;
class Test { static void Main() { using(var o=new OrcusConfig.Orcus()){var s=o.Run();Console.WriteLine(s.Firmware+" "+s.Current+" "+s.Timing+" "+s.Motion);} } }
