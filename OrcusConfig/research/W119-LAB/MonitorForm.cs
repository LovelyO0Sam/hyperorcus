using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.IO;
using System.Linq;
using System.Threading;
using System.Threading.Tasks;
using System.Windows.Forms;

namespace OrcusMonitor119 {
 internal sealed class DrawArea:Control {
  readonly List<Point> points=new List<Point>();
  public DrawArea() {DoubleBuffered=true;BackColor=Color.FromArgb(25,37,48);ForeColor=Color.FromArgb(219,230,238);}
  public void ClearPath(){points.Clear();Invalidate();}
  public void AddPoint(Point p) {
   if(points.Count>0&&points[points.Count-1]==p)return;
   if(points.Count>=512)points.RemoveAt(0);
   points.Add(p);Invalidate();
  }
  protected override void OnPaint(PaintEventArgs e) {
   base.OnPaint(e);
   if(points.Count>1)using(var pen=new Pen(Color.FromArgb(71,215,188),2))e.Graphics.DrawLines(pen,points.ToArray());
   using(var brush=new SolidBrush(ForeColor))e.Graphics.DrawString("仅在本区域移动与点击；仅记录当前窗口的系统事件",Font,brush,new PointF(14,14));
  }
 }
 internal sealed class MonitorForm:Form {
  static readonly Color Bg=Color.FromArgb(17,25,34),Surface=Color.FromArgb(26,37,49),TextColor=Color.FromArgb(230,237,245),
      Faint=Color.FromArgb(161,179,194),Accent=Color.FromArgb(71,215,188),Warn=Color.FromArgb(254,203,117);
  private readonly Func<IReportTransport> open;
  private CancellationTokenSource pending;
  private bool closing,fixturePreview;
  protected override bool ShowWithoutActivation{get{return fixturePreview||base.ShowWithoutActivation;}}
  private int readCount;
  internal int ReadCount{get{return readCount;}}
  private readonly Label identity=new Label(),summary=new Label(),route=new Label(),counts=new Label(),motionStatus=new Label(),motionResult=new Label();
  private readonly Button read=new Button(),sample=new Button(),begin=new Button(),stop=new Button();
  private readonly DataGridView grid=new DataGridView();
  private readonly TabControl tabs=new TabControl();
  private readonly DrawArea area=new DrawArea();
  private readonly FunctionalCheck function=new FunctionalCheck();
  private readonly Stopwatch watch=new Stopwatch();
  private readonly System.Windows.Forms.Timer tick=new System.Windows.Forms.Timer();
  static Label L(string text,Color c,int size=10){
   return new Label{Text=text,ForeColor=c,AutoSize=false,Font=new Font("Microsoft YaHei UI",size),Dock=DockStyle.Fill,TextAlign=ContentAlignment.MiddleLeft,Padding=new Padding(8,0,8,0)};
  }
  static void ConfigureLabel(Label l,Color c,int size=10) {
   l.ForeColor=c;l.AutoSize=false;l.Font=new Font("Microsoft YaHei UI",size);l.Dock=DockStyle.Fill;l.TextAlign=ContentAlignment.MiddleLeft;l.Padding=new Padding(8,2,8,2);
  }
  static void ButtonStyle(Button b,string title) {
   b.Text=title;b.FlatStyle=FlatStyle.Flat;b.FlatAppearance.BorderSize=0;b.BackColor=Accent;b.ForeColor=Bg;b.Font=new Font("Microsoft YaHei UI",10,FontStyle.Bold);
   b.Width=176;b.Height=36;b.Margin=new Padding(8,6,8,6);
  }
  static TableLayoutPanel MakeLayout(int rows) {
   return new TableLayoutPanel{Dock=DockStyle.Fill,ColumnCount=1,RowCount=rows,Padding=new Padding(14),BackColor=Bg};
  }
  static void Fixed(TableLayoutPanel t,int h){t.RowStyles.Add(new RowStyle(SizeType.Absolute,h));}
  public MonitorForm(Func<IReportTransport> opener) {
   if(opener==null)throw new ArgumentNullException("opener");open=opener;
   Text="ORCUS Monitor | W112 / W118";Font=new Font("Microsoft YaHei UI",10);BackColor=Bg;ForeColor=TextColor;
   StartPosition=FormStartPosition.CenterScreen;ClientSize=new Size(1030,730);MinimumSize=new Size(870,640);
   AutoScaleMode=AutoScaleMode.Dpi;
   tabs.Dock=DockStyle.Fill;tabs.Padding=new Point(20,8);Controls.Add(tabs);
   TabPage diag=new TabPage("只读诊断"){BackColor=Bg},fun=new TabPage("功能验证"){BackColor=Bg};
   tabs.TabPages.Add(diag);tabs.TabPages.Add(fun);
   var p=MakeLayout(7);diag.Controls.Add(p);
   Fixed(p,52);Fixed(p,50);Fixed(p,44);Fixed(p,72);Fixed(p,44);p.RowStyles.Add(new RowStyle(SizeType.Percent,100));Fixed(p,58);
   p.Controls.Add(L("ORCUS  /  诊断观察",Accent,19),0,0);
   var actions=new FlowLayoutPanel{Dock=DockStyle.Fill,WrapContents=false,BackColor=Bg};
   ButtonStyle(read,"读取状态");ButtonStyle(sample,"采样 8 个窗口");actions.Controls.Add(read);actions.Controls.Add(sample);
   p.Controls.Add(actions,0,1);
   ConfigureLabel(identity,Accent,13);p.Controls.Add(identity,0,2);
   ConfigureLabel(summary,TextColor);p.Controls.Add(summary,0,3);
   ConfigureLabel(counts,TextColor);p.Controls.Add(counts,0,4);
   grid.Dock=DockStyle.Fill;grid.BackgroundColor=Surface;grid.ReadOnly=true;grid.AllowUserToAddRows=false;grid.AllowUserToDeleteRows=false;
   grid.AllowUserToResizeRows=false;grid.RowHeadersVisible=false;grid.AutoSizeColumnsMode=DataGridViewAutoSizeColumnsMode.Fill;
   grid.SelectionMode=DataGridViewSelectionMode.FullRowSelect;grid.MultiSelect=false;grid.EnableHeadersVisualStyles=false;
   grid.ColumnHeadersDefaultCellStyle.BackColor=Surface;grid.ColumnHeadersDefaultCellStyle.ForeColor=Accent;
   grid.DefaultCellStyle.BackColor=Surface;grid.DefaultCellStyle.ForeColor=TextColor;grid.DefaultCellStyle.SelectionBackColor=Color.FromArgb(44,72,83);
   grid.DefaultCellStyle.SelectionForeColor=TextColor;grid.AlternatingRowsDefaultCellStyle.BackColor=Color.FromArgb(32,44,57);
   string[] titles={"窗口","位置","状态","P0.08","时间低27位 (μs)","孔径 (μs)","转变上界 (μs)"};
   int[] weights={7,7,20,9,22,15,20};
   for(int i=0;i<titles.Length;i++){var c=new DataGridViewTextBoxColumn{HeaderText=titles[i],FillWeight=weights[i],SortMode=DataGridViewColumnSortMode.NotSortable};grid.Columns.Add(c);}
   p.Controls.Add(grid,0,5);ConfigureLabel(route,Faint,9);p.Controls.Add(route,0,6);
   Clear("未连接 / 未读取","接入唯一一只 ORCUS 有线鼠标后，明确点击读取。启动面板不会访问设备。");
   read.Click+=async delegate{await RunRead(false);};
   sample.Click+=async delegate{await RunRead(true);};
   var f=MakeLayout(6);fun.Controls.Add(f);
   Fixed(f,52);Fixed(f,50);Fixed(f,66);f.RowStyles.Add(new RowStyle(SizeType.Percent,100));Fixed(f,91);Fixed(f,50);
   f.Controls.Add(L("ORCUS  /  15 秒功能测试",Accent,19),0,0);
   var fa=new FlowLayoutPanel{Dock=DockStyle.Fill,WrapContents=false};
   ButtonStyle(begin,"开始 15 秒测试");ButtonStyle(stop,"立即结束");stop.Enabled=false;fa.Controls.Add(begin);fa.Controls.Add(stop);f.Controls.Add(fa,0,1);
   ConfigureLabel(motionStatus,TextColor);f.Controls.Add(motionStatus,0,2);
   area.Dock=DockStyle.Fill;area.Font=new Font("Microsoft YaHei UI",10);f.Controls.Add(area,0,3);
   ConfigureLabel(motionResult,TextColor);f.Controls.Add(motionResult,0,4);
   f.Controls.Add(L("仅本窗口的 Windows 鼠标事件；不是回报率、端到端延迟或 SensorLock 测量，不区分多个鼠标。",Warn,9),0,5);
   motionStatus.Text="点击开始，然后仅使用待测试的 ORCUS 在下方区域画圆、左右移动并按下/松开各个鼠标键。另一个鼠标不要移动。";
   motionResult.Text="等待测试。";
   begin.Click+=delegate{watch.Restart();function.Begin(watch.ElapsedMilliseconds);area.ClearPath();tick.Start();begin.Enabled=false;stop.Enabled=true;UpdateFunctional();};
   stop.Click+=delegate{function.Stop();UpdateFunctional();};
   area.MouseMove+=delegate(object o,MouseEventArgs e){if(area.ClientRectangle.Contains(e.Location)&&function.Move(watch.ElapsedMilliseconds,e.X,e.Y)){area.AddPoint(e.Location);}};
   area.MouseDown+=delegate(object o,MouseEventArgs e){RecordButton(e,true);};
   area.MouseUp+=delegate(object o,MouseEventArgs e){RecordButton(e,false);};
   tick.Interval=100;tick.Tick+=delegate{UpdateFunctional();};
   FormClosing+=delegate{closing=true;if(pending!=null)pending.Cancel();function.Stop();tick.Stop();};
   FormClosed+=delegate{tick.Dispose();};
  }
  static int ButtonIndex(MouseButtons b) {switch(b){case MouseButtons.Left:return 0;case MouseButtons.Right:return 1;case MouseButtons.Middle:return 2;case MouseButtons.XButton1:return 3;case MouseButtons.XButton2:return 4;default:return -1;}}
  void RecordButton(MouseEventArgs e,bool down) {if(!area.ClientRectangle.Contains(e.Location))return;function.Button(watch.ElapsedMilliseconds,ButtonIndex(e.Button),down);UpdateFunctional();}
  void UpdateFunctional() {
   bool active=function.Tick(watch.ElapsedMilliseconds);
   if(!active){tick.Stop();begin.Enabled=true;stop.Enabled=false;}
   if(!function.Started)return;
   motionStatus.Text=active?String.Format("剩余 {0:F1} 秒：画圆、移动，在区域内完成各按钮的按下与松开。",function.Remaining(watch.ElapsedMilliseconds)/1000.0):
      "功能测试结束：计数仅表示本窗口观察到的 Windows 事件；按住未释放或未测试的键不会被判为通过。";
   var items=new List<string>();
   for(int i=0;i<5;i++)items.Add(String.Format("{0} {1}/{2}，成对 {3}{4}",FunctionalCheck.Names[i],function.Down[i],function.Up[i],function.Pairs[i],function.Held(i)?"（仍按住）":""));
   motionResult.Text="移动事件（位置变化） "+function.Moves+"    |    按下/松开计数\n"+String.Join("   ",items.Take(3))+"\n"+String.Join("   ",items.Skip(3));
  }
  void Clear(string title,string text) {
   identity.Text=title;identity.ForeColor=Warn;summary.Text=text;counts.Text="尚无有效采样；此前结果不会保留为当前确认。";grid.Rows.Clear();
   route.Text="P0.08 是软件读到的电平观察；没有光学曝光或硬件 SensorLock 的确认。独立窗口和缺口不连线。";
  }
  internal void Render(Snapshot s) {
   identity.ForeColor=Accent;identity.Text=Protocol.Name(s.Schema)+"    •    37B0:0042 有线 GET 回包确认（非密码学固件校验）";
   uint[] w=s.Status;
   summary.Text=String.Format("完成 {0:HH:mm:ss}    |    P0.08 当前 {1}    |    状态孔径 {2} μs    |    已忽略陈旧回包 {3}\n资源位图一致性：{4}；这不是硬件权限证明。",
       s.CompletedUtc.ToLocalTime(),(w[1]>>20)&1,unchecked(w[2]-w[0]),s.StaleReplies,s.ResourceCompatible?"与现有读取门槛匹配":"不匹配，未执行后续 GET");
   grid.Rows.Clear();Observations o=Observations.Compute(s.Windows);
   counts.Text=String.Format("窗口 {0}（完整 {7}，部分 {8}，全空 {9}，拒绝窗口 {4}）\n有效 {1}  |  孔径缺口 {2}  |  计数缺口 {3}  |  拒绝 {5} 槽  |  电平转变 {6}",
       s.Windows.Count,o.Valid,o.ApertureGap,o.CounterGap,o.RejectedWindows,o.RejectedSlots,o.TransitionCount,o.CompleteWindows,o.PartialWindows,o.EmptyWindows);
   foreach(Slot a in o.Slots) {
    bool ok=a.State=="有效";
    int row=grid.Rows.Add(a.Window,a.Index,a.State,ok?a.Level.ToString():"—",ok?a.Time.ToString():"—",ok?a.Width.ToString():"—",a.Bound.HasValue?a.Direction+" ≤ "+a.Bound.Value:"—");
    if(!ok)grid.Rows[row].DefaultCellStyle.ForeColor=Warn;
   }
   string routeText=s.Route==null?(s.RouteRejected?"路由详情 GET 被拒绝。":"本次未查询路由详情。"):
    String.Format("路由原始 CHEN130/134 = 0x{0:X}/0x{1:X}，端点 = 0x{2:X8}/0x{3:X8}。",s.Route[0],s.Route[1],s.Route[2],s.Route[3]);
   string obs=o.TransitionCount==0?"无可报告相邻电平转变。":String.Format("电平转变时间区间上界最小/最大 {0}/{1} μs；不是精确边沿时间。",o.MinBound,o.MaxBound);
   route.Text=routeText+" "+obs+"\n仅软件电平观察，不证明逐帧曝光、实际输入延迟或硬件 SensorLock；缺口/窗口之间不推断。";
  }
  internal void MarkFixturePreview(){fixturePreview=true;ShowInTaskbar=false;StartPosition=FormStartPosition.Manual;Location=new Point(-10000,-10000);Opacity=0;identity.Text="离线夹具演示  |  "+identity.Text;identity.ForeColor=Warn;}
  internal void SelectFunctionalFixture() {
   tabs.SelectedIndex=1;
   function.Begin(0);function.Move(0,0,0);
   for(int i=0;i<50;i++) {
    int x=300+(int)(100*Math.Cos(i*Math.PI/25)), y=160+(int)(80*Math.Sin(i*Math.PI/25));
    function.Move(i+1,x,y);area.AddPoint(new Point(x,y));
   }
   for(int i=0;i<5;i++){function.Button(70,i,true);function.Button(71,i,false);}
   function.Stop();UpdateFunctional();
   motionStatus.Text="离线夹具演示：示例移动与按钮计数，不代表实机检测。";
  }
  internal int RenderedRows{get{return grid.Rows.Count;}}
  internal string IdentityText{get{return identity.Text;}}
  internal string SummaryText{get{return summary.Text;}}
  internal string CountsText{get{return counts.Text;}}
  internal string FooterText{get{return route.Text;}}
  async Task RunRead(bool sampling) {
   if(pending!=null||closing)return;
   var cts=new CancellationTokenSource();pending=cts;read.Enabled=sample.Enabled=false;
   Clear("正在读取","已明确发起 "+(sampling?"8 个有限窗口":"一次状态和路由详情")+" 的只读 GET；不会写设置。");
   try {
    readCount++;
    Snapshot d=await Task.Run(()=>{using(IReportTransport t=open()){return new ReadSession(t).Fetch(!sampling,sampling?ReadSession.MaxWindows:0,cts.Token);}});
    if(!closing&&!IsDisposed)Render(d);
   } catch(Exception e) {
    if(!closing&&!IsDisposed)Clear("读取失败 / 本次结果丢弃",e.Message);
   } finally {
    pending=null;cts.Dispose();if(!closing&&!IsDisposed){read.Enabled=sample.Enabled=true;}
   }
  }
  [STAThread] static int Main(string[] args) {
   if(args.Length>0) {
    if(args.Length==2&&(args[0]=="--preview"||args[0]=="--preview-functional")) {
     try{SelfTests.SavePreview(args[1],args[0]=="--preview-functional");return 0;}catch(Exception){return 1;}
    }
    if(args.Length==2&&args[0]=="--test") {
     try {string log=SelfTests.Run();File.WriteAllText(args[1],log,System.Text.Encoding.UTF8);return 0;}
     catch(Exception e){File.WriteAllText(args[1],"FAIL\n"+e,System.Text.Encoding.UTF8);return 1;}
    }
    return 2;
   }
   Application.EnableVisualStyles();Application.SetCompatibleTextRenderingDefault(false);
   Application.Run(new MonitorForm(()=>new WiredGetTransport()));return 0;
  }
 }
}



