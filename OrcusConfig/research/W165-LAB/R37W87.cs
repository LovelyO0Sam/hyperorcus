using System;
using System.IO;
using System.Linq;
using System.Threading;
using System.Security.Cryptography;
using System.Windows.Forms;
using System.Drawing;
using System.Threading.Tasks;
namespace OrcusConfig {
 internal class R38Snapshot {
  internal byte Phase,Count;
  internal string Raw;
  internal bool Active {get{return (Phase&128)!=0;}}
  internal int Last {get{return Phase&127;}}
  public override string ToString(){return String.Format("诊断：{0}   有效相位样本：{1}/255\r\n最近 ADDRESS 相位：{2}\r\n软件 SOF/射频相位估计；仅 W165 接收反馈后进行有限微秒校正。",Active?"采集中":"关闭",Count,Last==127?"期限结束或参考失效":Count==0?"无":Last+" µs");}
 }
 internal partial class Orcus {
  internal static byte[] Request29(byte action,uint nonce){
   if(action>2||nonce==0)throw new ArgumentException();
   byte[] q=new byte[65];q[4]=7;q[6]=0xf7;q[7]=0x52;q[8]=0x38;q[9]=action;Array.Copy(BitConverter.GetBytes(nonce),0,q,10,4);return q;
  }
  internal static R38Snapshot Decode29(byte[] a,byte action,uint nonce){
   var q=Request29(action,nonce);
   if(a==null||a.Length!=65||a[0]!=0)throw new IOException("报文长度");
   if(a[5]!=0||a[6]!=0xf7)return null;
   if((a[1]!=0xa1&&a[1]!=2)||a[2]!=0||a[3]!=0||a[4]!=9||!a.Skip(7).Take(7).SequenceEqual(q.Skip(7).Take(7)))throw new IOException("R38 版本或 nonce 无效，不重复写入");
   var r=new R38Snapshot{Phase=a[14],Count=a[15],Raw=BitConverter.ToString(a).Replace("-","")};
   if(r.Count>0&&r.Last>124&&(r.Active||r.Last!=127)||r.Count==255&&r.Active||r.Count==0&&r.Last!=0&&r.Last!=127||r.Count==0&&r.Active&&r.Last!=127)throw new IOException("R38 相位状态非法");
   if(action==1&&(!r.Active||r.Count!=0||r.Last!=127)||action==2&&r.Active)throw new IOException("诊断应答异常，不重复命令");return r;
  }
  internal static byte[] MouseRequest76(uint n){
  if(n==0)throw new ArgumentException();var q=new byte[65];q[3]=2;q[4]=8;q[5]=1;q[6]=0x96;q[8]=0x76;Array.Copy(BitConverter.GetBytes(n),0,q,9,4);q[13]=0x50;q[14]=0x6d;return q;
 }
 internal static uint[] MouseDecode76(byte[] a,uint n){
  var q=MouseRequest76(n);if(a==null||a.Length!=65||a[0]!=0)throw new IOException("鼠标中继报文长度异常");
  if(a[5]!=1||a[6]!=0x96)return null;
  if((a[1]!=0xa1&&a[1]!=2)||a[3]!=2||a[4]!=18||a[7]!=0||a[8]!=0x76||!a.Skip(9).Take(6).SequenceEqual(q.Skip(9).Take(6))||a[15]!=101||a[16]!=1)throw new IOException("W165 无线只读统计未通过 nonce/版本核验");
  var count=BitConverter.ToUInt32(a,17);var restore=BitConverter.ToUInt32(a,21);
  if(count>8||restore>count)throw new IOException("鼠标校正计数异常");
  return new uint[]{count,restore};
 }
 internal uint[] MouseRead76(){
#if EMULATE
  throw new Exception("offline only");
#else
  if(!ViaReceiver)throw new IOException("仅接收器无线中继");
  uint n=0;using(var rng=RandomNumberGenerator.Create()){var b=new byte[4];while(n==0){rng.GetBytes(b);n=BitConverter.ToUInt32(b,0);}}
  var q=MouseRequest76(n);Check(HidD_SetFeature(handle,q,65),"W165 无线只读查询发送失败");
  for(int i=0;i<32;i++){Thread.Sleep(20);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"无线统计读取失败");var s=MouseDecode76(a,n);if(s!=null)return s;}
  throw new IOException("W165 无线只读查询超时；不开启闭环");
#endif
 }
 internal R38Snapshot Once29(byte action){
#if EMULATE
   throw new Exception("offline only");
#else
   if(!ViaReceiver)throw new IOException("仅 Crystal 8K 接收器");
   uint n=0;using(var rng=RandomNumberGenerator.Create()){var b=new byte[4];while(n==0){rng.GetBytes(b);n=BitConverter.ToUInt32(b,0);}}
   var q=Request29(action,n);Check(HidD_SetFeature(handle,q,65),"R38 本机命令发送失败");
   for(int i=0;i<8;i++){Thread.Sleep(30);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"R38 状态读取失败");var s=Decode29(a,action,n);if(s!=null)return s;}
   throw new IOException("超时；不重复命令");
#endif
  }
 }
 internal static class ReadR38 {
  static int Main(string[] args){try{
   if(args.Length!=1)throw new Exception("read | arm | stop | mouse-read");if(args[0]=="mouse-read"){using(var m=new Orcus(true)){var a=m.MouseRead76();Console.WriteLine("CORRECTIONS="+a[0]+" RESTORES="+a[1]);return 0;}}
   byte op;if(args[0]=="read")op=0;else if(args[0]=="arm")op=1;else if(args[0]=="stop")op=2;else throw new ArgumentException();
   using(var d=new Orcus(true)){
    var before=d.Once29(0);Console.WriteLine(DateTime.UtcNow.ToString("o")+",read,"+before.Raw);if(op==1&&before.Active)throw new IOException("已启用，不重复 ARM");
    if(op==1){var ms=d.MouseRead76();if(ms[0]!=ms[1]||ms[0]>=8)throw new IOException("鼠标仍有未恢复校正");Console.Error.WriteLine("W165 preflight CORRECTIONS="+ms[0]+" RESTORES="+ms[1]);}if(op==1||op==2&&before.Active){var a=d.Once29(op);Console.WriteLine(DateTime.UtcNow.ToString("o")+","+op+","+a.Raw);}
    var after=d.Once29(0);Console.WriteLine(DateTime.UtcNow.ToString("o")+",read,"+after.Raw);Console.Error.WriteLine("ACTIVE="+after.Active+" COUNT="+after.Count+" LAST="+after.Last);if(op==2&&after.Active)throw new IOException("STOP 未确认");return 0;
   }
  }catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}}
 }
 internal class Panel29:Form {
  readonly Label data;readonly Button read,arm,stop;readonly Label status;
  internal Panel29(){
   Text="Crystal 8K R38 接收器无线闭环实验";ClientSize=new Size(680,320);StartPosition=FormStartPosition.CenterScreen;Font=new Font("Microsoft YaHei UI",10);BackColor=Color.FromArgb(19,26,36);ForeColor=Color.White;
   Controls.Add(new Label{Text="R38 / 无线软件相位闭环（默认关闭）",Location=new Point(24,20),Size=new Size(632,38),ForeColor=Color.Turquoise,Font=new Font(Font,FontStyle.Bold)});
   read=new Button{Text="读取接收器状态",Location=new Point(24,65),Size=new Size(200,40)};arm=new Button{Text="启动有限闭环实验",Location=new Point(240,65),Size=new Size(200,40)};stop=new Button{Text="停止反馈",Location=new Point(456,65),Size=new Size(200,40)};Controls.AddRange(new Control[]{read,arm,stop});
   data=new Label{Text="W165 / R38 双时间戳试验。双向单槽 ±1 µs，最多 8 次；最近 SOF 低八位回绕后停止。未验证曝光相位。",Location=new Point(24,126),Size=new Size(632,128),Padding=new Padding(12),BackColor=Color.FromArgb(33,43,56)};Controls.Add(data);
   status=new Label{Text="等待",Location=new Point(24,272),Size=new Size(632,32),ForeColor=Color.Turquoise};Controls.Add(status);
   read.Click+=async(s,e)=>await Run(0);arm.Click+=async(s,e)=>await Run(1);stop.Click+=async(s,e)=>await Run(2);
  }
  async Task Run(byte op){if(op==1&&MessageBox.Show(this,"发送扩展 ACK，并允许 W165 改变无线时隙。未实机验证，确认启动？","R38 试验",MessageBoxButtons.YesNo,MessageBoxIcon.Warning)!=DialogResult.Yes)return;read.Enabled=arm.Enabled=stop.Enabled=false;try{
   var result=await Task.Run(()=>{using(var d=new Orcus(true)){var a=d.Once29(0);if(op==1&&a.Active)throw new IOException("已启用，不重复 ARM");if(op==1){var ms=d.MouseRead76();if(ms[0]!=ms[1]||ms[0]>=8)throw new IOException("鼠标仍有未恢复校正");}if(op==1||op==2&&a.Active)d.Once29(op);return d.Once29(0);}});
   data.Text=result.ToString();status.Text="接收器本机 nonce 已验证";
  }catch(Exception e){status.Text=e.Message;}finally{read.Enabled=arm.Enabled=stop.Enabled=true;}}
  [STAThread] static void Main(string[] args){Application.EnableVisualStyles();using(var f=new Panel29()){if(args.Length==1&&args[0]=="--preview-offline"){f.ShowInTaskbar=false;f.StartPosition=FormStartPosition.Manual;f.Location=new Point(-30000,-30000);f.Show();using(var b=new Bitmap(f.Width,f.Height)){f.DrawToBitmap(b,new Rectangle(Point.Empty,f.Size));b.Save("panel34.png");}return;}Application.Run(f);}}
 }
 internal static class Check29 {
  static void Main(){
   const uint n=0x12345684;
   for(byte op=0;op<3;op++){
    var q=Orcus.Request29(op,n);var a=(byte[])q.Clone();a[1]=0xa1;a[4]=9;a[14]=(byte)(op==1?255:127);
    if(Orcus.Decode29(a,op,n)==null)throw new Exception("decode failed");
    foreach(int k in new[]{0,1,2,3,4,7,8,9,10,11,12,13}){var b=(byte[])a.Clone();b[k]^=128;try{Orcus.Decode29(b,op,n);throw new Exception("invalid accepted");}catch(IOException){}}
   }
   var p=Orcus.Request29(0,n);p[1]=0xa1;p[4]=9;p[14]=124;p[15]=255;var s=Orcus.Decode29(p,0,n);if(s.Active||s.Last!=124||s.Count!=255)throw new Exception("stats");var m=Orcus.MouseRequest76(n);m[1]=0xa1;m[4]=18;m[15]=101;m[16]=1;m[17]=2;m[21]=2;var counts=Orcus.MouseDecode76(m,n);if(counts[0]!=2||counts[1]!=2)throw new Exception("mouse relay stats");var expired=(byte[])p.Clone();expired[14]=127;expired[15]=7;if(Orcus.Decode29(expired,0,n).Active)throw new Exception("expired");Console.WriteLine("PASS R38 nonce/wire/phase bounds, expiry sentinel and W165 relay read");
  }
 }
}


