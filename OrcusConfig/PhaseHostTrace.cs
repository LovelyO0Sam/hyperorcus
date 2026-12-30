// Standalone, manual ORCUS/Crystal Raw Input host-visible timing experiment.
// No HID feature commands, no firmware/configuration writes, no keyboard
// registration, no input suppression, no priority/timer/system adjustments.
// Only target mouse counts and motion magnitude are stored, never buttons,
// other device data or full device path. x64-only; no fabricated per-event time.
using System;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Windows.Forms;

internal static class PhaseHostTrace {
    const int WM_INPUT=0xff, WM_INPUT_DEVICE_CHANGE=0xfe;
    const uint RID_INPUT=0x10000003, RIDI_DEVICENAME=0x20000007;
    const uint RIM_TYPEMOUSE=0, RIDEV_INPUTSINK=0x100, RIDEV_DEVNOTIFY=0x2000, RIDEV_REMOVE=1;
    const int Header=24, MouseSize=24, Cap=65536;
    static volatile bool canceled;
    static bool foreground;
    static Form panel;
    static Label display;
    static string caption;
    static bool IsRemoval(int msg,IntPtr action,IntPtr handle,IntPtr target) {
        return msg==WM_INPUT_DEVICE_CHANGE && action.ToInt64()==2 && handle==target;
    }
    static bool PreparePanel(string mode) {
        caption=mode=="wired"?"ORCUS   /   USB":"CRYSTAL   /   2.4 GHz";
        panel=new Form { Text="ORCUS  |  Raw Input", Width=540, Height=210,
            StartPosition=FormStartPosition.CenterScreen,KeyPreview=true };
        display=new Label { Dock=DockStyle.Fill,TextAlign=System.Drawing.ContentAlignment.MiddleCenter,
            BackColor=System.Drawing.Color.FromArgb(22,31,43), ForeColor=System.Drawing.Color.Aquamarine,
            Font=new System.Drawing.Font("Microsoft YaHei UI",15) };
        panel.Controls.Add(display);
        panel.KeyDown+=(o,e)=>{if(e.KeyCode==Keys.Escape)canceled=true;};
        panel.FormClosing+=(o,e)=>{canceled=true;};
        panel.Show();panel.Activate();
        var elapsed=Stopwatch.StartNew();
        long ready=-1;
        while(!canceled && elapsed.ElapsedMilliseconds<30000){
            Application.DoEvents();
            if(panel.IsDisposed)return false;
            if(!panel.ContainsFocus)ready=-1;
            else if(ready<0)ready=elapsed.ElapsedMilliseconds;
            if(ready>=0 && elapsed.ElapsedMilliseconds-ready>=3000)return true;
            display.Text=caption+"\n"+(ready<0?"请点击此窗口开始":
                "请持续画圈，倒计时   /   "+(3-(elapsed.ElapsedMilliseconds-ready)/1000)+" s")+"\n按 Esc 停止";
            Thread.Sleep(25);
        }
        return false;
    }
    [StructLayout(LayoutKind.Sequential)] struct DeviceList {public IntPtr Handle;public uint Type;}
    [StructLayout(LayoutKind.Sequential)] struct RegisterDevice {public ushort Page,Usage;public uint Flags;public IntPtr Window;}
    [DllImport("user32.dll",SetLastError=true)] static extern uint GetRawInputDeviceList([Out] DeviceList[] d,ref uint n,uint s);
    [DllImport("user32.dll",CharSet=CharSet.Unicode,SetLastError=true)] static extern uint GetRawInputDeviceInfo(IntPtr h,uint cmd, StringBuilder s,ref uint n);
    [DllImport("user32.dll",SetLastError=true)] static extern bool RegisterRawInputDevices(RegisterDevice[] d,uint n,uint s);
    [DllImport("user32.dll",SetLastError=true)] static extern uint GetRawInputData(IntPtr h,uint cmd,IntPtr d,ref uint n,uint hdr);
    [DllImport("user32.dll",SetLastError=true)] static extern uint GetRawInputBuffer(IntPtr d,ref uint n,uint hdr);
    static InvalidOperationException Api(string s) {return new InvalidOperationException(s+" error "+Marshal.GetLastWin32Error());}
    static void Check(bool b,string s){if(!b)throw new InvalidDataException(s);}
    struct Stats {
        public int N,Motion,Absolute,NoCoalesce; public long Magnitude;
        public void Add(Stats s){N+=s.N;Motion+=s.Motion;Absolute+=s.Absolute;NoCoalesce+=s.NoCoalesce;Magnitude+=s.Magnitude;}
    }
    struct Sample {public long Start,End; public int First;public Stats S;}
    // NEXTRAWINPUTBLOCK aligns each variable-size block to pointer width on x64.
    // RAWMOUSE starts at byte24: usFlags +0, lLastX +12, lLastY +16.
    static Stats Parse(IntPtr data,int bytes,uint count,IntPtr target) {
        Stats s=new Stats();int off=0;
        Check(bytes>=0 && count <= (uint)(bytes/Header),"bad record count");
        for(uint i=0;i<count;i++) {
            Check(off<=bytes-Header,"short raw input header");
            uint kind=unchecked((uint)Marshal.ReadInt32(data,off));
            int len=Marshal.ReadInt32(data,off+4);
            Check(len>=Header && len<=bytes-off,"bad raw input size");
            if(kind==RIM_TYPEMOUSE && Marshal.ReadIntPtr(data,off+8)==target) {
                Check(len>=Header+MouseSize,"short raw mouse");
                int f=Marshal.ReadInt16(data,off+Header)&0xffff;
                s.N++;
                if((f&1)!=0) s.Absolute++;
                else {
                    int x=Marshal.ReadInt32(data,off+Header+12),y=Marshal.ReadInt32(data,off+Header+16);
                    if(x!=0||y!=0)s.Motion++;
                    s.Magnitude+=Math.Abs((long)x)+Math.Abs((long)y);
                }
                if((f&8)!=0)s.NoCoalesce++;
            }
            if(i+1<count){long next=(long)off+((len+7L)&~7L);Check(next<=bytes,"alignment overflow");off=(int)next;}
        }
        return s;
    }
    static IntPtr FindTarget(string pid) {
        uint n=0,sz=(uint)Marshal.SizeOf(typeof(DeviceList));
        if(GetRawInputDeviceList(null,ref n,sz)==uint.MaxValue)throw Api("device enumeration");
        Check(n>0 && n<4096,"unreasonable mouse device inventory");
        DeviceList[] list=new DeviceList[n];uint got=GetRawInputDeviceList(list,ref n,sz);
        if(got==uint.MaxValue)throw Api("device enumeration changed");
        Check(got<=list.Length,"device enumeration changed");
        IntPtr h=IntPtr.Zero;int matches=0;
        string mark="vid_37b0&pid_"+pid;
        for(int i=0;i<(int)got;i++) if(list[i].Type==RIM_TYPEMOUSE) {
            uint len=0;if(GetRawInputDeviceInfo(list[i].Handle,RIDI_DEVICENAME,null,ref len)==uint.MaxValue)continue;
            if(len==0 || len>4096)continue;
            StringBuilder path=new StringBuilder((int)len+1);
            uint ret=GetRawInputDeviceInfo(list[i].Handle,RIDI_DEVICENAME,path,ref len);
            if(ret==uint.MaxValue)continue;
            if(path.ToString().IndexOf(mark,StringComparison.OrdinalIgnoreCase)>=0){h=list[i].Handle;matches++;}
        }
        Check(matches==1,"Expected exactly one matching ORCUS/Crystal raw mouse, found "+matches+". Unplug duplicates/check mode; no data captured.");
        return h;
    }
    sealed class Sink:NativeWindow,IDisposable {
        readonly IntPtr h,one,buffer;readonly Sample[] samples;readonly long start,deadline;readonly DateTime startUtc;
        readonly System.Windows.Forms.Timer timer;bool registered;int used;bool stop;
        public string Status="complete";public long Start{get{return start;}}public long Deadline{get{return deadline;}}
        public int Count{get{return used;}}
        public Sink(IntPtr target,int seconds) {
            h=target; samples=new Sample[seconds*16000+4096];
            one=Marshal.AllocHGlobal(256);buffer=Marshal.AllocHGlobal(Cap);
            startUtc=DateTime.UtcNow;start=Stopwatch.GetTimestamp();deadline=start+seconds*Stopwatch.Frequency;
            timer=new System.Windows.Forms.Timer();timer.Interval=50;timer.Tick+=delegate{if(canceled)End("canceled");else if(Stopwatch.GetTimestamp()>=deadline)End(Status);};
            try{
                CreateParams p=new CreateParams();p.Caption="ORCUS host timing sink";p.Parent=new IntPtr(-3);CreateHandle(p);
                RegisterDevice d=new RegisterDevice{Page=1,Usage=2,Flags=(foreground?0u:RIDEV_INPUTSINK)|RIDEV_DEVNOTIFY,Window=Handle};
                if(!RegisterRawInputDevices(new[]{d},1,(uint)Marshal.SizeOf(typeof(RegisterDevice))))throw Api("mouse registration");
                registered=true;
                if(foreground){
                    panel.Deactivate+=delegate{canceled=true;};
                    timer.Tick+=delegate{
                        if(!panel.IsDisposed)display.Text=caption+"\n保持移动，还剩   /   "+
                            Math.Max(0,(deadline-Stopwatch.GetTimestamp())/(double)Stopwatch.Frequency).ToString("0.0")+" s\n按 Esc 停止";
                    };
                }
                timer.Start();
            }catch{Dispose();throw;}
        }
        void End(string reason){if(stop)return;Status=reason;stop=true;timer.Stop();Application.ExitThread();}
        protected override void WndProc(ref Message m) {
            if(m.Msg==WM_INPUT&&!stop){
                long t0=Stopwatch.GetTimestamp();
                if(t0<deadline&&!canceled){
                    try{
                        // GetMessage removed this WM_INPUT; read its lParam before draining extras.
                        uint n=256;uint ret=GetRawInputData(m.LParam,RID_INPUT,one,ref n,Header);
                        if(ret==uint.MaxValue)throw Api("raw input read");
                        Check(ret<=256,"oversized current input");
                        Stats batch=Parse(one,(int)ret,1,h);int first=batch.N;
                        int loops=0;
                        for(;loops<4;loops++){
                            n=Cap;ret=GetRawInputBuffer(buffer,ref n,Header);
                            if(ret==uint.MaxValue)throw Api("raw input buffer");
                            if(ret==0)break;
                            batch.Add(Parse(buffer,Cap,ret,h));
                        }
                        Check(loops<4,"input backlog exceeded bounded buffer drain");
                        if(batch.N>0){
                            Check(used<samples.Length,"sample storage exceeded");
                            samples[used++]=new Sample{Start=t0-start,End=Stopwatch.GetTimestamp()-start,First=first,S=batch};
                        }
                    }catch(Exception ex){End("invalid: "+ex.Message);}
                }
            }else if(!stop && IsRemoval(m.Msg,m.WParam,m.LParam,h)){End("invalid: target mouse removed");}
            base.WndProc(ref m); // preserve standard WM_INPUT cleanup; never suppress OS input
        }
        public void Save(string folder,string mode,int rate,int seconds){
            using(StreamWriter csv=new StreamWriter(Path.Combine(folder,"host-batches.csv"),false,new UTF8Encoding(false))){
                csv.WriteLine("start_ticks,end_ticks,first_target,events,nonzero_motion,abs_motion_counts,absolute_events,no_coalesce_events");
                for(int i=0;i<used;i++){Sample v=samples[i];Stats s=v.S;
                    csv.WriteLine(String.Format(CultureInfo.InvariantCulture,"{0},{1},{2},{3},{4},{5},{6},{7}",v.Start,v.End,v.First,s.N,s.Motion,s.Magnitude,s.Absolute,s.NoCoalesce));
                }
            }
            using(StreamWriter meta=new StreamWriter(Path.Combine(folder,"meta.txt"),false,new UTF8Encoding(false))){
                meta.WriteLine("schema=ORCUS-host-batch-v1");meta.WriteLine("mode="+mode);meta.WriteLine("nominal_rate="+rate);meta.WriteLine("seconds="+seconds);
                meta.WriteLine("qpc_frequency="+Stopwatch.Frequency);meta.WriteLine("status="+Status);meta.WriteLine("batch_count="+used);meta.WriteLine("target_pid="+(mode=="wired"?"0042":"0036"));
                meta.WriteLine("foreground="+foreground);
                meta.WriteLine("start_utc="+startUtc.ToString("o",CultureInfo.InvariantCulture));
                meta.WriteLine("timing=host_message_dispatch_and_batch_drain_not_physical_USB_or_exposure");
            }
        }
        public void Dispose(){timer.Stop();timer.Dispose();if(registered){RegisterDevice d=new RegisterDevice{Page=1,Usage=2,Flags=RIDEV_REMOVE,Window=IntPtr.Zero};RegisterRawInputDevices(new[]{d},1,(uint)Marshal.SizeOf(typeof(RegisterDevice)));registered=false;}
            if(Handle!=IntPtr.Zero)DestroyHandle();Marshal.FreeHGlobal(one);Marshal.FreeHGlobal(buffer);
        }
    }
    static void Test(){
        IntPtr dev=new IntPtr(12);
        Check(!IsRemoval(WM_INPUT_DEVICE_CHANGE,new IntPtr(1),dev,dev),"arrival is not removal");
        Check(!IsRemoval(WM_INPUT_DEVICE_CHANGE,new IntPtr(2),new IntPtr(13),dev),"unrelated device removal");
        Check(IsRemoval(WM_INPUT_DEVICE_CHANGE,new IntPtr(2),dev,dev),"target removal");
        Check(!IsRemoval(WM_INPUT,new IntPtr(2),dev,dev),"ordinary report");
        Check(IntPtr.Size==8,"x64 required");IntPtr m=Marshal.AllocHGlobal(256),h=new IntPtr(0x1234);
        try{
            for(int i=0;i<256;i++)Marshal.WriteByte(m,i,0);
            // Four synthetic records: target relative/no-coalesce, other mouse,
            // target absolute (do not accumulate counts), target INT_MIN delta.
            for(int i=0;i<4;i++){int off=i*48;Marshal.WriteInt32(m,off,0);Marshal.WriteInt32(m,off+4,48);Marshal.WriteIntPtr(m,off+8,i==1?new IntPtr(0x5555):h);}
            Marshal.WriteInt16(m,24,8);Marshal.WriteInt32(m,36,7);Marshal.WriteInt32(m,40,-11);
            Marshal.WriteInt32(m,48+36,99999);Marshal.WriteInt16(m,2*48+24,1);Marshal.WriteInt32(m,2*48+36,123456);
            Marshal.WriteInt32(m,3*48+36,int.MinValue);
            Stats s=Parse(m,192,4,h);Check(s.N==3&&s.Motion==2&&s.Absolute==1&&s.NoCoalesce==1&&s.Magnitude==2147483666L,"synthetic raw parser");
            Marshal.WriteInt32(m,4,23);bool bad=false;try{Parse(m,192,4,h);}catch(InvalidDataException){bad=true;}Check(bad,"invalid short header accepted");
            Marshal.WriteInt32(m,4,48);bad=false;try{Parse(m,140,4,h);}catch(InvalidDataException){bad=true;}Check(bad,"truncated record accepted");
            Stats one=Parse(m,48,1,h);Check(one.N==1&&one.Magnitude==18,"current event read");
        }finally{Marshal.FreeHGlobal(m);}
        Console.WriteLine("Offline parser and device notification tests passed. No user32 or device access.");
    }
    [STAThread] public static int Main(string[] args){
        try{
            if(args.Length==1&&args[0]=="--self-test"){Test();return 0;}
            foreground=args.Length==4 && args[0]=="--foreground";
            if(args.Length!=4||(!foreground && args[0]!="--capture")||(args[1]!="wired"&&args[1]!="wireless")){
                Console.WriteLine("Usage: PhaseHostTrace.exe --capture|--foreground wired|wireless 1000|2000|4000|8000 10..60\nUse --foreground for motion measurements. --capture is a background control.");return 2;}
            Check(IntPtr.Size==8&&Stopwatch.IsHighResolution,"x64 high-resolution QPC required");
            int rate=int.Parse(args[2],CultureInfo.InvariantCulture),seconds=int.Parse(args[3],CultureInfo.InvariantCulture);
            Check((rate==1000||rate==2000||rate==4000||rate==8000)&&seconds>=10&&seconds<=60,"invalid rate or duration");
            if(!foreground)Console.WriteLine("Keep same DPI and settings, move continuously on the pad. Rate label must match your manual settings. No firmware/config changes.\nPress Enter to start, or Ctrl+C to quit.");
            if(!foreground)Console.ReadLine();
            Console.CancelKeyPress+=delegate(object sender,ConsoleCancelEventArgs e){e.Cancel=true;canceled=true;};
            string pid=args[1]=="wired"?"0042":"0036";
            if(foreground){if(!PreparePanel(args[1]))return 1;}else for(int i=5;i>0;i--){if(canceled)return 1;Console.WriteLine("Start in "+i+"s");Thread.Sleep(1000);}
            if(canceled)return 1;
            IntPtr target=FindTarget(pid);
            string folder=Path.Combine(AppDomain.CurrentDomain.BaseDirectory,"trace-"+DateTime.UtcNow.ToString("yyyyMMddTHHmmssfffZ",CultureInfo.InvariantCulture)+"-"+args[1]+"-"+rate);
            Check(!Directory.Exists(folder),"output collision");
            Console.WriteLine("MOVE NOW for "+seconds+" seconds. Ctrl+C cancels.");
            using(Sink sink=new Sink(target,seconds)){
                Application.Run();
                if(sink.Status=="complete"){
                    if(sink.Count<2)sink.Status="invalid: insufficient target events";
                    try{if(FindTarget(pid)!=target)sink.Status="invalid: target changed";}
                    catch(InvalidDataException){sink.Status="invalid: target unavailable";}
                }
                Directory.CreateDirectory(folder);sink.Save(folder,args[1],rate,seconds);
                Console.WriteLine(sink.Status+"; "+sink.Count+" target batches. Results: "+folder);return sink.Status=="complete"?0:1;
            }
        }catch(Exception ex){Console.Error.WriteLine(ex.Message);return 1;}
    }
}

