// 基于 Qiye-Theideamaker / https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig，仅限非商业研究
using System;
using System.Drawing;
using System.Windows.Forms;
using System.Threading.Tasks;
using System.Linq;
namespace OrcusConfig {
 class View106:Form {
  Label data=new Label();
  Button read=new Button();
  static string Bits(uint mask,int n){
   var a=Enumerable.Range(0,n).Where(i=>(mask&(1u<<i))!=0).ToArray();
   return a.Length==0?"无":String.Join("、",a);
  }
  static string Fetch(){
   using(var d=new Orcus(false)){
    var p=d.FetchPage(1);System.Threading.Thread.Sleep(200);var w=d.FetchPage(0);
    string link=(w[10]&0x80000000)!=0?"句柄空闲，忽略旧记录":p[0]==0xe089dd4&&p[1]==0xe089da4?"DPPIC134 → DPPIC130   通道 "+(p[2]&255):"其他连接，请核对原始数据";
    return String.Format("读取于  {0:HH:mm:ss}     ·     有线 0042     ·     两次独立查询\n\n原厂连接 31      {1}\nDPPI 空闲位图    130 / 132 / 134     {2:X2} / {3:X2} / {4:X2}\nGPIOTE 空闲      {5}\nGRTC 空闲 CC     {6}\n\nP0.08 电平     {7}          缓存状态     0x{8:X2}     异常标记  {9}\nGPIO 采样窗口     {10} µs",DateTime.Now,link,w[5],w[6],w[11],Bits(w[9],8),Bits(w[7],16),(w[1]>>20)==1?"高":"低",p[11]&255,p[11]>>8,unchecked(w[2]-w[0]));
   }
  }
  View106(){
   Text="ORCUS    /    W106 有线只读诊断";Font=new Font("Microsoft YaHei UI",11);
   BackColor=Color.FromArgb(17,26,39);ForeColor=Color.White;
   ClientSize=new Size(630,425);FormBorderStyle=FormBorderStyle.FixedSingle;MaximizeBox=false;
   var title=new Label{Text="W106    /    原厂驱动资源",ForeColor=Color.Aquamarine};title.SetBounds(24,24,385,34);
   read.Text="读取一次";read.ForeColor=Color.Black;read.BackColor=Color.Aquamarine;read.SetBounds(466,18,136,36);
   data.SetBounds(24,78,586,258);data.Text="请连接已安装 W106 的 ORCUS。点击读取一次查看当前状态。";
   var note=new Label{Text="硬件 SensorLock 未证实\n空闲位不代表硬件授权。缓存状态和 GPIO 电平不能确认逐帧曝光。",ForeColor=Color.Khaki};note.SetBounds(24,350,590,70);
   Controls.AddRange(new Control[]{title,read,data,note});
   read.Click+=async delegate{
    read.Enabled=false;data.Text="正在读取…";
    try{data.Text=await Task.Run(()=>Fetch());}
    catch(Exception e){data.Text="查询未完成，请核对版本和有线连接。\n"+e.Message;}
    finally{read.Enabled=true;}
   };
  }
  [STAThread] static int Main(string[] args){
   Application.EnableVisualStyles();
   if(args.Length==1&&args[0]=="test"){try{using(var v=new View106())System.IO.File.WriteAllText("panel.txt",Fetch());return 0;}catch(Exception){return 1;}}
   Application.Run(new View106());return 0;
  }
 }
}
