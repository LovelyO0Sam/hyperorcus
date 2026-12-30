using System;
using System.Drawing;
using System.Diagnostics;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Windows.Forms;
namespace OrcusMonitor119 {
sealed class Trial {
 public int X,Y,Packets,Errors;
 public int[] Pairs=new int[5];
 public int Held;
 public void Add(int x,int y,int flags) {
  Packets++;
  if(x!=0)X++; if(y!=0)Y++;
  for(int i=0;i<5;i++) {
   int b=1<<i, v=(flags>>(2*i))&3;
   if(v==0)continue;
   if(v==3||((Held&b)!=0)==(v==1)){Errors++;continue;}
   if(v==1)Held|=b;
   else {Held&=~b;Pairs[i]++;}
  }
 }
 public bool Pass { get {return X>=10&&Y>=10&&Errors==0&&Held==0&&Array.TrueForAll(Pairs,n=>n>0);} }
 public override string ToString(){
  return String.Format("X / Y   {0} / {1}     输入包   {2}\n左   {3}      右   {4}      中   {5}      X1   {6}      X2   {7}\n未释放掩码   {8}      异常   {9}",X,Y,Packets,Pairs[0],Pairs[1],Pairs[2],Pairs[3],Pairs[4],Held,Errors);
 }
}
sealed class Check137:Form {
 [StructLayout(LayoutKind.Sequential)] struct Device {public ushort Page,Usage; public uint Flags; public IntPtr Target;}
 [StructLayout(LayoutKind.Sequential)] struct Item {public IntPtr Handle;public uint Type;}
 [DllImport("user32.dll",SetLastError=true)] static extern bool RegisterRawInputDevices(Device[] devices,uint n,uint size);
 [DllImport("user32.dll")] static extern uint GetRawInputDeviceList([Out] Item[] items,ref uint n,uint size);
 [DllImport("user32.dll",CharSet=CharSet.Unicode)] static extern uint GetRawInputDeviceInfoW(IntPtr h,uint cmd,StringBuilder name,ref uint n);
 [DllImport("user32.dll")] static extern uint GetRawInputData(IntPtr raw,uint cmd,IntPtr buf,ref uint n,uint size);
 static bool radio;
 internal static bool SourceMatch(string name,bool wireless){
  if(string.IsNullOrEmpty(name))return false;
  string k=wireless?"0036":"0042";
  string stem="HID#VID_37B0&PID_"+k+"&MI_00#";
  return (name.StartsWith(@"\\?\"+stem,StringComparison.OrdinalIgnoreCase)||
          name.StartsWith(@"\??\"+stem,StringComparison.OrdinalIgnoreCase))&&name.Length>4+stem.Length;
 }
 static bool Match(string name){return SourceMatch(name,radio);}
 static IntPtr Find(){
  uint n=0,size=(uint)Marshal.SizeOf(typeof(Item));
  if(GetRawInputDeviceList(null,ref n,size)!=0||n>1024)throw new Exception("设备列表不可用");
  Item[] a=new Item[n];uint count=GetRawInputDeviceList(a,ref n,size);
  if(count>a.Length)throw new Exception("设备变化，请重试");
  IntPtr found=IntPtr.Zero;
  foreach(Item i in a)if(i.Type==0&&i.Handle!=IntPtr.Zero){
   uint len=1024;var name=new StringBuilder(1024);
   if(GetRawInputDeviceInfoW(i.Handle,0x20000007,name,ref len)==uint.MaxValue)throw new Exception("无法确认鼠标来源");
   if(Match(name.ToString())){
    if(found!=IntPtr.Zero)throw new Exception("同类设备不唯一");
    found=i.Handle;
   }
  }
  if(found==IntPtr.Zero)throw new Exception("找不到所选 MI_00 输入接口");
  return found;
 }
 static int Status(){
  if(radio)return 0;
  using(var w=new WiredGetTransport()){
   var s=new ReadSession(w).Fetch(false,0,CancellationToken.None);
   if(!Protocol.Known(s.Schema)||!s.ResourceCompatible)throw new Exception("版本或资源状态不匹配");
   return s.Schema;
  }
 }
 readonly ComboBox mode=new ComboBox{DropDownStyle=ComboBoxStyle.DropDownList,Dock=DockStyle.Top};
 bool Combined{get{return mode.SelectedIndex>=4;}}
 int Limit{get{return Combined?30000:20000;}}
 bool Pause{get{return mode.SelectedIndex>=2;}}
 string Source{get{return radio?"接收器 0036（未读鼠标版本）":Protocol.Name(version);}}
 Recovery recovery;
 CueGuard cues;
 readonly Label info=new Label{Dock=DockStyle.Fill,TextAlign=ContentAlignment.MiddleCenter};
 readonly Button start=new Button{Text="开始 20 秒检查",Dock=DockStyle.Bottom,Height=64};
 readonly System.Windows.Forms.Timer timer=new System.Windows.Forms.Timer{Interval=100};
 readonly Stopwatch clock=new Stopwatch();
 IntPtr target,buffer; Trial trial;int version;
 Check137(){
  Text="ORCUS   /   W137   有线 / 无线检查";Font=new Font("Microsoft YaHei UI",12);
  ClientSize=new Size(760,490);StartPosition=FormStartPosition.CenterScreen;
  Controls.Add(info);Controls.Add(start);
  Controls.Add(mode);
  mode.Items.AddRange(new object[]{"有线 · 移动及五键","无线 · 移动及五键","有线 · 停止与恢复","无线 · 停止与恢复","有线 · 综合检查","无线 · 综合检查"});
  mode.SelectedIndexChanged+=delegate{
   radio=(mode.SelectedIndex%2)==1;
   start.Text="开始 "+(Limit/1000)+" 秒检查";
   info.Text=(radio?"只统计接收器 0036。测试前拔掉鼠标数据线。":"只统计有线 0042，首尾核对版本。")+"\n"+
    (Combined?"前 10 秒画圈并依次按下松开五键。\n再按提示画圈 5 秒、静止 10 秒、恢复画圈 5 秒。\n仅测主机输入。":Pause?"按提示画圈 5 秒，静止 10 秒，再画圈 5 秒。\n只统计 Windows 收到的非零位移，不测传感器延迟。":"点击开始后，请保持窗口在前台。\n在窗口内画小圈，依次按下并松开左、右、中、两个侧键。\n只统计所选设备的 Windows 原始输入。\n不测延迟或曝光，不自动刷写。");
  };mode.SelectedIndex=4;
  start.Click+=delegate{
   if(clock.IsRunning)return;
   try{
    start.Enabled=false;mode.Enabled=false;recovery=new Recovery();cues=Pause?new CueGuard(Combined):null;
    target=Find(); version=Status();
    if(target!=Find())throw new Exception("设备变化");
    trial=new Trial();clock.Restart();timer.Start();UpdateHud();
   }catch(Exception e){Stop(e.Message);}
  };
  timer.Tick+=delegate{
   if(clock.ElapsedMilliseconds<Limit){UpdateHud();return;}
   bool paint;if(cues!=null&&!cues.Tick(clock.ElapsedMilliseconds,out paint)){Stop("提示超时，结果无效。 "+cues.Error);return;}
   clock.Stop();timer.Stop();
   try{
    if(Find()!=target||Status()!=version||Find()!=target)throw new Exception("版本或设备变化");
    if(Combined)Stop(Source+(trial.Pass?"   五键和移动通过":"   五键或移动不完整")+"\n"+trial+"\n\n"+recovery);
    else if(Pause)Stop(Source+"\n"+recovery);else Stop(Source+(trial.Pass?"   功能检查通过":"   未通过，请检查输入")+"\n"+trial);
   }catch(Exception e){Stop("结果无效  "+e.Message);}
  };
  Deactivate+=delegate{if(clock.IsRunning)Stop("窗口失去焦点，结果无效。");};
 }
 void Stop(string s){timer.Stop();clock.Stop();info.Text=s;mode.Enabled=true;start.Enabled=true;}
 void UpdateHud(){
  bool paint=false;
  if(cues!=null&&!cues.Tick(clock.ElapsedMilliseconds,out paint)){Stop("提示超时，结果无效。 "+cues.Error);return;}
  RefreshCounts();
  if(paint){
   info.Refresh();
   long visible=clock.ElapsedMilliseconds;
   if(!clock.IsRunning)return;
   if(!cues.Painted(visible)){Stop("提示未及时绘制，结果无效。 "+cues.Error);return;}
   if(cues.Resume>=0)recovery.ResumeMs=cues.Resume-(Combined?10000:0);
  }
 }
 void RefreshCounts(){
   long ms=clock.ElapsedMilliseconds;
   if(Combined&&ms<10000){
    info.Text=Source+"\n请画圈并按下松开五键    "+(10-ms/1000)+" 秒\n\n"+trial;return;
   }
   if(Combined)ms-=10000;
   if(Pause){
    info.Text=Source+"\n\n"+(ms<5000?"请连续画圈":ms<15000?"请停止移动，保持静止":"请恢复画圈")+"    "+Math.Max(0,((ms<5000?5000:ms<15000?15000:20000)-ms+999)/1000)+" 秒\n\n"+recovery.Count+" 个非零位移包";return;}
   info.Text=Source+"     剩余 "+(20-clock.ElapsedMilliseconds/1000)+" 秒\n请在窗口内画圈并依次按下、松开五键\n\n"+trial;}
 protected override void OnHandleCreated(EventArgs e){
  base.OnHandleCreated(e);
  buffer=Marshal.AllocHGlobal(256);
  if(!RegisterRawInputDevices(new[]{new Device{Page=1,Usage=2,Flags=0x2000,Target=Handle}},1,(uint)Marshal.SizeOf(typeof(Device)))){
   start.Enabled=mode.Enabled=false;info.Text="原始输入注册失败，请关闭并重新打开检查工具。";
  }
 }
 protected override void OnHandleDestroyed(EventArgs e){
  timer.Stop();clock.Stop();Marshal.FreeHGlobal(buffer);buffer=IntPtr.Zero;base.OnHandleDestroyed(e);
 }
 protected override void WndProc(ref Message m){
  if(clock!=null&&clock.IsRunning){
   if(m.Msg==0xfe)Stop("输入设备发生变化，结果无效。");
   if(m.Msg==0xff&&clock.ElapsedMilliseconds<Limit){
    uint n=256;int h=8+2*IntPtr.Size;
    uint got=GetRawInputData(m.LParam,0x10000003,buffer,ref n,(uint)h);
    if(got<h+24||got>256)Stop("输入不完整，结果无效。");
    else if(Marshal.ReadInt32(buffer)==0&&Marshal.ReadIntPtr(buffer,8)==target){
     if((Marshal.ReadInt16(buffer,h)&1)!=0)Stop("不接受绝对坐标。");
     else {
      int x=Marshal.ReadInt32(buffer,h+12),y=Marshal.ReadInt32(buffer,h+16);
      long ticks=clock.ElapsedTicks;
      int flags=Marshal.ReadInt16(buffer,h+4);
      if(cues!=null&&!cues.Admit(clock.ElapsedMilliseconds)){base.WndProc(ref m);return;}
      if(Combined&&ticks<10*Stopwatch.Frequency)trial.Add(x,y,flags);
      else if(Pause){
       if(x!=0||y!=0)recovery.Add(ticks-(Combined?10*Stopwatch.Frequency:0));
      }else trial.Add(x,y,flags);
     }
    }
   }
  }
  base.WndProc(ref m);
 }
 [STAThread] static int Main(string[] args){
  try{
   if(args.Length==1&&args[0]=="--status"){
    var h=Find();int s=Status();if(Find()!=h)return 2;
    Console.WriteLine("0042 MI_00 unique, MI_02 GET "+Protocol.Name(s)+" map OK");return 0;
   }
   if(args.Length==1&&args[0]=="--test"){
    string p=@"\\?\HID#VID_37B0&PID_0042&MI_00#test";
    if(!Match(p)||Match(p.Replace("0042","0036"))||Match(p.Replace("00#","01#")))return 3;
    var t=new Trial();for(int j=0;j<10;j++)t.Add(1,-1,0);
    for(int i=0;i<5;i++){t.Add(0,0,1<<(2*i));if(t.Pass)return 4;t.Add(0,0,2<<(2*i));}
    if(!t.Pass)return 5;t.Add(0,0,2);if(t.Pass)return 6;
    radio=true;if(Match(p)||!Match(p.Replace("0042","0036")))return 7;
    Recovery.Test(); CueTests.Run(); Console.WriteLine("offline OK: legacy and W137 regressions; no device opened");return 0;
   }
   if(args.Length==1&&args[0]=="--receiver"){radio=true;Find();Console.WriteLine("0036 MI_00 present only");return 0;}
   if(args.Length!=0)return 7;
   Application.EnableVisualStyles();Application.Run(new Check137());return 0;
  }catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
 }
}
}
