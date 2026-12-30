using System;
using System.IO;
using System.Linq;
using System.Threading;
using System.Security.Cryptography;
using System.Windows.Forms;
using System.Drawing;
using System.Threading.Tasks;
namespace OrcusConfig {
 internal class R28Snapshot {
  internal byte Phase,Count;
  internal string Raw;
  internal bool Active {get{return (Phase&128)!=0;}}
  internal int Last {get{return Phase&127;}}
  public override string ToString(){return String.Format("诊断：{0}   有效相位样本：{1}/255\r\n最近 ADDRESS 相位：{2}\r\n仅软件 SOF 时间戳与原厂射频计时器的估计，不控制相位。",Active?"采集中":"关闭",Count,Count==0?"无":Last+" µs");}
 }
 internal partial class Orcus {
  internal static byte[] Request28(byte action,uint nonce){
   if(action>2||nonce==0)throw new ArgumentException();
   byte[] q=new byte[65];q[4]=7;q[6]=0xf7;q[7]=0x52;q[8]=0x28;q[9]=action;Array.Copy(BitConverter.GetBytes(nonce),0,q,10,4);return q;
  }
  internal static R28Snapshot Decode28(byte[] a,byte action,uint nonce){
   var q=Request28(action,nonce);
   if(a==null||a.Length!=65||a[0]!=0)throw new IOException("报文长度");
   if(a[5]!=0||a[6]!=0xf7)return null;
   if((a[1]!=0xa1&&a[1]!=2)||a[2]!=0||a[3]!=0||a[4]!=9||!a.Skip(7).Take(7).SequenceEqual(q.Skip(7).Take(7)))throw new IOException("R28 版本或 nonce 无效，不重复写入");
   var r=new R28Snapshot{Phase=a[14],Count=a[15],Raw=BitConverter.ToString(a).Replace("-","")};
   if(r.Count>0&&r.Last>124||r.Count==255&&r.Active||r.Count==0&&r.Last!=0&&r.Last!=127||r.Count==0&&r.Active&&r.Last!=127)throw new IOException("R28 相位状态非法");
   if(action==1&&(!r.Active||r.Count!=0||r.Last!=127)||action==2&&r.Active)throw new IOException("诊断应答异常，不重复命令");return r;
  }
  internal R28Snapshot Once28(byte action){
#if EMULATE
   throw new Exception("offline only");
#else
   if(!ViaReceiver)throw new IOException("仅 Crystal 8K 接收器");
   uint n=0;using(var rng=RandomNumberGenerator.Create()){var b=new byte[4];while(n==0){rng.GetBytes(b);n=BitConverter.ToUInt32(b,0);}}
   var q=Request28(action,n);Check(HidD_SetFeature(handle,q,65),"R28 本机命令发送失败");
   for(int i=0;i<8;i++){Thread.Sleep(30);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"R28 状态读取失败");var s=Decode28(a,action,n);if(s!=null)return s;}
   throw new IOException("超时；不重复命令");
#endif
  }
 }
 internal static class ReadR28 {
  static int Main(string[] args){try{
   if(args.Length!=1)throw new Exception("read | arm | stop");
   byte op;if(args[0]=="read")op=0;else if(args[0]=="arm")op=1;else if(args[0]=="stop")op=2;else throw new ArgumentException();
   using(var d=new Orcus(true)){
    var before=d.Once28(0);Console.WriteLine(DateTime.UtcNow.ToString("o")+",read,"+before.Raw);if(op==1&&before.Active)throw new IOException("已启用，不重复 ARM");
    if(op==1||op==2&&before.Active){var a=d.Once28(op);Console.WriteLine(DateTime.UtcNow.ToString("o")+","+op+","+a.Raw);}
    var after=d.Once28(0);Console.WriteLine(DateTime.UtcNow.ToString("o")+",read,"+after.Raw);Console.Error.WriteLine("ACTIVE="+after.Active+" COUNT="+after.Count+" LAST="+after.Last);if(op==2&&after.Active)throw new IOException("STOP 未确认");return 0;
   }
  }catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}}
 }
 internal class Panel28:Form {
  readonly Label data;readonly Button read,arm,stop;readonly Label status;
  internal Panel28(){
   Text="Crystal 8K R28 接收器本机诊断";ClientSize=new Size(680,320);StartPosition=FormStartPosition.CenterScreen;Font=new Font("Microsoft YaHei UI",10);BackColor=Color.FromArgb(19,26,36);ForeColor=Color.White;
   Controls.Add(new Label{Text="R28 / 接收器本机相位诊断（默认关闭）",Location=new Point(24,20),Size=new Size(632,38),ForeColor=Color.Turquoise,Font=new Font(Font,FontStyle.Bold)});
   read=new Button{Text="读取接收器状态",Location=new Point(24,65),Size=new Size(200,40)};arm=new Button{Text="启动 255 样本采集",Location=new Point(240,65),Size=new Size(200,40)};stop=new Button{Text="停止采集",Location=new Point(456,65),Size=new Size(200,40)};Controls.AddRange(new Control[]{read,arm,stop});
   data=new Label{Text="仅连接 Crystal 8K 接收器。鼠标保持无线，不需要拔插接收器。",Location=new Point(24,126),Size=new Size(632,128),Padding=new Padding(12),BackColor=Color.FromArgb(33,43,56)};Controls.Add(data);
   status=new Label{Text="等待",Location=new Point(24,272),Size=new Size(632,32),ForeColor=Color.Turquoise};Controls.Add(status);
   read.Click+=async(s,e)=>await Run(0);arm.Click+=async(s,e)=>await Run(1);stop.Click+=async(s,e)=>await Run(2);
  }
  async Task Run(byte op){read.Enabled=arm.Enabled=stop.Enabled=false;try{
   var result=await Task.Run(()=>{using(var d=new Orcus(true)){var a=d.Once28(0);if(op==1&&a.Active)throw new IOException("已启用，不重复 ARM");if(op==1||op==2&&a.Active)d.Once28(op);return d.Once28(0);}});
   data.Text=result.ToString();status.Text="接收器本机 nonce 已验证";
  }catch(Exception e){status.Text=e.Message;}finally{read.Enabled=arm.Enabled=stop.Enabled=true;}}
  [STAThread] static void Main(string[] args){Application.EnableVisualStyles();using(var f=new Panel28()){if(args.Length==1&&args[0]=="--preview-offline"){f.ShowInTaskbar=false;f.StartPosition=FormStartPosition.Manual;f.Location=new Point(-30000,-30000);f.Show();using(var b=new Bitmap(f.Width,f.Height)){f.DrawToBitmap(b,new Rectangle(Point.Empty,f.Size));b.Save("panel.png");}return;}Application.Run(f);}}
 }
 internal static class Check28 {
  static void Main(){
   const uint n=0x12345678;
   for(byte op=0;op<3;op++){
    var q=Orcus.Request28(op,n);var a=(byte[])q.Clone();a[1]=0xa1;a[4]=9;a[14]=(byte)(op==1?255:127);
    if(Orcus.Decode28(a,op,n)==null)throw new Exception("decode failed");
    foreach(int k in new[]{0,1,2,3,4,7,8,9,10,11,12,13}){var b=(byte[])a.Clone();b[k]^=128;try{Orcus.Decode28(b,op,n);throw new Exception("invalid accepted");}catch(IOException){}}
   }
   var p=Orcus.Request28(0,n);p[1]=0xa1;p[4]=9;p[14]=124;p[15]=255;var s=Orcus.Decode28(p,0,n);if(s.Active||s.Last!=124||s.Count!=255)throw new Exception("stats");Console.WriteLine("PASS R28 nonce/wire/phase bounds");
  }
 }
}

