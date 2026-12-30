using System;
using System.IO;
using System.Linq;
using System.Drawing;
using System.Text;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;
using System.Collections.Generic;
using System.Security.Cryptography;
namespace OrcusConfig {
internal partial class Orcus {
 internal static byte[] Request72(uint nonce,string action){
  if(nonce==0)throw new ArgumentException();
  byte cmd=action=="stats"?(byte)0x96:(byte)0x16;
  if(action!="stats"&&action!="arm"&&action!="stop")throw new ArgumentException(); byte magic=action=="stats"?(byte)0x48:action=="arm"?(byte)0x49:(byte)0x4a;
  var q=new byte[65];q[4]=8;q[5]=1;q[6]=cmd;q[8]=0x72; Array.Copy(BitConverter.GetBytes(nonce),0,q,9,4);q[13]=magic;q[14]=0x72;return q;
 }
 internal static Snapshot72 Decode72(byte[] a,uint nonce,string action){
  if(a==null||a.Length!=65||a[0]!=0||nonce==0)throw new IOException("HID 帧格式不符");
  var q=Request72(nonce,action);
  if(a[5]!=1||a[6]!=q[6])return null;
  if((a[1]!=0xa1&&a[1]!=2)||a[3]!=0||a[4]!=(action=="stats"?58:10)||a[7]!=0||a[8]!=0x72||
     BitConverter.ToUInt32(a,9)!=nonce||a[13]!=q[13]||a[14]!=0x72||a[15]!=72||a[16]!=1)
    throw new IOException("未确认 W72 响应；设备忙、拒绝或版本不符。不会自动重复命令。");
  var w=new uint[12];if(action=="stats"){
   Buffer.BlockCopy(a,17,w,0,48);
   if(w[5]>16384||w[6]!=0&&(w[6]<121||w[6]>129)||w[7]>7||w[8]>4||w[2]>124||w[4]!=0&&w[4]!=115&&(w[4]<121||w[4]>129)||(w[11]>>16)!=0&&((w[10]>>16)>(w[10]&65535)||(w[10]&65535)>(w[11]&65535)||(w[11]&65535)>124))throw new IOException("时序字段异常");
  }
  return new Snapshot72{W=w,Action=action,Raw=BitConverter.ToString(a).Replace("-",""),Utc=DateTime.UtcNow.ToString("o")};
 }
 internal Snapshot72 Once72(string action){
#if EMULATE
  throw new Exception("offline only");
#else
  if(ViaReceiver)throw new IOException("仅支持有线直连");
  uint n=0;using(var rng=RandomNumberGenerator.Create()){var b=new byte[4];while(n==0){rng.GetBytes(b);n=BitConverter.ToUInt32(b,0);}}
  var q=Request72(n,action);Check(HidD_SetFeature(handle,q,65),"命令发送失败");
  for(int i=0;i<8;i++){Thread.Sleep(30);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"读取失败");var s=Decode72(a,n,action);if(s!=null)return s;}
  throw new IOException("响应超时；不重复ARM");
#endif
 }
}
internal class Snapshot72 {
 internal uint[] W;internal string Raw,Utc,Action;
 internal bool Idle{get{return W[5]==0&&W[6]==0;}}
 internal string Describe(){
  var w=W;string[] states={"关闭","待SOF","运行","归位","原厂接管","迟到","模式保护","参考过期"};
  string spi=(w[11]>>16)==0?"未取得":String.Format("{0} / {1} / {2} µs",(w[10]>>16),(w[10]&65535),(w[11]&65535));
  return String.Format("控制状态: {0}    剩余租期 {1} ticks    比较器所有权 {2} µs\n\n"+
   "Timer软件相位最近 {3} µs  |  有效参考 {4}    SOF记录 {5}\n"+
   "最后写入比较值 {6} µs    比较值变化次数 {7}\n"+
   "SPI相位 最小/最近/最大: {8}，有效 {9}，拒绝 {10}\n原厂默认115µs；允许121–129µs；目标75µs。\n\n"+
   "只有有线8K且资源守卫通过才允许试验。超时或停止恢复原厂比较值；不修改曝光寄存器。",
   states[w[7]],w[5],w[6],w[2],w[1],w[9],w[4],w[0],spi,w[11]>>16,w[3]);
 }
}
internal class Panel72:Form {
 Label data,status;Button read,arm,stop,save; readonly List<string> log=new List<string>();
 Button Make(string name,int x,int w,EventHandler f){var b=new Button{Text=name,Location=new Point(x,96),Size=new Size(w,38)};b.Click+=f;Controls.Add(b);return b;}
 internal Panel72(){
  Text="ORCUS W72 / R27 有线软件相位试验";ClientSize=new Size(820,450);Font=new Font("Microsoft YaHei UI",10);StartPosition=FormStartPosition.CenterScreen;
  BackColor=Color.FromArgb(19,26,36);ForeColor=Color.White;
  Controls.Add(new Label{Text="ORCUS  /  W72  +  R27",Location=new Point(26,18),Size=new Size(750,30),ForeColor=Color.Turquoise,Font=new Font(Font,FontStyle.Bold)});
  Controls.Add(new Label{Text="默认关闭 · 约2秒可逆有线试验 · 不代表光学 SensorLock",Location=new Point(26,52),Size=new Size(780,30)});
  read=Make("读取状态",26,150,async(s,e)=>await Run("stats"));arm=Make("启动短期试验",192,190,async(s,e)=>await Run("arm"));stop=Make("停止/归位",398,150,async(s,e)=>await Run("stop"));save=Make("导出CSV",565,150,Save);
  data=new Label{Location=new Point(26,154),Size=new Size(768,226),Text="先读取 W72 状态。不要在游戏中启动实验。",BackColor=Color.FromArgb(33,43,56),Padding=new Padding(12),ForeColor=Color.White};Controls.Add(data);
  status=new Label{Location=new Point(26,393),Size=new Size(768,34),ForeColor=Color.Turquoise,Text="等待"};Controls.Add(status);
 }
 async Task Run(string action){
  read.Enabled=arm.Enabled=stop.Enabled=save.Enabled=false;
  try{
   if(action=="arm"&&MessageBox.Show(this,"短期软件PLL会改变原厂定时器周期并自动归位。确认启动？","W72短期实验",MessageBoxButtons.YesNo,MessageBoxIcon.Warning)!=DialogResult.Yes)return;
   Snapshot72 a=await Task.Run(()=>{using(var d=new Orcus(false))return d.Once72(action);});
   log.Add(a.Utc+","+action+","+a.Raw);
   if(action=="stats")data.Text=a.Describe();else{data.Text="已确认"+action+"请求，等待状态；ARM不会重复。";Thread.Sleep(60);var b=await Task.Run(()=>{using(var d=new Orcus(false))return d.Once72("stats");});log.Add(b.Utc+",stats,"+b.Raw);data.Text=b.Describe();}
   status.Text="W72 应答已校验";
  }catch(Exception ex){status.Text=ex.Message+"；若已ARM，租期仍将归位。";}
  finally{read.Enabled=arm.Enabled=stop.Enabled=save.Enabled=true;}
 }
 void Save(object sender,EventArgs e){using(var d=new SaveFileDialog{FileName="W72-"+DateTime.Now.ToString("yyyyMMdd-HHmmss")+".csv",Filter="CSV|*.csv"})if(d.ShowDialog()==DialogResult.OK)File.WriteAllLines(d.FileName,new[]{"host_utc,page,report_hex"}.Concat(log),Encoding.UTF8);}
 [STAThread] static void Main(string[] args){Application.EnableVisualStyles();using(var f=new Panel72()){if(args.Length==1&&args[0]=="--preview-offline"){f.ShowInTaskbar=false;f.StartPosition=FormStartPosition.Manual;f.Location=new Point(-30000,-30000);f.Show();using(var b=new Bitmap(f.Width,f.Height)){f.DrawToBitmap(b,new Rectangle(Point.Empty,f.Size));b.Save("panel.png");}return;}Application.Run(f);}}
}
}
