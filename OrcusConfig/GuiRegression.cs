using System;
using System.IO;
using System.Reflection;
using System.Threading;
using System.Windows.Forms;
using OrcusConfig;
using ViperConfig4;

static class GuiCheck {
    static object Get(object o, string name) {
        var f=o.GetType().GetField(name,BindingFlags.Instance|BindingFlags.NonPublic);
        if(f==null)throw new Exception("missing field "+name);
        return f.GetValue(o);
    }
    static void Set(object o, string name, object value) {
        var f=o.GetType().GetField(name,BindingFlags.Instance|BindingFlags.NonPublic);
        if(f==null)throw new Exception("missing field "+name);
        f.SetValue(o,value);
    }
    static object Call(object o, string name, params object[] args) {
        var m=o.GetType().GetMethod(name,BindingFlags.Instance|BindingFlags.NonPublic);
        if(m==null)throw new Exception("missing method "+name);
        return m.Invoke(o,args);
    }
    static NumericUpDown Num(object f,string name) { return (NumericUpDown)Get(f,name); }
    static ToggleSwitch Sw(object f,string name) { return (ToggleSwitch)Get(f,name); }
    [STAThread]
    static int Main() {
        Application.EnableVisualStyles();
        Application.SetCompatibleTextRenderingDefault(false);
        Application.AddMessageFilter(new WheelGuardFilter());
        var ctor=typeof(MainForm).GetConstructor(BindingFlags.Instance|BindingFlags.NonPublic,null,Type.EmptyTypes,null);
        var form=(MainForm)ctor.Invoke(null);
        try {
            var rate=(DarkComboBox)Get(form,"rate");
            rate.SelectedIndex=39;
            Sw(form,"linkSof").Checked=true;
            Sw(form,"lockOn").Checked=true;
            Sw(form,"lock8").Checked=true;
            Num(form,"lead").Value=44;
            Sw(form,"tracking").Checked=true;
            Sw(form,"direct").Checked=true;
            Sw(form,"abs").Checked=true;
            var profile=(DarkComboBox)Get(form,"profile");
            profile.SelectedIndex=2;
            var db=(NumericUpDown[])Get(form,"db");
            for(int i=0;i<4;i++)db[i].Value=10+i*10;
            Sw(form,"usbEnable").Checked=true;
            Num(form,"usbLead").Value=77;
            Num(form,"dz").Value=5;
            Num(form,"sm").Value=7;
            Sw(form,"downB").Checked=false;
            Set(form,"chosen",4);
            object draft=Call(form,"CaptureDraft");
            Call(form,"Build");
            Call(form,"RestoreDraft",draft);
            Console.WriteLine("rate={0} link={1} lock={2} lock8={3} lead={4} track={5} direct={6} abs={7} profile={8} usb={9}/{10} dz={11} sm={12} downB={13} chosen={14}",
                ((DarkComboBox)Get(form,"rate")).SelectedIndex,Sw(form,"linkSof").Checked,Sw(form,"lockOn").Checked,Sw(form,"lock8").Checked,
                Num(form,"lead").Value,Sw(form,"tracking").Checked,Sw(form,"direct").Checked,Sw(form,"abs").Checked,
                ((DarkComboBox)Get(form,"profile")).SelectedIndex,Sw(form,"usbEnable").Checked,Num(form,"usbLead").Value,Num(form,"dz").Value,
                Num(form,"sm").Value,Sw(form,"downB").Checked,(int)Get(form,"chosen"));
            Console.WriteLine("db={0},{1},{2},{3}",((NumericUpDown[])Get(form,"db"))[0].Value,((NumericUpDown[])Get(form,"db"))[1].Value,((NumericUpDown[])Get(form,"db"))[2].Value,((NumericUpDown[])Get(form,"db"))[3].Value);
            if(((DarkComboBox)Get(form,"rate")).SelectedIndex!=39 || !Sw(form,"linkSof").Checked || !Sw(form,"lockOn").Checked ||
               !Sw(form,"lock8").Checked || Num(form,"lead").Value!=44 || !Sw(form,"tracking").Checked ||
               !Sw(form,"direct").Checked || !Sw(form,"abs").Checked || ((DarkComboBox)Get(form,"profile")).SelectedIndex!=2 ||
               Sw(form,"usbEnable").Checked!=true || Num(form,"usbLead").Value!=77 ||
               Num(form,"dz").Value!=5 || Num(form,"sm").Value!=7 || Sw(form,"downB").Checked ||
               (int)Get(form,"chosen")!=4)
                throw new Exception("theme rebuild lost drafts");
            for(int i=0;i<4;i++)if(((NumericUpDown[])Get(form,"db"))[i].Value!=10+i*10)
                throw new Exception("debounce draft lost");
            Console.WriteLine("theme draft preserved");

            var state=new Orcus.State {
                Firmware="ZERO  β10",Current="x",Stored="x",Timing="原厂时序",Motion="Thread",
                Phase="关闭",Link="关闭",Zero=true,Live=true,Supported=true,Beta5=true,Beta6=true,Beta7=true,Beta8=true,Beta9=true,Beta10=true,
                Values=new Orcus.Settings(),Debounce=new byte[][]{new byte[5],new byte[5],new byte[5]},
                Record=null,Sensor=null,Usb=null
            };
            Set(form,"device",state);
            Set(form,"stale",false);
            Call(form,"Render");
            Func<Orcus,Orcus.State> fail=o=>{throw new IOException("simulated post-read failure");};
            typeof(MainForm).GetMethod("Request",BindingFlags.Instance|BindingFlags.NonPublic)
                .Invoke(form,new object[]{-1,false,false,fail,-1,false});
            for(int i=0;i<400 && (bool)Get(form,"busy");i++){Application.DoEvents();Thread.Sleep(10);}
            if((bool)Get(form,"busy"))throw new Exception("request did not complete");
            if(!ReferenceEquals(Get(form,"device"),state))throw new Exception("failed request cleared device");
            if(!(bool)Get(form,"stale"))throw new Exception("failed request did not mark stale");
            if(((Button)Get(form,"apply")).Enabled)throw new Exception("write enabled after failure");
            Console.WriteLine("failed request keeps state and blocks writes");
            return 0;
        } finally { form.Dispose(); }
    }
}
