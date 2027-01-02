using System;
using System.Diagnostics;
using System.Globalization;
using System.Drawing;
using System.Runtime.InteropServices;
using System.Threading;
using System.Windows.Forms;

namespace OrcusMonitor119 {
 // Separate ordinary host checker. No device registration, GET or other
 // device access occurs until a person starts an actual foreground round.
 internal sealed class WheelCheck148:Form {
  [StructLayout(LayoutKind.Sequential)] struct InputDevice {public ushort Page,Usage;public uint Flags;public IntPtr Target;}
  [StructLayout(LayoutKind.Sequential)] struct InputItem {public IntPtr Handle;public uint Type;}
  [DllImport("user32.dll",SetLastError=true)] static extern bool RegisterRawInputDevices(InputDevice[] devices,uint count,uint size);
  [DllImport("user32.dll",SetLastError=true)] static extern uint GetRawInputDeviceList([Out] InputItem[] items,ref uint count,uint size);
  [DllImport("user32.dll",CharSet=CharSet.Unicode,SetLastError=true)] static extern uint GetRawInputDeviceInfoW(IntPtr h,uint command,System.Text.StringBuilder name,ref uint size);
  [DllImport("user32.dll",SetLastError=true)] static extern uint GetRawInputData(IntPtr raw,uint command,IntPtr buffer,ref uint size,uint header);
  const int WM_INPUT=0xff,WM_INPUT_DEVICE_CHANGE=0xfe;
  const uint RIDEV_DEVNOTIFY=0x2000,RIDEV_REMOVE=1;
  internal static IntPtr UniqueTarget(IntPtr[] selected){
   // Shared pure uniqueness gate for UI inventory and tests.
   if(selected==null||selected.Length!=1||selected[0]==IntPtr.Zero)throw new InvalidOperationException("所选 MI_00 输入设备不存在或不唯一。");
   return selected[0];
  }
  static IntPtr Find(bool wireless){
   uint n=0,size=(uint)Marshal.SizeOf(typeof(InputItem));
   if(GetRawInputDeviceList(null,ref n,size)!=0||n>1024||n==0)throw new InvalidOperationException("原始输入设备列表不可用。");
   var items=new InputItem[n];uint got=GetRawInputDeviceList(items,ref n,size);
   if(got==uint.MaxValue||got>items.Length||got!=n)throw new InvalidOperationException("设备列表变化。");
   var found=new System.Collections.Generic.List<IntPtr>();
   for(int i=0;i<(int)got;i++){
    if(items[i].Type!=0||items[i].Handle==IntPtr.Zero)continue;
    uint len=1024;var name=new System.Text.StringBuilder(1024);
    if(GetRawInputDeviceInfoW(items[i].Handle,0x20000007,name,ref len)==uint.MaxValue||len>1024)
     throw new InvalidOperationException("无法确认鼠标来源。");
    if(Check144.SourceMatch(name.ToString(),wireless))found.Add(items[i].Handle);
   }
   return UniqueTarget(found.ToArray());
  }
  static int Status(bool wireless){
   if(wireless)return 0; // no extra receiver commands, no paired-version assumption
   using(var transport=new WiredGetTransport()){
    var s=new ReadSession(transport).Fetch(false,0,CancellationToken.None);
    if(!Protocol.Known(s.Schema)||!s.ResourceCompatible)throw new InvalidOperationException("有线固件版本或既有只读状态不匹配。");
    return s.Schema;
   }
  }
  enum UiState {Idle,Preparing,Running,Checking,Reference,Finished,Invalid}
  UiState state;
  readonly ComboBox device=new ComboBox(),condition=new ComboBox(),direction=new ComboBox(),reference=new ComboBox();
  readonly NumericUpDown planned=new NumericUpDown(),units=new NumericUpDown();
  readonly TextBox actual=new TextBox();
  readonly CheckBox calibrated=new CheckBox();
  readonly CueLabel cue=new CueLabel();
  readonly TextBox result=new TextBox();
  readonly Button start=new Button(),cancel=new Button(),confirm=new Button(),withoutReference=new Button();
  readonly Label actualLabel=new Label();
  readonly TableLayoutPanel settings=new TableLayoutPanel();
  readonly System.Windows.Forms.Timer timer=new System.Windows.Forms.Timer{Interval=100};
  readonly Stopwatch clock=new Stopwatch();
  readonly string[] history=new string[8];
  WheelPlan plan;
  WheelRound round;
  WheelResult pending;
  IntPtr target,buffer;
  int schema;
  bool registered,registrationBroken,readingInput,transitioning,hudUpdating,disposingResources,timerDisposed;
  static void Combo(ComboBox box,string[] choices){
   box.DropDownStyle=ComboBoxStyle.DropDownList;box.Dock=DockStyle.Fill;
   box.Items.AddRange(choices);box.SelectedIndex=0;
  }
  static void Number(NumericUpDown box,decimal min,decimal max,decimal value,int decimals){
   box.Minimum=min;box.Maximum=max;box.DecimalPlaces=decimals;box.Value=value;box.Dock=DockStyle.Fill;
  }
  void Row(string title,Control item){
   int n=settings.RowCount;
   settings.RowCount=n+1;settings.RowStyles.Add(new RowStyle(SizeType.AutoSize));
   var label=new Label{Text=title,AutoSize=true,Anchor=AnchorStyles.Left,Margin=new Padding(3,6,8,5)};
   item.Anchor=AnchorStyles.Top|AnchorStyles.Left|AnchorStyles.Right;
   settings.Controls.Add(label,0,n);settings.Controls.Add(item,1,n);
  }
  static void Button(Button b,string text,Action click){b.Text=text;b.AutoSize=true;b.Padding=new Padding(4);b.Click+=delegate{click();};}
  internal WheelCheck148(){
   Text="ORCUS W148 UI Quality 1 · 有线 / 无线滚轮检查";
   Font=new Font("Microsoft YaHei UI",10);
   AutoScaleMode=AutoScaleMode.Dpi;StartPosition=FormStartPosition.CenterScreen;
   ClientSize=new Size(900,700);MinimumSize=new Size(700,560);
   var layout=new TableLayoutPanel{Dock=DockStyle.Fill,ColumnCount=1,RowCount=4,Padding=new Padding(10)};
   layout.ColumnStyles.Add(new ColumnStyle(SizeType.Percent,100));
   layout.RowStyles.Add(new RowStyle(SizeType.AutoSize));layout.RowStyles.Add(new RowStyle(SizeType.AutoSize));
   layout.RowStyles.Add(new RowStyle(SizeType.Percent,100));layout.RowStyles.Add(new RowStyle(SizeType.AutoSize));
   Controls.Add(layout);
   settings.Dock=DockStyle.Top;settings.AutoSize=true;settings.AutoSizeMode=AutoSizeMode.GrowAndShrink;
   settings.ColumnCount=2;settings.ColumnStyles.Add(new ColumnStyle(SizeType.AutoSize));
   settings.ColumnStyles.Add(new ColumnStyle(SizeType.Percent,100));
   Combo(device,new[]{"有线鼠标 0042 / MI_00","无线接收器 0036 / MI_00"});
   Combo(condition,new[]{"仅滚轮（保持鼠标静止）","移动 + 滚轮（连续画圈同时拨动）"});
   Combo(direction,new[]{"正向（向远离自己方向）","负向（向自己方向）"});
   Combo(reference,new[]{"手工独立数实体刻度（粗略）","独立机械 / 视频记录（用户声明）"});
   Number(planned,1,1000,20,0);Number(units,0.01m,12000,120,2);
   calibrated.Text="我已另行标定每个刻度的 Windows 单位（否则只是估计）";
   calibrated.AutoSize=true;calibrated.Dock=DockStyle.Fill;
   // Calibrated is an explicit user declaration for this source and numeric unit value.
   units.ValueChanged+=delegate{calibrated.Checked=false;};
   device.SelectedIndexChanged+=delegate{calibrated.Checked=false;};
   Row("输入来源",device);Row("动作",condition);Row("方向",direction);
   Row("计划独立计数（格）",planned);Row("预声明 Windows 单位/格",units);
   Row("参考来源",reference);Row("参考单位",calibrated);
   layout.Controls.Add(settings,0,0);
   cue.AutoSize=false;cue.Height=100;cue.Dock=DockStyle.Fill;cue.TextAlign=ContentAlignment.MiddleCenter;
   cue.BackColor=Color.FromArgb(25,36,47);cue.ForeColor=Color.White;
   cue.Text="先选动作和方向。开始后只按提示操作20秒。\r\n无线时请确认鼠标以无线工作。每种动作与方向单独一轮。\r\n120 单位不保证等于一个实体刻度；最后2秒请保持静止。";
   layout.Controls.Add(cue,0,1);
   result.Multiline=true;result.ReadOnly=true;result.ScrollBars=ScrollBars.Both;result.WordWrap=true;
   result.Dock=DockStyle.Fill;result.TabStop=false;
   result.Text="测试只在此窗口可见且有焦点时进行。本轮滚轮总量在独立实数确认后显示；不会保存逐条事件或其它鼠标数据。\r\n无线只确认接收器身份，不能确认配对鼠标固件。";
   layout.Controls.Add(result,0,2);
   var commands=new FlowLayoutPanel{AutoSize=true,AutoSizeMode=AutoSizeMode.GrowAndShrink,WrapContents=true,Dock=DockStyle.Fill,FlowDirection=FlowDirection.LeftToRight};
   Button(start,"开始 20 秒",StartRound);
   Button(cancel,"取消",delegate{Abort("用户取消，本轮不产生有效结果。");});
   Button(confirm,"确认独立实数并查看",ConfirmReference);
   Button(withoutReference,"无独立参考，查看汇总",delegate{Expose(null);});
   actualLabel.Text="实际独立刻度数（0–1000）：";actualLabel.AutoSize=true;actualLabel.Margin=new Padding(8,10,0,0);
   // Blank is not a measured zero. Accept explicit integer zero, but not a default or malformed count.
   actual.Width=82;actual.MaxLength=4;actual.TextAlign=HorizontalAlignment.Center;
   actual.TextChanged+=delegate{SetControls();};
   commands.Controls.AddRange(new Control[]{start,cancel,actualLabel,actual,confirm,withoutReference});
   layout.Controls.Add(commands,0,3);
   timer.Tick+=delegate{UpdateHud();};
   Deactivate+=delegate{if(Busy)Abort("窗口失去焦点，本轮无效。");};
   VisibleChanged+=delegate{if(!Visible&&Busy)Abort("窗口不可见，本轮无效。");};
   Resize+=delegate{if(WindowState==FormWindowState.Minimized&&Busy)Abort("窗口最小化，本轮无效。");};
   SetControls();
  }
  bool Busy {get{return state==UiState.Preparing||state==UiState.Running||state==UiState.Checking;}}
  bool ActiveWindow(){
   return !IsDisposed&&!Disposing&&Visible&&Enabled&&cue.Visible&&cue.IsHandleCreated&&
          WindowState!=FormWindowState.Minimized&&Form.ActiveForm==this;
  }
  bool TryActual(out int count){return int.TryParse(actual.Text,NumberStyles.None,CultureInfo.InvariantCulture,out count)&&count>=0&&count<=1000;}
  void ConfirmReference(){int count;if(TryActual(out count))Expose(count);}
  void SetControls(){
   if(IsDisposed||Disposing)return;
   bool ready=!Busy&&state!=UiState.Reference&&!readingInput&&!transitioning&&!hudUpdating;
   settings.Enabled=ready;start.Enabled=ready&&!registrationBroken;
   cancel.Enabled=Busy||state==UiState.Reference;
   bool canReference=state==UiState.Reference&&!readingInput&&!transitioning&&!hudUpdating;
   actualLabel.Enabled=actual.Enabled=withoutReference.Enabled=canReference;
   int count;confirm.Enabled=canReference&&TryActual(out count);
  }
  void FreeBuffer(){if(buffer!=IntPtr.Zero){Marshal.FreeHGlobal(buffer);buffer=IntPtr.Zero;}}
  bool StopCapture(){
   if(!timerDisposed)timer.Stop();clock.Stop();
   bool ok=true;
   if(registered){
    // Remove only this process's mouse Raw Input registration.
    registered=false;
    ok=RegisterRawInputDevices(new[]{new InputDevice{Page=1,Usage=2,Flags=RIDEV_REMOVE,Target=IntPtr.Zero}},1,(uint)Marshal.SizeOf(typeof(InputDevice)));
    if(!ok)registrationBroken=true;
   }
   if(!readingInput)FreeBuffer();
   target=IntPtr.Zero;
   return ok;
  }
  void Abort(string why){
   if(state==UiState.Invalid||state==UiState.Finished||state==UiState.Idle)return;
   state=UiState.Invalid;if(round!=null)round.Invalidate(why);
   bool unregistered=StopCapture();
   pending=null;
   if(!IsDisposed&&!Disposing){
    cue.Text=why+(!unregistered?"\r\n输入注册注销失败，请关闭此程序后重开。":"");
    result.Text="本轮无有效汇总。没有新增历史结果。";
    SetControls();
   }
  }
  void StartRound(){
   if(Busy||state==UiState.Reference||registrationBroken||readingInput||transitioning||hudUpdating)return;
   transitioning=true;state=UiState.Preparing;pending=null;round=null;SetControls();
   cue.Text="正在确认所选输入设备及已知版本…";
   result.Text="本轮汇总暂不显示，避免影响独立手工计数。";
   try{
    bool wireless=device.SelectedIndex==1;
    IntPtr first=Find(wireless);if(state!=UiState.Preparing)return;
    int checkedSchema=Status(wireless);if(state!=UiState.Preparing)return;
    target=first;schema=checkedSchema;
    if(Find(wireless)!=target||!ActiveWindow())throw new InvalidOperationException("设备变化或窗口不在前台。");
    plan=new WheelPlan(wireless,condition.SelectedIndex==1,direction.SelectedIndex==0,(int)planned.Value,
                       units.Value,calibrated.Checked,(ReferenceKind)reference.SelectedIndex,schema);
    round=new WheelRound(plan);
    buffer=Marshal.AllocHGlobal(WheelRaw.Capacity);
    bool admitted=RegisterRawInputDevices(new[]{new InputDevice{Page=1,Usage=2,Flags=RIDEV_DEVNOTIFY,Target=Handle}},1,(uint)Marshal.SizeOf(typeof(InputDevice)));
    registered=admitted;
    if(state!=UiState.Preparing){StopCapture();return;}
    if(!admitted)throw new InvalidOperationException("前台原始输入注册失败。");
    if(!ActiveWindow())throw new InvalidOperationException("开始时窗口状态变化。");
    state=UiState.Running;clock.Restart();timer.Start();
    SetControls();UpdateHud();
   }catch(Exception e){Abort(e.Message);}
   finally{transitioning=false;SetControls();}
  }
  void UpdateHud(){
   if(state!=UiState.Running||round==null||!clock.IsRunning)return;
   if(hudUpdating||readingInput){Abort("输入或提示更新重入，本轮无效。");return;}
   hudUpdating=true;
   try{
    var at=ClockStamp.Capture(clock);
    var status=round.Update(at,ActiveWindow,delegate(HudView v){
     if(v.Stage!=HudStage.BasicTrial)throw new InvalidOperationException("滚轮提示阶段错误。");
     cue.Text=plan.Source+"\r\n"+plan.Condition+"；"+plan.Direction+"\r\n独立数 "+plan.PlannedDetents+" 格；剩2秒前完成，然后停手。剩余 "+v.RemainingSeconds+" 秒";
    },cue.RefreshAndCheck,delegate{return ClockStamp.Capture(clock);});
    if(state!=UiState.Running)return;
    if(status==HudResult.Complete){FinishRound();return;}
    if(status!=HudResult.Running)Abort("提示状态无效："+round.Error);
   }catch(Exception e){Abort(e.Message);}
   finally{hudUpdating=false;if(state!=UiState.Running)SetControls();}
  }
  void FinishRound(){
   if(state!=UiState.Running||round==null||round.State!=WheelRoundState.Completed)return;
   if(transitioning||readingInput){Abort("输入结束重入，本轮无效。");return;}
   transitioning=true;state=UiState.Checking;IntPtr finishedTarget=target;
   try{
    if(!StopCapture()){Abort("原始输入注销失败，本轮无效。请关闭重开。");return;}
    if(!ActiveWindow()||Find(plan.Wireless)!=finishedTarget)throw new InvalidOperationException("首尾设备或焦点不一致。");
    if(state!=UiState.Checking)return;
    if(Status(plan.Wireless)!=schema)throw new InvalidOperationException("首尾版本不一致。");
    if(state!=UiState.Checking)return;
    if(Find(plan.Wireless)!=finishedTarget||!ActiveWindow())throw new InvalidOperationException("首尾设备或焦点不一致。");
    if(state!=UiState.Checking)return;
    EnterReference(round.CompletedResult());
   }catch(Exception e){Abort(e.Message);}
   finally{transitioning=false;SetControls();}
  }
  // Enter only after the original finish/identity checks succeeded.
  void EnterReference(WheelResult completed){
   pending=completed;
   state=UiState.Reference;
   actual.Clear();
   cue.Text="本轮输入采集已结束。\r\n先填写你独立数到的实际刻度数，再确认查看汇总；没有独立参考请选择仅汇总。";
   result.Text="当前滚轮量仍隐藏。请不要根据计划值猜测实际刻度数。";
   SetControls();
  }
  void Expose(int? n){
   if(state!=UiState.Reference||pending==null||readingInput||transitioning||hudUpdating)return;
   var done=pending;pending=null;state=UiState.Finished;
   try{
    string detail=done.Describe(n);
    history[done.Plan.HistoryKey]=done.Compact(n);
    var lines=new System.Collections.Generic.List<string>();
    for(int i=0;i<history.Length;i++)if(history[i]!=null)lines.Add(history[i]);
    result.Text=detail+"\r\n\r\n本窗口最近各条件汇总（不混算版本、参考或无线配对身份）：\r\n"+String.Join("\r\n",lines.ToArray());
    cue.Text="本轮结束。可以切换动作或方向，再独立测试。";
    SetControls();
   }catch(Exception e){state=UiState.Invalid;cue.Text="汇总无效："+e.Message;result.Text="本轮汇总未完成。";SetControls();}
  }
  protected override void WndProc(ref Message msg){
   try{
    if(msg.Msg==WM_INPUT_DEVICE_CHANGE&&Busy){Abort("输入设备拓扑变化，本轮无效。");return;}
    if(msg.Msg!=WM_INPUT||state!=UiState.Running||round==null||!clock.IsRunning)return;
    ClockStamp sample=ClockStamp.Capture(clock); // single receipt snapshot
    if(!round.CanCapture(sample,ActiveWindow())){
     if(round.State==WheelRoundState.Invalid)Abort(round.Error);
     return;
    }
    // No RIDEV_INPUTSINK, and reject a mismatched delivery code before reading.
    if(msg.WParam!=IntPtr.Zero){Abort("非前台的原始输入消息，本轮无效。");return;}
    if(buffer==IntPtr.Zero||target==IntPtr.Zero){Abort("输入会话已失效。");return;}
    if(readingInput){Abort("原始输入读取重入，本轮无效。");return;}
    readingInput=true;
    try{
     IntPtr readBuffer=buffer,readTarget=target;
     uint h=(uint)WheelRaw.HeaderBytes,n=h;
     uint got=GetRawInputData(msg.LParam,WheelRaw.RID_HEADER,readBuffer,ref n,h);
     if(state!=UiState.Running||target!=readTarget||buffer!=readBuffer)return;
     int expected=WheelRaw.SelectedHeader(readBuffer,got,readTarget);
     if(expected==0)return; // only header for every nonselected mouse
     if(!ActiveWindow()){Abort("窗口失去焦点，本轮无效。");return;}
     // Revalidate exact source and header size on the full selected input.
     n=WheelRaw.Capacity;
     got=GetRawInputData(msg.LParam,WheelRaw.RID_INPUT,readBuffer,ref n,h);
     if(state!=UiState.Running||target!=readTarget||buffer!=readBuffer)return;
     var data=WheelRaw.Decode(readBuffer,got,expected,readTarget);
     if(!round.Accept(sample,ActiveWindow(),data)&&round.State==WheelRoundState.Invalid)Abort(round.Error);
    }finally{readingInput=false;if(state!=UiState.Running){FreeBuffer();SetControls();}}
   }catch(Exception e){if(Busy)Abort(e.Message);}
   finally{base.WndProc(ref msg);} // required foreground WM_INPUT cleanup
  }
  protected override void OnHandleDestroyed(EventArgs e){
   if(Busy||state==UiState.Reference)Abort("窗口句柄变化，本轮无效。");
   StopCapture();base.OnHandleDestroyed(e);
  }
  protected override void Dispose(bool disposing){
   if(!disposing||disposingResources){base.Dispose(disposing);return;}
   disposingResources=true;state=UiState.Invalid;
   if(round!=null)round.Invalidate("窗口关闭。");
   StopCapture();
   try{base.Dispose(disposing);}finally{timer.Dispose();timerDisposed=true;}
  }
  // Test entry creates a nonshown form and does not call StartRound. No
  // Raw Input registration or device query occurs; UI controls only.
  internal static bool OfflineLayoutProbe(){
   using(var f=new WheelCheck148()){
    f.PerformLayout();
    bool normal=f.start.Enabled&&!f.cancel.Enabled&&!f.confirm.Enabled&&!f.actual.Enabled&&
      f.result.ReadOnly&&f.settings.Enabled&&f.device.SelectedIndex==0&&f.condition.SelectedIndex==0&&f.direction.SelectedIndex==0&&f.reference.SelectedIndex==0&&f.device.Text.Length>0&&f.condition.Text.Length>0&&f.direction.Text.Length>0&&f.reference.Text.Length>0&&f.target==IntPtr.Zero&&f.buffer==IntPtr.Zero&&!f.registered;
    f.ClientSize=new Size(730,570);f.PerformLayout();
    bool layout=normal&&f.start.Enabled&&f.result.Width>0&&f.result.Height>0&&f.cue.Width>0&&f.cue.Height>0&&
     f.device.Width>0&&f.condition.Width>0&&f.start.Width>0&&f.result.Parent!=null;
    // Inject ONLY an already aggregated fixture into the post-test UI.
    // Verify independent-count gate and actual exposure of the summary;
    // no simulated native device or fake physical observation.
    var fake=new WheelTotals();
    fake.Add(new ClockStamp(1),new WheelSample(false,true,false,240));
    var fixture=new WheelPlan(false,false,true,2,120,false,ReferenceKind.Manual,Protocol.W134);
    f.pending=new WheelResult(fixture,fake);f.state=UiState.Reference;
    f.result.Text="当前滚轮量仍隐藏。";f.SetControls();
    bool hidden=!f.result.Text.Contains("240")&&!f.start.Enabled&&!f.confirm.Enabled&&f.actual.Enabled&&f.withoutReference.Enabled&&f.actual.Text=="";
    f.transitioning=true;f.SetControls();f.Expose(9);
    hidden=hidden&&!f.confirm.Enabled&&f.pending!=null&&!f.result.Text.Contains("240");
    f.transitioning=false;f.SetControls();
    f.actual.Text="2";hidden=hidden&&f.confirm.Enabled;
    f.ConfirmReference();
    bool shown=f.state==UiState.Finished&&f.result.Text.Contains("正向 +240 单位")&&f.result.Text.Contains("独立实数 2 格")&&
      f.start.Enabled&&!f.confirm.Enabled&&f.pending==null&&f.history[fixture.HistoryKey]!=null;
    f.Expose(5);bool noReentry=!f.result.Text.Contains("独立实数 5 格");
    using(var bmp=new Bitmap(f.ClientSize.Width,f.ClientSize.Height)){
     // No Show(), no Application.Run(), no input registration. The
     // nonshown control tree's own drawing serves as layout smoke test.
     f.DrawToBitmap(bmp,new Rectangle(Point.Empty,bmp.Size));
    }
    bool answer=layout&&hidden&&shown&&noReentry&&!f.registered&&f.target==IntPtr.Zero&&f.buffer==IntPtr.Zero;
    f.Dispose();f.Dispose(); // ordinary repeated disposal, no registration
    return answer&&f.timerDisposed;
   }
  }
  [STAThread] static int Main(string[] args){
   try{
    if(args.Length==1&&args[0]=="--quality-test"){QualityProbe.Run(false);return 0;}
    if(args.Length==1&&args[0]=="--test"){
     WheelTests148.Run();
     return 0;
    }
    if(args.Length!=0)return 2;
    Application.EnableVisualStyles();
    Application.SetCompatibleTextRenderingDefault(false);
    Application.Run(new WheelCheck148());return 0;
   }catch(Exception e){Console.Error.WriteLine(e.Message);return 1;}
  }
 }
}
