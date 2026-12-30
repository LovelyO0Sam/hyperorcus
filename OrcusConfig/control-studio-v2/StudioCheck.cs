#if !EMULATE
#error This suite must compile with the simulated transport; it must never access physical HID.
#endif
using System;
using System.Linq;
using System.Windows.Forms;
using System.Drawing;
namespace OrcusConfig{
sealed partial class MainForm{
    static void Check(bool b,string description){if(!b)throw new Exception(description);Console.WriteLine("PASS "+description);}
    internal static void TestStudio(){
        using(var f=new MainForm()){
            f.Opacity=0;
            f.Show(); Application.DoEvents();
            Check(f.tab==9 && f.device==null && !f.busy && !f.stale,"startup stays offline on overview");
            Check(!f.apply.Enabled && !f.save.Enabled && !f.writes.Any(b=>b.Enabled) && !f.usbSave.Enabled && !f.fineSave.Enabled && !f.snapshot.Enabled,"all writes and device snapshot unavailable before connect");
            for(int i=0;i<f.pages.Length;i++){
                f.nav[i].PerformClick(); Application.DoEvents();
                int active=Array.FindIndex(f.pages,p=>p.Visible);
                Check(active==i && f.pages.Count(p=>p.Visible)==1 && f.title.Text==pageNames[i],"navigation "+i);
            }
            f.ShowPage(10);
            Check(f.capBadges[3].Text=="研究中" && f.pages[10].Controls.Cast<Control>().SelectMany(p=>p.Controls.Cast<Control>()).OfType<Button>().Any(b=>!b.Enabled && b.Text=="尚未实现"),"native exposure lock explicitly unavailable");
            var measured=ReportTiming.Read(new System.IO.StringReader("timestamp_ms\n100\n100.125\n100.250\n100.375"));
            Check(measured.Count==3 && measured.Hz==8000 && measured.Median==125 && measured.P99==125 && measured.Bins[1]==3,"exact 8 kHz sample with timestamp units");
            var jitter=ReportTiming.Read(new System.IO.StringReader("interval_us\n100\n100\n100\n500"));
            Check(jitter.Hz==5000 && jitter.P95==500 && jitter.Median==100 && jitter.Bins[3]==1,"rate uses count over time and preserves long tail");
            foreach(string bad in new[]{"interval_us\n0\n1","timestamp_ms\n99\n100\n98","interval_ms\n1\nNaN","bogus\n0\n1"}){bool rejected=false;try{ReportTiming.Read(new System.IO.StringReader(bad));}catch(FormatException){rejected=true;}Check(rejected,"malformed or nonmonotonic sample refused");}
            f.Request(0); Check(!f.busy && f.device==null,"transport dispatch guard skips disconnected write");
            var a=new Orcus.State{Zero=true,Live=true,Supported=true,Beta5=true,Beta6=true,Beta7=true,Beta8=true,Beta9=true,Beta10=true,Firmware="ZERO beta10",Current="test",Stored="test",Timing="test",Motion="test",Phase="test",Link="test",Values=new Orcus.Settings(),Debounce=new[]{new byte[5],new byte[5],new byte[5]},Usb=new byte[32]};
            a.Usb[27]=128;f.device=a;f.Render();f.ShowPage(0);
            Check(f.apply.Enabled && f.usbSave.Enabled && f.capBadges[0].Text=="接口可用" && f.capBadges[1].Text=="含 8K 选项" && f.capBadges[2].Text=="接口可用","modern report enables only published capabilities");
            Check(f.homeApi.Text=="β10 兼容接口" && f.homeNote.Text.Contains("不能"),"beta10 marker does not identify exact branch");
            f.stale=true;f.Render();Check(!f.apply.Enabled && !f.usbSave.Enabled && !f.fineSave.Enabled && !f.writes.Any(b=>b.Enabled),"stale read prevents device writes");
            f.Request(5);Check(!f.busy,"stale direct dispatch safely rejected");
            f.stale=false;a.Usb=null;a.Beta5=false;a.Beta10=false;f.Render();
            Check(!f.lock8.Enabled && !f.usbSave.Enabled && !f.fineSave.Enabled && f.capBadges[2].Text=="不支持","legacy capabilities respected");
            a.Supported=false;f.Render();Check(!f.apply.Enabled && !f.writes.Any(b=>b.Enabled),"unrecognized report cannot write");
        }
    }
}
static class StudioCheck{
    [STAThread] static int Main(){Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);try{MainForm.TestStudio();return 0;}catch(Exception ex){Console.Error.WriteLine(ex);return 1;}}
}
}