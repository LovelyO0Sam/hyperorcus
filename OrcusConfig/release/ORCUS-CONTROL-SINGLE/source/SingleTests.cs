using System;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Drawing;
using System.Runtime.InteropServices;
using System.Security.Cryptography;
using System.Collections.Generic;
using System.Windows.Forms;

namespace OrcusFactory140 {
internal static class SingleTests {
    static int count;
    static void C(bool ok,string note){if(!ok)throw new Exception("Single EXE: "+note);count++;}
    static object Get(object o,string n){return o.GetType().GetField(n,BindingFlags.Instance|BindingFlags.NonPublic).GetValue(o);}
    static void Set(object o,string n,object v){o.GetType().GetField(n,BindingFlags.Instance|BindingFlags.NonPublic).SetValue(o,v);}
    static void Load(FactoryForm f){f.GetType().GetMethod("LoadState",BindingFlags.Instance|BindingFlags.NonPublic).Invoke(f,null);}
    [DllImport("shcore.dll")]static extern int GetProcessDpiAwareness(IntPtr process,out int awareness);
    static void Embedded(){
        var expected=new Dictionary<string,string>{
            {"W112-mock.bin","ab20e9024f97427ffa44aeb3fa5945b099ecc97e005d18b1f94f06f235590741"},
            {"W118-mock.bin","d5f27569be8231989d638106be8df3655349502e6733beaf77f43d68d19bff6b"},
            {"W127-mock.bin","a85dbb52b47fa41463f405ff1cc825e38f0099d2ff7b19f2726fb3bc6ff94327"},
            {"W131-mock.bin","97871ef4e0aaa5c2916378c027aedf575fa1ff38287bf0e3580146e7fa6921b5"},
            {"W134-mock.bin","d439e12c3264821a811aee73198f374994ef7d867a6d0b73c1e6556664e80353"}
        };
        var asm=typeof(SingleTests).Assembly;
        C(asm.GetManifestResourceNames().OrderBy(x=>x).SequenceEqual(expected.Keys.OrderBy(x=>x)),"exact embedded mock fixtures");
        foreach(var f in expected)using(var r=asm.GetManifestResourceStream(f.Key))using(var hash=SHA256.Create()){
            C(r!=null&&r.Length==64,"fixture embedded "+f.Key);
            C(BitConverter.ToString(hash.ComputeHash(r)).Replace("-","").ToLowerInvariant()==f.Value,"fixture exact "+f.Key);
        }
    }
    static void ShowHidden(FactoryForm f){
        f.ShowInTaskbar=false;f.Opacity=0;f.StartPosition=FormStartPosition.Manual;f.Location=new Point(-32000,-32000);
        f.Show();Application.DoEvents();
    }
    static void ChildGeometry(Control parent){
        var visible=parent.Controls.Cast<Control>().Where(c=>c.Visible).ToArray();
        for(int i=0;i<visible.Length;i++){
            var a=visible[i];
            C(a.Left>=0&&a.Top>=0&&a.Right<=parent.ClientSize.Width+2&&a.Bottom<=parent.ClientSize.Height+2,
                "compact child in bounds "+a.GetType().Name+" "+a.Text);
            for(int j=i+1;j<visible.Length;j++){
                var b=visible[j];
                var intersection=Rectangle.Intersect(a.Bounds,b.Bounds);
                C(intersection.Width<=0||intersection.Height<=0,"sibling overlap "+a.Text+" / "+b.Text);
            }
            if(a is Panel)ChildGeometry(a);
        }
    }
    static void StartupChecks(){
        int aware;C(GetProcessDpiAwareness(IntPtr.Zero,out aware)==0&&aware==1,"embedded System-DPI awareness, no sidecar");
        C(!File.Exists(typeof(SingleTests).Assembly.Location+".config"),"cannot rely on exe.config");
        int calls=0;
        using(var f=new FactoryForm(()=>{calls++;throw new Exception("Startup must not open HID");})){
            ShowHidden(f);
            var cv=(Panel)Get(f,"canvas");var vp=(Panel)Get(f,"viewport");
            var apply=(List<Button>)Get(f,"apply");
            C(f.AutoScaleMode==AutoScaleMode.Dpi&&vp.AutoScroll,"DPI scaling with scroll viewport");
            C(f.ClientSize.Width<=cv.Width+5&&f.ClientSize.Height<=cv.Height+5,"compact initial viewport");
            C(apply.All(b=>!b.Enabled)&&!((Button)Get(f,"batteryRead")).Enabled,"all writes and battery read closed before initial explicit GET");
            C(((Button)Get(f,"refresh")).Enabled&&((TextBox)Get(f,"status")).Text.Contains("有线"),"explicit read and wired-only notice");
            C(calls==0,"construction and hidden shown no device access");
            ChildGeometry(cv);
            Set(f,"state",FactoryTests.Fixture());Load(f);Application.DoEvents();
            C(((Button)Get(f,"rateWrite")).Enabled&&((Button)Get(f,"dpiWrite")).Enabled,"valid loaded mock normal controls");
            ChildGeometry(cv);
            C(calls==0,"rendering validated mock state does not access devices");
            f.Hide();
        }
    }
    internal static string Startup(){
        count=0;Embedded();StartupChecks();
        return "PASS SINGLE STARTUP "+count+" assertions: embedded fixture SHA, system DPI manifest, absent config, compact normal form shown off-screen with fake transport only, geometries, no automatic HID.";
    }
    internal static string Run(){return Startup();}
}
}
