// UI-only regression harness. Compiles against exact original W148 or patched UI.
// A completed aggregate fixture is supplied to the nonshown control tree.
// No StartRound, hardware registration, device query or real UI presentation.
using System;
using System.Reflection;
using System.Windows.Forms;

namespace OrcusMonitor119 {
 internal static class QualityProbe {
  const BindingFlags Private=BindingFlags.Instance|BindingFlags.NonPublic;
  static int n;
  static T Field<T>(WheelCheck148 f,string key){return (T)typeof(WheelCheck148).GetField(key,Private).GetValue(f);}
  static void Set(WheelCheck148 f,string key,object value){typeof(WheelCheck148).GetField(key,Private).SetValue(f,value);}
  static void Call(WheelCheck148 f,string method,params object[] args){
   typeof(WheelCheck148).GetMethod(method,Private).Invoke(f,args);
  }
  static void Click(Button b){
   // Invoke the actual installed click event handler without presenting a form.
   typeof(Button).GetMethod("OnClick",Private).Invoke(b,new object[]{EventArgs.Empty});
  }
  static void Check(bool yes,string what){
   if(!yes)throw new InvalidOperationException("FAIL: "+what);
   n++;Console.WriteLine("PASS "+what);
  }
  static WheelResult Fixture(){
   var totals=new WheelTotals();
   totals.Add(new ClockStamp(1),new WheelSample(false,true,false,240));
   return new WheelResult(new WheelPlan(false,false,true,2,120,false,ReferenceKind.Manual,Protocol.W134),totals);
  }
  static void LegacyRef(WheelCheck148 f){
   Set(f,"pending",Fixture());
   var field=typeof(WheelCheck148).GetField("state",Private);
   field.SetValue(f,Enum.Parse(field.FieldType,"Reference"));
   Field<NumericUpDown>(f,"actual").Value=0;
   Field<TextBox>(f,"result").Text="fixture: current count hidden";
   Call(f,"SetControls");
  }
  static void FixedRef(WheelCheck148 f){Call(f,"EnterReference",Fixture());}
  static string Result(WheelCheck148 f){return Field<TextBox>(f,"result").Text;}
  static void Legacy(){
   using(var f=new WheelCheck148()){
    LegacyRef(f);
    Check(Field<NumericUpDown>(f,"actual").Value==0 && Field<Button>(f,"confirm").Enabled,"legacy reference default 0 enabled without entering a value");
    Click(Field<Button>(f,"confirm"));
    Check(Result(f).Contains("独立实数 0 格") && Field<WheelResult>(f,"pending")==null,"legacy original click publishes unentered zero as user count");
   }
   using(var f=new WheelCheck148()){
    var cal=Field<CheckBox>(f,"calibrated");
    cal.Checked=true;
    Field<NumericUpDown>(f,"units").Value=240;
    Check(cal.Checked,"legacy independently calibrated checkbox survives unit change");
    Field<ComboBox>(f,"device").SelectedIndex=1;
    Check(cal.Checked,"legacy independently calibrated checkbox survives source change");
   }
  }
  static void Fixed(){
   using(var f=new WheelCheck148()){
    var box=Field<TextBox>(f,"actual");var confirm=Field<Button>(f,"confirm");
    var summary=Field<Button>(f,"withoutReference");
    box.Text="5"; // stale previous draft; same production enter transition must clear it
    FixedRef(f);
    Check(box.Text=="" && box.Enabled && !confirm.Enabled && summary.Enabled && !Result(f).Contains("240"),"reference transition resets old draft to blank and hides aggregate");
    Click(confirm);
    Check(Field<WheelResult>(f,"pending")!=null && !Result(f).Contains("240"),"direct blank click cannot publish");
    foreach(string bad in new[]{"-1","1.5","1001","abc"," ","10001"}){
     box.Text=bad;Click(confirm);
     Check(!confirm.Enabled && Field<WheelResult>(f,"pending")!=null && !Result(f).Contains("240"),"reject invalid explicit count "+(bad==" "?"space":bad));
    }
    box.Text="0";
    Check(confirm.Enabled,"explicit zero is selectable");
    Click(confirm);
    Check(Result(f).Contains("独立实数 0 格") && Result(f).Contains("无法评价"),"explicit zero is labeled and not evaluated");
    FixedRef(f);box.Text="1000";Check(confirm.Enabled,"upper count boundary valid");
    box.Text="2";Click(confirm);
    Check(Result(f).Contains("独立实数 2 格")&&Result(f).Contains("正向 +240 单位")&&Field<WheelResult>(f,"pending")==null,"explicit measured count shows original aggregate");
    FixedRef(f);
    Click(summary);
    Check(Result(f).Contains("未提供独立刻度数")&&!Result(f).Contains("独立实数 0 格"),"no-reference entry remains distinct from zero");
   }
   using(var f=new WheelCheck148()){
    var cal=Field<CheckBox>(f,"calibrated");
    var units=Field<NumericUpDown>(f,"units");
    var source=Field<ComboBox>(f,"device");
    cal.Checked=true;
    Field<ComboBox>(f,"condition").SelectedIndex=1;
    Check(cal.Checked,"same source/unit different trial condition preserves declaration");
    units.Value=240;
    Check(!cal.Checked,"changing units revokes prior declaration");
    cal.Checked=true;
    source.SelectedIndex=1;
    Check(!cal.Checked,"changing source revokes prior declaration");
    cal.Checked=true;
    units.Value=120;
    Check(!cal.Checked,"editing back to former units still requires renewed declaration");
    cal.Checked=true;
    Check(cal.Checked,"explicit renewed declaration possible");
   }
  }
  internal static void Run(bool before){
   n=0;if(before)Legacy();else Fixed();
   Console.WriteLine("PASS "+n+(before?" legacy reproduction checks":" focused fixed UI checks")+"; no device/Raw Input calls; nonshown form");
  }
  [STAThread] static int Main(string[] args){
   try{if(args.Length!=1||args[0]!="--before")return 2;Run(true);return 0;}
   catch(Exception e){Console.Error.WriteLine(e.ToString());return 1;}
  }
 }
}
