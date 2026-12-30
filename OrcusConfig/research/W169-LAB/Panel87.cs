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
 internal static byte[] Request76(uint nonce,string action){
  if(nonce==0)throw new ArgumentException();
  if(action=="route"||action=="bus"){
   var r=new byte[65];r[4]=8;r[5]=1;r[6]=0x96;r[8]=0x7a;r[13]=(byte)(action=="bus"?0x4b:0x4a);r[14]=0x7e;
   Array.Copy(BitConverter.GetBytes(nonce),0,r,9,4);return r;
  }
  byte cmd=action=="stats"?(byte)0x96:(byte)0x16;
  byte magic;switch(action){case "stats":magic=0x48;break;case "arm":case "arm75":magic=0x49;break;case "stop":magic=0x4a;break;case "arm81":magic=0x4b;break;case "arm87":magic=0x4c;break;case "arm90":magic=0x4d;break;case "soak":magic=0x4e;break;case "play":magic=0x4f;break;default:throw new ArgumentException();}
  var q=new byte[65];q[4]=8;q[5]=1;q[6]=cmd;q[8]=0x76; Array.Copy(BitConverter.GetBytes(nonce),0,q,9,4);q[13]=magic;q[14]=0x6e;return q;
 }
 internal static Snapshot76 Decode76(byte[] a,uint nonce,string action){
  if(a==null||a.Length!=65||a[0]!=0||nonce==0)throw new IOException("HID 帧格式不符");
  var q=Request76(nonce,action);
  if(a[5]!=1||a[6]!=q[6])return null;
  if((a[1]!=0xa1&&a[1]!=2)||a[3]!=0||a[4]!=((action=="stats"||action=="route"||action=="bus")?58:10)||a[7]!=0||a[8]!=q[8]||
     BitConverter.ToUInt32(a,9)!=nonce||a[13]!=q[13]||a[14]!=q[14]||a[15]!=102||a[16]!=1)
    throw new IOException("未确认 W166 响应；设备忙、拒绝或版本不符。不会自动重复命令。");
  var w=new uint[12];if(action=="stats"){
   Buffer.BlockCopy(a,17,w,0,48);
   if(w[5]>14400000||w[6]!=0&&(w[6]<121||w[6]>129)||w[7]>7||(w[8]&255)>4||(w[8]>>8)!=0&&(w[8]>>8)!=75&&(w[8]>>8)!=81&&(w[8]>>8)!=87&&(w[8]>>8)!=90||w[2]>124||w[4]!=0&&w[4]!=115&&(w[4]<121||w[4]>129)||(w[11]>>16)!=0&&((w[10]>>16)>(w[10]&65535)||(w[10]&65535)>(w[11]&65535)||(w[11]&65535)>124))throw new IOException("时序字段异常");
  }
  if(action=="bus") Buffer.BlockCopy(a,17,w,0,48);
  if(action=="route"){
   Buffer.BlockCopy(a,17,w,0,48);
   if((w[10]>>24)!=0||((w[10]>>8)&255)>1)throw new IOException("SPI 状态字段异常");
  }
  return new Snapshot76{W=w,Action=action,Raw=BitConverter.ToString(a).Replace("-",""),Utc=DateTime.UtcNow.ToString("o")};
 }
 internal Snapshot76 Once76(string action){
#if EMULATE
  throw new Exception("offline only");
#else
  if(ViaReceiver)throw new IOException("仅支持有线直连");
  uint n=0;using(var rng=RandomNumberGenerator.Create()){var b=new byte[4];while(n==0){rng.GetBytes(b);n=BitConverter.ToUInt32(b,0);}}
  var q=Request76(n,action);Check(HidD_SetFeature(handle,q,65),"命令发送失败");
  for(int i=0;i<8;i++){Thread.Sleep(30);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"读取失败");var s=Decode76(a,n,action);if(s!=null)return s;}
  throw new IOException("响应超时；不重复ARM");
#endif
 }
}
internal class Snapshot76 {
 internal uint[] W;internal string Raw,Utc,Action;
 internal bool Idle{get{return W[5]==0&&W[6]==0;}}
 internal string Describe(){
  if(Action=="bus"){
   string pin=(W[0]&0x80000000)!=0?"断开":"P"+((W[0]>>5)&15)+"."+ (W[0]&31);
   string mhz=W[1]>=2&&W[1]<=126?(16.0/W[1]).ToString("0.###"):"未知";
   return "SPIM130   硬件 CSN "+pin+"    分频 "+W[1]+"    推算时钟 "+mhz+" MHz"+
    "\nCONFIG 0x"+W[2].ToString("X")+"    CSNDUR "+W[3]+"    CSNPOL "+W[4]+
    "\nSCK / MOSI / MISO 配置  "+String.Join("  ",W.Skip(5).Take(3).Select(x=>x.ToString("X8")))+
    "\nSTOP 订阅 / STARTED 发布 / END 发布 / SHORTS  "+String.Join("  ",W.Skip(8).Select(x=>x.ToString("X8")))+
    "\n\n只读配置。时钟按 16 MHz 内核估算，实际片选和相位需测量。";
  }
  if(Action=="route"){
   Func<uint,string> ch=x=>(x&0x80000000)==0?"—":"CH"+(x&255);
   uint age=W[10]>>16;
   return "TIMER130 比较事件发布（CC0 至 CC5）    "+String.Join("  ",W.Take(6).Select(ch))+
    "\nSPIM130 任务订阅    启动 "+ch(W[6])+"    暂停 "+ch(W[7])+"    恢复 "+ch(W[8])+
    "\n定时器中断掩码  0x"+W[9].ToString("X8")+"    位移队列  "+W[11]+"/8"+
    "\nSPI 忙标记 "+((W[10]>>8)&255)+"    读长 "+(W[10]&255)+"    恢复状态码 "+age+
    "\n\n单次只读快照。未读取 TIMER131 或 DPPIC133，不能据此确认通道可用或曝光锁定。";
  }
  var w=W;string[] states={"关闭","待SOF","运行","归位","原厂接管","迟到","模式保护","参考过期"};
  string spi=(w[11]>>16)==0?"未取得":String.Format("{0} / {1} / {2} µs",(w[10]>>16),(w[10]&65535),(w[11]&65535));
  return String.Format("控制状态: {0}    剩余租期 {1} ticks    比较器所有权 {2} µs\n\n"+
   "Timer软件相位最近 {3} µs  |  有效参考 {4}    SOF记录 {5}\n"+
   "最后写入比较值 {6} µs    比较值变化次数 {7}\n"+
   "SPI相位 最小/最近/最大: {8}，有效 {9}，拒绝 {10}\n原厂默认115µs；允许121–129µs；目标档位 {11} µs。\n\n"+
   "只有有线8K且资源守卫通过才允许试验。超时或停止恢复原厂比较值；不修改曝光寄存器。",
   states[w[7]],w[5],w[6],w[2],w[1],w[9],w[4],w[0],spi,w[11]>>16,w[3],w[8]>>8);
 }
}
internal class Panel76:Form {
 Label data,status;Button read,arm,stop,save,route,bus;ComboBox target; readonly List<string> log=new List<string>();
 Button Make(string name,int x,int w,EventHandler f){var b=new Button{Text=name,Location=new Point(x,96),Size=new Size(w,38)};b.Click+=f;Controls.Add(b);return b;}
 bool pending;
 protected override void OnFormClosing(FormClosingEventArgs e){
  if(pending&&e.CloseReason==CloseReason.UserClosing){e.Cancel=true;status.Text="正在核验设备响应，请等待操作完成。";}
  base.OnFormClosing(e);
 }
 internal Panel76(){
  Text="ORCUS W166 / R38 有线软件相位试验";ClientSize=new Size(820,490);Font=new Font("Microsoft YaHei UI",10);StartPosition=FormStartPosition.CenterScreen;
  BackColor=Color.FromArgb(19,26,36);ForeColor=Color.White;
  Controls.Add(new Label{Text="ORCUS  /  W166  +  R38",Location=new Point(26,18),Size=new Size(750,30),ForeColor=Color.Turquoise,Font=new Font(Font,FontStyle.Bold)});
  Controls.Add(new Label{Text="默认关闭 · 2秒 / 30秒 / 30分钟可逆有线试验 · 不代表光学 SensorLock",Location=new Point(26,52),Size=new Size(780,30)});
  read=Make("读取状态",26,150,async(s,e)=>await Run("stats"));arm=Make("启动短期试验",192,190,async(s,e)=>await Run(target.SelectedIndex==4?"soak":target.SelectedIndex==5?"play":"arm"+target.SelectedItem.ToString()));stop=Make("停止/归位",398,150,async(s,e)=>await Run("stop"));save=Make("导出CSV",565,150,Save);
  Controls.Add(new Label{Text="Timer相位目标(µs)：",Location=new Point(26,146),Size=new Size(165,30)});target=new ComboBox{Location=new Point(197,144),Size=new Size(180,30),DropDownStyle=ComboBoxStyle.DropDownList};target.Items.AddRange(new object[]{75,81,87,90,"87 / 30秒","87 / 30分钟"});target.SelectedIndex=0;Controls.Add(target);
  bus=Make("总线配置",398,150,async(s,e)=>await Run("bus"));bus.Top=142;
  route=Make("硬件快照",565,150,async(s,e)=>await Run("route"));route.Top=142;
  data=new Label{Location=new Point(26,186),Size=new Size(768,226),Text="先读取 W166 状态。不要在游戏中启动实验。",BackColor=Color.FromArgb(33,43,56),Padding=new Padding(12),ForeColor=Color.White};Controls.Add(data);
  status=new Label{Location=new Point(26,430),Size=new Size(768,34),ForeColor=Color.Turquoise,Text="等待"};Controls.Add(status);
 }
 async Task Run(string action){
  if(pending)return;
  pending=true;
  bus.Enabled=route.Enabled=read.Enabled=arm.Enabled=stop.Enabled=save.Enabled=target.Enabled=false;
  try{
   if((action.StartsWith("arm")||action=="soak"||action=="play")&&MessageBox.Show(this,"软件PLL会改变原厂定时器周期，期限到达或失去有效参考时自动归位。确认启动？","W166短期实验",MessageBoxButtons.YesNo,MessageBoxIcon.Warning)!=DialogResult.Yes)return;
   Snapshot76 a=await Task.Run(()=>{using(var d=new Orcus(false)){if(action!="bus"&&action!="route"&&action!="stats"&&action!="stop"&&!d.Once76("stats").Idle)throw new IOException("请先停止当前试验并确认归位");return d.Once76(action);}});
   log.Add(a.Utc+","+action+","+a.Raw);
   if(action=="stats"||action=="route"||action=="bus")data.Text=a.Describe();else{data.Text="已确认"+action+"请求，等待状态；ARM不会重复。";await Task.Delay(60);var b=await Task.Run(()=>{using(var d=new Orcus(false))return d.Once76("stats");});log.Add(b.Utc+",stats,"+b.Raw);data.Text=b.Describe();if(action=="stop"&&!b.Idle)throw new IOException("已收到停止请求，定时器尚未归位");}
   status.Text="W166 应答已校验";
  }catch(Exception ex){data.Text="本次状态未确认，已清除旧读数。";status.Text=ex.Message+"；请读取状态确认是否已归位。";}
  finally{pending=false;bus.Enabled=route.Enabled=read.Enabled=arm.Enabled=stop.Enabled=save.Enabled=target.Enabled=true;}
 }
 void Save(object sender,EventArgs e){using(var d=new SaveFileDialog{FileName="W166-"+DateTime.Now.ToString("yyyyMMdd-HHmmss")+".csv",Filter="CSV|*.csv"})if(d.ShowDialog()==DialogResult.OK)File.WriteAllLines(d.FileName,new[]{"host_utc,page,report_hex"}.Concat(log),Encoding.UTF8);}
 [STAThread] static void Main(string[] args){Application.EnableVisualStyles();using(var f=new Panel76()){if(args.Length==1&&args[0]=="--preview-offline"){f.ShowInTaskbar=false;f.StartPosition=FormStartPosition.Manual;f.Location=new Point(-30000,-30000);f.Show();using(var b=new Bitmap(f.Width,f.Height)){f.DrawToBitmap(b,new Rectangle(Point.Empty,f.Size));b.Save("panel.png");}return;}Application.Run(f);}}
}
}


