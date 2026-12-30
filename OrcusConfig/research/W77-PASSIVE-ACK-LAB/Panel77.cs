using System;
using System.Drawing;
using System.Windows.Forms;
using System.Threading.Tasks;
namespace OrcusConfig {
 internal sealed class Panel77:Form {
  readonly Button read,arm,stop;readonly TextBox info;
  internal Panel77(){Text="ORCUS W77 / Crystal R29 - Passive ACK diagnostics";ClientSize=new Size(740,360);StartPosition=FormStartPosition.CenterScreen;Font=new Font("Microsoft YaHei UI",10);BackColor=Color.FromArgb(18,25,35);ForeColor=Color.White;
   Controls.Add(new Label{Text="W77 / R29  Passive radio feedback diagnosis",Location=new Point(20,16),Size=new Size(700,32),Font=new Font(Font,FontStyle.Bold),ForeColor=Color.Turquoise});
   Controls.Add(new Label{Text="Read-only mouse counters. Bounded receiver test: 255 samples. No wireless timer writes.",Location=new Point(20,50),Size=new Size(700,40)});
   read=new Button{Text="Read",Location=new Point(20,95),Size=new Size(220,40)};arm=new Button{Text="Start bounded test",Location=new Point(260,95),Size=new Size(220,40)};stop=new Button{Text="Stop / read",Location=new Point(500,95),Size=new Size(220,40)};Controls.AddRange(new Control[]{read,arm,stop});
   info=new TextBox{Multiline=true,ReadOnly=true,Location=new Point(20,150),Size=new Size(700,184),BackColor=Color.FromArgb(32,46,58),ForeColor=Color.White,Font=new Font("Consolas",10),Text="Waiting for W77 mouse + R29 receiver."};Controls.Add(info);
   read.Click+=async(s,e)=>await Work("read");arm.Click+=async(s,e)=>await Work("arm");stop.Click+=async(s,e)=>await Work("stop");}
  async Task Work(string a){read.Enabled=arm.Enabled=stop.Enabled=false;try{info.Text=await Task.Run(()=>Read77.Run(a));}catch(Exception e){info.Text=e.Message;}finally{read.Enabled=arm.Enabled=stop.Enabled=true;}}
  [STAThread] static void Main(string[] args){Application.EnableVisualStyles();using(var f=new Panel77()){if(args.Length==1&&args[0]=="--preview-offline"){f.ShowInTaskbar=false;f.StartPosition=FormStartPosition.Manual;f.Location=new Point(-30000,-30000);f.Show();using(var b=new Bitmap(f.Width,f.Height)){f.DrawToBitmap(b,new Rectangle(Point.Empty,f.Size));b.Save("panel77.png");}return;}Application.Run(f);}}
 }
}