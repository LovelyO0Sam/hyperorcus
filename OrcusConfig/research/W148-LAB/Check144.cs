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
sealed class Check144:Form {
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
 CueSession cues;
 readonly CueLabel info=new CueLabel{Dock=DockStyle.Fill,TextAlign=ContentAlignment.MiddleCenter};
 readonly Button start=new Button{Text="开始 20 秒检查",Dock=DockStyle.Bottom,Height=64};
 readonly System.Windows.Forms.Timer timer=new System.Windows.Forms.Timer{Interval=100};
 readonly Stopwatch clock=new Stopwatch();
 IntPtr target,buffer; Trial trial;int version;
 Check144(){
  Text="ORCUS   /   W144   有线 / 无线检查";Font=new Font("Microsoft YaHei UI",12);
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
    start.Enabled=false;mode.Enabled=false;recovery=new Recovery();cues=new CueSession(Combined,Pause);
    target=Find(); version=Status();
    if(target!=Find())throw new Exception("设备变化");
    if(Form.ActiveForm!=this)throw new Exception("窗口失去焦点，结果无效。");
    trial=new Trial();clock.Restart();timer.Start();UpdateHud();
   }catch(Exception e){Stop(e.Message);}
  };
  timer.Tick+=delegate{UpdateHud();};
  Deactivate+=delegate{if(clock.IsRunning)Stop("窗口失去焦点，结果无效。");};
 }
 bool ActiveRound(){return clock.IsRunning&&!IsDisposed&&!Disposing&&Visible&&info.Visible&&WindowState!=FormWindowState.Minimized&&info.IsHandleCreated&&Form.ActiveForm==this;}
 void Stop(string s){
  if(cues!=null)cues.Cancel();timer.Stop();clock.Stop();
  if(IsDisposed||Disposing)return;
  info.Text=s;mode.Enabled=true;start.Enabled=true;
 }
 void Finish(){
  clock.Stop();timer.Stop();
  try{
   if(Find()!=target||Status()!=version||Find()!=target)throw new Exception("版本或设备变化");
   if(Combined)Stop(Source+(trial.Pass?"   五键和移动通过":"   五键或移动不完整")+"\n"+trial+"\n\n"+recovery);
   else if(Pause)Stop(Source+"\n"+recovery);else Stop(Source+(trial.Pass?"   功能检查通过":"   未通过，请检查输入")+"\n"+trial);
  }catch(Exception e){Stop("结果无效  "+e.Message);}
 }
 void UpdateHud(){
  if(!clock.IsRunning||cues==null)return;
  try{
   ClockStamp snapshot=ClockStamp.Capture(clock);
   HudResult result=cues.Update(snapshot,ActiveRound,RefreshCounts,info.RefreshAndCheck,
                                 delegate{return ClockStamp.Capture(clock);});
   if(!clock.IsRunning)return;
   if(result==HudResult.Complete){Finish();return;}
   if(result!=HudResult.Running){Stop("提示或焦点状态无效，结果无效。 "+cues.Error);return;}
   if(cues.ResumeMs>=0)recovery.ResumeMs=cues.ResumeMs;
  }catch(Exception e){Stop("提示绘制失败，结果无效。 "+e.Message);}
 }
 void RefreshCounts(HudView view){
  info.Text=view.Text(Source,trial.ToString(),recovery.Count);
 }
 protected override void OnHandleCreated(EventArgs e){
  base.OnHandleCreated(e);
  buffer=Marshal.AllocHGlobal(256);
  if(!RegisterRawInputDevices(new[]{new Device{Page=1,Usage=2,Flags=0x2000,Target=Handle}},1,(uint)Marshal.SizeOf(typeof(Device)))){
   start.Enabled=mode.Enabled=false;info.Text="原始输入注册失败，请关闭并重新打开检查工具。";
  }
 }
 protected override void OnHandleDestroyed(EventArgs e){
  if(cues!=null)cues.Cancel();timer.Stop();clock.Stop();Marshal.FreeHGlobal(buffer);buffer=IntPtr.Zero;base.OnHandleDestroyed(e);
 }
 protected override void WndProc(ref Message m){
  if(clock!=null&&clock.IsRunning){
   if(m.Msg==0xfe)Stop("输入设备发生变化，结果无效。");
   if(m.Msg==0xff&&clock.IsRunning&&cues!=null){
    ClockStamp sample=ClockStamp.Capture(clock);
    if(!cues.WithinWindow(sample)){base.WndProc(ref m);return;}
    uint n=256;int h=8+2*IntPtr.Size;
    uint got=GetRawInputData(m.LParam,0x10000003,buffer,ref n,(uint)h);
    if(got<h+24||got>256)Stop("输入不完整，结果无效。");
    else if(Marshal.ReadInt32(buffer)==0&&Marshal.ReadIntPtr(buffer,8)==target){
     if((Marshal.ReadInt16(buffer,h)&1)!=0)Stop("不接受绝对坐标。");
     else {
      int x=Marshal.ReadInt32(buffer,h+12),y=Marshal.ReadInt32(buffer,h+16);
      int flags=Marshal.ReadInt16(buffer,h+4);
      bool active=ActiveRound();
      if(!active)Stop("窗口失去焦点，结果无效。");
      else if(cues!=null){
       SampleRoute route=cues.Admit(sample,active);
       if(route==SampleRoute.Trial)trial.Add(x,y,flags);
       else if(route==SampleRoute.Recovery&&(x!=0||y!=0))recovery.Add(cues.RecoveryTicks(sample));
      }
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
    Recovery.Test(); CueTests.Run(); CueSessionTests.Run(); Console.WriteLine("offline OK: legacy, W137 and W144 regressions; no device opened");return 0;
   }
   if(args.Length==1&&args[0]=="--receiver"){radio=true;Find();Console.WriteLine("0036 MI_00 present only");return 0;}
   if(args.Length!=0)return 7;
   Application.EnableVisualStyles();Application.Run(new Check144());return 0;
  }catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
 }
}
}
