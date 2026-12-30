// 基于 Qiye-Theideamaker / https://github.com/Qiye-Theideamaker/ViperV4Pro-OpenConfig，仅限非商业研究
using System;
using System.Drawing;
using System.Windows.Forms;
using System.Threading.Tasks;
namespace OrcusConfig {
 class View104:Form {
  Label data=new Label();
  Button read=new Button();
  ComboBox select=new ComboBox();
  static string Fetch(bool old){
   using(var d=new Orcus(false)){
    uint[] w=old?d.Once102(0).W:d.Once104(0).W;
    uint ok=w[6]>>16, missing=w[0]-w[10]-ok;
    string state=w[10]>0?"有拒绝记录":w[9]>0?"采样中":missing>0?"存在未配对记录":ok==0?"无样本":"预算已关闭";
    return String.Format("W{0}    {1}     {2:HH:mm:ss}  本地读取时间\n剩余调用  {3}    有效  {4}    未配对  {5}    拒绝  {6}\n{7}",old?102:104,state,DateTime.Now,w[9],ok,missing,w[10],ok==0?"暂无有效区间":String.Format("最小 / 末次 / 最大     {0} / {1} / {2} µs",w[5]>>16,w[5]&65535,w[6]&65535));
   }
  }
  View104(){
   Text="ORCUS   ·   0042 有线诊断";Font=new Font("Microsoft YaHei UI",11);BackColor=Color.FromArgb(17,26,39);ForeColor=Color.White;
   ClientSize=new Size(600,330);FormBorderStyle=FormBorderStyle.FixedSingle;MaximizeBox=false;
   var title=new Label{Text="SPI 准备区间   /   软件观测",ForeColor=Color.Aquamarine};title.SetBounds(24,20,480,32);
   select.DropDownStyle=ComboBoxStyle.DropDownList;select.Items.AddRange(new[]{"W102","W104"});select.SelectedIndex=0;select.SetBounds(24,64,128,32);
   read.Text="读取一次";read.ForeColor=Color.Black;read.BackColor=Color.Aquamarine;read.SetBounds(166,61,132,34);
   data.SetBounds(24,114,555,105);data.Text="请选择已安装的版本。仅读取状态，不启动采样。";
   var note=new Label{Text="硬件锁定未证实\n缺少逐帧曝光、MOTION 硬件时间戳、SPI 电气边沿和无线回执。",ForeColor=Color.Khaki};note.SetBounds(24,241,560,74);
   Controls.AddRange(new Control[]{title,select,read,data,note});
   select.SelectedIndexChanged+=delegate{data.Text="等待重新读取";};
   read.Click+=async delegate{
    bool old=select.SelectedIndex==0;read.Enabled=select.Enabled=false;data.Text="正在读取…";
    try{data.Text=await Task.Run(()=>Fetch(old));}
    catch(Exception e){data.Text="无法确认当前状态，请核对版本和有线连接。\n"+e.Message;}
    finally{read.Enabled=select.Enabled=true;}
   };
  }
  [STAThread] static int Main(string[] args){
   Application.EnableVisualStyles();
   if(args.Length==1&&args[0]=="test102"){using(var v=new View104()){System.IO.File.WriteAllText("status102.txt",Fetch(true));}return 0;}
   Application.Run(new View104());return 0;
  }
 }
}
