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
 internal static byte[] Request75(uint nonce,string action){
  if(nonce==0)throw new ArgumentException();
  byte cmd=(action=="stats"||action=="rfstats")?(byte)0x96:(byte)0x16;
  byte magic;switch(action){case "stats":magic=0x48;break;case "arm":case "arm75":magic=0x49;break;case "stop":magic=0x4a;break;case "arm81":magic=0x4b;break;case "arm87":magic=0x4c;break;case "arm90":magic=0x4d;break;case "soak":magic=0x4e;break;case "play":magic=0x4f;break;case "rfstats":magic=0x50;break;case "rfarm":magic=0x51;break;case "rfstop":magic=0x52;break;default:throw new ArgumentException();}
  var q=new byte[65];q[4]=8;q[5]=1;q[6]=cmd;q[8]=0x75; Array.Copy(BitConverter.GetBytes(nonce),0,q,9,4);q[13]=magic;q[14]=0x75;return q;
 }
 internal static Snapshot75 Decode75(byte[] a,uint nonce,string action){
  if(a==null||a.Length!=65||a[0]!=0||nonce==0)throw new IOException("HID 帧格式不符");
  var q=Request75(nonce,action);
  if(a[5]!=1||a[6]!=q[6])return null;
  if((a[1]!=0xa1&&a[1]!=2)||a[3]!=0||a[4]!=((action=="stats"||action=="rfstats")?58:10)||a[7]!=0||a[8]!=0x75||
     BitConverter.ToUInt32(a,9)!=nonce||a[13]!=q[13]||a[14]!=0x75||a[15]!=75||a[16]!=1)
    throw new IOException("未确认 W75 响应；设备忙、拒绝或版本不符。不会自动重复命令。");
  var w=new uint[12];if(action=="rfstats"){Buffer.BlockCopy(a,17,w,0,48);if(w[0]>1||w[6]>8192||(w[4]!=0&&((w[4]&0xff0000)!=0x10000||((w[4]>>8)&255)>124||(w[4]&1)!=0))||w.Skip(7).Any(x=>x!=0))throw new IOException("无线诊断字段异常");}else if(action=="stats"){
   Buffer.BlockCopy(a,17,w,0,48);
   if(w[5]>14400000||w[6]!=0&&(w[6]<121||w[6]>129)||w[7]>7||(w[8]&255)>4||(w[8]>>8)!=0&&(w[8]>>8)!=75&&(w[8]>>8)!=81&&(w[8]>>8)!=87&&(w[8]>>8)!=90||w[2]>124||w[4]!=0&&w[4]!=115&&(w[4]<121||w[4]>129)||(w[11]>>16)!=0&&((w[10]>>16)>(w[10]&65535)||(w[10]&65535)>(w[11]&65535)||(w[11]&65535)>124))throw new IOException("时序字段异常");
  }
  return new Snapshot75{W=w,Action=action,Raw=BitConverter.ToString(a).Replace("-",""),Utc=DateTime.UtcNow.ToString("o")};
 }
 internal Snapshot75 Once75(string action){
#if EMULATE
  throw new Exception("offline only");
#else
  if(ViaReceiver)throw new IOException("仅支持有线直连");
  uint n=0;using(var rng=RandomNumberGenerator.Create()){var b=new byte[4];while(n==0){rng.GetBytes(b);n=BitConverter.ToUInt32(b,0);}}
  var q=Request75(n,action);Check(HidD_SetFeature(handle,q,65),"命令发送失败");
  for(int i=0;i<8;i++){Thread.Sleep(30);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"读取失败");var s=Decode75(a,n,action);if(s!=null)return s;}
  throw new IOException("响应超时；不重复ARM");
#endif
 }
}
internal class Snapshot75 {
 internal uint[] W;internal string Raw,Utc,Action;
 internal bool Idle{get{return W[5]==0&&W[6]==0;}}
 internal string Describe(){
  var w=W;if(Action=="rfstats")return String.Format("无线诊断：{0}\n有效连续反馈 {1}  | 重复 {2}  | 格式拒绝 {3}\n时序不连续 {4}  | 剩余请求 {5}/8192\n最近标签相位 {6} µs（R27 ADDRESS 估计）  | SOF 低字节 {7}\n无无线调相、无传感器寄存器写入。仅用于 R27 诊断。",w[0]==1?"已启用":"关闭",w[1],w[2],w[3],w[5],w[6],w[4]==0?"未获取":((w[4]>>8)&255).ToString(),w[4]&255);string[] states={"关闭","待SOF","运行","归位","原厂接管","迟到","模式保护","参考过期"};
  string spi=(w[11]>>16)==0?"未取得":String.Format("{0} / {1} / {2} µs",(w[10]>>16),(w[10]&65535),(w[11]&65535));
  return String.Format("控制状态: {0}    剩余租期 {1} ticks    比较器所有权 {2} µs\n\n"+
   "Timer软件相位最近 {3} µs  |  有效参考 {4}    SOF记录 {5}\n"+
   "最后写入比较值 {6} µs    比较值变化次数 {7}\n"+
   "SPI相位 最小/最近/最大: {8}，有效 {9}，拒绝 {10}\n原厂默认115µs；允许121–129µs；目标档位 {11} µs。\n\n"+
   "只有有线8K且资源守卫通过才允许试验。超时或停止恢复原厂比较值；不修改曝光寄存器。",
   states[w[7]],w[5],w[6],w[2],w[1],w[9],w[4],w[0],spi,w[11]>>16,w[3],w[8]>>8);
 }
}
internal class Panel75:Form {
 Label data,status;Button read,arm,stop,save,rfRead,rfArm,rfStop;ComboBox target; readonly List<string> log=new List<string>();
 Button Make(string name,int x,int w,EventHandler f){var b=new Button{Text=name,Location=new Point(x,96),Size=new Size(w,38)};b.Click+=f;Controls.Add(b);return b;}
 internal Panel75(){
  Text="ORCUS W75 / R27 有线软件相位试验";ClientSize=new Size(820,555);Font=new Font("Microsoft YaHei UI",10);StartPosition=FormStartPosition.CenterScreen;
  BackColor=Color.FromArgb(19,26,36);ForeColor=Color.White;
  Controls.Add(new Label{Text="ORCUS  /  W75  +  R27",Location=new Point(26,18),Size=new Size(750,30),ForeColor=Color.Turquoise,Font=new Font(Font,FontStyle.Bold)});
  Controls.Add(new Label{Text="默认关闭 · 2秒 / 30秒 / 30分钟可逆有线试验 · 不代表光学 SensorLock",Location=new Point(26,52),Size=new Size(780,30)});
  read=Make("读取状态",26,150,async(s,e)=>await Run("stats"));arm=Make("启动短期试验",192,190,async(s,e)=>await Run(target.SelectedIndex==4?"soak":target.SelectedIndex==5?"play":"arm"+target.SelectedItem.ToString()));stop=Make("停止/归位",398,150,async(s,e)=>await Run("stop"));save=Make("导出CSV",565,150,Save);
  Controls.Add(new Label{Text="Timer相位目标(µs)：",Location=new Point(26,146),Size=new Size(165,30)});target=new ComboBox{Location=new Point(197,144),Size=new Size(180,30),DropDownStyle=ComboBoxStyle.DropDownList};target.Items.AddRange(new object[]{75,81,87,90,"87 / 30秒","87 / 30分钟"});target.SelectedIndex=0;Controls.Add(target);
  data=new Label{Location=new Point(26,186),Size=new Size(768,226),Text="先读取 W75 状态。不要在游戏中启动实验。",BackColor=Color.FromArgb(33,43,56),Padding=new Padding(12),ForeColor=Color.White};Controls.Add(data);
  rfRead=new Button{Text="读取无线反馈",Location=new Point(26,426),Size=new Size(216,38)};rfArm=new Button{Text="R27 无线诊断（有限请求）",Location=new Point(254,426),Size=new Size(284,38)};rfStop=new Button{Text="停止无线诊断",Location=new Point(550,426),Size=new Size(244,38)};rfRead.Click+=async(s,e)=>await Run("rfstats");rfArm.Click+=async(s,e)=>await Run("rfarm");rfStop.Click+=async(s,e)=>await Run("rfstop");Controls.AddRange(new Control[]{rfRead,rfArm,rfStop});
  status=new Label{Location=new Point(26,502),Size=new Size(768,34),ForeColor=Color.Turquoise,Text="等待"};Controls.Add(status);
 }
 async Task Run(string action){
  read.Enabled=arm.Enabled=stop.Enabled=save.Enabled=target.Enabled=rfRead.Enabled=rfArm.Enabled=rfStop.Enabled=false;
  try{
   if((action.StartsWith("arm")||action=="soak"||action=="play")&&MessageBox.Show(this,"软件PLL会改变原厂定时器周期，期限到达或失去有效参考时自动归位。确认启动？","W75短期实验",MessageBoxButtons.YesNo,MessageBoxIcon.Warning)!=DialogResult.Yes)return;
   if(action=="rfarm"&&MessageBox.Show(this,"仅当确认配对接收器是 R27 后启用。保持鼠标电源，切换无线并移动，然后重新插线读取。最多 8192 个请求，不改变传感器或无线时序。","R27 诊断",MessageBoxButtons.YesNo,MessageBoxIcon.Warning)!=DialogResult.Yes)return;
   Snapshot75 a=await Task.Run(()=>{using(var d=new Orcus(false))return d.Once75(action);});
   log.Add(a.Utc+","+action+","+a.Raw);
   if(action=="stats"||action=="rfstats")data.Text=a.Describe();else{data.Text="已确认"+action+"请求，等待状态；ARM不会重复。";Thread.Sleep(60);var b=await Task.Run(()=>{using(var d=new Orcus(false))return d.Once75(action.StartsWith("rf")?"rfstats":"stats");});log.Add(b.Utc+","+b.Action+","+b.Raw);data.Text=b.Describe();}
   status.Text="W75 应答已校验";
  }catch(Exception ex){status.Text=ex.Message+"；若已ARM，租期仍将归位。";}
  finally{read.Enabled=arm.Enabled=stop.Enabled=save.Enabled=target.Enabled=rfRead.Enabled=rfArm.Enabled=rfStop.Enabled=true;}
 }
 void Save(object sender,EventArgs e){using(var d=new SaveFileDialog{FileName="W75-"+DateTime.Now.ToString("yyyyMMdd-HHmmss")+".csv",Filter="CSV|*.csv"})if(d.ShowDialog()==DialogResult.OK)File.WriteAllLines(d.FileName,new[]{"host_utc,page,report_hex"}.Concat(log),Encoding.UTF8);}
 [STAThread] static void Main(string[] args){Application.EnableVisualStyles();using(var f=new Panel75()){if(args.Length==1&&args[0]=="--preview-offline"){f.ShowInTaskbar=false;f.StartPosition=FormStartPosition.Manual;f.Location=new Point(-30000,-30000);f.Show();using(var b=new Bitmap(f.Width,f.Height)){f.DrawToBitmap(b,new Rectangle(Point.Empty,f.Size));b.Save("panel.png");}return;}Application.Run(f);}}
}
}

