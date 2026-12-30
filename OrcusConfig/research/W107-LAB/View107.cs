// 基于 Qiye-Theideamaker / https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig，仅限非商业研究
using System;
using System.Drawing;
using System.Windows.Forms;
using System.Threading.Tasks;
using System.Linq;
namespace OrcusConfig {
 class View107:Form {
  Label data=new Label();
  Button read=new Button();
  static string Bits(uint mask,int n){
   var a=Enumerable.Range(0,n).Where(i=>(mask&(1u<<i))!=0).ToArray();
   return a.Length==0?"无":String.Join("、",a);
  }
  static string Fetch(){
   using(var d=new Orcus(false)){
    var w=d.Get107(0);
    if(w==null||w[5]!=251||w[6]!=13||w[7]!=0x6080||w[8]!=65536||w[9]!=31||w[10]!=2147483647||w[11]!=9)throw new Exception("资源状态未确认。");
    System.Threading.Thread.Sleep(240);
    var p=d.Get107(1);
    if(p==null)throw new Exception("路由回读被拒绝。");
    bool route=(p[0]&p[1]&4)!=0&&p[2]==0x80000002&&p[3]==0x80000002&&(p[4]&0x1ff3)==0x473;
    string link=route?"TIMER132 → 通道 2 → P2.07":"端点未匹配";
    return String.Format("读取于  {0:HH:mm:ss}     ·     有线 0042     ·     两次独立查询\n\n原厂硬件路由     {1}\nDPPI 130 / 134  使能值     0x{2:X2} / 0x{3:X2}\n通道 3  使能位     {4} / {5}       授权未知\nGPIOTE 空闲      {6}        GRTC 空闲 CC     {7}\n\nP0.08 电平     {8}          缓存状态     0x{9:X2}     异常标记  {10}",DateTime.Now,link,p[0],p[1],(p[0]>>3)&1,(p[1]>>3)&1,Bits(w[9],8),Bits(w[7],16),(w[1]>>20)==1?"高":"低",p[11]&255,p[11]>>8);
   }
  }
  View107(){
   Text="ORCUS    /    W107 有线只读诊断";Font=new Font("Microsoft YaHei UI",11);
   BackColor=Color.FromArgb(17,26,39);ForeColor=Color.White;
   ClientSize=new Size(630,425);FormBorderStyle=FormBorderStyle.FixedSingle;MaximizeBox=false;
   var title=new Label{Text="W107    /    原厂硬件路由",ForeColor=Color.Aquamarine};title.SetBounds(24,24,385,34);
   read.Text="读取一次";read.ForeColor=Color.Black;read.BackColor=Color.Aquamarine;read.SetBounds(466,18,136,36);
   data.SetBounds(24,78,586,258);data.Text="请连接已安装 W107 的 ORCUS。点击读取一次查看当前状态。";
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
   if(args.Length==1&&args[0]=="test"){try{using(var v=new View107())System.IO.File.WriteAllText("panel.txt",Fetch());return 0;}catch(Exception){return 1;}}
   Application.Run(new View107());return 0;
  }
 }
}
