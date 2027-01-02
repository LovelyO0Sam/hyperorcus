using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Text;
using System.Windows.Forms;
using System.Drawing;

namespace OrcusH20Config {
 sealed class PulseStudy : Form {
 [StructLayout(LayoutKind.Sequential)] struct Device { public ushort Page,Usage; public uint Flags; public IntPtr Target; }
 [StructLayout(LayoutKind.Sequential)] struct Item { public IntPtr Handle; public uint Type; }
 [DllImport("user32.dll",SetLastError=true)] static extern bool RegisterRawInputDevices(Device[] d,uint n,uint s);
 [DllImport("user32.dll",SetLastError=true)] static extern uint GetRawInputDeviceList([Out] Item[] d,ref uint n,uint s);
 [DllImport("user32.dll",CharSet=CharSet.Unicode,ExactSpelling=true,SetLastError=true)] static extern uint GetRawInputDeviceInfoW(IntPtr h,uint cmd,StringBuilder name,ref uint n);
 [DllImport("user32.dll",SetLastError=true)] static extern uint GetRawInputData(IntPtr r,uint c,IntPtr p,ref uint n,uint h);
 const uint Input=0x10000003;
 const int WM_INPUT=0xff,WM_CHANGE=0xfe;
 static IntPtr Find(string pid){
  uint n=0,s=(uint)Marshal.SizeOf(typeof(Item));
  if(GetRawInputDeviceList(null,ref n,s)!=0||n==0||n>1024)throw new InvalidOperationException("raw input inventory failed");
  var items=new Item[n];uint got=GetRawInputDeviceList(items,ref n,s);
  if(got==uint.MaxValue||got!=n)throw new InvalidOperationException("device list changed");
  var matches=new List<IntPtr>();
  foreach(var i in items){
   if(i.Type!=0)continue;
   uint len=0;
   if(GetRawInputDeviceInfoW(i.Handle,0x20000007,null,ref len)==uint.MaxValue||len==0||len>1024)continue;
   var name=new StringBuilder((int)len+1);
   if(GetRawInputDeviceInfoW(i.Handle,0x20000007,name,ref len)==uint.MaxValue)continue;
   string a=name.ToString().ToUpperInvariant();
   if(a.Contains("VID_37B0&PID_"+pid)&&!matches.Contains(i.Handle))matches.Add(i.Handle);
  }
  if(matches.Count!=1)throw new InvalidOperationException("Expected one target mouse collection, found "+matches.Count);
  return matches[0];
 }

 // Count only this mouse's relative motion on the foreground UI thread.
 // This is a Windows event rate, not a USB transaction counter.
 internal sealed class MotionRate : NativeWindow, IDisposable {
  IntPtr target,buffer;
  bool registered,invalid;
  long begin;
  int count,deltaMax;
  long deltaSum;
  readonly Form owner;
  public MotionRate(Form form,bool receiver) {
   owner=form;
   try {
    target=Find(receiver?"0036":"0042");
    buffer=Marshal.AllocHGlobal(64);
    CreateHandle(new CreateParams { Parent=new IntPtr(-3) });
    registered=RegisterRawInputDevices(new[]{new Device{Page=1,Usage=2,Flags=0x2000,Target=Handle}},1,(uint)Marshal.SizeOf(typeof(Device)));
    owner.Deactivate+=LostFocus;
    invalid=Form.ActiveForm!=owner;
    begin=Stopwatch.GetTimestamp();
   } catch(Exception) { invalid=true; }
  }
  void LostFocus(object sender,EventArgs args){invalid=true;}
  internal static bool Removed(IntPtr change,IntPtr device,IntPtr expected) {
   return change==new IntPtr(2) && device==expected;
  }
  internal static bool RelativeMotion(IntPtr data,uint bytes,IntPtr expected) {
   return bytes>=48 && bytes<=64 && Marshal.ReadInt32(data)==0 && Marshal.ReadIntPtr(data,8)==expected
     && (Marshal.ReadInt16(data,24)&1)==0 && (Marshal.ReadInt32(data,36)!=0 || Marshal.ReadInt32(data,40)!=0);
  }
  protected override void WndProc(ref Message m){
   // GIDC_ARRIVAL (1) also fires for devices present at registration.
   if(registered && m.Msg==WM_CHANGE && Removed(m.WParam,m.LParam,target)) invalid=true;
   if(registered && !invalid && m.Msg==WM_INPUT && m.WParam==IntPtr.Zero) {
    uint n=64;
    uint bytes=GetRawInputData(m.LParam,Input,buffer,ref n,24);
    if(bytes==uint.MaxValue) invalid=true;
    else if(RelativeMotion(buffer,bytes,target)) {
    count++;
    int dx=Marshal.ReadInt32(buffer,36),dy=Marshal.ReadInt32(buffer,40);
    int d=Math.Abs(dx)+Math.Abs(dy);deltaSum+=d;if(d>deltaMax)deltaMax=d;
   }
   }
   base.WndProc(ref m);
  }
  public string Result() {
   double seconds=(Stopwatch.GetTimestamp()-begin)/(double)Stopwatch.Frequency;
   return !registered || invalid || seconds<=0 ? "不可用" : (count/seconds).ToString("F0")+" Hz";
  }
  public string Delta() {
   return !registered || invalid || count<=0 ? "不可用" : (deltaSum/(double)count).ToString("F1")+" / "+deltaMax;
  }
  public void Dispose(){
   owner.Deactivate-=LostFocus;
   if(registered) RegisterRawInputDevices(new[]{new Device{Page=1,Usage=2,Flags=1}},1,(uint)Marshal.SizeOf(typeof(Device)));
   registered=false;
   if(Handle!=IntPtr.Zero) DestroyHandle();
   if(buffer!=IntPtr.Zero){Marshal.FreeHGlobal(buffer);buffer=IntPtr.Zero;}
  }
 }

 readonly OrcusDevice device;
 readonly SensorCfg expected;
 readonly Label info=new Label();
 readonly Button probe=new Button();
 readonly Button start=new Button();
 readonly System.Windows.Forms.Timer timer=new System.Windows.Forms.Timer();
 readonly long[] times=new long[130000];
 readonly double[] speeds=new double[130000];
 int count;
 IntPtr target,buffer;
 bool active;
 long origin,deadline;
 int[] first,meta,phase;
 string profile;
 public PulseStudy(OrcusDevice d,SensorCfg c) {
  device=d;expected=c;
  Text="W228–W233  ·  有线运动采样分析";
  ClientSize=new Size(620,300);
  StartPosition=FormStartPosition.CenterParent;
  Font=new Font("Microsoft YaHei UI",9);
  info.SetBounds(20,16,580,218);
  info.Text="点击开始后连续匀速移动 12 秒，保持窗口在前台。建议固定 CPI、相同表面，尽量不抬鼠。\n\n仅分析所选有线鼠标的相对位移大小和到达时间，不保存轨迹或按键。汇总结果保存到本地文档目录。\n\n测量 Windows 运动事件及固件计数。不能直接识别曝光或 USB 总线事务。";
  start.SetBounds(20,242,170,36); start.Text="开始 12 秒采样";
  if(c.Schema==0x022B || c.Schema==0x022C || c.Schema==0x022D){
   info.Text="W231 固件边界实验会短暂改变读取时刻，可能出现顿挫。点击后立即匀速移动约 3 秒，保持贴垫。实验结束恢复 70 µs。\n\n"+info.Text;
   probe.SetBounds(212,242,210,36);probe.Text="W231 · 交替读取实验";
   if(c.Schema==0x022C){
    info.Text="W232 固定 70 µs 读取，第二次事务在 26/30 µs 间切换。可能顿挫。请贴垫匀速移动约 3 秒。结束恢复 26 µs。\n\n请按 A–C–C–A 重复，保持设置一致。";
    probe.Text="W232 · 写入时序实验";
   }
   if(c.Schema==0x022D){
    info.Text="W233 两笔事务整体平移，2/26 或 6/30 µs。选择固定读取点后，在同一点完成 A–C–C–A。可能短暂顿挫。点击后贴垫匀速移动约 3 秒。完成后恢复 2/26/70 µs。";
    probe.Text="W233 · 固定脉宽实验";
    readAt.DropDownStyle=ComboBoxStyle.DropDownList;
    readAt.SetBounds(438,247,140,30);
    readAt.Items.AddRange(new object[]{"读取 68 µs","读取 70 µs","读取 72 µs","读取 74 µs"});
    readAt.SelectedIndex=1;
    Controls.Add(readAt);
   }
   probe.Click+=delegate{RunProbe();};
   Controls.Add(probe);
  }
  Controls.AddRange(new Control[]{info,start});
  start.Click+=delegate{if(active) Abort("已取消"); else Begin();};
  timer.Interval=40; timer.Tick+=delegate{if(active && Stopwatch.GetTimestamp()>=deadline) Finish();};
  Deactivate+=delegate{if(active) Abort("窗口离开前台，采样作废");};
 }
 // Page 4, words 2..6. Only the firmware controls CC3.
 public static int[] BoundaryResult(int[] page){
  if(page==null || page.Length!=12 || (page[8]&255)!=3) throw new InvalidDataException("接管已退出");
  int[] v=new int[14];
  for(int i=0;i<12;i++) v[i]=(page[2+i/4]>>(8*(i%4)))&255;
  v[12]=page[5];v[13]=page[6];
  if(v[0]!=4 && v[0]!=5) throw new InvalidDataException("未收到实验结束状态，请重新读取或停止接管");
  if(v[0]==4 && (v[3]!=0 || v[2]!=128 || v[1]<68 || v[1]>72 || v[1]%2!=0 ||
     v[4]>64 || v[5]>64 || v[6]>63 || v[8]+v[9]+v[10]>v[6] || v[11]>127 ||
     v[12]<0 || v[13]<0 || v[12]>4194304 || v[13]>4194304 || page[9]!=0))
     throw new InvalidDataException("实验统计异常或跨周期，请重新接管");
  return v;
 }
 public static int[] TransitionResult(int[] page){
  if(page==null || page.Length!=12 || (page[8]&255)!=3 || page[9]!=0)
   throw new InvalidDataException("接管已退出或发生跨周期");
  if((page[2]&255)==5) throw new InvalidDataException("实验中止，请重新接管");
  if(page[2]!=0x10004) throw new InvalidDataException("未收到完整的四轮实验");
  int[] v=new int[9]; v[0]=4;
  for(int i=0;i<8;i++) v[i+1]=(page[3+i/2]>>(16*(i%2)))&65535;
  for(int i=0;i<4;i++){
   int moving=(i==0?2044:2048)-v[i+1];
   if(moving<0 || v[i+5]<moving || v[i+5]>31*moving)
    throw new InvalidDataException("零位移计数与位移和不符");
  }
  return v;
 }
 readonly ComboBox readAt=new ComboBox();
 public static int[] PairedResult(int[] page,int selector){
  if(selector<0 || selector>3 || page==null || page.Length!=12 ||
     (page[2]&0xc000)!=(selector<<14)) throw new InvalidDataException("固件读取点不符");
  var copy=(int[])page.Clone();
  copy[2]&=~0xc000;
  return TransitionResult(copy);
 }
 async void RunProbe(){
  bool paired=expected.Schema==0x022D;
  int selector=paired?readAt.SelectedIndex:0;
  readAt.Enabled=false;
  start.Enabled=probe.Enabled=false;
  try{
   target=Find("0042");profile=Check();
   if(profile.EndsWith("MS=?")) throw new InvalidOperationException("请先确认 Motion Sync 状态");
   var before=device.PulseCounters(4);
   var health=device.PulseCounters(7);
   if(before[9]!=0 || health[2]!=0 || ((health[10]>>8)&255)!=0 ||
      (health[11]&255)!=0 || (health[9]&0xff0000)!=0)
     throw new InvalidOperationException("已有跨周期、积压、恢复或离垫，请重新接管后再试。");
   info.Text="请持续匀速移动，保持贴垫。固件正在进行时序实验，完成后自动恢复。";
   info.Refresh();
   device.StartBoundaryProbe(selector);
   await System.Threading.Tasks.Task.Delay(2300);
   if(IsDisposed) return;
   int[] page=device.PulseCounters(4);
   var after=device.PulseCounters(7);
   bool shift=paired || expected.Schema==0x022C;
   int[] v=paired?PairedResult(page,selector):shift?TransitionResult(page):BoundaryResult(page);
   if(Check()!=profile) throw new InvalidOperationException("设备配置发生变化，结果作废");
   bool clean=v[0]==4 && after[2]==0 && ((after[10]>>8)&255)==0 && (after[11]&255)==0 &&
      (after[9]&unchecked((int)0xffff0000))==(health[9]&unchecked((int)0xffff0000));
   if(shift){
    info.Text=profile+(paired?"  读取 "+(68+2*selector)+" µs":"")+"\n"+(clean?"采集完成，请对照 A–C–C–A。":"存在异常，结果作废。")+
     "\n前拍→本拍（µs）   26→26    26→30    30→26    30→30"+
     "\n零位移次数     "+string.Join("     ",Array.ConvertAll(v,x=>x.ToString()),1,4)+
     "\n限幅位移和     "+string.Join("     ",Array.ConvertAll(v,x=>x.ToString()),5,4)+"\n仅反映运动数据，不确定曝光时刻。";
   }else{
   int total=v[8]+v[9]+v[10];
   string result=!clean?"中止或存在异常，结果作废。请重新接管。":
      total==0?"未观察到通过保持检查的边界。":total<3?"通过保持的次数过少，建议复测。":"发现候选数据可读区间，请与 C 组及重复采样比较。";
   info.Text=profile+"\n"+result+"\n扫描块 "+(64-v[3])+"，候选 "+v[6]+"，通过保持 "+total+
    "\n66–70 µs  "+v[8]+" 次      68–72 µs  "+v[9]+" 次      70–74 µs  "+v[10]+" 次"+
    "\n末块早/晚零位移 "+v[4]+"/"+v[5]+"，绝对位移和 "+v[12]+"/"+v[13]+
    "\n仅反映固件读数，无法直接确认光学曝光。";
   }
   string dir=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments),"ORCUS-Pulse");
   Directory.CreateDirectory(dir);
   string file=Path.Combine(dir,paired?"paired-w233.csv":shift?"transition-w232.csv":"boundary-w231.csv");
   string columns=shift?"timestamp,profile_text,valid,state,z00,z01,z10,z11,s00,s01,s10,s11":"timestamp,profile_text,valid,state,center,index,remaining,zero_early,zero_late,candidates,last_center,hold68,hold70,hold72,hold_zeros,sum_early,sum_late";
   string line=DateTime.Now.ToString("o",CultureInfo.InvariantCulture)+",\""+profile.Replace("\"","\"\"")+"\","+(clean?"1":"0")+","+string.Join(",",v);
   if(paired){ columns+=",read_us"; line+=","+(68+2*selector); }
   File.AppendAllText(file,(!File.Exists(file)?columns+"\r\n":"")+line+"\r\n",Encoding.UTF8);
   info.Text+="\n已保存到 文档 / ORCUS-Pulse / "+Path.GetFileName(file);
  }catch(Exception ex){if(!IsDisposed)info.Text="边界实验 · "+ex.Message;}
  finally{if(!IsDisposed)readAt.Enabled=start.Enabled=probe.Enabled=true;}
 }
 string Check() {
  if(Native.FindConfigPaths(0x0042).Count!=1 || Find("0042")!=target) throw new Exception("请仅连接一只有线 H20");
  var s=device.ReadStatus();
  var c=device.ReadSensorCfg();
  if(!c.PulseControl || c.Schema!=expected.Schema || c.Mode!=3 || c.Flags!=expected.Flags || c.FpsId!=expected.FpsId || c.HighDpi!=expected.HighDpi)
    throw new Exception("设备状态变化，请重新读取");
  if(!s.ProfileOk || !s.HasDpi || !s.PollOk || s.PollingHz!=8000 || !s.ActiveOk || s.ActiveStage<1 || s.ActiveStage>s.Stages.Count)
    throw new Exception("请重新读取 8K 配置");
  return ((c.Flags&1)==0?"A":(c.NoWriteControl?"C":"B"))+" · "+(c.ForceFps ? OrcusDevice.FpsIdToHz(c.FpsId)+" 档":"基础配方")
    +" · flags="+c.Flags+" filter="+c.HighDpi+" profile="+s.Profile+" stage="+s.ActiveStage+" CPI="+string.Join("/",s.Stages[s.ActiveStage-1])+" MS="+(s.MotionOk?s.MotionSync.ToString():"?");
 }
 void Begin(){
  try {
   target=Find("0042");profile=Check();
   phase=device.PulseCounters(4);meta=device.PulseCounters(7);first=device.PulseCounters(3);
   if((phase[8]&255)!=3 || (first[0]&255)!=3 || (meta[0]&255)!=3) throw new Exception("未接管");
   buffer=Marshal.AllocHGlobal(64);
   if(!RegisterRawInputDevices(new[]{new Device{Page=1,Usage=2,Flags=0x2000,Target=Handle}},1,(uint)Marshal.SizeOf(typeof(Device)))) throw new Exception("Raw Input 注册失败");
   count=0;origin=Stopwatch.GetTimestamp();deadline=origin+12*Stopwatch.Frequency;
   probe.Enabled=false;active=true;timer.Start();start.Text="取消";
   info.Text=profile+"\n\n请持续匀速移动 12 秒，保持前台，不要点击按键。";
  } catch(Exception ex){Abort(ex.Message);}
 }
 void Stop(){
  timer.Stop();
  if(active) RegisterRawInputDevices(new[]{new Device{Page=1,Usage=2,Flags=1}},1,(uint)Marshal.SizeOf(typeof(Device)));
  active=false;probe.Enabled=true;
  if(buffer!=IntPtr.Zero){ Marshal.FreeHGlobal(buffer);buffer=IntPtr.Zero; }
  start.Text="开始 12 秒采样";
 }
 void Abort(string why){Stop();info.Text=why;}
 protected override void OnFormClosing(FormClosingEventArgs e){Stop();base.OnFormClosing(e);}
 protected override void Dispose(bool disposing){if(disposing){Stop();timer.Dispose();}base.Dispose(disposing);}
 protected override void WndProc(ref Message m){
  if(active && m.Msg==WM_CHANGE && m.LParam==target) Abort("设备变化");
  if(active && m.Msg==WM_INPUT && m.WParam==IntPtr.Zero){
   uint n=64;
   uint got=GetRawInputData(m.LParam,Input,buffer,ref n,24);
   if(got==uint.MaxValue) Abort("Raw Input 读取失败");
   else if(got>=48 && Marshal.ReadIntPtr(buffer,8)==target && Marshal.ReadInt32(buffer)==0 && (Marshal.ReadInt16(buffer,24)&1)==0){
    long t=Stopwatch.GetTimestamp();
    double x=Marshal.ReadInt32(buffer,36),y=Marshal.ReadInt32(buffer,40);
    if(t<=deadline && (x!=0 || y!=0)){
     if(count==times.Length) Abort("缓冲已满");
     else {times[count]=t-origin;speeds[count++]=Math.Sqrt(x*x+y*y);}
    }
   }
  }
  base.WndProc(ref m);
 }
 static double Median(List<double> v){v.Sort();return v.Count==0?0:(v[(v.Count-1)/2]+v[v.Count/2])/2;}
 // DFT magnitude relative to mean displacement. Aggregate each bin before
 // picking peaks so that unrelated noise peaks do not stack across windows.
 static readonly double[,] cosTable=Basis(false),sinTable=Basis(true);
 static double[,] Basis(bool sine){
  var table=new double[36,96];
  for(int b=21;b<=35;b++)
   for(int k=0;k<96;k++){
    double angle=2*Math.PI*b*k/96;
    table[b,k]=sine?Math.Sin(angle):Math.Cos(angle);
   }
  return table;
 }
 static void Peak(List<double>[] spectrum,int center,double[] result,int offset){
  for(int b=center-3;b<=center+3;b++){
   double value=Median(spectrum[b]);
   if(value>result[offset]+1e-12){
    result[offset]=value;result[offset+1]=b;
   }
  }
 }
 // Fold displacement magnitude by event index. No interpolation across gaps.
 public static double[] Analyze(long[] t,double[] v,int n,long freq){
  var p3=new List<double>();var p4=new List<double>();var cv=new List<double>();
  var spectrum=new List<double>[36];
  for(int b=21;b<=35;b++) spectrum[b]=new List<double>();
  int total=0;
  for(int i=0;i+96<=n;i+=96){
   total++;
   double elapsed=(t[i+95]-t[i])*1e6/freq;
   if(elapsed<11500 || elapsed>12250) continue;
   double sum=0,square=0;
   var bins=new double[8];
   bool ok=true;
   for(int k=0;k<96;k++){
    int j=i+k;
    if(k>0 && (t[j]<t[j-1] || (t[j]-t[j-1])*1e6/freq>500)) ok=false;
    sum+=v[j];square+=v[j]*v[j];bins[k/12]+=v[j];
   }
   if(!ok || sum<96*8 || bins.Max()-bins.Min()>sum/8*.25) continue;
   cv.Add(Math.Sqrt(Math.Max(0,96*square/(sum*sum)-1)));
   for(int b=21;b<=35;b++){
    if(b==28) continue;
    double re=0,im=0;
    for(int k=0;k<96;k++){
     double centered=v[i+k]-sum/96;
     re+=centered*cosTable[b,k];im+=centered*sinTable[b,k];
    }
    spectrum[b].Add(2*Math.Sqrt(re*re+im*im)/sum);
   }
   foreach(int period in new[]{3,4}){
    var group=new double[period];
    for(int k=0;k<96;k++) group[k%period]+=v[i+k];
    (period==3?p3:p4).Add((group.Max()-group.Min())*period/sum);
   }
  }
  var result=new double[]{total,cv.Count,Median(cv),Median(p3),Median(p4),0,0,0,0};
  Peak(spectrum,32,result,5);Peak(spectrum,24,result,7);
  return result;
 }
 void Finish(){
  Stop();
  try{
   var last=device.PulseCounters(3);var after=device.PulseCounters(7);var tail=device.PulseCounters(4);
   if((tail[8]&255)!=3 || Check()!=profile || (last[0]&255)!=3 || (after[0]&255)!=3) throw new Exception("窗口内状态变化");
   SensorCfg c=device.ReadSensorCfg();StatusData s=device.ReadStatus();
   long reads=(uint)(last[1]-first[1]),decoded=(uint)(last[9]-first[9]),callbacks=(uint)(last[5]-first[5]);
   if(reads>130000 || decoded>130000 || callbacks>130000) throw new Exception("计数重置或采样超时，结果无效");
   uint errors=(uint)(last[2]-first[2]);
   int lift=((last[6]>>24)-(first[6]>>24))&255;
   int drops=(after[10]>>8)&255,prior=(meta[10]>>8)&255;
   uint split=(uint)(tail[9]-phase[9]);
   int recovery=(after[11]-meta[11])&255;
    var a=Analyze(times,speeds,count,Stopwatch.Frequency);
    string group=(c.Flags&1)==0?"A":(c.NoWriteControl?"C":"B");
    string mode=c.ForceFps?OrcusDevice.FpsIdToHz(c.FpsId)+"fps":"base";
    int cpiX=s.Stages[s.ActiveStage-1][0],cpiY=s.Stages[s.ActiveStage-1][1];
    int dropsValue=(drops==255 || drops<prior)?-1:(drops-prior);
    int valid=(a[1]>=20 && errors==0 && split==0 && recovery==0 && lift==0 && dropsValue==0 && reads>0 && Math.Abs(reads-decoded)<=1)?1:0;
    string result=profile+"\nWindows 非零运动事件 "+count+"，合格窗口 "+a[1]+"/"+a[0]+"（每窗 96 个事件）"+
    "\n固件读取 "+reads+"，解码 "+decoded+"，回调 "+callbacks+"，错误 "+errors+
    "\n跨周期 "+split+"，恢复下限 "+recovery+"，抬起下限 "+lift+"，积压丢弃 "+(drops==255 || drops<prior?"未知":(drops-prior).ToString())+
    (a[1]<20?"\n有效窗口不足，建议提高 CPI 并保持速度。":string.Format(CultureInfo.InvariantCulture,"\n位移变异系数 {0:P2}，三拍差 {1:P2}，四拍差 {2:P2}",a[2],a[3],a[4]))+
    ((errors!=0 || recovery!=0 || lift>0 || split>0 || drops!=prior || drops==255 || reads==0 || Math.Abs(reads-decoded)>1)?"\n存在积压、抬起、异常或计数不确定，应复测。":"")+
    (a[1]<20?"":string.Format(CultureInfo.InvariantCulture,"\n三拍邻域峰 {0:P1} (k={1})，四拍邻域峰 {2:P1} (k={3})",a[5],a[6],a[7],a[8]))+
    "\n固件快照与主机窗口边界不同。以上无法证明逐帧曝光。";
   info.Text=result;
   string dir=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.MyDocuments),"ORCUS-Pulse");
    Directory.CreateDirectory(dir);
    string name=DateTime.Now.ToString("yyyyMMdd-HHmmss-fff")+"-"+profile[0]+".txt";
    File.WriteAllText(Path.Combine(dir,name),result,Encoding.UTF8);
    string csvPath=Path.Combine(dir,"pulse-summary.csv");
    string csv=string.Join(",",new string[]{
      DateTime.Now.ToString("o",CultureInfo.InvariantCulture),group,mode,c.Flags.ToString(CultureInfo.InvariantCulture),
      c.HighDpi.ToString(CultureInfo.InvariantCulture),s.Profile.ToString(CultureInfo.InvariantCulture),
      s.ActiveStage.ToString(CultureInfo.InvariantCulture),cpiX.ToString(CultureInfo.InvariantCulture),cpiY.ToString(CultureInfo.InvariantCulture),
      a[1].ToString("0",CultureInfo.InvariantCulture),count.ToString(CultureInfo.InvariantCulture),
      a[2].ToString("R",CultureInfo.InvariantCulture),a[3].ToString("R",CultureInfo.InvariantCulture),a[4].ToString("R",CultureInfo.InvariantCulture),
      reads.ToString(CultureInfo.InvariantCulture),decoded.ToString(CultureInfo.InvariantCulture),callbacks.ToString(CultureInfo.InvariantCulture),
      errors.ToString(CultureInfo.InvariantCulture),split.ToString(CultureInfo.InvariantCulture),recovery.ToString(CultureInfo.InvariantCulture),
      lift.ToString(CultureInfo.InvariantCulture),dropsValue.ToString(CultureInfo.InvariantCulture),valid.ToString(CultureInfo.InvariantCulture)});
    const string columns="timestamp,group,mode,flags,high_dpi,profile,stage,cpi_x,cpi_y,windows,events,cv,p3,p4,reads,decoded,callbacks,errors,split,recovery,lift,drops,valid";
    bool newFile=!File.Exists(csvPath);
    File.AppendAllText(csvPath,(newFile?columns+"\r\n":"")+csv+"\r\n",Encoding.UTF8);
    string scan=Path.Combine(dir,"pulse-spectrum.csv");
    string extra=string.Format(CultureInfo.InvariantCulture,",{0:X4},{1},{2:R},{3},{4:R},{5}",c.Schema,s.MotionOk?s.MotionSync.ToString(CultureInfo.InvariantCulture):"?",a[5],a[6],a[7],a[8]);
    File.AppendAllText(scan,(!File.Exists(scan)?columns+",schema,motion_sync,band3,k3,band4,k4\r\n":"")+csv+extra+"\r\n",Encoding.UTF8);
    info.Text+="\n已保存到 文档 / ORCUS-Pulse / "+name;
  }catch(Exception ex){info.Text="采样或保存失败 · "+ex.Message;}
 }
 }
}
