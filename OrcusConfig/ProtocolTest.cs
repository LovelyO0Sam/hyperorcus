using System;
namespace OrcusConfig {
class ProtocolTest {
    static int Main() {
        try {
            using(var o=new Orcus()) {
                int[] modes={0,6,2,3,4,5};
                int[] smooth={144,2,0};
                for(int i=0;i<modes.Length;i++){
                    var s=o.Run(modes[i],true,true);
                    var data=s.Sensor;
                    if(!s.Beta10 || !s.Beta9 || !s.Beta8 || !s.Beta7 || !s.Beta6 || !s.Beta5 || s.Firmware!="ZERO  β10" || data.Length!=42 || data[26]!=68 || data[41]!=16 || !s.Live || s.Mode!=modes[i] || s.Stored!=Orcus.Names[modes[i]] ||
                        data[17]!=(i<3?32:0) || data[18]!=smooth[i%3] || data[19]!=smooth[i%3])
                        throw new Exception("Wrong preset, snapshot or stored mode");
                }
                foreach(byte sm in new byte[]{0,2,39,144}) {
                    var c=o.Run(7,true,true,88,sm);
                    if(!c.SameFeel(c.Record) || c.Sensor[17]!=16 || c.Sensor[18]!=sm || c.Sensor[19]!=sm || c.Sensor[26]!=4)
                        throw new Exception("custom sensor");
                }
                for(byte id=0;id<40;id++) {
                    var s=o.Change(new Orcus.Settings{Id=id},true,true);
                    if(s.Values.Id!=id || s.Pending)throw new Exception("FPS preset");
                }
                var linked=o.FollowWired(new Orcus.Settings{Id=39},true);
                if(linked.Values.UsbLead!=48 || linked.Pending || !linked.Timing.Contains("16k"))throw new Exception("frame ratio");
                o.ConfigureUsb(32,false);
                if(o.FollowWired(new Orcus.Settings{Id=38},true).Values.UsbLead!=32)throw new Exception("SOF override");
                var v=new Orcus.Settings{Id=255,U=50,Slow=1,Fast=1};
                o.Change(v,true,false);
                v.U=20; v.Slow=5; v.Fast=2;
                o.Change(v,true,true);
                v.Lock=v.Lock8=true; v.Lead=32;
                if(!o.Change(v,false,true).Values.Lock8)throw new Exception("8K LOCK");
                o.ConfigureUsb(48,true);
                v.Lock8=false;
                o.Change(v,false,true);
                foreach(int lead in new[]{0,80,117,499}) {
                    v.Lead=lead; v.Lock=true; v.Direct=true; v.Tracking=true; v.Abs=true;
                    var state=o.Change(v,false,true,true);
                    if(!state.Values.SameTiming(v) || !state.Values.SameRadio(v))throw new Exception("radio");
                }
                foreach(int lead in new[]{16,48,80,110,0}) {
                    var usb=o.ConfigureUsb(lead,true);
                    if(usb.Values.UsbLead!=lead || usb.Values.Lead!=499 || !usb.Values.Lock)
                        throw new Exception("Wired and wireless lead isolation");
                }
                o.Change(new Orcus.Settings(),false,true);
                try {o.Run(7,false,false,8,145);throw new Exception("Out-of-range fine smooth accepted");}
                catch(System.IO.IOException) {}
                for(byte n=1;n<=3;n++)o.SetDebounce(n,new byte[]{0,255,20,n});
                try {o.Change(new Orcus.Settings{Id=255,U=50,Slow=1,Fast=2},true,true);throw new Exception("Invalid U/S/F accepted");}
                catch(System.IO.IOException) {}
                try {o.Change(new Orcus.Settings{Abs=true},false,true);throw new Exception("Missing ABS confirmation");}
                catch(System.IO.IOException) {}
            }
            return 0;
        } catch(Exception e) {Console.Error.WriteLine(e);return 1;}
    }
}
}
