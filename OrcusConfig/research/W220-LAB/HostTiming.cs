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

class ReportTiming:Form {
 [StructLayout(LayoutKind.Sequential)] struct Device { public ushort Page,Usage; public uint Flags; public IntPtr Target; }
 [StructLayout(LayoutKind.Sequential)] struct Item { public IntPtr Handle; public uint Type; }
 [DllImport("user32.dll",SetLastError=true)] static extern bool RegisterRawInputDevices(Device[] d,uint n,uint s);
 [DllImport("user32.dll",SetLastError=true)] static extern uint GetRawInputDeviceList([Out] Item[] d,ref uint n,uint s);
 [DllImport("user32.dll",CharSet=CharSet.Unicode,SetLastError=true)] static extern uint GetRawInputDeviceInfoW(IntPtr h,uint cmd,StringBuilder name,ref uint n);
 [DllImport("user32.dll",SetLastError=true)] static extern uint GetRawInputData(IntPtr r,uint c,IntPtr p,ref uint n,uint h);
 const uint Header=0x10000005, Input=0x10000003;
 const int WM_INPUT=0xff,WM_CHANGE=0xfe;
 ComboBox mode=new ComboBox(); Button start=new Button(); Label label=new Label();
 System.Windows.Forms.Timer timer=new System.Windows.Forms.Timer();
 List<long> stamps=new List<long>(130000); IntPtr target=IntPtr.Zero, buffer=IntPtr.Zero;
 bool running=false; long origin,end; string link;
 static string F(double x){return x.ToString("F3",CultureInfo.InvariantCulture);}
 static double Quantile(double[] a,double p){int i=(int)Math.Ceiling(a.Length*p)-1;return a[Math.Max(0,i)];}
 static string Summary(List<long> hits,long frequency){
  if(hits.Count<2)return "{\"status\":\"insufficient_motion\",\"events\":"+hits.Count+",\"physical_latency_measured\":false}";
  double[] gap=new double[hits.Count-1];
  for(int i=0;i<gap.Length;i++){if(hits[i+1]<hits[i])throw new InvalidOperationException("clock reversed");gap[i]=(hits[i+1]-hits[i])*1000000.0/frequency;}
  double total=(hits[hits.Count-1]-hits[0])/(double)frequency;
  if(total<=0)return "{\"status\":\"inconclusive\",\"events\":"+hits.Count+",\"physical_latency_measured\":false}";
  double[] sorted=(double[])gap.Clone(); Array.Sort(sorted);
  int gaps250=gap.Count(x=>x>250),gaps1000=gap.Count(x=>x>1000),zeros=gap.Count(x=>x==0);
  return "{\"status\":\"observed_host_arrivals\",\"events\":"+hits.Count+",\"seconds\":"+F(total)+",\"host_event_rate_hz\":"+F(gap.Length/total)+",\"gap_p50_us\":"+F(Quantile(sorted,.5))+",\"gap_p95_us\":"+F(Quantile(sorted,.95))+",\"gap_p99_us\":"+F(Quantile(sorted,.99))+",\"gap_max_us\":"+F(sorted[sorted.Length-1])+",\"gaps_over_250us\":"+gaps250+",\"gaps_over_1000us\":"+gaps1000+",\"same_tick_intervals\":"+zeros+",\"physical_latency_measured\":false,\"usb_bus_rate_measured\":false}";
 }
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
 ReportTiming(){
  Text="ORCUS  ·  主机运动事件到达间隔";Size=new Size(730,330);
  mode.Items.AddRange(new object[]{"Wireless receiver 0036","Wired mouse 0042"});mode.SelectedIndex=0;mode.DropDownStyle=ComboBoxStyle.DropDownList;mode.SetBounds(15,12,610,26);
  start.Text="开始 15 秒测试";start.SetBounds(15,50,150,35);
  label.SetBounds(15,95,660,180);label.Text="选择连接方式后，点击开始并持续移动鼠标 15 秒。仅保存目标鼠标的运动事件到达时间，不记录坐标或按键。";
  Controls.AddRange(new Control[]{mode,start,label}); start.Click+=(s,e)=>{if(running)Finish(false,"cancelled");else Begin();};
  timer.Interval=50;timer.Tick+=(s,e)=>{if(running&&Stopwatch.GetTimestamp()>=end)Finish(true,"complete");};
  Deactivate+=(s,e)=>{if(running)Finish(false,"foreground lost");};
 }
 void Begin(){
  try{
   link=mode.SelectedIndex==0?"radio":"wired";target=Find(link=="radio"?"0036":"0042");
   buffer=Marshal.AllocHGlobal(64);stamps.Clear();
   // Foreground only, no NOLEGACY flag and no INPUTSINK.
   if(!RegisterRawInputDevices(new[]{new Device{Page=1,Usage=2,Flags=0x2000,Target=Handle}},1,(uint)Marshal.SizeOf(typeof(Device))))throw new InvalidOperationException("registration failed");
   origin=Stopwatch.GetTimestamp();end=origin+15*Stopwatch.Frequency;running=true;mode.Enabled=false;start.Text="Cancel";timer.Start();label.Text="请持续移动鼠标 15 秒，保持此窗口在前台。";
  }catch(Exception ex){Cleanup();label.Text=ex.Message;}
 }
 void Cleanup(){
  RegisterRawInputDevices(new[]{new Device{Page=1,Usage=2,Flags=1,Target=IntPtr.Zero}},1,(uint)Marshal.SizeOf(typeof(Device)));
  if(buffer!=IntPtr.Zero){Marshal.FreeHGlobal(buffer);buffer=IntPtr.Zero;}
  target=IntPtr.Zero;running=false;timer.Stop();mode.Enabled=start.Enabled=true;start.Text="开始 15 秒测试";
 }
 void Finish(bool valid,string reason){
  if(!running)return;
  if(valid){try{if(Find(link=="radio"?"0036":"0042")!=target){valid=false;reason="target identity changed";}}catch{valid=false;reason="target identity unavailable";}}
  Cleanup();
  string result=valid?Summary(stamps,Stopwatch.Frequency):"{\"status\":\"aborted\",\"physical_latency_measured\":false}";
  try{
   string name=Path.Combine(Environment.CurrentDirectory,"host-"+link+"-"+DateTime.UtcNow.ToString("yyyyMMdd-HHmmss-fff")+".json");
   File.WriteAllText(name,"{\"link\":\""+link+"\",\"reason\":\""+reason+"\",\"summary\":"+result+",\"ticks_per_second\":"+Stopwatch.Frequency+",\"arrival_ticks\":["+string.Join(",",stamps.Select(x=>x.ToString(CultureInfo.InvariantCulture)).ToArray())+"]}",Encoding.UTF8);
   label.Text=reason+"\n"+result+"\n"+Path.GetFileName(name);
  }catch(Exception ex){label.Text=ex.Message;}
 }
 protected override void WndProc(ref Message m){
  if(running&&m.Msg==WM_CHANGE&&m.WParam.ToInt64()==2&&m.LParam==target){Finish(false,"target removed");}
  if(running&&m.Msg==WM_INPUT&&m.WParam==IntPtr.Zero){
   uint n=24;
   uint got=GetRawInputData(m.LParam,Header,buffer,ref n,24);
   if(got==24&&Marshal.ReadInt32(buffer,0)==0&&Marshal.ReadIntPtr(buffer,8)==target){
    int expected=Marshal.ReadInt32(buffer,4);
    if(expected>=48&&expected<=64){
     n=64;got=GetRawInputData(m.LParam,Input,buffer,ref n,24);
     if(got==expected&&Marshal.ReadIntPtr(buffer,8)==target&&Marshal.ReadInt32(buffer,0)==0){
      // Data is not retained: only a nonzero relative-motion event's host arrival time.
      if((Marshal.ReadInt16(buffer,24)&1)==0&&(Marshal.ReadInt32(buffer,36)!=0||Marshal.ReadInt32(buffer,40)!=0)){
       long t=Stopwatch.GetTimestamp();
       if(t<=end&&stamps.Count<150000)stamps.Add(t-origin);
      }
     }
    }
   }
  }
  base.WndProc(ref m);
 }
 protected override void OnFormClosing(FormClosingEventArgs e){if(running)Finish(false,"closed");base.OnFormClosing(e);}
 [STAThread] static int Main(string[] args){
  if(args.Length==1&&args[0]=="--test"){
   var seq=new List<long>{0,125,250,375,500,625,750,875,1000};
   string a=Summary(seq,1000000);
   if(!a.Contains("\"host_event_rate_hz\":8000.000")||!a.Contains("\"gap_p99_us\":125.000"))return 1;
   if(!Summary(new List<long>{0},1000000).Contains("insufficient_motion"))return 2;
   if(!Summary(new List<long>{0,0},1000000).Contains("inconclusive"))return 3;
   if(!Summary(new List<long>{0,125,250,1500},1000000).Contains("\"gaps_over_1000us\":1"))return 4;
   try{Summary(new List<long>{100,90},1000000);return 5;}catch(InvalidOperationException){}
   Console.WriteLine("PASS five summary tests; no input registration");return 0;
  }
  Application.EnableVisualStyles();
  var form=new ReportTiming();
  if(args.Length==1 && args[0]=="--radio-once"){
   form.Shown+=(s,e)=>{form.Activate();form.Begin();if(!form.running){Console.WriteLine(form.label.Text);form.Close();}};
   form.timer.Tick+=(s,e)=>{if(!form.running){Console.WriteLine(form.label.Text);form.Close();}};
   var exit=new System.Windows.Forms.Timer{Interval=17500};
   exit.Tick+=(s,e)=>form.Close();exit.Start();
  }
  Application.Run(form);return 0;
 }
}

