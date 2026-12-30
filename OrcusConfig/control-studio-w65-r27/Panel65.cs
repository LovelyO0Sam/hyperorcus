// Non-commercial ORCUS research, derived from Qiye-Theideamaker/ViperV4Pro-OpenConfig.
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
 internal static byte[] Request(uint nonce,bool stats=false){
  if(nonce==0) throw new ArgumentException();
  var q=new byte[65];q[4]=8;q[5]=1;q[6]=0x96;q[8]=0x65;
  Array.Copy(BitConverter.GetBytes(nonce),0,q,9,4);q[13]=(byte)(stats?0x48:0x47);q[14]=0x65;return q;
 }
 internal static Snapshot Decode(byte[] a,uint nonce,bool stats=false){
  if(a==null||a.Length!=65||a[0]!=0||nonce==0)throw new IOException("HID 报告格式不符。");
  if(a[5]!=1||a[6]!=0x96)return null;
  if((a[1]!=0xa1&&a[1]!=2)||a[3]!=0||a[4]!=58||a[7]!=0||a[8]!=0x65||
     BitConverter.ToUInt32(a,9)!=nonce||a[13]!=(stats?0x48:0x47)||a[14]!=0x65||a[15]!=65||a[16]!=1)
    throw new IOException("未确认 W65 回复。检查固件、连接、统计忙或传感器就绪状态。");
  var w=new uint[12];Buffer.BlockCopy(a,17,w,0,48);
  if(!stats && ((w[1]>>21)!=0||unchecked(w[2]-w[0])>8||(w[8]>>24)!=0))
   throw new IOException("时间窗口或状态字段无效。");
  if(stats && ((w[5]&0x00f00000)!=0||(w[5]>>24)>15||(w[11]!=0&&w[11]!=20&&w[11]!=37&&w[11]!=40)))
   throw new IOException("被动统计字段无效。");
  return new Snapshot{Stats=stats,Raw=BitConverter.ToString(a).Replace("-",""),W=w,Utc=DateTime.UtcNow.ToString("o")};
 }
 internal Snapshot Once(bool stats){
#if EMULATE
  throw new Exception("测试不允许 HID");
#else
  if(ViaReceiver)throw new IOException("只支持有线直连。");
  uint n=0;using(var rng=RandomNumberGenerator.Create()){var b=new byte[4];while(n==0){rng.GetBytes(b);n=BitConverter.ToUInt32(b,0);}}
  var q=Request(n,stats);Check(HidD_SetFeature(handle,q,65),"无法发送只读查询。");
  for(int i=0;i<8;i++){
   Thread.Sleep(30);var a=new byte[65];Check(HidD_GetFeature(handle,a,65),"读取失败。");
   var s=Decode(a,n,stats);if(s!=null)return s;
  }
  throw new IOException("回复超时，未重发。");
#endif
 }
}
internal class Snapshot {
 internal bool Stats;
 static string Time(uint z,uint n){
  if(n==0)return "尚无样本";
  return ((z&65535)==65535?"无效":(z&65535).ToString())+" / "+(z>>16)+" µs";
 }
 internal static string Budget(decimal p,decimal e,decimal j,decimal cost){
  return String.Format("35 µs    间隔余量 {0:F2}    SPI 余量 {1:F2}          37 µs    间隔余量 {2:F2}    SPI 余量 {3:F2}    (µs)\n74 / 106 µs 处余量 {4:F2} / {5:F2} µs     ·     各项须严格为正，不能证明硬件可用。",p-44-e-j,9.5m-cost,p-42-e-j,7.5m-cost,8.5m-e-cost,9.5m-e-cost);
 }
 internal string Summary(){
  uint[] w=W;uint lr=w[10];
  bool known=(w[11]==40&&new uint[]{0xe085edf,0xe086337,0xe08678f,0xe086ce1,0xe087139,0xe0875ad,0xe0879ed,0xe087db9,0x23004fd7,0x23005483,0x23005883}.Contains(lr))||
   (w[11]==37&&(lr==0x23006117||lr==0x23006541))||(w[11]==20&&lr==0x23005cbf);
  string spi=w[9]==0?"尚无样本":(known?"匹配 07:42 配置路径":"页未知")+"  U"+w[11]+"    LR "+lr.ToString("X8");
  return String.Format("原厂 GRTC 中断   {0} 次      P0.08 低电平   {1} 次      耗时末次 / 最大   {2}\n"+
    "硬件 CC 读取   {3} 次      读取耗时末次 / 最大   {4}\n{5}\n"+
    "资源分配成功   {6} 次      130 → 132 CH3   {7} 次\n"+
    "寄存器 42h 写入候选   {8} 次      {9}\n\n比较值可能来自定时任务。写入意图不证明传感器已采用该值。",
    w[0],w[1],Time(w[2],w[0]),w[3],Time(w[6],w[3]),w[3]==0?"尚未观察到原厂硬件 CC 读取":"最近 CC"+(w[5]>>24)+"    值 "+(((ulong)(w[5]&0xfffff)<<32)|w[4]),w[7],w[8],w[9],spi);
 }
 internal uint[] W;internal string Raw,Utc;
 internal string Describe(){
  if(Stats)return Summary();var w=W;ulong t=((ulong)(w[1]&0xfffff)<<32)|w[0];
  string gate=((w[5]&~255u)|(w[6]&~13u)|(w[7]&~0xe080u)|(w[9]&~255u)|(w[11]&~13u))!=0?"位图超出已知范围，停止判读":
    (w[3]&256)!=0||w[4]!=12||(w[8]&65535)!=0?"引脚状态或占用需核对":
    (w[5]&w[6]&8)==0||(w[7]&0x6080)==0||(w[9]&0xfb)==0||w[10]==0?"软件候选资源不齐":
    w[7]==0xe080?"GRTC 仍为初始掩码，需复核":"软件位图有候选，硬件权限未知";
  return String.Format("P0.08   {0}     ·     读取跨度 {1} µs     ·     SYSCOUNTER {2}\n\n"+
   "DPPI 130 / 132 / 134      {3:X2}   /   {4:X2}   /   {5:X2}\nGRTC 空闲掩码   {6:X4}       GPIOTE   {7:X2}       GPPI   {8:X8}\n"+
   "DIR  {9:X8}      PIN_CNF  {10:X8}      引脚元数据  {11:X4}      驱动  {12:X2}\n\n{13}",
   (w[1]>>20)==1?"高":"低",unchecked(w[2]-w[0]),t,w[5],w[6],w[11],w[7],w[9],w[10],w[3],w[4],w[8]&65535,w[8]>>16,gate);
 }
}
internal static class Trace {
 static int Lower(List<long> xs,long v){int i=xs.BinarySearch(v);return i<0?~i:i;}
 internal static string Analyze(IEnumerable<string> lines){
  var x=new List<long>();var f=new List<long>();var r=new List<long>();var u=new List<KeyValuePair<long,string>>();
  long prev=-1;int row=0;
  foreach(var line in lines){
   if(++row==1){if(line!="time_ns,event")throw new InvalidDataException("需要 time_ns,event 表头。");continue;}
   var p=line.Split(',');long t;
   if(p.Length!=2||!long.TryParse(p[0],out t)||t<0||t<prev||t>1000000000000000L)throw new InvalidDataException("时间无效或未排序，行 "+row);
   prev=t;var list=p[1]=="exposure"?x:p[1]=="fall"?f:p[1]=="read"?r:null;
   if(list!=null){if(list.Count>0&&list.Last()==t)throw new InvalidDataException("重复事件，行 "+row);list.Add(t);}
   else if(new[]{"u20","u24","u25","u26","u37","u40"}.Contains(p[1]))u.Add(new KeyValuePair<long,string>(t,p[1]));
   else if(p[1]!="usb"&&p[1]!="rf")throw new InvalidDataException("未知事件，行 "+row);
  }
  if(x.Count<3||r.Count<2)throw new InvalidDataException("至少需要 3 次独立曝光和 2 次 SPI 读取。");
  int zero=0,one=0,many=0;long min=long.MaxValue,lo=long.MaxValue,hi=long.MinValue;
  for(int i=1;i<x.Count-1;i++){
   long l=(x[i-1]+x[i]+1)/2,h=(x[i]+x[i+1]+1)/2;
   if(l<r[0]||h>r.Last())continue;
   int k=Lower(f,l),n=Lower(f,h)-k;
   if(n==0)zero++;else if(n==1){one++;lo=Math.Min(lo,f[k]-x[i]);hi=Math.Max(hi,f[k]-x[i]);}else many++;
  }
  if(zero+one+many==0)throw new InvalidDataException("没有完整的共钟曝光窗口。");
  for(int i=1;i<f.Count;i++)min=Math.Min(min,f[i]-f[i-1]);
  var sb=new StringBuilder();
  sb.AppendFormat("曝光窗    无边沿 {0}    单边沿 {1}    多边沿 {2}\n",zero,one,many);
  if(one>0)sb.AppendFormat("单边沿相对曝光偏移  {0} 至 {1} ns\n",lo,hi);
  if(f.Count>=2)sb.AppendFormat("最短观测间隔  {0} ns   ·   {1}\n",min,min<=42000?"两方案均未通过基础界限":min<=44000?"35 µs 方案未通过基础界限":"大于 44 µs，不能保证全局下限");
  sb.AppendFormat("\n07:42 已解码写入 {0} 次。相对写入前一周期的均值，跨写入 / 写后首个完整周期。\n",u.Count);
  var cross=new Dictionary<string,List<long>>();var diffs=new Dictionary<string,List<long>>();
  for(int i=0;i<u.Count;i++){
   long t=u[i].Key;int k=Lower(x,t);
   if(k<2||k+1>=x.Count||x[k]==t||(i>0&&u[i-1].Key>=x[k-2])||(i+1<u.Count&&u[i+1].Key<=x[k+1]))continue;
   if(!diffs.ContainsKey(u[i].Value))diffs.Add(u[i].Value,new List<long>());
   if(!cross.ContainsKey(u[i].Value))cross.Add(u[i].Value,new List<long>());cross[u[i].Value].Add((x[k]-x[k-1])-(x[k-1]-x[k-2]));
   diffs[u[i].Value].Add((x[k+1]-x[k])-(x[k-1]-x[k-2]));
  }
  if(diffs.Count==0)sb.Append("无可隔离写入。");
  foreach(var z in diffs)sb.AppendFormat("{0}   n={1}   {2:F1} / {3:F1} ns     ",z.Key,z.Value.Count,cross[z.Key].Average(),z.Value.Average());
  return sb.ToString();
 }
}
internal class Panel65:Form {
 Color pale=Color.FromArgb(167,188,207),mint=Color.FromArgb(93,231,201),card=Color.FromArgb(33,43,56);
 Label data,status;Button query,resources,save,import;List<string> log=new List<string>();
 Label L(string s,int x,int y,int w,int h,Color c,float size,bool bold=false){
  var label=new Label{Text=s,Location=new Point(x,y),Size=new Size(w,h),ForeColor=c,Font=new Font("Microsoft YaHei UI",size,bold?FontStyle.Bold:FontStyle.Regular),UseMnemonic=false};
  Controls.Add(label);return label;
 }
 Button B(string s,int x,int w,EventHandler action){
  var b=new Button{Text=s,Location=new Point(x,109),Size=new Size(w,39),BackColor=card,ForeColor=mint,FlatStyle=FlatStyle.Flat,Cursor=Cursors.Hand};
  b.FlatAppearance.BorderColor=Color.FromArgb(75,99,120);b.Click+=action;Controls.Add(b);return b;
 }
 internal Panel65(){
  Text="ORCUS   /   W65  ·  被动诊断";ClientSize=new Size(902,618);AutoScaleMode=AutoScaleMode.None;
  FormBorderStyle=FormBorderStyle.FixedSingle;MaximizeBox=false;StartPosition=FormStartPosition.CenterScreen;
  BackColor=Color.FromArgb(19,26,36);Font=new Font("Microsoft YaHei UI",10);
  L("ORCUS    /    W65     +     R27",32,22,400,24,mint,10,true);
  L("原厂时序观测",30,48,500,53,Color.White,23,true);
  L("USB 有线直连   ·   单次查询   ·   无后台轮询",485,61,405,28,pale,11);
  query=B("读取被动统计",34,145,ReadOne);query.BackColor=mint;query.ForeColor=BackColor;
  save=B("导出诊断记录",193,156,Save);save.Enabled=false;
  import=B("分析外部波形 CSV",363,198,Import);
  resources=B("读取资源",575,126,ReadOne);
  B("分段预算",715,145,Model);
  data=L("等待读取 W65 设备\n\n被动统计显示原厂中断、硬件 CC 读取耗时和自然发生的资源分配。\n资源页显示 P0.08 电平读取时间窗与软件位图。查询不启动硬件捕获。\n\n外部波形请使用同一时钟采集的光电曝光、下降沿和 SPI 读事件。",34,169,834,246,Color.White,11);
  data.BackColor=card;data.Padding=new Padding(22,17,12,5);
  status=L("未连接   ·   关闭其他配置软件后手动读取",34,427,830,36,mint,10);
  L("仍需验证",34,474,160,29,Color.FromArgb(255,195,109),12,true);
  L("硬件授权未知     /     曝光关系未知     /     07:42 调相未标定",34,507,835,32,Color.White,12,true);
  L("35 / 37 µs 仅作模型比较。外部数据的相关性不能证明因果或硬件权限。\n回退至 W64 请使用独立回退包。本面板没有刷写功能。",34,549,836,65,pale,10);
 }
 void Model(object sender,EventArgs e){
  using(var f=new Form{Text="分段预算    /    离线假设",ClientSize=new Size(820,260),BackColor=BackColor,ForeColor=Color.White,Font=Font,StartPosition=FormStartPosition.CenterParent,MaximizeBox=false,FormBorderStyle=FormBorderStyle.FixedDialog}){
   var ns=new NumericUpDown[4];var values=new[]{46.25m,2m,1m,8m};
   var info=new Label{Location=new Point(21,118),Size=new Size(785,122),ForeColor=mint};
   f.Controls.Add(info);
   Action calc=()=>info.Text=Snapshot.Budget(ns[0].Value,ns[1].Value,ns[2].Value,ns[3].Value)+"\n\n输入均为假设值。读点 ±2.5 µs，SPI 前迟到 1.5 µs。请勿用 CC 读耗时替代完整开销。";
   for(int i=0;i<4;i++){
    f.Controls.Add(new Label{Location=new Point(21+i*198,19),Size=new Size(191,26),Text=new[]{"最短边沿间隔 (µs)","后段额外延迟 (µs)","传播时延变化 (µs)","每次完整开销 (µs)"}[i]});
    ns[i]=new NumericUpDown{Location=new Point(21+i*198,53),Size=new Size(172,32),Maximum=10000,DecimalPlaces=2,Increment=0.25m,Value=values[i]};
    f.Controls.Add(ns[i]);ns[i].ValueChanged+=(o,a)=>calc();
   }
   calc();f.ShowDialog(this);
  }
 }
 async void ReadOne(object sender,EventArgs e){
  resources.Enabled=query.Enabled=import.Enabled=save.Enabled=false;data.Text="读取中…";status.Text="正在验证回复";
  bool stats=sender==query;
  try{var snap=await Task.Run(()=>{using(var o=new Orcus(false))return o.Once(stats);});
   log.Add(snap.Utc+","+(stats?"stats":"resources")+","+snap.Raw);data.Text=snap.Describe();status.Text=snap.Utc+"   ·   W65 已响应   ·   共 "+log.Count+" 条";}
  catch(Exception ex){data.Text=ex.Message;status.Text="读取失败，未自动重试。";}
  finally{resources.Enabled=query.Enabled=import.Enabled=true;save.Enabled=log.Count>0;}
 }
 void Save(object sender,EventArgs e){
  using(var d=new SaveFileDialog{FileName="W65-"+DateTime.Now.ToString("yyyyMMdd-HHmmss")+".csv",Filter="CSV|*.csv"}){
   if(d.ShowDialog()!=DialogResult.OK)return;
   try{File.WriteAllLines(d.FileName,new[]{"host_utc,page,report_hex"}.Concat(log),Encoding.UTF8);status.Text="已导出 "+log.Count+" 条原始快照。";}
   catch(Exception ex){status.Text=ex.Message;}
  }
 }
 async void Import(object sender,EventArgs e){
  using(var d=new OpenFileDialog{Filter="CSV|*.csv"}){
   if(d.ShowDialog()!=DialogResult.OK)return;
   import.Enabled=resources.Enabled=query.Enabled=false;string p=d.FileName;status.Text="正在分析本地波形…";
   try{data.Text=await Task.Run(()=>Trace.Analyze(File.ReadLines(p)));status.Text="仅外部数据   ·   "+Path.GetFileName(p);}
   catch(Exception ex){data.Text=ex.Message;status.Text="导入失败";}
   finally{resources.Enabled=query.Enabled=import.Enabled=true;}
  }
 }
 [STAThread] static void Main(string[] args){
  Application.EnableVisualStyles();using(var f=new Panel65()){
   if(args.Length==1&&args[0]=="--preview-offline"){f.ShowInTaskbar=false;f.StartPosition=FormStartPosition.Manual;f.Location=new Point(-30000,-30000);f.Show();using(var b=new Bitmap(f.Width,f.Height)){f.DrawToBitmap(b,new Rectangle(Point.Empty,f.Size));b.Save("panel.png");}return;}
   Application.Run(f);
  }
 }
}
}


