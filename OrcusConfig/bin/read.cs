using System;
class Probe {static void Main(){try{using(var o=new OrcusConfig.Orcus()){
var s=o.Run(-1,false,true);var a=s.Sensor;
Console.WriteLine("{0} {1} applied={2} stored={3} SPI dead={4:X2} smooth={5:X2}/{6:X2} FPS={7}/{8}/{9} Direct={10}, LOCK={11}, ABS={12}",s.Firmware,s.Current,!s.Pending,s.Values.MatchesRecord(s.Record),a[17],a[18],a[19],a[14],a[15],a[16],s.Values.Direct,s.Values.Lock,s.Values.Abs);
}}catch(Exception e){Console.WriteLine(e.Message);Environment.ExitCode=1;}}}
