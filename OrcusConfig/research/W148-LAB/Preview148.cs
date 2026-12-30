using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.Reflection;
using System.Windows.Forms;
internal static class Preview148 {
 static void Handles(Control c){IntPtr h=c.Handle;var cb=c as ComboBox;if(cb!=null)Console.WriteLine(cb.SelectedIndex+" / "+cb.Text+" / items "+cb.Items.Count);foreach(Control x in c.Controls)Handles(x);c.PerformLayout();}
 [STAThread] static void Main(){
  Application.EnableVisualStyles();
  Application.SetCompatibleTextRenderingDefault(false);
  var a=Assembly.LoadFrom("OrcusWheel148.exe");
  var typ=a.GetType("OrcusMonitor119.WheelCheck148",true);
  foreach(var sz in new[]{new Size(900,700),new Size(730,570)}){
   using(var f=(Form)Activator.CreateInstance(typ,true)){
    // Deliberately nonshown form. No Start action and no input registration.
    f.ClientSize=sz;Handles(f);f.PerformLayout();
    using(var b=new Bitmap(f.Width,f.Height)){
     f.DrawToBitmap(b,new Rectangle(Point.Empty,b.Size));
     b.Save("offline-"+sz.Width+".png",ImageFormat.Png);
    }
   }
  }
 }
}
